"""Shared FastAPI dependencies."""

from __future__ import annotations

from functools import lru_cache

from app.services.detector import CustomDetector


@lru_cache(maxsize=4)
def get_detector(model_path: str) -> CustomDetector:
    """Reuse detector instances across API requests."""
    return CustomDetector(model_path=model_path)

