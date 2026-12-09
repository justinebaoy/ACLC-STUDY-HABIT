from collections import Counter
from dataclasses import dataclass
from importlib.metadata import version
from math import isfinite, sqrt
from statistics import mean
from warnings import catch_warnings, simplefilter

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import KMeans
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import adjusted_rand_score, davies_bouldin_score, silhouette_score
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from app.analysis_profiles import profile_groups, summarize_rows
from app.survey_csv import CATEGORY_CHOICES, FREQUENCY_FIELDS, AcceptedRow


ORDINAL_FIELDS = ("review_frequency", "exam_preparation")
SCALED_FIELDS = ("study_hours", *ORDINAL_FIELDS, *FREQUENCY_FIELDS)
NOMINAL_FIELDS = ("study_schedule", "study_method", "study_location")
INPUT_FIELDS = (*SCALED_FIELDS, *NOMINAL_FIELDS)
UNWEIGHTED = "Unweighted categories"
NO_LOCATION = "Without study location"
PRIMARY_SEED = 42
STABILITY_SEEDS = (0, 1, 2, 3, 4)
NOMINAL_WEIGHT = 1 / sqrt(2)
MIN_K = 2
MAX_K = 8
KMEANS_OPTIONS = {"init": "k-means++", "n_init": 20, "max_iter": 300, "tol": 0.0001, "algorithm": "lloyd"}


@dataclass(frozen=True)
class PreparedFeatures:
    matrix: np.ndarray
    feature_order: tuple[str, ...]
    dropped_constants: tuple[str, ...]
    distinct_rows: int


@dataclass(frozen=True)
class AnalysisResult:
    settings: dict
    library_versions: dict[str, str]
    descriptive_summaries: dict
    candidate_metrics: list[dict]
    candidate_assignments: dict[str, dict]
    sensitivity_results: dict[str, list[dict]]


def analysis_settings() -> dict:
    return {
        "method": "K-Means",
        "distance": "euclidean",
        "kmeans": dict(KMEANS_OPTIONS),
        "primary_seed": PRIMARY_SEED,
        "stability_seeds": list(STABILITY_SEEDS),
        "preprocessing": {
            "scaled_fields": list(SCALED_FIELDS),
            "ordinal_encoding": {field: list(CATEGORY_CHOICES[field]) for field in ORDINAL_FIELDS},
            "nominal_categories": {field: list(CATEGORY_CHOICES[field]) for field in NOMINAL_FIELDS},
            "nominal_weight": NOMINAL_WEIGHT,
            "sensitivity_options": {
                UNWEIGHTED: {"nominal_weight": 1.0, "excluded_fields": []},
                NO_LOCATION: {"nominal_weight": NOMINAL_WEIGHT, "excluded_fields": ["study_location"]},
            },
        },
        "requested_candidate_range": [MIN_K, MAX_K],
    }


def library_versions() -> dict[str, str]:
    return {name: version(name) for name in ("numpy", "pandas", "scikit-learn", "scipy")}


def _without_constants(matrix, names) -> PreparedFeatures:
    if not len(matrix):
        return PreparedFeatures(matrix[:, :0], (), names, 0)

    varies = np.any(matrix != matrix[0], axis=0)
    selected = matrix[:, varies]
    return PreparedFeatures(
        selected,
        tuple(name for name, keep in zip(names, varies, strict=True) if keep),
        tuple(name for name, keep in zip(names, varies, strict=True) if not keep),
        len(np.unique(selected, axis=0)) if selected.shape[1] else 1,
    )


