import csv
import unittest
from io import StringIO
from pathlib import Path

from app.survey_csv import CsvFileError, MAX_FILE_BYTES, MAX_RESPONSES, validate_csv


DOCS = Path(__file__).resolve().parents[1] / "docs"
FIXTURES = DOCS / "fixtures"
HEADERS, VALID_ROW = list(csv.reader(
    StringIO((FIXTURES / "survey-valid.csv").read_text(encoding="utf-8"), newline="")
))[:2]


def upload(rows, *, headers=HEADERS):
    with StringIO(newline="") as buffer:
        writer = csv.writer(buffer)
        writer.writerow(headers)
        writer.writerows(rows)
        return buffer.getvalue().encode("utf-8")


def response(**changes):
    fields = dict(zip(HEADERS, VALID_ROW))
    fields.update(changes)
    return list(fields.values())


class SurveyCsvTests(unittest.TestCase):
    def test_valid_fixture_normalizes_all_72_responses(self):
        result = validate_csv((FIXTURES / "survey-valid.csv").read_bytes())

        self.assertEqual(result.total_rows, 72)
        self.assertEqual(len(result.accepted_rows), 72)
        self.assertEqual(result.excluded_rows, 0)
        self.assertEqual(result.issues, [])
        self.assertEqual(result.accepted_rows[0]["source_row"], 2)
        values = result.accepted_rows[0]["response_values"]
        self.assertEqual(values["program"], "IT")
        self.assertEqual(values["study_hours"], 3.25)
        self.assertEqual(values["concentration"], 4)
        self.assertIsInstance(values["concentration"], int)

    def test_invalid_fixture_preserves_four_rows_and_identical_patterns(self):
        result = validate_csv((FIXTURES / "survey-invalid-rows.csv").read_bytes())

        self.assertEqual(result.total_rows, 6)
        self.assertEqual(result.excluded_rows, 2)
        self.assertEqual([row["source_row"] for row in result.accepted_rows], [2, 4, 6, 7])
        self.assertEqual(result.accepted_rows[0]["response_values"], result.accepted_rows[3]["response_values"])
        self.assertEqual(
            [(issue["row"], issue["field"], issue["severity"]) for issue in result.issues],
            [(3, "study_hours", "error"), (5, "program", "error")],
        )

    def test_missing_duplicate_and_unexpected_headers_are_file_errors(self):
        with self.assertRaisesRegex(CsvFileError, "study_hours"):
            validate_csv((FIXTURES / "survey-missing-column.csv").read_bytes())
        with self.assertRaisesRegex(CsvFileError, "duplicate"):
            validate_csv(upload([], headers=[*HEADERS, "program"]))
        with self.assertRaisesRegex(CsvFileError, "unexpected"):
            validate_csv(upload([], headers=[*HEADERS, "other_field"]))

    def test_bom_quoted_comma_reordered_headers_and_non_study_choices_are_valid(self):
        row = response(
            study_hours="0",
            study_method="I do not usually study outside scheduled classes",
            study_location="I do not usually study outside scheduled classes",
            exam_preparation="On the examination day, before the exam begins",
        )
        result = validate_csv(b"\xef\xbb\xbf" + upload([row[::-1]], headers=HEADERS[::-1]))

        self.assertEqual(result.excluded_rows, 0)
        values = result.accepted_rows[0]["response_values"]
        self.assertEqual(values["study_hours"], 0.0)
        self.assertEqual(values["study_method"], "I do not usually study outside scheduled classes")
        self.assertEqual(values["study_location"], "I do not usually study outside scheduled classes")
        self.assertEqual(values["exam_preparation"], "On the examination day, before the exam begins")

    def test_invalid_fields_share_one_exclusion_and_can_leave_zero_accepted(self):
        result = validate_csv(upload([response(year_level="Other", study_hours="NaN", planning="6")]))

        self.assertEqual(result.total_rows, 1)
        self.assertEqual(result.excluded_rows, 1)
        self.assertEqual(result.accepted_rows, [])
        self.assertEqual(
            [(issue["row"], issue["field"]) for issue in result.issues],
            [(2, "year_level"), (2, "study_hours"), (2, "planning")],
        )

    def test_notes_starting_line_after_multiline_quoted_field(self):
        result = validate_csv(upload([
            response(study_method="Not\na category"),
            [],
            response(study_hours="25"),
            VALID_ROW,
        ]))

        self.assertEqual(result.total_rows, 3)
        self.assertEqual([issue["row"] for issue in result.issues], [2, 5])
        self.assertEqual(result.accepted_rows[0]["source_row"], 6)

    def test_hours_are_bounded_before_float_conversion(self):
        result = validate_csv(upload([
            response(study_hours="24"),
            response(study_hours="24.00000000000000001"),
            response(study_hours="Infinity"),
        ]))

        self.assertEqual([row["source_row"] for row in result.accepted_rows], [2])
        self.assertEqual(result.excluded_rows, 2)

    def test_configured_high_hours_warning_does_not_exclude(self):
        rows = upload([response(study_hours="10"), response(study_hours="10.5")])
        self.assertEqual(validate_csv(rows).issues, [])

        result = validate_csv(rows, high_hours_threshold=10)
        self.assertEqual(result.excluded_rows, 0)
        self.assertEqual(len(result.accepted_rows), 2)
        self.assertEqual(
            [(issue["row"], issue["field"], issue["severity"]) for issue in result.issues],
            [(3, "study_hours", "warning")],
        )

    def test_bad_utf8_malformed_quotes_and_oversize_upload_are_file_errors(self):
        with self.assertRaisesRegex(CsvFileError, "UTF-8"):
            validate_csv(b"\xff")
        with self.assertRaisesRegex(CsvFileError, "quoting"):
            validate_csv(upload([]) + b'"unclosed\n')
        with self.assertRaisesRegex(CsvFileError, "1 MiB"):
            validate_csv(b"x" * (MAX_FILE_BYTES + 1))

    def test_response_count_limit_applies_to_even_the_shortest_invalid_rows(self):
        with self.assertRaisesRegex(CsvFileError, "5,000 responses"):
            validate_csv(upload([["IT"]] * (MAX_RESPONSES + 1)))
