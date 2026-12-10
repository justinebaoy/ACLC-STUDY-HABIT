from dataclasses import dataclass


MIN_VISIBLE_COUNT = 5
PRIVACY_NOTE = "Some results are withheld to protect small groups."
REPORT_IDENTITY = ("id", "dataset_id", "analysis_id", "questionnaire_version", "approved_at")
METRIC_FIELDS = ("inertia", "silhouette", "davies_bouldin", "stability_ari")


@dataclass(frozen=True)
class DisclosurePolicy:
    overall_hidden: bool
    programs_hidden: bool
    hidden_distributions: frozenset[str]
    groups_hidden: bool
    candidate_sizes_hidden: bool


def _small(count: int | None) -> bool:
    return count is not None and 0 < count < MIN_VISIBLE_COUNT


def _hidden_cell(cell: dict) -> bool:
    return cell["suppressed"] or _small(cell["count"])


def _policy(overall: dict, programs: dict) -> DisclosurePolicy:
    views = [overall, *programs.values()]
    overall_hidden = overall["scope"]["suppressed"] or _small(overall["overall_valid_n"])
    programs_hidden = any(
        report["scope"]["suppressed"] or _small(report["scope"]["valid_n"])
        for report in programs.values()
    )
    hidden_distributions = {
        distribution["label"]
        for report in views
        for distribution in report["summary"]["distributions"]
        if any(_hidden_cell(cell) for cell in distribution["categories"])
    }
    if programs_hidden:
        hidden_distributions.add("Program")
    groups_hidden = any(
        report["groups"].get("suppressed", False)
        or any(_hidden_cell(row) for row in report["groups"]["rows"])
        for report in views
    )
    candidate_sizes_hidden = groups_hidden or any(
        _small(size) for candidate in overall["metrics"] for size in candidate["sizes"] or []
    )
    return DisclosurePolicy(
        overall_hidden, programs_hidden, frozenset(hidden_distributions), groups_hidden, candidate_sizes_hidden
    )


def _round(value: float | None, places: int) -> float | None:
    return None if value is None else round(value, places)


def _cell(cell: dict, *, hidden: bool = False) -> dict:
    return {
        "label": cell["label"],
        "count": None if hidden else cell["count"],
        "percent": None if hidden else _round(cell["percent"], 1),
        "suppressed": hidden,
    }


def _metrics(overall: dict, policy: DisclosurePolicy) -> list[dict]:
    if policy.overall_hidden:
        return []
    return [
        {
            "k": metric["k"],
            "eligible": metric["eligible"],
            **{field: _round(metric[field], 3) for field in METRIC_FIELDS},
            "sizes": (
                None
                if policy.candidate_sizes_hidden or metric["sizes"] is None
                else list(metric["sizes"])
            ),
            "reason": metric["reason"],
            "sizes_suppressed": policy.candidate_sizes_hidden and metric["sizes"] is not None,
        }
        for metric in overall["metrics"]
    ]


def _release_view(report: dict, overall: dict, policy: DisclosurePolicy) -> dict:
    scope = report["scope"]
    summary = report["summary"]
    groups = report["groups"]
    scope_hidden = policy.overall_hidden or (scope["program"] is not None and policy.programs_hidden)
    groups_hidden = scope_hidden or policy.groups_hidden
    return {
        **{field: report[field] for field in REPORT_IDENTITY},
        "overall_valid_n": None if policy.overall_hidden else overall["overall_valid_n"],
        "scope": {
            "program": scope["program"],
            "valid_n": None if scope_hidden else scope["valid_n"],
            "suppressed": scope_hidden,
        },
        "summary": {
            "study_hours_mean": None if scope_hidden else _round(summary["study_hours_mean"], 2),
            "study_hours_median": None if scope_hidden else _round(summary["study_hours_median"], 2),
            "distributions": [] if scope_hidden else [
                {
                    "label": distribution["label"],
                    "categories": [
                        _cell(cell, hidden=distribution["label"] in policy.hidden_distributions)
                        for cell in distribution["categories"]
                    ],
                }
                for distribution in summary["distributions"]
            ],
        },
        "groups": {
            "status": groups["status"],
            "selected_k": None if policy.overall_hidden else groups["selected_k"],
            "note": PRIVACY_NOTE if groups_hidden else groups["note"],
            "rows": [] if groups_hidden else [
                {"id": row["id"], **_cell(row)} for row in groups["rows"]
            ],
            "suppressed": groups_hidden,
        },
        "metrics": _metrics(overall, policy),
        "export_url": None,
    }


def release_views(payload: dict, *, suppress_small_counts: bool = True) -> dict:
    overall = payload["overall"]
    programs = payload["programs"]
    policy = _policy(overall, programs) if suppress_small_counts else DisclosurePolicy(
        overall_hidden=False,
        programs_hidden=False,
        hidden_distributions=frozenset(),
        groups_hidden=False,
        candidate_sizes_hidden=False,
    )
    return {
        "overall": _release_view(overall, overall, policy),
        "programs": {program: _release_view(report, overall, policy) for program, report in programs.items()},
    }
