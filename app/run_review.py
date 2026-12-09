from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID, uuid4

from flask import Blueprint, abort, redirect, render_template, request, url_for
from psycopg.types.json import Jsonb

from app.access import page_context, prevent_caching, require_csrf, researcher_database
from app.analysis_runs import execute_run, start_run
from app.report_snapshot import approved_payload, report_metrics, report_preview, sensitivity_rows


run_review = Blueprint("run_review", __name__)
run_review.after_request(prevent_caching)


@dataclass(frozen=True)
class ReviewRun:
    id: UUID
    dataset_id: UUID
    status: str
    error: str | None
    questionnaire_version: str
    settings: dict
    summaries: dict | None
    candidates: list[dict] | None
    assignments: dict | None
    sensitivity: dict | None

    def eligible_k(self, value: str) -> int | None:
        for candidate in self.candidates or []:
            k = candidate["k"]
            if str(k) == value and candidate["eligible"] and str(k) in (self.assignments or {}):
                return k
        return None

    def report_inputs(self, selected_k, note):
        return {
            "dataset_id": self.dataset_id,
            "run_id": self.id,
            "questionnaire_version": self.questionnaire_version,
            "summaries": self.summaries,
            "candidates": self.candidates or [],
            "assignments": self.assignments or {},
            "selected_k": selected_k,
            "note": note,
        }


def _find_run(db, run_id, *, lock=False) -> ReviewRun:
    query = """
        SELECT r.id, r.dataset_id, r.status, r.error_summary, d.questionnaire_version,
               r.settings, r.descriptive_summaries, r.candidate_metrics,
               r.candidate_assignments, r.sensitivity_results
        FROM study_habits.analysis_runs AS r
        JOIN study_habits.datasets AS d ON d.id = r.dataset_id
        WHERE r.id = %s
    """
    if lock:
        query += " FOR UPDATE OF r"
    row = db.execute(query, (run_id,)).fetchone()
    if row is None:
        abort(404)
    return ReviewRun(*row)


def _approved_report_id(db, run_id):
    row = db.execute(
        "SELECT id FROM study_habits.reports WHERE analysis_run_id = %s", (run_id,)
    ).fetchone()
    return row[0] if row else None


def _render_review(run, *, selected_k=None, approved_id=None, error=None, decision="", rationale=""):
    page = page_context(signed_in=True)
    if error:
        page["notices"].append({"kind": "error", "text": error})
    elif approved_id:
        page["notices"].append({"kind": "info", "text": "A report has already been approved for this run."})

    preview = None
    if run.status == "complete":
        note = run.settings.get("reason")
        if selected_k is None and not note:
            note = "Select an eligible candidate to see its group profiles."
        preview = report_preview(**run.report_inputs(selected_k, note))

    return render_template(
        "analysis_review.html",
        page=page,
        analysis={
            "id": str(run.id),
            "dataset_id": str(run.dataset_id),
            "status": run.status,
            "error": run.error,
            "preview_k": selected_k,
            "candidates": report_metrics(run.candidates or []),
            "sensitivity": sensitivity_rows((run.sensitivity or {}).get(str(selected_k), [])),
            "report_preview": preview,
            "approved_report_id": str(approved_id) if approved_id else None,
        },
        approval={"decision": decision, "rationale": rationale},
    )


@run_review.post("/datasets/<uuid:dataset_id>/runs")
def run_dataset(dataset_id):
    request.max_content_length = 16 * 1024
    with researcher_database() as (db, researcher_id):
        require_csrf()
        run_id = start_run(db, dataset_id, researcher_id)
        if run_id is None:
            abort(404)
        execute_run(db, run_id)
    return redirect(url_for("run_review.review", run_id=run_id), code=303)


@run_review.get("/runs/<uuid:run_id>")
def review(run_id):
    with researcher_database() as (db, _):
        run = _find_run(db, run_id)
        approved_id = _approved_report_id(db, run_id)
    requested_k = request.args.get("k", "")
    selected_k = run.eligible_k(requested_k) if run.status == "complete" else None
    if requested_k and selected_k is None:
        return _render_review(run, approved_id=approved_id, error="Choose an eligible candidate."), 422
    return _render_review(run, selected_k=selected_k, approved_id=approved_id)


def _approve_snapshot(db, run, researcher_id, decision, selected_k, rationale):
    report_id = uuid4()
    approved_at = datetime.now(UTC)
    note = "The researcher recorded an inconclusive grouping." if decision == "inconclusive" else None
    payload = approved_payload(
        **run.report_inputs(selected_k, note), report_id=report_id, approved_at=approved_at
    )
    db.execute(
        """
        INSERT INTO study_habits.reports
            (id, analysis_run_id, outcome, selected_k, approval_rationale, approved_by, approved_at, aggregate_payload)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (report_id, run.id, decision, selected_k, rationale, researcher_id, approved_at, Jsonb(payload)),
    )
    updated = db.execute(
        "UPDATE study_habits.published_report SET current_report_id = %s WHERE singleton RETURNING singleton",
        (report_id,),
    ).fetchone()
    if updated is None:
        abort(503)


@run_review.post("/runs/<uuid:run_id>/approve")
def approve(run_id):
    request.max_content_length = 16 * 1024
    with researcher_database() as (db, researcher_id):
        require_csrf()
        run = _find_run(db, run_id, lock=True)
        if _approved_report_id(db, run_id) is not None:
            return redirect(url_for("run_review.review", run_id=run_id), code=303)

        decision = request.form.get("decision", "")
        rationale = request.form.get("rationale", "").strip()
        preview_k = run.eligible_k(request.form.get("selected_k", "")) if run.status == "complete" else None

        error = None
        if run.status != "complete":
            error = "Approve a completed analysis."
        elif decision not in {"selected", "inconclusive"}:
            error = "Choose whether to use selected groups or report an inconclusive result."
        elif not rationale or len(rationale) > 2000 or "\x00" in rationale:
            error = "Enter an approval rationale of up to 2,000 characters."
        elif decision == "selected" and preview_k is None:
            error = "Choose an eligible group count to approve."
        if error:
            return _render_review(
                run, selected_k=preview_k, error=error, decision=decision, rationale=rationale
            ), 422

        selected_k = preview_k if decision == "selected" else None
        _approve_snapshot(db, run, researcher_id, decision, selected_k, rationale)
    return redirect(url_for("run_review.review", run_id=run_id), code=303)
