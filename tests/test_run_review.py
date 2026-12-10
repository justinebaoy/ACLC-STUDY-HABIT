from dataclasses import dataclass
from pathlib import Path
from unittest import TestCase
from unittest.mock import MagicMock, patch
from uuid import UUID

from jinja2 import DictLoader

from app import create_app
from app.analysis_profiles import profile_groups, summarize_rows
from app.survey_csv import validate_csv
from test_startup import TEST_SETTINGS


RESEARCHER = UUID(int=1)
DATASET = UUID(int=2)
RUN = UUID(int=3)
CSRF_TOKEN = "run-review-token"
PRIVATE_MARKER = "private-row-membership"
INCONCLUSIVE_REASON = "Too few distinct patterns for eligible groups."
FIXTURES = Path(__file__).resolve().parents[1] / "docs" / "fixtures"

REVIEW_TEMPLATE = """
    Status: {{ analysis.status }}.
    {% if analysis.error %}{{ analysis.error }}{% endif %}
    Approved: {{ analysis.approved_report_id or '' }}.
    Decision: {{ approval.decision }}.
    Rationale: {{ approval.rationale }}
    {% for notice in page.notices %}{{ notice.text }}{% endfor %}
    {{ analysis.candidates | tojson }}
    {{ analysis.sensitivity | tojson }}
    {% if analysis.report_preview %}
        Preview: {{ analysis.preview_k }}.
        Valid responses: {{ analysis.report_preview.overall_valid_n }}.
        Mean: {{ analysis.report_preview.summary.study_hours_mean }}.
        {{ analysis.report_preview.groups | tojson }}
    {% endif %}
"""


@dataclass
class StoredRun:
    status: str
    error: str | None = None
    inconclusive: bool = False


class RunDatabase:
    def __init__(self):
        rows = validate_csv((FIXTURES / "survey-valid.csv").read_bytes()).accepted_rows[:8]
        labels = [1, 2, 1, 2, 1, 2, 1, 2]
        self.summaries = summarize_rows(rows)
        self.candidates = [
            {"k": 2, "eligible": True, "inertia": 9.5, "silhouette": 0.6,
             "davies_bouldin": 0.5, "stability_ari": 0.9, "sizes": [4, 4], "reason": None,
             "seed_runs": [PRIVATE_MARKER]},
            {"k": 3, "eligible": False, "inertia": None, "silhouette": None,
             "davies_bouldin": None, "stability_ari": None, "sizes": None,
             "reason": "Fewer groups found.", "seed_runs": []},
        ]
        self.assignments = {
            "2": {"memberships": [PRIVATE_MARKER], "profiles": profile_groups(rows, labels)},
        }
        self.sensitivity = {
            "2": [{"configuration": "Without study location", "ari": 0.7, "sizes": [4, 4],
                   "note": None, "profiles": [PRIVATE_MARKER], "profile_changes": []}],
        }
        self.datasets = {DATASET}
        self.runs = {RUN: StoredRun("complete")}
        self.reports = {}
        self.current_report = UUID(int=99)
        self.created_runs = []
        self.phase = "test"
        self.active = True
        self.connection = MagicMock()
        self.connection.__enter__.return_value = self.connection
        self.connection.execute.side_effect = self.execute

    def start_run(self, db, dataset_id, researcher_id):
        if dataset_id not in self.datasets:
            return None
        if researcher_id != RESEARCHER:
            raise AssertionError("Run has the wrong researcher.")
        run_id = UUID(int=100 + len(self.created_runs))
        self.created_runs.append(run_id)
        self.runs[run_id] = StoredRun("running")
        return run_id

    def complete_run(self, db, run_id):
        run = self.runs[run_id]
        run.status = "complete"
        return run.status

    def execute(self, statement, params=()):
        query = " ".join(statement.lower().split())
        cursor = MagicMock()
        if "from study_habits.published_report" in query:
            cursor.fetchone.return_value = (self.phase,)
        elif "from study_habits.researchers" in query:
            cursor.fetchone.return_value = (self.active,)
        elif "from study_habits.analysis_runs" in query:
            cursor.fetchone.return_value = self.run_row(params[0])
        elif "from study_habits.reports" in query:
            report = self.reports.get(params[0])
            cursor.fetchone.return_value = (report["id"],) if report else None
        elif query.startswith("insert into study_habits.reports"):
            self.insert_report(params)
        elif query.startswith("update study_habits.published_report"):
            self.current_report = params[0]
            cursor.fetchone.return_value = (True,)
            cursor.rowcount = 1
        else:
            raise AssertionError(f"Unexpected database operation: {query}")
        return cursor

    def run_row(self, run_id):
        run = self.runs.get(run_id)
        if run is None:
            return None

        summary = candidates = assignments = sensitivity = None
        if run.status == "complete":
            summary = self.summaries
            candidates = [] if run.inconclusive else self.candidates
            assignments = {} if run.inconclusive else self.assignments
            sensitivity = {} if run.inconclusive else self.sensitivity
        return (
            run_id, DATASET, run.status, run.error, "v1",
            {"reason": INCONCLUSIVE_REASON} if run.inconclusive else {},
            summary, candidates, assignments, sensitivity,
        )

    def insert_report(self, params):
        report_id, run_id, decision, selected_k, rationale, _, _, payload = params
        if run_id in self.reports:
            raise AssertionError("A repeat approval attempted to replace an immutable report.")
        self.reports[run_id] = {
            "id": report_id,
            "decision": decision,
            "selected_k": selected_k,
            "rationale": rationale,
            "payload": payload.obj,
        }


