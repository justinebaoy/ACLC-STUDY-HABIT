"""Render the shared page templates with synthetic fixture data.

The preview never reads the application database and never writes to the
fixture files. It exists so the templates can be reviewed without Supabase.
"""

from __future__ import annotations

import json
from pathlib import Path

from flask import Flask, abort, redirect, render_template, request

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = json.loads((ROOT / "docs" / "fixtures" / "pages.json").read_text(encoding="utf-8"))

TEMPLATES = {
    "dashboard": "dashboard.html",
    "dashboard_program": "dashboard.html",
    "dashboard_empty": "dashboard.html",
    "dashboard_inconclusive": "dashboard.html",
    "dashboard_suppressed": "dashboard.html",
    "signin": "signin.html",
    "signin_error": "signin.html",
    "workspace": "workspace.html",
    "workspace_empty": "workspace.html",
    "workspace_upload_error": "workspace.html",
    "import_review": "import_review.html",
    "analysis_review": "analysis_review.html",
    "analysis_running": "analysis_review.html",
    "analysis_failed": "analysis_review.html",
    "analysis_inconclusive": "analysis_review.html",
}

NAV_AREA = {
    "signin": "signin",
    "signin_error": "signin",
    "workspace": "workspace",
    "workspace_empty": "workspace",
    "workspace_upload_error": "workspace",
    "import_review": "workspace",
    "analysis_review": "workspace",
    "analysis_running": "workspace",
    "analysis_failed": "workspace",
    "analysis_inconclusive": "workspace",
}

app = Flask(
    __name__,
    template_folder=str(ROOT / "templates"),
    static_folder=str(ROOT / "static"),
)


def render_fixture(key: str, *, active_nav: str | None = None, **extra):
    if key not in FIXTURES or key not in TEMPLATES:
        abort(404, description="Unknown preview fixture.")
    context = dict(FIXTURES[key])
    context.update(extra)
    context["active_nav"] = active_nav or NAV_AREA.get(key, "dashboard")
    return render_template(TEMPLATES[key], **context)


def analysis_fixture() -> dict:
    return FIXTURES["analysis_review"]["analysis"]


def import_fixture() -> dict:
    return FIXTURES["import_review"]["import_review"]


@app.get("/")
def dashboard():
    program = request.args.get("program")
    if program is not None:
        if program == "":
            return render_fixture("dashboard", active_nav="dashboard")
        if program == "IT":
            return render_fixture("dashboard_program", active_nav="dashboard")
        abort(404, description="No preview fixture for this program.")

    fixture = request.args.get("fixture", "dashboard")
    return render_fixture(fixture, active_nav="dashboard")


@app.get("/login")
def login():
    return render_fixture("signin", active_nav="signin")


@app.get("/research")
def research():
    return render_fixture("workspace", active_nav="workspace")


@app.get("/imports/<import_id>")
def review_import(import_id: str):
    return render_fixture("import_review", active_nav="workspace")


@app.get("/runs/<run_id>")
def review_run(run_id: str):
    requested_k = request.args.get("k", type=int)
    return render_fixture(
        "analysis_review", active_nav="workspace", requested_k=requested_k
    )


@app.post("/login")
def post_login():
    return redirect("/research", code=303)


@app.post("/logout")
def post_logout():
    return redirect("/login", code=303)


@app.post("/imports")
def post_import():
    return redirect(f"/imports/{import_fixture()['id']}", code=303)


@app.post("/imports/<import_id>/confirm")
def confirm_import(import_id: str):
    return redirect("/research", code=303)


@app.post("/datasets/<dataset_id>/runs")
def start_run(dataset_id: str):
    return redirect(f"/runs/{analysis_fixture()['id']}", code=303)


@app.post("/runs/<run_id>/approve")
def approve_run(run_id: str):
    decision = request.form.get("decision")
    if decision == "selected":
        return redirect("/?fixture=dashboard", code=303)
    if decision == "inconclusive":
        return redirect("/?fixture=dashboard_inconclusive", code=303)
    return redirect(f"/runs/{run_id}", code=303)


if __name__ == "__main__":
    print("Fixture preview: http://127.0.0.1:5001/")
    print("Dashboard variants: /?fixture=dashboard_empty, dashboard_inconclusive, dashboard_suppressed")
    app.run(host="127.0.0.1", port=5001, debug=False)
