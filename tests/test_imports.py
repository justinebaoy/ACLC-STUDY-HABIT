from contextlib import closing
from io import BytesIO
from pathlib import Path
from unittest import TestCase
from unittest.mock import MagicMock, patch
from uuid import UUID

from jinja2 import DictLoader
from werkzeug.test import EnvironBuilder

from app import create_app
from app.survey_csv import MAX_FILE_BYTES
from test_startup import TEST_SETTINGS


FIXTURES = Path(__file__).resolve().parents[1] / "docs" / "fixtures"
OWNER_ID = UUID(int=1)
OTHER_ID = UUID(int=2)
CSRF_TOKEN = "test-form-token"
TEST_TEMPLATES = {
    "workspace.html": "{{ form_error or '' }}",
    "import_review.html": """
        {{ import_review.filename }} {{ import_review.questionnaire_version }}
        Rows: {{ import_review.total_rows }}/{{ import_review.accepted_rows }}/{{ import_review.excluded_rows }}
        {% for issue in import_review.issues %}
            {{ issue.row }} {{ issue.field }} {{ issue.severity }}
        {% endfor %}
        {% for notice in page.notices %}{{ notice.text }}{% endfor %}
    """,
}


class ImportDatabase:
    def __init__(self):
        self.phase = "test"
        self.previews = {}
        self.datasets = {}
        self.responses = []
        self.connection = MagicMock()
        self.connection.__enter__.return_value = self.connection
        self.connection.execute.side_effect = self.execute
        self.connection.cursor.return_value.__enter__.return_value.executemany.side_effect = (
            self.save_responses
        )

    def execute(self, statement, params=()):
        query = " ".join(statement.lower().split())
        cursor = MagicMock()
        if "from study_habits.published_report" in query:
            cursor.fetchone.return_value = (self.phase,)
        elif "from study_habits.researchers" in query:
            cursor.fetchone.return_value = (True,) if params[0] in (OWNER_ID, OTHER_ID) else None
        elif query.startswith("insert into study_habits.import_previews"):
            owner, filename, version, summary, accepted, issues = params
            preview_id = UUID(int=100 + len(self.previews))
            self.previews[preview_id] = (owner, filename, version, summary.obj, accepted.obj, issues.obj)
            cursor.fetchone.return_value = (preview_id,)
        elif "from study_habits.import_previews" in query:
            preview_id, owner = params
            row = self.previews.get(preview_id)
            cursor.fetchone.return_value = row[1:] if row and row[0] == owner else None
        elif "from study_habits.datasets where source_preview_id" in query:
            row = self.datasets.get(params[0])
            cursor.fetchone.return_value = (row[0],) if row else None
        elif query.startswith("insert into study_habits.datasets"):
            preview_id, version, count, exclusions, note = params
            dataset_id = UUID(int=200 + len(self.datasets))
            if preview_id in self.datasets:
                raise AssertionError("A repeat confirmation attempted to insert a dataset again.")
            self.datasets[preview_id] = (dataset_id, version, count, exclusions.obj, note)
            cursor.fetchone.return_value = (dataset_id,)
        elif "from study_habits.datasets" in query or "from study_habits.analysis_runs" in query:
            cursor.fetchall.return_value = []
        else:
            raise AssertionError("Unexpected database operation in CSV import.")
        return cursor

    def save_responses(self, statement, rows):
        if "insert into study_habits.survey_responses" not in statement.lower():
            raise AssertionError("Unexpected batch operation in CSV import.")
        self.responses.extend((dataset_id, row, values.obj) for dataset_id, row, values in rows)


