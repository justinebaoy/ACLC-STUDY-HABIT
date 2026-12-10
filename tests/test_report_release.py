from copy import deepcopy
import json
import unittest

from app.report_release import PRIVACY_NOTE, release_views


def _cells(labels, counts):
    total = sum(counts)
    return [
        {
            "label": label,
            "count": count,
            "percent": 100 * count / total if total else None,
            "suppressed": False,
        }
        for label, count in zip(labels, counts, strict=True)
    ]


def _approved(program_sizes=(15, 15, 15), *, first_group=(5, 6, 15), first_year=(5, 7, 10)):
    programs = ("IT", "CS", "WAD")
    total = sum(program_sizes)
    sizes = [sum(first_group), total - sum(first_group)]
    metrics = [
        {
            "k": 2, "eligible": True, "inertia": 17.123456, "silhouette": 0.765432,
            "davies_bouldin": 0.123456, "stability_ari": None, "sizes": sizes, "reason": None,
        },
        {
            "k": 3, "eligible": True, "inertia": 15.333333, "silhouette": 0.555555,
            "davies_bouldin": 0.23456, "stability_ari": 0.989898,
            "sizes": [10, 10, total - 20], "reason": None,
        },
    ]

    def report(program, index):
        n = total if index is None else program_sizes[index]
        year = sum(first_year) if index is None else first_year[index]
        group = sum(first_group) if index is None else first_group[index]
        program_counts = program_sizes if index is None else [n if i == index else 0 for i in range(3)]
        return {
            "id": "approved-report",
            "dataset_id": "dataset",
            "analysis_id": "run",
            "questionnaire_version": "v1",
            "approved_at": "2026-12-09T00:00:00+00:00",
            "overall_valid_n": total,
            "scope": {"program": program, "valid_n": n, "suppressed": False},
            "summary": {
                "study_hours_mean": 2.135 if n else None,
                "study_hours_median": 1.775 if n else None,
                "distributions": [
                    {"label": "Program", "categories": _cells(programs, program_counts)},
                    {"label": "Year level", "categories": _cells(("First", "Second"), (year, n - year))},
                ],
            },
            "groups": {
                "status": "selected",
                "selected_k": 2,
                "note": None,
                "rows": [
                    {"id": f"group-{i}", **cell}
                    for i, cell in enumerate(
                        _cells(("Group 1 (median: 2 hours)", "Group 2 (median: 1 hour)"), (group, n - group)),
                        start=1,
                    )
                ],
            },
            "metrics": deepcopy(metrics),
            "export_url": None,
        }

    return {
        "overall": report(None, None),
        "programs": {program: report(program, index) for index, program in enumerate(programs)},
    }


def _views(released):
    return [released["overall"], *released["programs"].values()]


class ReportReleaseTests(unittest.TestCase):
    def test_true_zero_is_visible_and_rounding_is_shared(self):
        payload = _approved()
        original = deepcopy(payload)
        released = release_views(payload)

        self.assertEqual(payload, original)
        self.assertEqual(released["overall"]["summary"]["study_hours_mean"], 2.13)
        self.assertEqual(released["overall"]["metrics"][0]["inertia"], 17.123)
        self.assertIsNone(released["overall"]["metrics"][0]["stability_ari"])
        self.assertEqual(released["programs"]["IT"]["groups"]["rows"][0]["percent"], 33.3)
        self.assertEqual(released["programs"]["WAD"]["groups"]["rows"][1], {
            "id": "group-2", "label": "Group 2 (median: 1 hour)",
            "count": 0, "percent": 0.0, "suppressed": False,
        })

    def test_small_overall_total_removes_all_numeric_results(self):
        payload = _approved((3, 0, 0), first_group=(2, 0, 0), first_year=(1, 0, 0))
        payload["overall"]["groups"]["note"] = "Tiny-scope private note"

        for view in _views(release_views(payload)):
            self.assertIsNone(view["overall_valid_n"])
            self.assertEqual(view["scope"]["valid_n"], None)
            self.assertTrue(view["scope"]["suppressed"])
            self.assertIsNone(view["summary"]["study_hours_mean"])
            self.assertIsNone(view["summary"]["study_hours_median"])
            self.assertEqual(view["summary"]["distributions"], [])
            self.assertEqual(view["groups"]["rows"], [])
            self.assertIsNone(view["groups"]["selected_k"])
            self.assertEqual(view["groups"]["note"], PRIVACY_NOTE)
            self.assertEqual(view["metrics"], [])

    def test_small_program_withholds_complementary_program_denominators(self):
        payload = _approved((15, 15, 4), first_group=(5, 5, 4), first_year=(5, 7, 4))
        released = release_views(payload)
        self.assertEqual(released["overall"]["scope"]["valid_n"], 34)
        for category in released["overall"]["summary"]["distributions"][0]["categories"]:
            self.assertTrue(category["suppressed"])
            self.assertIsNone(category["count"])
            self.assertIsNone(category["percent"])
        for report in released["programs"].values():
            self.assertTrue(report["scope"]["suppressed"])
            self.assertIsNone(report["scope"]["valid_n"])
            self.assertIsNone(report["summary"]["study_hours_mean"])
            self.assertEqual(report["summary"]["distributions"], [])
        self.assertEqual(released["overall"]["metrics"], released["programs"]["IT"]["metrics"])

    def test_small_year_cell_withholds_distribution_across_all_views(self):
        released = release_views(_approved(first_year=(4, 7, 10)))
        for report in _views(released):
            self.assertIsNotNone(report["scope"]["valid_n"])
            self.assertFalse(report["scope"]["suppressed"])
            for category in report["summary"]["distributions"][1]["categories"]:
                self.assertTrue(category["suppressed"])
                self.assertIsNone(category["count"])
                self.assertIsNone(category["percent"])
        self.assertEqual(released["overall"]["summary"]["distributions"][0]["categories"][0]["count"], 15)

    def test_small_selected_group_hides_all_group_rows_and_candidate_sizes(self):
        released = release_views(_approved(first_group=(2, 6, 15)))
        for report in _views(released):
            self.assertTrue(report["groups"]["suppressed"])
            self.assertEqual(report["groups"]["rows"], [])
            self.assertEqual(report["groups"]["note"], PRIVACY_NOTE)
            for metric in report["metrics"]:
                self.assertIsNone(metric["sizes"])
                self.assertTrue(metric["sizes_suppressed"])
        self.assertNotIn("median: ", json.dumps(released))

    def test_small_candidate_hides_sizes_without_hiding_safe_selected_groups(self):
        payload = _approved()
        payload["overall"]["metrics"][1]["sizes"] = [20, 23, 2]
        released = release_views(payload)
        for report in _views(released):
            self.assertFalse(report["groups"]["suppressed"])
            self.assertTrue(report["groups"]["rows"])
            self.assertTrue(all(metric["sizes"] is None for metric in report["metrics"]))

    def test_projection_excludes_internal_fields(self):
        payload = _approved()
        payload["overall"]["raw_rows"] = "PRIVATE"
        payload["overall"]["groups"]["rows"][0]["memberships"] = "PRIVATE"
        payload["overall"]["metrics"][0]["seed_runs"] = "PRIVATE"
        data = json.dumps(release_views(payload))
        self.assertNotIn("PRIVATE", data)