class RunReviewTests(TestCase):
    def setUp(self):
        with patch.dict("os.environ", TEST_SETTINGS, clear=True):
            self.app = create_app()
        self.app.testing = True
        self.production_templates = self.app.jinja_loader
        self.app.jinja_loader = DictLoader({"analysis_review.html": REVIEW_TEMPLATE})
        self.client = self.app.test_client()
        with self.client.session_transaction() as session:
            session["researcher_id"] = str(RESEARCHER)
            session["csrf_token"] = CSRF_TOKEN
        self.database = RunDatabase()
        self.enterContext(patch("app.database.psycopg.connect", return_value=self.database.connection))
        self.enterContext(patch("app.run_review.start_run", side_effect=self.database.start_run))
        self.enterContext(patch("app.run_review.execute_run", side_effect=self.database.complete_run))

    def approve(self, run_id=RUN, **fields):
        return self.client.post(
            f"/runs/{run_id}/approve",
            data={"csrf_token": CSRF_TOKEN, **fields},
        )

    def test_start_creates_a_new_draft_on_each_retry(self):
        old_pointer = self.database.current_report
        for expected_id in (UUID(int=100), UUID(int=101)):
            response = self.client.post(f"/datasets/{DATASET}/runs", data={"csrf_token": CSRF_TOKEN})

            self.assertEqual(response.status_code, 303)
            self.assertEqual(response.location, f"/runs/{expected_id}")
            self.assertIn(b"Status: complete.", self.client.get(response.location).data)
        self.assertEqual(self.database.current_report, old_pointer)
        self.assertEqual(self.database.reports, {})

    def test_review_shows_eligible_preview_without_private_assignment_data(self):
        response = self.client.get(f"/runs/{RUN}?k=2")

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.cache_control.no_store)
        self.assertIn(b"Preview: 2.", response.data)
        self.assertIn(b"Valid responses: 8.", response.data)
        self.assertIn(b"Without study location", response.data)
        self.assertNotIn(PRIVATE_MARKER.encode(), response.data)

    def test_production_review_approves_the_previewed_candidate_and_hides_the_form(self):
        self.app.jinja_loader = self.production_templates
        draft = self.client.get(f"/runs/{RUN}?k=2")

        self.assertEqual(draft.status_code, 200)
        self.assertRegex(draft.get_data(as_text=True), r'<input [^>]*name="selected_k"[^>]*value="2"')
        self.assertEqual(draft.data.count(b"Mean study hours/day"), 3)
        self.assertNotIn(PRIVATE_MARKER.encode(), draft.data)
        self.assertIn(b"Approve report", draft.data)

        approval = self.approve(decision="selected", selected_k="2", rationale="Stable separation.")
        self.assertEqual(approval.status_code, 303)
        published = self.client.get(approval.location)

        self.assertEqual(published.status_code, 200)
        self.assertIn(str(self.database.current_report).encode(), published.data)
        self.assertNotIn(f'action="/runs/{RUN}/approve"'.encode(), published.data)
        self.assertNotIn(b">Draft<", published.data)

    def test_production_review_shows_the_inconclusive_reason_and_descriptive_findings(self):
        self.app.jinja_loader = self.production_templates
        self.database.runs[RUN] = StoredRun("complete", inconclusive=True)

        review = self.client.get(f"/runs/{RUN}")

        self.assertEqual(review.status_code, 200)
        self.assertIn(INCONCLUSIVE_REASON.encode(), review.data)
        self.assertIn(b"Mean study hours/day", review.data)
        self.assertIn(b"Report inconclusive clustering", review.data)
        self.assertNotRegex(review.get_data(as_text=True), r'<input [^>]*name="selected_k"')

    def test_unknown_or_ineligible_candidates_are_rejected(self):
        for selected_k in ("3", "99", "invalid"):
            with self.subTest(selected_k=selected_k):
                response = self.client.get(f"/runs/{RUN}?k={selected_k}")
                self.assertEqual(response.status_code, 422)
                self.assertNotIn(f"Preview: {selected_k}.".encode(), response.data)

    def test_running_and_failed_runs_cannot_be_approved(self):
        old_pointer = self.database.current_report
        for status in ("running", "failed"):
            with self.subTest(status=status):
                self.database.runs[RUN] = StoredRun(status, error="Analysis could not complete." if status == "failed" else None)
                review = self.client.get(f"/runs/{RUN}")
                self.assertEqual(review.status_code, 200)
                self.assertIn(f"Status: {status}.".encode(), review.data)
                if status == "failed":
                    self.assertIn(b"Analysis could not complete.", review.data)
                response = self.approve(decision="inconclusive", rationale="Reviewed.")
                self.assertEqual(response.status_code, 422)
        self.assertEqual(self.database.current_report, old_pointer)
        self.assertFalse(self.database.reports)

    def test_invalid_approval_leaves_current_report_unchanged(self):
        old_pointer = self.database.current_report
        for form in (
            {"decision": "other", "rationale": "Reviewed."},
            {"decision": "selected", "selected_k": "3", "rationale": "Reviewed."},
            {"decision": "selected", "rationale": "Reviewed."},
            {"decision": "inconclusive", "rationale": "   "},
        ):
            with self.subTest(form=form):
                self.assertEqual(self.approve(**form).status_code, 422)
        self.assertEqual(self.database.current_report, old_pointer)
        self.assertFalse(self.database.reports)

    def test_rejected_approval_preserves_decision_and_rationale(self):
        response = self.approve(decision="selected", selected_k="3", rationale="Keep this rationale.")

        self.assertEqual(response.status_code, 422)
        self.assertIn(b"Decision: selected.", response.data)
        self.assertIn(b"Rationale: Keep this rationale.", response.data)

    def test_approval_is_immutable_and_repeat_does_not_republish_old_report(self):
        first = self.approve(decision="selected", selected_k="2", rationale="Stable separation.")
        self.assertEqual(first.status_code, 303)
        self.assertEqual(first.location, f"/runs/{RUN}")
        original = self.database.reports[RUN]
        self.assertEqual(self.database.current_report, original["id"])
        self.assertEqual(original["payload"]["overall"]["groups"]["selected_k"], 2)
        self.assertNotIn(PRIVATE_MARKER, str(original["payload"]))
        self.assertIn(f"Approved: {original['id']}.".encode(), self.client.get(first.location).data)

        second_run = UUID(int=4)
        self.database.runs[second_run] = StoredRun("complete", inconclusive=True)
        second = self.approve(second_run, decision="inconclusive", rationale="Insufficient variation.")
        self.assertEqual(second.status_code, 303)
        replacement = self.database.reports[second_run]
        self.assertEqual(replacement["payload"]["overall"]["groups"]["rows"], [])
        self.assertEqual(replacement["payload"]["overall"]["overall_valid_n"], 8)
        self.assertEqual(self.database.current_report, replacement["id"])

        repeated = self.approve(decision="inconclusive", rationale="Changed my mind.")
        self.assertEqual(repeated.status_code, 303)
        self.assertEqual(self.database.reports[RUN], original)
        self.assertEqual(self.database.current_report, replacement["id"])

    def test_unknown_resources_404_and_mutations_require_sign_in_and_csrf(self):
        unknown = UUID(int=7)
        self.assertEqual(
            self.client.post(f"/datasets/{unknown}/runs", data={"csrf_token": CSRF_TOKEN}).status_code, 404
        )
        self.assertEqual(self.client.get(f"/runs/{unknown}").status_code, 404)
        self.assertEqual(self.approve(unknown, decision="inconclusive", rationale="Reviewed.").status_code, 404)
        self.assertEqual(self.client.post(f"/datasets/{DATASET}/runs").status_code, 400)
        self.assertEqual(self.client.post(f"/runs/{RUN}/approve").status_code, 400)
        anonymous = self.app.test_client()
        self.assertEqual(anonymous.get(f"/runs/{RUN}").location, "/login")
        self.assertEqual(anonymous.post(f"/datasets/{DATASET}/runs").location, "/login")
        self.assertEqual(anonymous.post(f"/runs/{RUN}/approve").location, "/login")
        self.assertFalse(self.database.created_runs)
        self.assertFalse(self.database.reports)

    def test_phase_mismatch_and_inactive_membership_block_drafts_and_approvals(self):
        old_pointer = self.database.current_report
        for phase, active, expected in (("research", True, 503), ("test", False, 403)):
            with self.subTest(phase=phase, active=active):
                self.database.phase = phase
                self.database.active = active

                self.assertEqual(self.client.get(f"/runs/{RUN}").status_code, expected)
                self.assertEqual(
                    self.client.post(f"/datasets/{DATASET}/runs", data={"csrf_token": CSRF_TOKEN}).status_code,
                    expected,
                )
                self.assertEqual(self.approve(decision="inconclusive", rationale="Reviewed.").status_code, expected)
        self.assertEqual(self.database.current_report, old_pointer)
        self.assertFalse(self.database.created_runs)
        self.assertFalse(self.database.reports)
