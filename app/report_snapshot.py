from datetime import datetime
from uuid import UUID

from app.survey_csv import CATEGORY_CHOICES


def report_metrics(candidates: list[dict]) -> list[dict]:
    return [
        {
            "k": candidate["k"],
            "eligible": candidate["eligible"],
            "inertia": candidate["inertia"],
            "silhouette": candidate["silhouette"],
            "davies_bouldin": candidate["davies_bouldin"],
            "stability_ari": candidate["stability_ari"],
            "sizes": list(candidate["sizes"]) if candidate["sizes"] is not None else None,
            "reason": candidate["reason"],
        }
        for candidate in candidates
    ]


def sensitivity_rows(rows: list[dict]) -> list[dict]:
    return [
        {
            "configuration": row["configuration"],
            "ari": row["ari"],
            "sizes": list(row["sizes"]) if row["sizes"] is not None else None,
            "note": row["note"],
            "profile_changes": [
                {
                    "primary_group": change["primary_group"],
                    "comparison_group": change["comparison_group"],
                    "shared_members": change["shared_members"],
                    "count_change": change["count_change"],
                    "mean_study_hours_change": change["mean_study_hours_change"],
                    "median_study_hours_change": change["median_study_hours_change"],
                }
                for change in row.get("profile_changes", [])
            ],
        }
        for row in rows
    ]


def _summary(summary: dict) -> dict:
    return {
        "study_hours_mean": summary["study_hours_mean"],
        "study_hours_median": summary["study_hours_median"],
        "distributions": [
            {
                "label": distribution["label"],
                "categories": [
                    {
                        "label": category["label"],
                        "count": category["count"],
                        "percent": category["percent"],
                        "suppressed": False,
                    }
                    for category in distribution["categories"]
                ],
            }
            for distribution in summary["distributions"]
        ],
    }


def _group_id(profile: dict) -> str:
    return f"group-{profile['id']}"


def _group_rows(profiles: list[dict], program: str | None, valid_n: int) -> list[dict]:
    rows = []
    for profile in profiles:
        count = profile["count"] if program is None else profile["program_comparisons"][program]["count"]
        rows.append({
            "id": _group_id(profile),
            "label": profile["label"],
            "count": count,
            "percent": 100 * count / valid_n if valid_n else None,
            "suppressed": False,
        })
    return rows


def _scope(
    identity: dict,
    summary: dict,
    metrics: list[dict],
    profiles: list[dict],
    selected_k: int | None,
    note: str | None,
    program: str | None = None,
) -> dict:
    valid_n = summary["valid_n"]
    return {
        **identity,
        "scope": {"program": program, "valid_n": valid_n, "suppressed": False},
        "summary": _summary(summary),
        "groups": {
            "status": "selected" if selected_k is not None else "inconclusive",
            "selected_k": selected_k,
            "note": note,
            "rows": _group_rows(profiles, program, valid_n),
        },
        "metrics": metrics,
        "export_url": None,
    }


def report_preview(
    *,
    dataset_id: UUID,
    run_id: UUID,
    questionnaire_version: str,
    summaries: dict,
    candidates: list[dict],
    assignments: dict,
    selected_k: int | None,
    note: str | None,
) -> dict:
    identity = {
        "id": None,
        "dataset_id": str(dataset_id),
        "analysis_id": str(run_id),
        "questionnaire_version": questionnaire_version,
        "approved_at": None,
        "overall_valid_n": summaries["valid_n"],
    }
    profiles = assignments[str(selected_k)]["profiles"] if selected_k is not None else []
    report = _scope(identity, summaries, report_metrics(candidates), profiles, selected_k, note)
    report["group_profiles"] = [
        {"id": _group_id(profile), "label": profile["label"], "summary": _summary(profile)}
        for profile in profiles
    ]
    return report


def approved_payload(
    *,
    dataset_id: UUID,
    run_id: UUID,
    questionnaire_version: str,
    summaries: dict,
    candidates: list[dict],
    assignments: dict,
    selected_k: int | None,
    note: str | None,
    report_id: UUID,
    approved_at: datetime,
) -> dict:
    identity = {
        "id": str(report_id),
        "dataset_id": str(dataset_id),
        "analysis_id": str(run_id),
        "questionnaire_version": questionnaire_version,
        "approved_at": approved_at.isoformat(),
        "overall_valid_n": summaries["valid_n"],
    }
    profiles = assignments[str(selected_k)]["profiles"] if selected_k is not None else []
    metrics = report_metrics(candidates)
    return {
        "overall": _scope(identity, summaries, metrics, profiles, selected_k, note),
        "programs": {
            program: _scope(
                identity, summaries["program_summaries"][program], metrics, profiles, selected_k, note, program
            )
            for program in CATEGORY_CHOICES["program"]
        },
    }
