import os
from datetime import timedelta
from pathlib import Path

from flask import Flask
from jinja2 import ChoiceLoader, FileSystemLoader

from app.access import access
from app.imports import imports
from app.published_reports import published
from app.run_review import run_review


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
    app.config.update(
        SESSION_COOKIE_SECURE=(
            settings["APP_ENVIRONMENT"] == "research" or os.environ.get("RENDER") == "true"
        ),
        SESSION_COOKIE_SAMESITE="Lax",
        PERMANENT_SESSION_LIFETIME=timedelta(hours=1),
        SESSION_REFRESH_EACH_REQUEST=False,
    )
    app.jinja_loader = ChoiceLoader([
        app.jinja_loader,
        FileSystemLoader(project_root / "app" / "fallback_templates"),
    ])
    app.register_blueprint(access)
    app.register_blueprint(imports)
    app.register_blueprint(run_review)
    app.register_blueprint(published)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app