def _prepare(rows: list[AcceptedRow]) -> tuple[PreparedFeatures, dict[str, PreparedFeatures]]:
    columns = (*SCALED_FIELDS, *(
        f"{field}={label}" for field in NOMINAL_FIELDS for label in CATEGORY_CHOICES[field]
    ))
    without_location = len(columns) - len(CATEGORY_CHOICES["study_location"])
    if not rows:
        empty = np.empty((0, len(columns)))
        primary = _without_constants(empty, columns)
        return primary, {
            UNWEIGHTED: primary,
            NO_LOCATION: _without_constants(empty[:, :without_location], columns[:without_location]),
        }

    answers = pd.DataFrame.from_records([row["response_values"] for row in rows], columns=INPUT_FIELDS)
    scaled_input = answers[list(SCALED_FIELDS)].copy()
    for field in ORDINAL_FIELDS:
        codes = {label: score for score, label in enumerate(CATEGORY_CHOICES[field], start=1)}
        scaled_input[field] = answers[field].map(codes)
    scaled = StandardScaler().fit_transform(scaled_input)
    encoder = OneHotEncoder(categories=[list(CATEGORY_CHOICES[field]) for field in NOMINAL_FIELDS], sparse_output=False)
    nominal = encoder.fit_transform(answers[list(NOMINAL_FIELDS)])
    primary_matrix = np.column_stack((scaled, nominal * NOMINAL_WEIGHT))
    return _without_constants(primary_matrix, columns), {
        UNWEIGHTED: _without_constants(np.column_stack((scaled, nominal)), columns),
        NO_LOCATION: _without_constants(primary_matrix[:, :without_location], columns[:without_location]),
    }


def _fit(features: PreparedFeatures, k: int, seed: int) -> tuple[KMeans, list[int]]:
    model = KMeans(n_clusters=k, random_state=seed, **KMEANS_OPTIONS)
    with catch_warnings():
        simplefilter("ignore", ConvergenceWarning)
        raw_labels = model.fit_predict(features.matrix)
    canonical = {label: group_id for group_id, label in enumerate(dict.fromkeys(raw_labels), 1)}
    return model, [canonical[label] for label in raw_labels]


def _sizes(labels: list[int]) -> list[int]:
    counts = Counter(labels)
    return [counts[label] for label in sorted(counts)]


def _cluster_count_reason(actual: int, requested: int) -> str:
    return f"The fit returned {actual} groups when {requested} were requested."


def _stability(features: PreparedFeatures, k: int, labels: list[int]) -> tuple[list[dict], float | None]:
    runs = []
    for seed in STABILITY_SEEDS:
        _, comparison = _fit(features, k, seed)
        actual = len(set(comparison))
        runs.append({
            "seed": seed,
            "ari": float(adjusted_rand_score(labels, comparison)) if actual == k else None,
            "reason": None if actual == k else _cluster_count_reason(actual, k),
        })
    available = [run["ari"] for run in runs if run["ari"] is not None]
    return runs, mean(available) if available else None


def _profile_changes(primary_labels, comparison_labels, primary_profiles, comparison_profiles) -> list[dict]:
    k = len(primary_profiles)
    overlap = np.zeros((k, k), dtype=int)
    np.add.at(overlap, (np.asarray(primary_labels) - 1, np.asarray(comparison_labels) - 1), 1)
    primary_order, comparison_order = linear_sum_assignment(overlap, maximize=True)
    changes = []
    for primary_index, comparison_index in zip(primary_order, comparison_order, strict=True):
        primary = primary_profiles[primary_index]
        comparison = comparison_profiles[comparison_index]
        changes.append({
            "primary_group": primary["id"],
            "comparison_group": comparison["id"],
            "shared_members": int(overlap[primary_index, comparison_index]),
            "count_change": comparison["count"] - primary["count"],
            "mean_study_hours_change": comparison["study_hours_mean"] - primary["study_hours_mean"],
            "median_study_hours_change": comparison["study_hours_median"] - primary["study_hours_median"],
        })
    return changes


