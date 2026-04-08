"""Unit tests for report generation."""

from __future__ import annotations

from pathlib import Path

from app.services.report_gen import generate_excel_report, generate_pdf_report


def test_generate_excel_report_creates_file(tmp_path: Path) -> None:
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
        output_dir=tmp_path,
    )

    assert report_path.exists()
    assert report_path.suffix == ".xlsx"


def test_generate_pdf_report_creates_file(tmp_path: Path) -> None:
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
        output_dir=tmp_path,
    )

    assert report_path.exists()
    assert report_path.suffix == ".pdf"
