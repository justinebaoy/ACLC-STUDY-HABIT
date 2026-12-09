from argparse import ArgumentParser
from pathlib import Path

import psycopg
from dotenv import load_dotenv

from app import create_app


MIGRATION = Path(__file__).resolve().parent.parent / "migrations/001_initial_schema.sql"
TABLES = {
    "researchers",
    "import_previews",
    "datasets",
    "survey_responses",
    "analysis_runs",
    "reports",
    "published_report",
}


def verify_schema(connection):
    tables = connection.execute(
        """
        SELECT c.relname, c.relrowsecurity
        FROM pg_catalog.pg_class AS c
        JOIN pg_catalog.pg_namespace AS n ON n.oid = c.relnamespace
        WHERE n.nspname = 'study_habits' AND c.relkind = 'r'
        """
    ).fetchall()
    if not TABLES.issubset({name for name, rls in tables if rls}):
        raise RuntimeError("The database is missing study tables or row-level security.")

    for role in ("anon", "authenticated"):
        can_use_schema = connection.execute(
            "SELECT has_schema_privilege(%s, 'study_habits', 'USAGE')", (role,)
        ).fetchone()[0]
        table_grants = connection.execute(
            """
            SELECT EXISTS (
                SELECT 1
                FROM pg_catalog.pg_class AS c
                JOIN pg_catalog.pg_namespace AS n ON n.oid = c.relnamespace
                WHERE n.nspname = 'study_habits' AND c.relkind = 'r'
                    AND has_any_column_privilege(%s, c.oid, 'SELECT, INSERT, UPDATE, REFERENCES')
            )
            """,
            (role,),
        ).fetchone()[0]
        if can_use_schema or table_grants:
            raise RuntimeError(f"The {role} role has unexpected access to the study schema.")

    state = connection.execute(
        "SELECT data_phase, current_report_id IS NOT NULL FROM study_habits.published_report"
    ).fetchone()
    if state is None:
        raise RuntimeError("The current report pointer is missing.")
    return state


def run_setup(apply: bool) -> None:
    config = create_app().config
    if apply and config["APP_ENVIRONMENT"] != "test":
        raise RuntimeError("The initial migration requires APP_ENVIRONMENT=test.")

    with psycopg.connect(config["DATABASE_URL"], connect_timeout=10, sslmode="require") as db:
        db.execute("SELECT 1").fetchone()
        print("Database connection verified.")
        if apply:
            db.execute(MIGRATION.read_text(encoding="utf-8"), prepare=False)
        phase, has_current_report = verify_schema(db)
        if apply and (phase != "test" or has_current_report):
            raise RuntimeError("The initial database state must be test with no current report.")
        if phase != config["APP_ENVIRONMENT"]:
            raise RuntimeError("The configured mode and database phase disagree.")

    if apply:
        print("Initial schema applied.")
    print(f"Schema verified. Phase: {phase}. Current report: {'present' if has_current_report else 'none'}.")
    print("Public Supabase roles have no access to the study tables.")


def main() -> None:
    parser = ArgumentParser(description="Apply or verify the initial study database schema.")
    parser.add_argument("--apply", action="store_true", help="Apply the initial migration once.")
    args = parser.parse_args()
    load_dotenv()
    try:
        run_setup(args.apply)
    except psycopg.Error as exc:
        detail = f" (SQLSTATE {exc.sqlstate})" if exc.sqlstate else ""
        raise SystemExit(f"Database setup failed: {type(exc).__name__}{detail}.") from None
    except RuntimeError as exc:
        raise SystemExit(str(exc)) from None


if __name__ == "__main__":
    main()
