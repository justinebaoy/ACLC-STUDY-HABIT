import csv
import re
from dataclasses import dataclass
from decimal import Decimal
from io import StringIO
from typing import Literal, TypedDict


MAX_FILE_BYTES = 1024 * 1024
MAX_RESPONSES = 5_000

FREQUENCY_FIELDS = (
    "planning",
    "schedule_adherence",
    "goal_setting",
    "procrastination",
    "digital_distraction",
    "concentration",
    "self_checking",
    "study_consistency",
)
REQUIRED_HEADERS = (
    "program",
    "year_level",
    "study_hours",
    "review_frequency",
    "study_schedule",
    "study_method",
    "study_location",
    "exam_preparation",
    *FREQUENCY_FIELDS,
)
NO_OUTSIDE_STUDY = "I do not usually study outside scheduled classes"
CATEGORY_CHOICES = {
    "program": ("IT", "CS", "WAD"),
    "year_level": ("1st", "2nd", "3rd", "4th", "Other enrolled year"),
    "review_frequency": (
        "Never",
        "Less than weekly",
        "Once a week",
        "Several days a week",
        "Daily or almost daily",
    ),
    "study_schedule": (
        "Fixed regular schedule",
        "Flexible schedule planned around availability",
        "No regular or planned schedule",
    ),
    "study_method": (
        "Reading notes or textbooks",
        "Watching instructional videos",
        "Practice exercises or coding",
        "Group study",
        "Other",
        NO_OUTSIDE_STUDY,
    ),
    "study_location": (
        "Home",
        "Dormitory or boarding house",
        "Library",
        "Other campus space",
        "Other",
        NO_OUTSIDE_STUDY,
    ),
    "exam_preparation": (
        "I do not prepare before examinations",
        "On the examination day, before the exam begins",
        "One day before the examination",
        "Two to seven days before",
        "More than seven days before",
    ),
}
FREQUENCY_SCORES = {"1", "2", "3", "4", "5"}
DECIMAL_NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)")


class CsvFileError(ValueError):
    """The upload cannot be staged as a survey CSV."""


class AcceptedRow(TypedDict):
    source_row: int
    response_values: dict[str, str | int | float]


class Issue(TypedDict):
    row: int
    field: str
    severity: Literal["error", "warning"]
    message: str


@dataclass
class ValidationResult:
    total_rows: int
    accepted_rows: list[AcceptedRow]
    issues: list[Issue]

    @property
    def excluded_rows(self) -> int:
        return self.total_rows - len(self.accepted_rows)


def validate_csv(raw: bytes, *, high_hours_threshold: float | None = None) -> ValidationResult:
    if len(raw) > MAX_FILE_BYTES:
        raise CsvFileError("Upload a CSV no larger than 1 MiB.")
    try:
        content = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise CsvFileError("Save the file as a UTF-8 CSV and upload it again.") from None

    reader = csv.reader(StringIO(content, newline=""), strict=True)
    result = ValidationResult(total_rows=0, accepted_rows=[], issues=[])
    try:
        headers = next(reader, [])
        _check_headers(headers)
        positions = {field: index for index, field in enumerate(headers)}

        while True:
            source_row = reader.line_num + 1
            row = next(reader, None)
            if row is None:
                return result
            if not row:
                continue
            result.total_rows += 1
            if result.total_rows > MAX_RESPONSES:
                raise CsvFileError(f"Upload a CSV with no more than {MAX_RESPONSES:,} responses.")
            if len(row) != len(REQUIRED_HEADERS):
                result.issues.append({
                    "row": source_row,
                    "field": "row",
                    "severity": "error",
                    "message": "Use one value for each of the 16 survey columns.",
                })
                continue

            response_values = {}
            for field in REQUIRED_HEADERS:
                try:
                    response_values[field] = _parse_value(field, row[positions[field]].strip())
                except ValueError as exc:
                    result.issues.append({
                        "row": source_row,
                        "field": field,
                        "severity": "error",
                        "message": str(exc),
                    })
            if len(response_values) != len(REQUIRED_HEADERS):
                continue

            result.accepted_rows.append({"source_row": source_row, "response_values": response_values})
            if high_hours_threshold is not None and response_values["study_hours"] > high_hours_threshold:
                result.issues.append({
                    "row": source_row,
                    "field": "study_hours",
                    "severity": "warning",
                    "message": "Study hours exceed the review threshold. Check the reported value.",
                })
    except csv.Error:
        raise CsvFileError("Check the CSV formatting, quoting, and field lengths.") from None


def _check_headers(headers: list[str]) -> None:
    if not headers:
        raise CsvFileError("Put the survey template's header on the first row.")
    if len(headers) != len(set(headers)):
        raise CsvFileError("Remove duplicate columns and use the survey template headers.")
    missing = [field for field in REQUIRED_HEADERS if field not in headers]
    if missing:
        raise CsvFileError(f"Missing required columns: {', '.join(missing)}.")
    if len(headers) != len(REQUIRED_HEADERS):
        raise CsvFileError("Remove unexpected columns and use the survey template headers.")


def _parse_value(field: str, value: str) -> str | int | float:
    if not value:
        raise ValueError("A response is required.")
    if field == "study_hours":
        if DECIMAL_NUMBER.fullmatch(value):
            hours = Decimal(value)
            if 0 <= hours <= 24:
                return float(hours)
        raise ValueError("Enter a number from 0 to 24 hours per day.")
    if field in FREQUENCY_FIELDS:
        if value in FREQUENCY_SCORES:
            return int(value)
        raise ValueError("Enter a whole number from 1 to 5.")
    if value not in CATEGORY_CHOICES[field]:
        raise ValueError("Choose a response listed for this survey question.")
    return value
