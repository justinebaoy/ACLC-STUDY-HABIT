import csv
import json
from datetime import UTC, datetime
from io import StringIO
from unittest import TestCase
from unittest.mock import MagicMock, patch
from uuid import UUID

from jinja2 import ChoiceLoader, DictLoader

from app import create_app
from app.analysis_profiles import profile_groups, summarize_rows
from app.report_snapshot import approved_payload
from app.survey_csv import CATEGORY_CHOICES, FREQUENCY_FIELDS
from test_startup import TEST_SETTINGS


REPORT_ID = UUID(int=1)
RESEARCHER_ID = UUID(int=4)
PROGRAMS = ["IT", "CS", "WAD"]
CSV_FIELDS = ["section", "metric", "category", "program", "count", "percent", "value", "status"]


def make_payload(*, small_group=False, small_program=False):
    rows, labels = [], []
    for program in PROGRAMS:
        size = 2 if small_program and program == "IT" else 15
        first_group = 2 if small_group and program == "IT" else 8
        for index in range(size):
            values = {field: options[0] for field, options in CATEGORY_CHOICES.items()}
            values.update(dict.fromkeys(FREQUENCY_FIELDS, 1))
            values.update(program=program, study_hours=1.25 + index / 100)
            rows.append({"source_row": len(rows) + 2, "response_values": values})
            labels.append(1 if index < first_group else 2)

    profiles = profile_groups(rows, labels)
    candidates = [
        {"k": 2, "eligible": True, "inertia": 5.123456, "silhouette": 0.56789,
         "davies_bouldin": 0.34567, "stability_ari": 0.87654,
         "sizes": [profile["count"] for profile in profiles], "reason": None}
    ]
    return approved_payload(
        dataset_id=UUID(int=2),
        run_id=UUID(int=3),
        questionnaire_version="mock-v1",
        summaries=summarize_rows(rows),
        candidates=candidates,
        assignments={"2": {"profiles": profiles, "memberships": [{"source_row": 2}]}},
        selected_k=2,
        note=None,
        report_id=REPORT_ID,
        approved_at=datetime(2026, 12, 9, tzinfo=UTC),
    )


class ReportDatabase:
    def __init__(self):
        self.phase = "test"
        self.current_report_phase = None
        self.active = True
        self.payload = None
        self.read_reports = 0
        self.connection = MagicMock()
        self.connection.__enter__.return_value = self.connection
        self.connection.execute.side_effect = self.execute

    def execute(self, sql, params=()):
        query = " ".join(sql.lower().split())
        cursor = MagicMock()
        if "aggregate_payload" in query and "study_habits.reports" in query:
            self.read_reports += 1
            cursor.fetchone.return_value = (self.payload, self.current_report_phase or self.phase)
        elif "from study_habits.published_report" in query:
            cursor.fetchone.return_value = (self.phase,)
        elif "from study_habits.researchers" in query:
            cursor.fetchone.return_value = (self.active,)
        else:
            raise AssertionError(f"Unexpected database operation: {query}")
        return cursor


