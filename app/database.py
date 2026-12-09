from contextlib import contextmanager

import psycopg
from flask import abort, current_app


@contextmanager
def connect_database():
    config = current_app.config
    try:
        with psycopg.connect(config["DATABASE_URL"], connect_timeout=5, sslmode="require") as db:
            phase = db.execute(
                "SELECT data_phase FROM study_habits.published_report WHERE singleton"
            ).fetchone()
            if phase != (config["APP_ENVIRONMENT"],):
                abort(503)
            yield db
    except psycopg.Error as exc:
        current_app.logger.warning("Study database request failed (%s).", type(exc).__name__)
        abort(503)
