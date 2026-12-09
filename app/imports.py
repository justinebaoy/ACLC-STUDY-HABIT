from dataclasses import dataclass
from uuid import UUID

from flask import Blueprint, abort, redirect, render_template, request, url_for
from psycopg.types.json import Jsonb
from werkzeug.exceptions import RequestEntityTooLarge

from app.access import (
    page_context,
    prevent_caching,
    render_workspace,
    require_csrf,
    researcher_database,
)
from app.survey_csv import MAX_FILE_BYTES, AcceptedRow, CsvFileError, Issue, validate_csv


imports = Blueprint("imports", __name__)
imports.after_request(prevent_caching)


@dataclass(frozen=True)
class ImportPreview:
    filename: str
    questionnaire_version: str
    summary: dict[str, int]
    accepted_rows: list[AcceptedRow]
    issues: list[Issue]

    def context(self, import_id: UUID, *, saved: bool) -> dict:
        return {
            "id": str(import_id),
            "filename": self.filename,
            "questionnaire_version": self.questionnaire_version,
            "total_rows": self.summary["total_rows"],
            "accepted_rows": len(self.accepted_rows),
            "excluded_rows": self.summary["excluded_rows"],
            "can_confirm": bool(self.accepted_rows) and not saved,
            "issues": self.issues,
        }


def _owned_preview(db, import_id, researcher_id, *, lock=False) -> ImportPreview:
    query = """
        SELECT source_filename, questionnaire_version, validation_summary, accepted_rows, issues
        FROM study_habits.import_previews
        WHERE id = %s AND researcher_id = %s
    """
    if lock:
        query += " FOR UPDATE"
    row = db.execute(query, (import_id, researcher_id)).fetchone()
    if row is None:
        abort(404)
    return ImportPreview(*row)


def _saved_dataset(db, import_id):
    return db.execute(
        "SELECT id FROM study_habits.datasets WHERE source_preview_id = %s", (import_id,)
    ).fetchone()


def _render_review(import_id, preview, *, saved=False, error=None, acknowledged=False, note=""):
    page = page_context(signed_in=True)
    if error:
        page["notices"].append({"kind": "error", "text": error})
    elif saved:
        page["notices"].append({"kind": "info", "text": "This preview has already been saved."})
    return render_template(
        "import_review.html",
        page=page,
        import_review=preview.context(import_id, saved=saved),
        confirmation={"acknowledged": acknowledged, "note": note},
    )


@imports.post("/imports")
def upload():
    request.max_content_length = MAX_FILE_BYTES + 16 * 1024
    request.max_form_parts = 3
    with researcher_database() as (db, researcher_id):
        version = ""
        try:
            require_csrf()
            version = request.form.get("questionnaire_version", "").strip()
            if not version.isprintable() or len(version) > 64:
                version = ""
                raise CsvFileError("Enter a questionnaire version of up to 64 printable characters.")
            uploaded = request.files.get("file")
            if uploaded is None or not uploaded.filename:
                raise CsvFileError("Choose a CSV file to upload.")
            filename = uploaded.filename.replace("\\", "/").rsplit("/", 1)[-1]
            if not filename.isprintable() or len(filename) > 200:
                raise CsvFileError("Use a file name of up to 200 printable characters.")
            result = validate_csv(uploaded.stream.read(MAX_FILE_BYTES + 1))
        except RequestEntityTooLarge:
            return render_workspace(db, form_error="Upload one CSV file of up to 1 MiB."), 422
        except CsvFileError as exc:
            return render_workspace(db, form_error=str(exc), upload_version=version), 422

        summary = {"total_rows": result.total_rows, "excluded_rows": result.excluded_rows}
        import_id = db.execute(
            """
            INSERT INTO study_habits.import_previews
                (researcher_id, source_filename, questionnaire_version, validation_summary, accepted_rows, issues)
            VALUES (%s, %s, %s, %s, %s, %s) RETURNING id
            """,
            (researcher_id, filename, version, Jsonb(summary), Jsonb(result.accepted_rows), Jsonb(result.issues)),
        ).fetchone()[0]

    return redirect(url_for("imports.review", import_id=import_id), code=303)


@imports.get("/imports/<uuid:import_id>")
def review(import_id):
    with researcher_database() as (db, researcher_id):
        preview = _owned_preview(db, import_id, researcher_id)
        saved = _saved_dataset(db, import_id) is not None
    return _render_review(import_id, preview, saved=saved)


@imports.post("/imports/<uuid:import_id>/confirm")
def confirm(import_id):
    request.max_content_length = 16 * 1024
    with researcher_database() as (db, researcher_id):
        require_csrf()
        preview = _owned_preview(db, import_id, researcher_id, lock=True)
        if _saved_dataset(db, import_id) is not None:
            return redirect(url_for("access.research"), code=303)

        acknowledged = request.form.get("confirm_exclusions") in {"on", "1", "true", "yes"}
        note = request.form.get("exclusion_note", "").strip()
        exclusions = [issue for issue in preview.issues if issue["severity"] == "error"]
        error = None
        if not preview.accepted_rows:
            error = "Upload a corrected CSV with at least one eligible response."
        elif exclusions and (not acknowledged or not note):
            error = "Acknowledge the excluded rows and enter an exclusion note."
        elif exclusions and (len(note) > 2000 or "\x00" in note):
            error = "Enter an exclusion note of up to 2,000 characters."
        if error:
            return _render_review(
                import_id, preview, error=error, acknowledged=acknowledged, note=note
            ), 422

        dataset_id = db.execute(
            """
            INSERT INTO study_habits.datasets
                (source_preview_id, questionnaire_version, accepted_count, exclusions, exclusion_note)
            VALUES (%s, %s, %s, %s, %s) RETURNING id
            """,
            (
                import_id, preview.questionnaire_version, len(preview.accepted_rows),
                Jsonb(exclusions), note if exclusions else None,
            ),
        ).fetchone()[0]
        with db.cursor() as cursor:
            cursor.executemany(
                """
                INSERT INTO study_habits.survey_responses (dataset_id, source_row, response_values)
                VALUES (%s, %s, %s)
                """,
                [
                    (dataset_id, row["source_row"], Jsonb(row["response_values"]))
                    for row in preview.accepted_rows
                ],
            )

    return redirect(url_for("access.research"), code=303)
