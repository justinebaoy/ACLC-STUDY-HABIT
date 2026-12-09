import json
import unittest
from pathlib import Path

from app.analysis_profiles import profile_groups, summarize_rows
from app.survey_csv import validate_csv


FIXTURES = Path(__file__).resolve().parents[1] / "docs" / "fixtures"


class AnalysisProfileTests(unittest.TestCase):
    def setUp(self):
        self.rows = validate_csv((FIXTURES / "survey-valid.csv").read_bytes()).accepted_rows

    def test_overall_counts_and_study_hours_are_in_the_original_units(self):
        summary = summarize_rows(self.rows)

        self.assertEqual(summary["valid_n"], 72)
        self.assertAlmostEqual(summary["study_hours_mean"], 2.02, places=2)
        self.assertEqual(summary["study_hours_median"], 2.0)
        self.assertEqual(summary["program_counts"], {"IT": 24, "CS": 24, "WAD": 24})
        self.assertEqual(sum(summary["year_counts"].values()), 72)
        self.assertEqual(sum(summary["program_year_counts"]["IT"].values()), 24)
        self.assertEqual(summary["program_summaries"]["IT"]["study_hours_mean"], 43 / 24)

    def test_distributions_keep_questionnaire_order_even_for_absent_choices(self):
        summary = summarize_rows(self.rows)
        distributions = {dist["field"]: dist["categories"] for dist in summary["distributions"]}

        self.assertEqual(
            [(row["label"], row["count"]) for row in distributions["review_frequency"]],
            [
                ("Never", 24),
                ("Less than weekly", 0),
                ("Once a week", 24),
                ("Several days a week", 0),
                ("Daily or almost daily", 24),
            ],
        )
        self.assertEqual([row["value"] for row in distributions["procrastination"]], [1, 2, 3, 4, 5])
        self.assertEqual(sum(row["count"] for row in distributions["procrastination"]), 72)
        self.assertAlmostEqual(sum(row["percent"] for row in distributions["review_frequency"]), 100)

    def test_group_comparisons_use_fixed_assignments_and_each_program_denominator(self):
        group_ids = [2 if row["response_values"]["program"] == "IT" else 1 for row in self.rows]
        first, second = profile_groups(self.rows, group_ids)

        self.assertEqual([first["id"], second["id"]], [1, 2])
        self.assertEqual([first["count"], second["count"]], [48, 24])
        self.assertEqual(first["program_comparisons"]["IT"], {"valid_n": 24, "count": 0, "percent": 0.0})
        self.assertEqual(second["program_comparisons"]["IT"], {"valid_n": 24, "count": 24, "percent": 100.0})
        self.assertEqual(second["study_hours_mean"], 43 / 24)
        self.assertIn("h/day median", second["label"])

    def test_absent_program_has_zero_count_and_undefined_percentage(self):
        only_it = [row for row in self.rows if row["response_values"]["program"] == "IT"]
        profile, = profile_groups(only_it, [1] * len(only_it))
        absent = summarize_rows(only_it)["program_summaries"]["WAD"]

        self.assertEqual(profile["program_comparisons"]["WAD"], {"valid_n": 0, "count": 0, "percent": None})
        self.assertIsNone(absent["study_hours_mean"])
        self.assertIsNone(absent["distributions"][0]["categories"][0]["percent"])
        json.dumps(profile, allow_nan=False)

    def test_group_assignments_must_match_the_saved_responses(self):
        with self.assertRaises(ValueError):
            profile_groups(self.rows, [1])
