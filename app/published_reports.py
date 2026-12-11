import csv
from contextlib import contextmanager
from io import StringIO
from uuid import UUID

from flask import Blueprint, Response, abort, current_app, render_template, request, url_for

from app.access import page_context, prevent_caching, researcher_database, researcher_signed_in
from app.database import connect_database
from app.report_release import METRIC_FIELDS, release_views
from app.survey_csv import CATEGORY_CHOICES


published = Blueprint("published", __name__)
published.after_request(prevent_caching)

PROGRAMS = CATEGORY_CHOICES["program"]


@contextmanager
def _report_database():
    config = current_app.config
    if config["APP_ENVIRONMENT"] == "research" and not config["PUBLIC_RESEARCH_REPORT"]:
        with researcher_database() as (db, _):
            yield db, True
    else:
        with connect_database() as db:
            yield db, researcher_signed_in(db)


def _read_current(db):
    row = db.execute(
        """
        SELECT r.aggregate_payload, p.data_phase
        FROM study_habits.published_report AS p
        LEFT JOIN study_habits.reports AS r ON r.id = p.current_report_id
        WHERE p.singleton
        """
    ).fetchone()
    if row is None or row[1] != current_app.config["APP_ENVIRONMENT"]:
        abort(503)
    return row[0]


def _requested_program():
    programs = request.args.getlist("program")
    if len(programs) > 1 or (programs and programs[0] and programs[0] not in PROGRAMS):
        raise ValueError("Choose one of the listed programs.")
    return (programs[0] or None) if programs else None


def _select_report(payload, program, *, suppress_small_counts=True):
    views = release_views(payload, suppress_small_counts=suppress_small_counts)
    report = views["overall"] if program is None else views["programs"][program]
    report["export_url"] = url_for("published.report_csv", report_id=report["id"], program=program)
    return report


def _report_error(code, message, signed_in):
    return render_template(
        "report_error.html",
        page=page_context(signed_in=signed_in),
        message=message,
        dashboard_url=url_for("published.dashboard"),
    ), code


@published.get("/")
def dashboard():
    with _report_database() as (db, signed_in):
        try:
            program = _requested_program()
        except ValueError as exc:
            return _report_error(400, str(exc), signed_in)
        payload = _read_current(db)
    report = _select_report(
        payload, program, suppress_small_counts=current_app.config["APP_ENVIRONMENT"] != "research"
    ) if payload else None
    return render_template(
        "dashboard.html",
        page=page_context(signed_in=signed_in),
        report=report,
        filters={"program": program, "options": PROGRAMS},
    )


@published.get("/report.csv")
def report_csv():
    with _report_database() as (db, signed_in):
        try:
            program = _requested_program()
        except ValueError as exc:
            return _report_error(400, str(exc), signed_in)
        values = request.args.getlist("report_id")
        try:
            if len(values) != 1:
                raise ValueError
            report_id = str(UUID(values[0]))
        except ValueError:
            return _report_error(400, "The export needs a valid report ID.", signed_in)
        payload = _read_current(db)
    if not payload or payload["overall"]["id"] != report_id:
        return _report_error(409, "The current report has changed. Download it from the dashboard.", signed_in)

    report = _select_report(payload, program)
    response = Response(_render_csv(report), mimetype="text/csv")
    response.headers.set("Content-Disposition", "attachment", filename=f"study-habits-{report_id}.csv")
    return response


def _render_csv(report):
    output = StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(("section", "metric", "category", "program", "count", "percent", "value", "status"))
    scope = report["scope"]
    summary = report["summary"]
    groups = report["groups"]

    def row(section, metric, category="", *, count=None, percent=None, value=None, status=""):
        if status == "suppressed":
            status = ""
        writer.writerow((section, metric, category, scope["program"], count, percent, value, status))

    scope_status = "suppressed" if scope["suppressed"] else ""
    row("summary", "valid_responses", count=scope["valid_n"], status=scope_status)
    row("summary", "mean_study_hours_per_day", value=summary["study_hours_mean"], status=scope_status)
    row("summary", "median_study_hours_per_day", value=summary["study_hours_median"], status=scope_status)

    for distribution in summary["distributions"]:
        for category in distribution["categories"]:
            row(
                "distribution", distribution["label"], category["label"],
                count=category["count"], percent=category["percent"],
                status="suppressed" if category["suppressed"] else "",
            )

    if groups.get("suppressed"):
        row("groups", "group_count", status="suppressed")
    elif groups["status"] == "inconclusive":
        row("groups", "group_count", status="inconclusive")
    else:
        for group in groups["rows"]:
            row(
                "groups", "group_count", group["label"],
                count=group["count"], percent=group["percent"],
                status="suppressed" if group["suppressed"] else "",
            )

    for candidate in report["metrics"]:
        for metric in METRIC_FIELDS:
            value = candidate[metric]
            row("metrics", metric, candidate["k"], value=value, status="unavailable" if value is None else "")
        if candidate["sizes"] is None:
            status = "suppressed" if candidate.get("sizes_suppressed") else "unavailable"
            row("metrics", "group_size", candidate["k"], status=status)
        else:
            for size in candidate["sizes"]:
                row("metrics", "group_size", candidate["k"], count=size)

    return output.getvalue()
