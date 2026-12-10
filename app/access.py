import json
from contextlib import closing, contextmanager
from http.client import HTTPException, HTTPSConnection
from secrets import compare_digest, token_urlsafe
from urllib.parse import urlsplit
from uuid import UUID

from flask import Blueprint, abort, current_app, redirect, render_template, request, session, url_for

from app.database import connect_database


access = Blueprint("access", __name__)


def authenticate(email: str, password: str) -> UUID | None:
    origin = urlsplit(current_app.config["SUPABASE_URL"])
    if origin.scheme != "https" or not origin.hostname or origin.username is not None:
        abort(503)

    try:
        with closing(HTTPSConnection(origin.hostname, port=origin.port, timeout=5)) as connection:
            connection.request(
                "POST",
                "/auth/v1/token?grant_type=password",
                body=json.dumps({"email": email, "password": password}),
                headers={
                    "apikey": current_app.config["SUPABASE_PUBLISHABLE_KEY"],
                    "Content-Type": "application/json",
                },
            )
            response = connection.getresponse()
            if response.status == 429:
                abort(429)
            if response.status not in {200, 400, 401, 403, 422}:
                abort(503)
            payload = json.loads(response.read(65536))
            if response.status == 200:
                return UUID(payload["user"]["id"])
            error_code = payload.get("error_code") or payload.get("code")
            if error_code in {"invalid_credentials", "email_not_confirmed", "user_banned"}:
                return None
            abort(503)
    except (OSError, HTTPException, KeyError, ValueError, TypeError, AttributeError):
        current_app.logger.warning("Supabase sign-in returned an unavailable or invalid response.")
        abort(503)


def _membership_is_active(db, researcher_id: UUID) -> bool:
    row = db.execute(
        "SELECT active FROM study_habits.researchers WHERE id = %s", (researcher_id,)
    ).fetchone()
    return row == (True,)


def researcher_signed_in(db) -> bool:
    researcher_id = session.get("researcher_id")
    return researcher_id is not None and _membership_is_active(db, UUID(researcher_id))


def page_context(*, signed_in: bool) -> dict:
    token = session.get("csrf_token")
    if token is None:
        token = session["csrf_token"] = token_urlsafe(32)
    return {
        "environment": current_app.config["APP_ENVIRONMENT"],
        "signed_in": signed_in,
        "csrf_token": token,
        "notices": [],
    }


def require_csrf() -> None:
    expected = session.get("csrf_token", "")
    submitted = request.form.get("csrf_token", "")
    if not expected or not compare_digest(expected.encode(), submitted.encode()):
        abort(400, description="The form expired. Reload the page and try again.")


@access.after_request
def prevent_caching(response):
    response.cache_control.no_store = True
    return response


@access.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("signin.html", page=page_context(signed_in=False), form={"email": "", "error": None})

    require_csrf()
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "")
    researcher_id = None
    if email and password:
        with connect_database() as db:
            researcher_id = authenticate(email, password)
            if researcher_id is not None and not _membership_is_active(db, researcher_id):
                abort(403)

    if researcher_id is not None:
        session.clear()
        session.permanent = True
        session["researcher_id"] = str(researcher_id)
        session["csrf_token"] = token_urlsafe(32)
        return redirect(url_for("access.research"), code=303)

    return render_template(
        "signin.html",
        page=page_context(signed_in=False),
        form={"email": email, "error": "Sign-in failed. Check your email and password."},
    ), 422


@access.post("/logout")
def logout():
    require_csrf()
    session.clear()
    return redirect(url_for("access.login"), code=303)


@contextmanager
def researcher_database():
    researcher_id = session.get("researcher_id")
    if researcher_id is None:
        abort(redirect(url_for("access.login"), code=303))

    researcher_id = UUID(researcher_id)
    with connect_database() as db:
        if not _membership_is_active(db, researcher_id):
            abort(403)
        yield db, researcher_id


def render_workspace(db, *, form_error=None, upload_version=""):
    datasets = [
        {
            "id": str(dataset_id),
            "label": f"Dataset {str(dataset_id)[:8]}",
            "valid_rows": count,
            "questionnaire_version": version,
        }
        for dataset_id, count, version in db.execute(
            """
            SELECT id, accepted_count, questionnaire_version
            FROM study_habits.datasets ORDER BY confirmed_at DESC, id DESC LIMIT 20
            """
        ).fetchall()
    ]
    runs = [
        {"id": str(run_id), "dataset_id": str(dataset_id), "status": status, "label": f"Run {str(run_id)[:8]}"}
        for run_id, dataset_id, status in db.execute(
            """
            SELECT id, dataset_id, status
            FROM study_habits.analysis_runs ORDER BY started_at DESC, id DESC LIMIT 20
            """
        ).fetchall()
    ]

    return render_template(
        "workspace.html",
        page=page_context(signed_in=True),
        datasets=datasets,
        runs=runs,
        form_error=form_error,
        upload_version=upload_version,
    )


@access.get("/research")
def research():
    with researcher_database() as (db, _):
        return render_workspace(db)