def _sensitivity(rows, k, labels, profiles, alternatives) -> list[dict]:
    results = []
    for name, alternative in alternatives.items():
        result = {"configuration": name, "ari": None, "sizes": None, "note": None,
                  "profiles": [], "profile_changes": []}
        if alternative.distinct_rows < k:
            result["note"] = f"Only {alternative.distinct_rows} distinct prepared responses remain."
        else:
            _, comparison = _fit(alternative, k, PRIMARY_SEED)
            actual = len(set(comparison))
            if actual != k:
                result["note"] = _cluster_count_reason(actual, k)
            else:
                comparison_profiles = profile_groups(rows, comparison)
                result.update(
                    ari=float(adjusted_rand_score(labels, comparison)),
                    sizes=_sizes(comparison),
                    profiles=comparison_profiles,
                    profile_changes=_profile_changes(labels, comparison, profiles, comparison_profiles),
                )
        results.append(result)
    return results


def _candidate_results(features, rows, alternatives, upper_k) -> tuple[list[dict], dict, dict]:
    metrics = []
    assignments = {}
    sensitivity = {}
    for k in range(MIN_K, upper_k + 1):
        model, labels = _fit(features, k, PRIMARY_SEED)
        sizes = _sizes(labels)
        candidate = {"k": k, "eligible": len(sizes) == k, "inertia": None, "silhouette": None,
                     "davies_bouldin": None, "stability_ari": None, "sizes": None, "reason": None, "seed_runs": []}
        metrics.append(candidate)
        if not candidate["eligible"]:
            candidate["reason"] = _cluster_count_reason(len(sizes), k)
            continue

        calculations = {
            "inertia": float(model.inertia_),
            "silhouette": float(silhouette_score(features.matrix, labels)),
            "davies_bouldin": float(davies_bouldin_score(features.matrix, labels)),
        }
        unavailable = [metric for metric, value in calculations.items() if not isfinite(value)]
        candidate.update({metric: value if isfinite(value) else None for metric, value in calculations.items()})
        candidate["sizes"] = sizes
        candidate["seed_runs"], candidate["stability_ari"] = _stability(features, k, labels)
        if unavailable:
            candidate["reason"] = f"Undefined metrics: {', '.join(unavailable)}."

        profiles = profile_groups(rows, labels)
        key = str(k)
        assignments[key] = {
            "memberships": [
                {"source_row": row["source_row"], "group_id": label}
                for row, label in zip(rows, labels, strict=True)
            ],
            "profiles": profiles,
        }
        sensitivity[key] = _sensitivity(rows, k, labels, profiles, alternatives)
    return metrics, assignments, sensitivity


def analyze_rows(rows: list[AcceptedRow]) -> AnalysisResult:
    ordered = sorted(rows, key=lambda row: row["source_row"])
    summaries = summarize_rows(ordered)
    primary, alternatives = _prepare(ordered)
    upper_k = min(MAX_K, len(ordered) - 1, primary.distinct_rows)
    metrics, assignments, sensitivity = _candidate_results(primary, ordered, alternatives, upper_k)
    reason = None
    if len(ordered) < 3:
        reason = "At least three valid responses are required to evaluate a grouping."
    elif primary.distinct_rows < MIN_K:
        reason = "There are fewer than two distinct prepared responses."
    elif not assignments:
        reason = "None of the candidate fits returned the requested number of groups."

    settings = analysis_settings()
    settings["preprocessing"].update(
        feature_order=list(primary.feature_order),
        dropped_constants=list(primary.dropped_constants),
        distinct_rows=primary.distinct_rows,
        alternatives={
            name: {
                "feature_order": list(alternative.feature_order),
                "dropped_constants": list(alternative.dropped_constants),
                "distinct_rows": alternative.distinct_rows,
            }
            for name, alternative in alternatives.items()
        },
    )
    settings["candidate_range"] = [MIN_K, upper_k] if upper_k >= MIN_K else None
    settings["reason"] = reason
    return AnalysisResult(
        descriptive_summaries=summaries,
        candidate_metrics=metrics,
        candidate_assignments=assignments,
        sensitivity_results=sensitivity,
        library_versions=library_versions(),
        settings=settings,
    )
