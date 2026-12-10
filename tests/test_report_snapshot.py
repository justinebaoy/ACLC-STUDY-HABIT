import json
import unittest
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID

from app.analysis_profiles import profile_groups, summarize_rows
from app.report_snapshot import approved_payload, report_preview, sensitivity_rows
from app.survey_csv import validate_csv


FIXTURES = Path(__file__).resolve().parents[1] / "docs" / "fixtures"


class ReportSnapshotTests(unittest.TestCase):
    def setUp(self):
        rows = validate_csv((FIXTURES / "survey-valid.csv").read_bytes()).accepted_rows
        summaries = summarize_rows(rows)
        group_ids = [2 if row["response_values"]["program"] == "IT" else 1 for row in rows]
        profiles = profile_groups(rows, group_ids)
        summaries["distributions"][0]["categories"][0]["private_value"] = "extra secret data"
        profiles[0]["private_stats"] = "extra secret data"
        self.inputs = {
            "dataset_id": UUID(int=1),
            "run_id": UUID(int=2),
            "questionnaire_version": "2026-12",
            "summaries": summaries,
            "candidates": [{
                "k": 2,
                "eligible": True,
                "inertia": 40,
                "silhouette": 0.72,
                "davies_bouldin": 0.3,
                "stability_ari": 0.95,
                "sizes": [48, 24],
                "reason": None,
                "seed_runs": [{"private_stats": "extra secret data"}],
            }],
            "assignments": {"2": {"memberships": rows, "profiles": profiles}},
            "selected_k": 2,
            "note": "The reviewed solution uses two groups.",
        }

    def test_approved_payload_preserves_program_denominators_and_group_ids(self):
        payload = approved_payload(
            **self.inputs,
            report_id=UUID(int=3),
            approved_at=datetime(2026, 12, 12, tzinfo=timezone.utc),
        )
        overall = payload["overall"]
        it_report = payload["programs"]["IT"]

        self.assertEqual(overall["id"], str(UUID(int=3)))
        self.assertEqual(overall["approved_at"], "2026-12-12T00:00:00+00:00")
        self.assertEqual(overall["scope"], {"program": None, "valid_n": 72, "suppressed": False})
        self.assertEqual(it_report["scope"], {"program": "IT", "valid_n": 24, "suppressed": False})
        self.assertEqual(it_report["overall_valid_n"], 72)
        self.assertEqual(it_report["summary"]["study_hours_mean"], 43 / 24)
        self.assertEqual(
            [(row["id"], row["count"], row["percent"]) for row in it_report["groups"]["rows"]],
            [("group-1", 0, 0.0), ("group-2", 24, 100.0)],
        )
        self.assertEqual(it_report["metrics"], overall["metrics"])
        serialized = json.dumps(payload, allow_nan=False)
        for key in ("memberships", "source_row", "seed_runs", "extra secret data", "group_profiles"):
            self.assertNotIn(key, serialized)

    def test_preview_profiles_are_aggregate_only(self):
        report = report_preview(**self.inputs)
        self.assertIsNone(report["id"])
        self.assertIsNone(report["approved_at"])
        self.assertIsNone(report["export_url"])
        self.assertEqual(report["groups"]["status"], "selected")
        self.assertEqual(report["group_profiles"][1]["id"], "group-2")
        self.assertEqual(report["group_profiles"][1]["summary"]["study_hours_mean"], 43 / 24)
        serialized = json.dumps(report, allow_nan=False)
        for key in ("memberships", "source_row", "seed_runs", "extra secret data"):
            self.assertNotIn(key, serialized)

    def test_inconclusive_approval_retains_summary_only(self):
        payload = approved_payload(
            **{**self.inputs, "selected_k": None, "note": "Clustering was inconclusive."},
            report_id=UUID(int=3),
            approved_at=datetime(2026, 12, 12, tzinfo=timezone.utc),
        )
        report = payload["overall"]
        self.assertEqual(report["summary"]["study_hours_median"], 2.0)
        self.assertEqual(report["groups"], {
            "status": "inconclusive",
            "selected_k": None,
            "note": "Clustering was inconclusive.",
            "rows": [],
        })

    def test_sensitivity_rows_preserve_only_comparison_totals(self):
        response = sensitivity_rows([{
            "configuration": "Unweighted categories",
            "ari": 0.9,
            "sizes": [48, 24],
            "note": None,
            "profiles": self.inputs["assignments"]["2"]["profiles"],
            "profile_changes": [{
                "primary_group": 1,
                "comparison_group": 2,
                "shared_members": 20,
                "count_change": 1,
                "mean_study_hours_change": 0.25,
                "median_study_hours_change": 0,
                "member_ids": [1, 3, 4],
            }],
        }])[0]
        self.assertEqual(response["profile_changes"][0]["shared_members"], 20)
        self.assertNotIn("profiles", response)
        self.assertNotIn("member_ids", response["profile_changes"][0])
