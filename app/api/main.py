"""FastAPI application entry point."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import router as api_router
from app.services.db_service import init_db
from app.utils.config import APP_NAME, ensure_runtime_dirs


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Initialize runtime directories and the local database on startup."""
    ensure_runtime_dirs()
    init_db()
    yield


def create_app() -> FastAPI:
    """Create the Geeska Customs AI API application."""
    app = FastAPI(
        title=f"{APP_NAME} API",
        description=(
            "API d'inspection douaniere assistee par IA pour la comparaison manifeste / "
            "realite, le comptage d'objets et la tracabilite des inspections."
        ),
        version="0.1.0",
        lifespan=lifespan,
    )
    app.include_router(api_router)
    return app


app = create_app()
