"""Unit tests for model evaluation helpers."""

from __future__ import annotations

from app.services.model_eval_service import (
    analyze_manifest_compatibility,
    build_inspection_comparison,
    compute_evaluation_metrics,
    normalize_label,
)


def test_normalize_label_maps_common_french_terms() -> None:
    assert normalize_label("camion") == "truck"
    assert normalize_label("telephone") == "cell phone"
    assert normalize_label("bouteille") == "bottle"


def test_analyze_manifest_compatibility_splits_supported_and_unsupported() -> None:
    manifest = {
        "expected_items": [
            {"label": "camion", "expected_quantity": 1},
            {"label": "lait", "expected_quantity": 2},
        ]
    }
    result = analyze_manifest_compatibility(manifest, {"truck", "person"})

    assert result["supported"] == ["camion"]
    assert result["unsupported"] == ["lait"]


def test_compute_evaluation_metrics_aggregates_history() -> None:
    inspections = [
        {
            "status": "CRITIQUE",
            "detection_summary": {
                "total_objects": 0,
                "average_confidence": 0.0,
                "quality_flag": "NO_DETECTION",
            },
        },
        {
            "status": "OK",
            "detection_summary": {
                "total_objects": 2,
                "average_confidence": 0.8,
                "quality_flag": "OK",
            },
        },
    ]
    metrics = compute_evaluation_metrics(
        inspections,
        {"supported": ["truck"], "unsupported": ["milk carton"]},
    )

    assert metrics["total_inspections"] == 2
    assert metrics["average_confidence"] == 0.8
    assert metrics["no_detection_rate"] == 0.5
    assert metrics["critical_rate"] == 0.5
    assert metrics["compatible_manifest_ratio"] == 0.5


def test_build_inspection_comparison_creates_expected_delta() -> None:
    inspection = {
        "detection_summary": {
            "class_counts": {"cell phone": 1, "person": 1},
        }
    }
    manifest = {
        "expected_items": [
            {"label": "telephone", "expected_quantity": 2},
            {"label": "person", "expected_quantity": 1},
        ]
    }

    comparison = build_inspection_comparison(inspection, manifest)

    assert comparison.iloc[0]["Detecte"] == 1
    assert comparison.iloc[0]["Ecart"] == -1
    assert comparison.iloc[1]["Detecte"] == 1
