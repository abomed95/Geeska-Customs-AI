"""Unit tests for customs audit logic."""

from __future__ import annotations

from app.services.audit_service import compare_manifest_to_detection


def test_compare_manifest_to_detection_flags_mismatch_and_unexpected() -> None:
    manifest = {
        "expected_items": [
            {"label": "person", "expected_quantity": 2},
            {"label": "truck", "expected_quantity": 1},
        ]
    }
    detected_summary = {
        "class_counts": {
            "person": 1,
            "truck": 1,
            "car": 2,
        }
    }

    result = compare_manifest_to_detection(manifest, detected_summary)

    assert len(result["matches"]) == 1
    assert len(result["mismatches"]) == 1
    assert len(result["unexpected_items"]) == 1
    assert result["risk_score"] > 0
    assert result["status"] == "ALERTE"


def test_compare_manifest_to_detection_returns_ok_when_fully_matching() -> None:
    manifest = {
        "expected_items": [
            {"label": "box", "expected_quantity": 4},
        ]
    }
    detected_summary = {"class_counts": {"box": 4}}

    result = compare_manifest_to_detection(manifest, detected_summary)

    assert result["matches"][0]["label"] == "box"
    assert result["mismatches"] == []
    assert result["missing_items"] == []
    assert result["unexpected_items"] == []
    assert result["risk_score"] == 0
    assert result["status"] == "OK"
