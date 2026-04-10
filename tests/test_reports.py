"""Unit tests for report generation."""

from __future__ import annotations

import shutil
import uuid
from pathlib import Path

from app.services.report_gen import generate_excel_report, generate_pdf_report


def test_generate_excel_report_creates_file() -> None:
    tmp_dir = Path("data/test_output") / f"excel_{uuid.uuid4().hex}"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    try:
        report_path = generate_excel_report(
            inspection_id=1,
            image_name="inspection.jpg",
            detection_summary={
                "total_objects": 3,
                "class_counts": {"person": 2, "truck": 1},
                "average_confidence": 0.87,
            },
            audit_results={
                "status": "OK",
                "risk_score": 0,
                "matches": [],
                "mismatches": [],
                "missing_items": [],
                "unexpected_items": [],
            },
            output_dir=tmp_dir,
        )

        assert report_path.exists()
        assert report_path.suffix == ".xlsx"
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def test_generate_pdf_report_creates_file() -> None:
    tmp_dir = Path("data/test_output") / f"pdf_{uuid.uuid4().hex}"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    try:
        report_path = generate_pdf_report(
            inspection_id=2,
            image_name="inspection.jpg",
            image_path=None,
            detection_summary={
                "total_objects": 1,
                "class_counts": {"truck": 1},
                "average_confidence": 0.92,
            },
            audit_results={
                "status": "ALERTE",
                "risk_score": 35,
                "matches": [],
                "mismatches": [],
                "missing_items": [],
                "unexpected_items": [],
            },
            output_dir=tmp_dir,
        )

        assert report_path.exists()
        assert report_path.suffix == ".pdf"
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
