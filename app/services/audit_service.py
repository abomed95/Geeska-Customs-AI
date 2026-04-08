"""Audit logic for customs manifest reconciliation."""

from __future__ import annotations

from typing import Any


def compare_manifest_to_detection(
    manifest: dict[str, Any],
    detected_summary: dict[str, Any],
) -> dict[str, Any]:
    """Compare declared quantities with detected quantities and compute a risk profile."""
    expected_items = manifest.get("expected_items", [])
    detected_counts = {
        str(label).lower(): int(count)
        for label, count in detected_summary.get("class_counts", {}).items()
    }

    matches: list[dict[str, Any]] = []
    mismatches: list[dict[str, Any]] = []
    missing_items: list[dict[str, Any]] = []
    unexpected_items: list[dict[str, Any]] = []

    risk_score = 0
    matched_labels: set[str] = set()

    for item in expected_items:
        label = str(item.get("label", "")).strip()
        expected_qty = int(item.get("expected_quantity", 0))
        normalized_label = label.lower()
        detected_qty = detected_counts.get(normalized_label, 0)
        difference = detected_qty - expected_qty

        if detected_qty == expected_qty and expected_qty > 0:
            matches.append(
                {
                    "label": label,
                    "expected_quantity": expected_qty,
                    "detected_quantity": detected_qty,
                    "difference": difference,
                }
            )
        elif detected_qty == 0 and expected_qty > 0:
            missing_items.append(
                {
                    "label": label,
                    "expected_quantity": expected_qty,
                    "detected_quantity": 0,
                    "difference": difference,
                }
            )
            risk_score += min(40, 12 + expected_qty * 4)
        else:
            mismatches.append(
                {
                    "label": label,
                    "expected_quantity": expected_qty,
                    "detected_quantity": detected_qty,
                    "difference": difference,
                }
            )
            risk_score += min(30, 8 + abs(difference) * 5)

        matched_labels.add(normalized_label)

    for label, detected_qty in detected_counts.items():
        if label in matched_labels:
            continue
        unexpected_items.append(
            {
                "label": label,
                "expected_quantity": 0,
                "detected_quantity": detected_qty,
                "difference": detected_qty,
            }
        )
        risk_score += min(25, 10 + detected_qty * 3)

    risk_score = min(risk_score, 100)
    status = _status_from_risk(risk_score, missing_items, unexpected_items)

    return {
        "matches": matches,
        "mismatches": mismatches,
        "missing_items": missing_items,
        "unexpected_items": unexpected_items,
        "risk_score": risk_score,
        "status": status,
    }


def _status_from_risk(
    risk_score: int,
    missing_items: list[dict[str, Any]],
    unexpected_items: list[dict[str, Any]],
) -> str:
    """Map a risk score and major discrepancies to a customs status."""
    if risk_score >= 70 or len(missing_items) >= 2:
        return "CRITIQUE"
    if risk_score >= 30 or unexpected_items or missing_items:
        return "ALERTE"
    return "OK"