class PublishedReportTests(TestCase):
    def setUp(self):
        self.database = ReportDatabase()
        self.enterContext(patch("app.database.psycopg.connect", return_value=self.database.connection))
        self.client = self.make_client("test")

    def make_client(self, environment, **settings):
        with patch.dict("os.environ", {**TEST_SETTINGS, "APP_ENVIRONMENT": environment, **settings}, clear=True):
            app = create_app()
        app.testing = True
        app.jinja_loader = ChoiceLoader([
            DictLoader({
                "dashboard.html": "{{ {'report': report, 'filters': filters, 'page': page}|tojson }}",
            }),
            app.jinja_loader,
        ])
        return app.test_client()

    def dashboard(self, path="/"):
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200)
        self.assertIn("no-store", response.headers["Cache-Control"])
        return json.loads(response.data)

    def export(self, program=None, report_id=REPORT_ID):
        args = {"report_id": str(report_id)}
        if program is not None:
            args["program"] = program
        return self.client.get("/report.csv", query_string=args)

    def csv_rows(self, program=None):
        response = self.export(program)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "text/csv")
        self.assertIn("attachment", response.headers["Content-Disposition"])
        self.assertIn("no-store", response.headers["Cache-Control"])
        reader = csv.DictReader(StringIO(response.get_data(as_text=True).lstrip("\ufeff")))
        self.assertEqual(reader.fieldnames, CSV_FIELDS)
        return list(reader)

    def test_no_snapshot_is_a_successful_empty_dashboard(self):
        dashboard = self.dashboard()
        self.assertIsNone(dashboard["report"])
        self.assertEqual(dashboard["filters"]["options"], PROGRAMS)
        self.assertIsNone(dashboard["filters"]["program"])
        self.assertEqual(dashboard["page"]["environment"], "test")

    def test_projection_and_export_use_same_report_scope_and_rounded_values(self):
        self.database.payload = make_payload()
        overall = self.dashboard()["report"]
        view = self.dashboard("/?program=IT")
        report = view["report"]
        rows = self.csv_rows("IT")

        self.assertEqual(overall["scope"]["valid_n"], 45)
        self.assertEqual(report["scope"]["valid_n"], 15)
        self.assertEqual(view["filters"]["program"], "IT")
        self.assertEqual(
            [row["id"] for row in report["groups"]["rows"]],
            [row["id"] for row in overall["groups"]["rows"]],
        )
        self.assertEqual(report["metrics"], overall["metrics"])
        self.assertIn(f"report_id={REPORT_ID}", report["export_url"])
        self.assertIn("program=IT", report["export_url"])
        self.assertNotIn("memberships", json.dumps(report))

        def match(section, metric, category=None):
            return next(row for row in rows if row["section"] == section and row["metric"] == metric
                        and (category is None or row["category"] == category))

        self.assertEqual(int(match("summary", "valid_responses")["count"]), report["scope"]["valid_n"])
        self.assertEqual(
            float(match("summary", "mean_study_hours_per_day")["value"]),
            report["summary"]["study_hours_mean"],
        )
        first_group = report["groups"]["rows"][0]
        group = match("groups", "group_count", first_group["label"])
        self.assertEqual(first_group["percent"], 53.3)
        self.assertEqual(float(group["percent"]), first_group["percent"])
        self.assertEqual(int(group["count"]), first_group["count"])
        self.assertEqual(float(match("metrics", "silhouette", "2")["value"]), report["metrics"][0]["silhouette"])

        review = next(item for item in report["summary"]["distributions"]
                      if item["label"] == "Review frequency outside class")
        zero = next(item for item in review["categories"] if item["count"] == 0)
        row = match("distribution", review["label"], zero["label"])
        self.assertEqual(int(row["count"]), 0)
        self.assertEqual(float(row["percent"]), 0)

    def test_small_group_remains_private_in_overall_and_each_program_and_export(self):
        self.database.payload = make_payload(small_group=True)
        for program in (None, *PROGRAMS):
            with self.subTest(program=program):
                report = self.dashboard("/" if program is None else f"/?program={program}")["report"]
                self.assertTrue(report["groups"]["suppressed"])
                self.assertEqual(report["groups"]["rows"], [])
                self.assertIsNone(report["metrics"][0]["sizes"])
                rows = self.csv_rows(program)
                self.assertTrue(any(row["metric"] == "valid_responses" for row in rows))
                protected = [row for row in rows if row["metric"] in {"group_count", "group_size"}]
                self.assertCountEqual([row["metric"] for row in protected], ["group_count", "group_size"])
                for row in protected:
                    self.assertEqual((row["count"], row["percent"], row["value"], row["status"]),
                                     ("", "", "", ""))
                self.assertTrue(any(row["metric"] == "silhouette" for row in rows))
                self.assertNotIn("suppressed", {row["status"] for row in rows})

    def test_small_program_is_not_recoverable_from_complementary_denominators(self):
        self.database.payload = make_payload(small_program=True)
        report = self.dashboard()["report"]
        self.assertEqual(report["scope"]["valid_n"], 32)
        program_breakdown = next(item for item in report["summary"]["distributions"] if item["label"] == "Program")
        self.assertTrue(all(item["count"] is None and item["percent"] is None
                            for item in program_breakdown["categories"]))
        overall_rows = self.csv_rows()
        self.assertTrue(any(row["metric"] == "valid_responses" for row in overall_rows))
        program_rows = [row for row in overall_rows if row["metric"] == "Program"]
        self.assertCountEqual([row["category"] for row in program_rows], PROGRAMS)
        for row in program_rows:
            self.assertEqual((row["count"], row["percent"], row["status"]), ("", "", ""))
        self.assertNotIn("suppressed", {row["status"] for row in overall_rows})
        for program in PROGRAMS:
            with self.subTest(program=program):
                scope = self.dashboard(f"/?program={program}")["report"]["scope"]
                self.assertTrue(scope["suppressed"])
                self.assertIsNone(scope["valid_n"])
                rows = self.csv_rows(program)
                summary = [row for row in rows if row["section"] == "summary"]
                self.assertCountEqual([row["metric"] for row in summary], [
                    "valid_responses", "mean_study_hours_per_day", "median_study_hours_per_day",
                ])
                for row in summary:
                    self.assertEqual((row["count"], row["percent"], row["value"], row["status"]),
                                     ("", "", "", ""))
                self.assertNotIn("suppressed", {row["status"] for row in rows})

    def test_invalid_queries_return_a_safe_link(self):
        for path in ("/?program=engineering", "/report.csv",
                     "/report.csv?report_id=not-a-uuid", f"/report.csv?report_id={REPORT_ID}&program=engineering"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 400)
                self.assertIn(b'href="/"', response.data)

    def test_stale_export_points_to_the_current_dashboard(self):
        self.database.payload = make_payload()
        response = self.export(report_id=UUID(int=99))
        self.assertEqual(response.status_code, 409)
        self.assertIn(b"The current report has changed.", response.data)
        self.assertIn(b"/static/css/site.css", response.data)
        self.assertRegex(
            response.get_data(as_text=True),
            r'<a [^>]*href="/"[^>]*>\s*Return to the current dashboard\s*</a>',
        )
        self.assertNotIn("Content-Disposition", response.headers)

    def test_research_dashboard_and_export_require_active_membership(self):
        self.database.phase = "research"
        self.database.payload = make_payload()
        self.client = self.make_client("research")
        paths = ("/", f"/report.csv?report_id={REPORT_ID}")
        for path in paths:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 303)
            self.assertEqual(response.location, "/login")
        self.assertEqual(self.database.read_reports, 0)

        with self.client.session_transaction() as session:
            session["researcher_id"] = str(RESEARCHER_ID)
        self.database.active = False
        for path in paths:
            self.assertEqual(self.client.get(path).status_code, 403)
        self.assertEqual(self.database.read_reports, 0)

        self.database.active = True
        view = self.dashboard()
        self.assertEqual(view["page"]["environment"], "research")
        self.assertTrue(view["page"]["signed_in"])
        self.assertTrue(self.csv_rows())

    def test_public_research_dashboard_shows_exact_counts_and_export_still_suppresses(self):
        self.database.phase = "research"
        self.database.payload = make_payload(small_group=True)
        self.client = self.make_client("research", PUBLIC_RESEARCH_REPORT="true")

        view = self.dashboard("/?program=IT")
        self.assertFalse(view["page"]["signed_in"])
        self.assertFalse(view["report"]["groups"]["suppressed"])
        self.assertEqual([row["count"] for row in view["report"]["groups"]["rows"]], [2, 13])
        self.assertEqual(view["report"]["metrics"][0]["sizes"], [18, 27])
        rows = self.csv_rows("IT")
        self.assertTrue(any(row["metric"] == "valid_responses" for row in rows))
        group_rows = [row for row in rows if row["section"] == "groups"]
        self.assertEqual([(row["count"], row["status"]) for row in group_rows], [("", "")])
        self.assertNotIn("suppressed", {row["status"] for row in rows})

        workspace = self.client.get("/research")
        self.assertEqual(workspace.status_code, 303)
        self.assertEqual(workspace.headers["Location"], "/login")

    def test_stale_test_configuration_cannot_reach_the_report(self):
        self.database.payload = make_payload()
        self.database.phase = "research"
        self.assertEqual(self.client.get("/").status_code, 503)
        self.assertEqual(self.export().status_code, 503)
        self.assertEqual(self.database.read_reports, 0)

    def test_cutover_between_phase_check_and_pointer_read_fails_closed(self):
        self.database.payload = make_payload()
        self.database.current_report_phase = "research"
        self.assertEqual(self.client.get("/").status_code, 503)
        self.assertEqual(self.export().status_code, 503)
        self.assertEqual(self.database.read_reports, 2)
