"""Central application configuration."""

from __future__ import annotations

import os
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
APP_DIR = ROOT_DIR / "app"
DATA_DIR = ROOT_DIR / "data"
MODELS_DIR = ROOT_DIR / "models"
REPORTS_DIR = DATA_DIR / "reports"
UPLOADS_DIR = DATA_DIR / "uploads"
DB_PATH = Path(os.getenv("DB_PATH", DATA_DIR / "geeska_customs.db"))
DEFAULT_MODEL_PATH = os.getenv("MODEL_PATH", "yolov8n.pt")
SAMPLE_MANIFEST_PATH = DATA_DIR / "sample_manifest.json"

APP_NAME = "Geeska Customs AI"
PAGE_TITLE = "Inspection Douaniere Assistee par IA"
PRIMARY_COLOR = "#0C3B66"
SECONDARY_COLOR = "#F1E2BE"
SUCCESS_COLOR = "#1C7C54"
WARNING_COLOR = "#D18E00"
CRITICAL_COLOR = "#B3261E"
LIGHT_BG = "#F6F8FB"


def ensure_runtime_dirs() -> None:
    """Create runtime directories used by the application."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)


def resolve_model_path(model_path: str) -> str:
    """Resolve a model name or path against the local workspace when possible."""
    requested_path = Path(model_path)
    candidate_paths = []

    if requested_path.is_absolute():
        candidate_paths.append(requested_path)
    else:
        candidate_paths.extend(
            [
                ROOT_DIR / requested_path,
                MODELS_DIR / requested_path.name,
            ]
        )

    for candidate in candidate_paths:
        if candidate.exists():
            return str(candidate)

    return model_path
