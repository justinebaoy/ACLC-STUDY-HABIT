from collections import Counter, defaultdict
from statistics import fmean, median
from typing import TypedDict

from app.survey_csv import CATEGORY_CHOICES, AcceptedRow


DISTRIBUTION_LABELS = {
    "program": "Program",
    "year_level": "Year level",
    "review_frequency": "Review frequency outside class",
    "study_schedule": "Study schedule",
    "study_method": "Study method",
    "study_location": "Study location",
    "exam_preparation": "Exam preparation",
    "planning": "Study planning",
    "schedule_adherence": "Studying at intended times",
    "goal_setting": "Goal setting",
    "procrastination": "Procrastination",
    "digital_distraction": "Digital distraction",
    "concentration": "Concentration",
    "self_checking": "Self-checking",
    "study_consistency": "Study consistency",
}
FREQUENCY_LABELS = {
    1: "Never",
    2: "Rarely",
    3: "Sometimes",
    4: "Often",
    5: "Always",
}


class CategoryCount(TypedDict):
    value: str | int
    label: str
    count: int
    percent: float | None


class Distribution(TypedDict):
    field: str
    label: str
    categories: list[CategoryCount]


class PopulationSummary(TypedDict):
    valid_n: int
    study_hours_mean: float | None
    study_hours_median: float | None
    distributions: list[Distribution]
    program_counts: dict[str, int]
    year_counts: dict[str, int]
    program_year_counts: dict[str, dict[str, int]]


class DatasetSummary(PopulationSummary):
    program_summaries: dict[str, PopulationSummary]


class ProgramComparison(TypedDict):
    valid_n: int
    count: int
    percent: float | None


class GroupProfile(PopulationSummary):
    id: int
    label: str
    count: int
    percent: float
    program_comparisons: dict[str, ProgramComparison]


def _percent(count: int, valid_n: int) -> float | None:
    return 100 * count / valid_n if valid_n else None


def _summarize(rows: list[AcceptedRow]) -> PopulationSummary:
    responses = [row["response_values"] for row in rows]
    valid_n = len(responses)
    study_hours = [float(response["study_hours"]) for response in responses]
    field_counts = {
        field: Counter(response[field] for response in responses)
        for field in DISTRIBUTION_LABELS
    }
    program_year_counts = Counter(
        (response["program"], response["year_level"]) for response in responses
    )
    distributions = []
    for field, label in DISTRIBUTION_LABELS.items():
        choices = CATEGORY_CHOICES.get(field)
        labels = {value: value for value in choices} if choices is not None else FREQUENCY_LABELS
        distributions.append({
            "field": field,
            "label": label,
            "categories": [
                {
                    "value": value,
                    "label": category_label,
                    "count": field_counts[field][value],
                    "percent": _percent(field_counts[field][value], valid_n),
                }
                for value, category_label in labels.items()
            ],
        })
    return {
        "valid_n": valid_n,
        "study_hours_mean": fmean(study_hours) if study_hours else None,
        "study_hours_median": median(study_hours) if study_hours else None,
        "distributions": distributions,
        "program_counts": {
            program: field_counts["program"][program] for program in CATEGORY_CHOICES["program"]
        },
        "year_counts": {
            year: field_counts["year_level"][year] for year in CATEGORY_CHOICES["year_level"]
        },
        "program_year_counts": {
            program: {
                year: program_year_counts[program, year] for year in CATEGORY_CHOICES["year_level"]
            }
            for program in CATEGORY_CHOICES["program"]
        },
    }


def summarize_rows(rows: list[AcceptedRow]) -> DatasetSummary:
    by_program = {program: [] for program in CATEGORY_CHOICES["program"]}
    for row in rows:
        by_program[row["response_values"]["program"]].append(row)
    return {
        **_summarize(rows),
        "program_summaries": {program: _summarize(items) for program, items in by_program.items()},
    }


def profile_groups(rows: list[AcceptedRow], group_ids: list[int]) -> list[GroupProfile]:
    by_group = defaultdict(list)
    for row, group_id in zip(rows, group_ids, strict=True):
        by_group[group_id].append(row)
    program_sizes = Counter(row["response_values"]["program"] for row in rows)

    profiles = []
    for group_id, members in sorted(by_group.items()):
        summary = _summarize(members)
        program_comparisons = {
            program: {
                "valid_n": program_sizes[program],
                "count": count,
                "percent": _percent(count, program_sizes[program]),
            }
            for program, count in summary["program_counts"].items()
        }
        profiles.append({
            **summary,
            "id": group_id,
            "label": f"Group {group_id} ({summary['study_hours_median']:g} h/day median)",
            "count": len(members),
            "percent": 100 * len(members) / len(rows),
            "program_comparisons": program_comparisons,
        })
    return profiles