class ImportTests(TestCase):
    def setUp(self):
        with patch.dict("os.environ", TEST_SETTINGS, clear=True):
            self.app = create_app()
        self.app.testing = True
        self.app.jinja_loader = DictLoader(TEST_TEMPLATES)
        self.client = self.client_for(OWNER_ID)
        self.database = ImportDatabase()
        self.enterContext(patch("app.database.psycopg.connect", return_value=self.database.connection))

    def client_for(self, researcher_id):
        client = self.app.test_client()
        with client.session_transaction() as session:
            session["researcher_id"] = str(researcher_id)
            session["csrf_token"] = CSRF_TOKEN
        return client

    def upload(self, filename, *, content=None, csrf_token=CSRF_TOKEN):
        raw = (FIXTURES / filename).read_bytes() if content is None else content
        with closing(EnvironBuilder(path="/imports", method="POST", data={
            "file": (BytesIO(raw), filename),
            "questionnaire_version": "v1",
            "csrf_token": csrf_token,
        })) as builder:
            environ = builder.get_environ()
            with environ["wsgi.input"]:
                return self.client.open(environ)

    def stage(self, filename, *, content=None):
        result = self.upload(filename, content=content)
        self.assertEqual(result.status_code, 303)
        self.assertTrue(result.location.startswith("/imports/"))
        return result.location

    def confirm(self, preview_url, **fields):
        return self.client.post(
            f"{preview_url}/confirm", data={"csrf_token": CSRF_TOKEN, **fields}
        )

    def test_valid_upload_previews_then_saves_72_source_rows_once(self):
        preview_url = self.stage("survey-valid.csv")
        preview = self.client.get(preview_url)
        self.assertEqual(preview.status_code, 200)
        self.assertIn(b"survey-valid.csv v1", preview.data)
        self.assertIn(b"Rows: 72/72/0", preview.data)
        self.assertTrue(preview.cache_control.no_store)
        self.assertFalse(self.database.datasets)

        first = self.confirm(preview_url)
        again = self.confirm(preview_url)
        self.assertEqual(first.status_code, 303)
        self.assertTrue(first.location.startswith("/research"))
        self.assertEqual(again.status_code, 303)
        self.assertEqual(again.location, first.location)

        (dataset,) = self.database.datasets.values()
        self.assertEqual(dataset[1:4], ("v1", 72, []))
        self.assertEqual([row for _, row, _ in self.database.responses], list(range(2, 74)))
        self.assertEqual({dataset_id for dataset_id, _, _ in self.database.responses}, {dataset[0]})

    def test_exclusions_require_both_fields_and_duplicate_answers_are_retained(self):
        preview_url = self.stage("survey-invalid-rows.csv")
        preview = self.client.get(preview_url)
        self.assertIn(b"Rows: 6/4/2", preview.data)
        self.assertIn(b"3 study_hours error", preview.data)
        self.assertIn(b"5 program error", preview.data)

        for form in ({"confirm_exclusions": "on"}, {"exclusion_note": "Reviewed."}):
            with self.subTest(form=form):
                self.assertEqual(self.confirm(preview_url, **form).status_code, 422)
                self.assertFalse(self.database.datasets)
                self.assertFalse(self.database.responses)

        result = self.confirm(preview_url, confirm_exclusions="on", exclusion_note="Reviewed.")
        self.assertEqual(result.status_code, 303)
        self.assertEqual(self.confirm(preview_url).status_code, 303)
        (dataset,) = self.database.datasets.values()
        self.assertEqual(dataset[2], 4)
        self.assertEqual({issue["row"] for issue in dataset[3]}, {3, 5})
        self.assertEqual(dataset[4], "Reviewed.")
        responses = {row: values for _, row, values in self.database.responses}
        self.assertEqual(set(responses), {2, 4, 6, 7})
        self.assertEqual(responses[2], responses[7])

    def test_missing_header_returns_workspace_error_without_creating_preview(self):
        result = self.upload("survey-missing-column.csv")
        self.assertEqual(result.status_code, 422)
        self.assertIn(b"study_hours", result.data)
        self.assertFalse(self.database.previews)

    def test_oversized_file_returns_workspace_error_without_creating_preview(self):
        for size in (MAX_FILE_BYTES + 1, MAX_FILE_BYTES + 32 * 1024):
            with self.subTest(size=size):
                with self.upload("oversized.csv", content=b"x" * size) as result:
                    self.assertEqual(result.status_code, 422)
                self.assertFalse(self.database.previews)

    def test_corrected_upload_creates_a_new_preview_without_replacing_saved_data(self):
        original = self.stage("survey-invalid-rows.csv")
        saved = self.confirm(original, confirm_exclusions="on", exclusion_note="Reviewed.")
        self.assertEqual(saved.status_code, 303)
        saved_datasets = self.database.datasets.copy()
        saved_responses = self.database.responses.copy()

        corrected = self.stage("survey-valid.csv")
        self.assertNotEqual(original, corrected)
        self.assertIn(b"Rows: 72/72/0", self.client.get(corrected).data)
        self.assertEqual(self.database.datasets, saved_datasets)
        self.assertEqual(self.database.responses, saved_responses)

    def test_zero_accepted_rows_remain_unsaved(self):
        lines = (FIXTURES / "survey-invalid-rows.csv").read_bytes().splitlines(keepends=True)
        preview_url = self.stage("all-invalid.csv", content=lines[0] + lines[2] + lines[4])
        self.assertIn(b"Rows: 2/0/2", self.client.get(preview_url).data)
        result = self.confirm(preview_url, confirm_exclusions="on", exclusion_note="Reviewed.")
        self.assertEqual(result.status_code, 422)
        self.assertFalse(self.database.datasets)
        self.assertFalse(self.database.responses)

    def test_review_and_confirmation_are_private_to_preview_owner(self):
        preview_url = self.stage("survey-valid.csv")
        other = self.client_for(OTHER_ID)
        self.assertEqual(other.get(preview_url).status_code, 404)
        self.assertEqual(
            other.post(f"{preview_url}/confirm", data={"csrf_token": CSRF_TOKEN}).status_code,
            404,
        )
        self.assertFalse(self.database.datasets)

    def test_mutation_requires_session_and_csrf(self):
        anonymous = self.app.test_client()
        response = anonymous.post("/imports")
        self.assertEqual(response.status_code, 303)
        self.assertEqual(response.location, "/login")
        self.assertEqual(self.upload("survey-valid.csv", csrf_token="wrong").status_code, 400)
        self.assertFalse(self.database.previews)
        preview_url = self.stage("survey-valid.csv")
        self.assertEqual(self.confirm(preview_url, csrf_token="wrong").status_code, 400)
        self.assertFalse(self.database.datasets)

    def test_phase_mismatch_blocks_import_reads_and_writes(self):
        preview_url = self.stage("survey-valid.csv")
        self.database.phase = "research"
        self.assertEqual(self.upload("survey-valid.csv").status_code, 503)
        self.assertEqual(self.client.get(preview_url).status_code, 503)
        self.assertEqual(self.confirm(preview_url).status_code, 503)
        self.assertEqual(len(self.database.previews), 1)
        self.assertFalse(self.database.datasets)
