import logging
from uuid import UUID

from psycopg import Connection
from psycopg.types.json import Jsonb

from app.analysis import analysis_settings, analyze_rows, library_versions


logger = logging.getLogger(__name__)


def start_run(db: Connection, dataset_id: UUID, creator_id: UUID) -> UUID | None:
    dataset = db.execute(
        "SELECT questionnaire_version FROM study_habits.datasets WHERE id = %s",
        (dataset_id,),
    ).fetchone()
    if dataset is None:
        return None

    settings = {
        **analysis_settings(),
        "dataset_id": str(dataset_id),
        "questionnaire_version": dataset[0],
    }
    return db.execute(
        """
        INSERT INTO study_habits.analysis_runs (dataset_id, creator_id, status, settings, library_versions)
        VALUES (%s, %s, 'running', %s, %s) RETURNING id
        """,
        (dataset_id, creator_id, Jsonb(settings), Jsonb(library_versions())),
    ).fetchone()[0]


def execute_run(db: Connection, run_id: UUID) -> str | None:
    run = db.execute(
        """
        SELECT r.dataset_id, r.status, d.questionnaire_version, d.accepted_count
        FROM study_habits.analysis_runs AS r
        JOIN study_habits.datasets AS d ON r.dataset_id = d.id
        WHERE r.id = %s
        FOR UPDATE OF r
        """,
        (run_id,),
    ).fetchone()
    if run is None:
        return None
    dataset_id, status, questionnaire_version, accepted_count = run
    if status != "running":
        return status

    responses = db.execute(
        """
        SELECT source_row, response_values FROM study_habits.survey_responses
        WHERE dataset_id = %s ORDER BY source_row
        """,
        (dataset_id,),
    ).fetchall()
    rows = [{"source_row": source_row, "response_values": values} for source_row, values in responses]
    if len(rows) != accepted_count:
        return _fail_run(db, run_id, "Saved response count does not match the dataset.")

    try:
        result = analyze_rows(rows)
    except Exception as exc:
        logger.warning("Study analysis failed (%s).", type(exc).__name__)
        return _fail_run(db, run_id, "Analysis could not complete. Try a new run.")

    settings = {
        **result.settings,
        "dataset_id": str(dataset_id),
        "questionnaire_version": questionnaire_version,
    }
    db.execute(
        """
        UPDATE study_habits.analysis_runs
        SET status = 'complete', finished_at = clock_timestamp(),
            settings = %s, library_versions = %s, descriptive_summaries = %s,
            candidate_metrics = %s, candidate_assignments = %s, sensitivity_results = %s
        WHERE id = %s
        """,
        (
            Jsonb(settings),
            Jsonb(result.library_versions),
            Jsonb(result.descriptive_summaries),
            Jsonb(result.candidate_metrics),
            Jsonb(result.candidate_assignments),
            Jsonb(result.sensitivity_results),
            run_id,
        ),
    )
    return "complete"


def _fail_run(db: Connection, run_id: UUID, summary: str) -> str:
    db.execute(
        """
        UPDATE study_habits.analysis_runs
        SET status = 'failed', finished_at = clock_timestamp(), error_summary = %s
        WHERE id = %s
        """,
        (summary, run_id),
    )
    return "failed"
