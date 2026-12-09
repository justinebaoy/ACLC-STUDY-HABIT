import json
import unittest
from pathlib import Path

import numpy as np

from app.analysis import _prepare, analyze_rows
from app.survey_csv import validate_csv


FIXTURES = Path(__file__).resolve().parents[1] / "docs" / "fixtures"


def _responses(filename):
    return validate_csv((FIXTURES / filename).read_bytes()).accepted_rows


class AnalysisTests(unittest.TestCase):
    def test_valid_fixture_is_reproducible_and_covers_all_candidates(self):
        rows = _responses("survey-valid.csv")
        result = analyze_rows(rows)
        self.assertEqual(result, analyze_rows(list(reversed(rows))))
        self.assertEqual(result.descriptive_summaries["valid_n"], 72)
        self.assertEqual([candidate["k"] for candidate in result.candidate_metrics], list(range(2, 9)))
        self.assertEqual(result.settings["kmeans"]["n_init"], 20)
        self.assertEqual(result.settings["primary_seed"], 42)
        preprocessing = result.settings["preprocessing"]
        feature_names = preprocessing["feature_order"] + preprocessing["dropped_constants"]
        self.assertEqual(len(feature_names), 26)
        self.assertNotIn("program", feature_names)
        self.assertNotIn("year_level", feature_names)
        for candidate in result.candidate_metrics:
            with self.subTest(k=candidate["k"]):
                self.assertTrue(candidate["eligible"])
                self.assertEqual(sum(candidate["sizes"]), 72)
                self.assertIsNotNone(candidate["silhouette"])
                self.assertIsNotNone(candidate["davies_bouldin"])
                self.assertEqual([run["seed"] for run in candidate["seed_runs"]], [0, 1, 2, 3, 4])
                self.assertIsNotNone(candidate["stability_ari"])
                key = str(candidate["k"])
                self.assertEqual(
                    [entry["source_row"] for entry in result.candidate_assignments[key]["memberships"]],
                    list(range(2, 74)),
                )
                self.assertEqual(len(result.sensitivity_results[key]), 2)
        json.dumps(result.__dict__, allow_nan=False)

    def test_inconclusive_fixture_retains_descriptive_results(self):
        result = analyze_rows(_responses("survey-inconclusive.csv"))
        self.assertEqual(result.descriptive_summaries["valid_n"], 12)
        self.assertIsNotNone(result.descriptive_summaries["study_hours_mean"])
        self.assertEqual(result.settings["preprocessing"]["distinct_rows"], 1)
        self.assertIsNotNone(result.settings["reason"])
        self.assertEqual(result.candidate_metrics, [])
        self.assertEqual(result.candidate_assignments, {})
        self.assertEqual(result.sensitivity_results, {})

    def test_nominal_weight_and_removal_of_location_change_available_partitions(self):
        source = _responses("survey-inconclusive.csv")[0]["response_values"]
        rows = [
            {"source_row": index, "response_values": {**source, "study_location": location}}
            for index, location in enumerate(("Home", "Home", "Library", "Library"), start=2)
        ]
        primary, alternatives = _prepare(rows)
        self.assertAlmostEqual(float(np.linalg.norm(primary.matrix[0] - primary.matrix[2])), 1)
        unweighted = alternatives["Unweighted categories"].matrix
        self.assertAlmostEqual(float(np.linalg.norm(unweighted[0] - unweighted[2])), 2**0.5)

        result = analyze_rows(rows)
        self.assertEqual([candidate["k"] for candidate in result.candidate_metrics], [2])
        unweighted_result, no_location_result = result.sensitivity_results["2"]
        self.assertEqual(unweighted_result["ari"], 1)
        self.assertTrue(all(change["count_change"] == 0 for change in unweighted_result["profile_changes"]))
        self.assertIsNone(no_location_result["ari"])
        self.assertIsNone(no_location_result["sizes"])
        self.assertIn("Only 1 distinct prepared responses", no_location_result["note"])

    def test_two_responses_are_below_the_candidate_range(self):
        result = analyze_rows(_responses("survey-valid.csv")[:2])
        self.assertEqual(result.descriptive_summaries["valid_n"], 2)
        self.assertEqual(result.candidate_metrics, [])
        self.assertIsNone(result.settings["candidate_range"])
