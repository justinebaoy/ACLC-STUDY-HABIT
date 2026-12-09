import os
from pathlib import Path

from flask import Flask


REQUIRED_SETTINGS = (
    "APP_ENVIRONMENT",
    "SECRET_KEY",
    "DATABASE_URL",
    "SUPABASE_URL",
    "SUPABASE_PUBLISHABLE_KEY",
)


def create_app() -> Flask:
    settings = {name: os.environ.get(name, "") for name in REQUIRED_SETTINGS}
    missing = [name for name, value in settings.items() if not value.strip()]
    if missing:
        raise RuntimeError(f"Missing environment settings: {', '.join(missing)}")
    if settings["APP_ENVIRONMENT"] not in {"test", "research"}:
        raise RuntimeError("APP_ENVIRONMENT must be test or research")

    project_root = Path(__file__).resolve().parent.parent
    app = Flask(
        __name__,
        template_folder=str(project_root / "templates"),
        static_folder=str(project_root / "static"),
    )
    app.config.update(settings)
    app.config["SESSION_COOKIE_SECURE"] = settings["APP_ENVIRONMENT"] == "research"
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app
