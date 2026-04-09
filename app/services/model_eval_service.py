"""Evaluation helpers for model readiness and inspection quality."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


def normalize_label(label: str) -> str:
    """Normalize common French labels to YOLO/COCO-friendly names."""
    aliases = {
        "camion": "truck",
        "personne": "person",
        "telephone": "cell phone",
        "portable": "cell phone",
        "bouteille": "bottle",
        "boite": "box",
        "boîte": "box",
        "carton": "box",
    }
    cleaned = str(label).strip().lower()
    return aliases.get(cleaned, cleaned)


def load_manifest_data(
    uploaded_manifest: Any | None,
    fallback_path: Path | None,
) -> dict[str, Any] | None:
    """Load a manifest from uploaded CSV/JSON or a fallback file path."""
    if uploaded_manifest is not None:
        suffix = Path(uploaded_manifest.name).suffix.lower()
        if suffix == ".json":
            return json.loads(uploaded_manifest.getvalue().decode("utf-8"))
        if suffix == ".csv":
            dataframe = pd.read_csv(uploaded_manifest)
            required_columns = {"label", "expected_quantity"}
            missing_columns = required_columns.difference(dataframe.columns)
            if missing_columns:
                raise ValueError(
                    "Le CSV manifeste doit contenir les colonnes 'label' et 'expected_quantity'."
                )
            return {
                "manifest_id": f"IMPORT-{Path(uploaded_manifest.name).stem}",
                "operator": "Import utilisateur",
                "origin": "Non renseignee",
                "destination": "Non renseignee",
                "expected_items": [
                    {
                        "label": str(row["label"]),
                        "expected_quantity": int(row["expected_quantity"]),
                    }
                    for _, row in dataframe.iterrows()
                ],
            }

        raise ValueError("Format de manifeste non supporte. Utilisez un fichier CSV ou JSON.")

    if fallback_path and fallback_path.exists():
        return json.loads(fallback_path.read_text(encoding="utf-8"))
    return None


def analyze_manifest_compatibility(
    manifest: dict[str, Any] | None,
    supported_labels: set[str],
) -> dict[str, list[str]]:
    """Classify manifest labels as supported or unsupported by the active model."""
    if not manifest:
        return {"supported": [], "unsupported": []}

    supported: list[str] = []
    unsupported: list[str] = []
    for item in manifest.get("expected_items", []):
        original_label = str(item.get("label", ""))
        normalized_label = normalize_label(original_label)
        if normalized_label in supported_labels:
            supported.append(original_label)
        else:
            unsupported.append(original_label)
    return {"supported": supported, "unsupported": unsupported}


def build_manifest_table(manifest: dict[str, Any] | None) -> pd.DataFrame:
    """Create a display dataframe from the active manifest."""
    if not manifest:
        return pd.DataFrame(columns=["Article", "Etiquette IA", "Quantite attendue"])

    return pd.DataFrame(
        [
            {
                "Article": item.get("label", "-"),
                "Etiquette IA": normalize_label(item.get("label", "-")),
                "Quantite attendue": item.get("expected_quantity", 0),
            }
            for item in manifest.get("expected_items", [])
        ]
    )


def compute_evaluation_metrics(
    inspections: list[dict[str, Any]],
    compatibility: dict[str, list[str]],
) -> dict[str, Any]:
    """Aggregate inspection history into executive evaluation metrics."""
    total_inspections = len(inspections)
    if total_inspections == 0:
        return {
            "total_inspections": 0,
            "average_confidence": 0.0,
            "no_detection_rate": 0.0,
            "review_required_rate": 0.0,
            "critical_rate": 0.0,
            "compatible_manifest_ratio": 0.0,
            "latest_inspection": None,
        }

    summaries = [inspection.get("detection_summary", {}) for inspection in inspections]
    quality_flags = [summary.get("quality_flag", "UNKNOWN") for summary in summaries]
    confidence_values = [
        float(summary.get("average_confidence", 0.0))
        for summary in summaries
        if summary.get("total_objects", 0) > 0
    ]

    average_confidence = (
        round(sum(confidence_values) / len(confidence_values), 4)
        if confidence_values
        else 0.0
    )
    no_detection_rate = round(
        sum(1 for flag in quality_flags if flag == "NO_DETECTION") / total_inspections,
        4,
    )
    review_required_rate = round(
        sum(1 for flag in quality_flags if flag in {"LOW_CONFIDENCE_ONLY", "REVIEW_REQUIRED"}) / total_inspections,
        4,
    )
    critical_rate = round(
        sum(1 for inspection in inspections if inspection.get("status") == "CRITIQUE") / total_inspections,
        4,
    )

    supported_count = len(compatibility.get("supported", []))
    unsupported_count = len(compatibility.get("unsupported", []))
    total_manifest_labels = supported_count + unsupported_count
    compatible_manifest_ratio = (
        round(supported_count / total_manifest_labels, 4) if total_manifest_labels else 0.0
    )

    return {
        "total_inspections": total_inspections,
        "average_confidence": average_confidence,
        "no_detection_rate": no_detection_rate,
        "review_required_rate": review_required_rate,
        "critical_rate": critical_rate,
        "compatible_manifest_ratio": compatible_manifest_ratio,
        "latest_inspection": inspections[0],
    }


def build_inspection_comparison(
    inspection: dict[str, Any] | None,
    manifest: dict[str, Any] | None,
) -> pd.DataFrame:
    """Compare one inspection summary with the current manifest."""
    if not inspection or not manifest:
        return pd.DataFrame(columns=["Article", "Attendu", "Detecte", "Ecart"])

    class_counts = inspection.get("detection_summary", {}).get("class_counts", {})
    rows: list[dict[str, Any]] = []
    for item in manifest.get("expected_items", []):
        normalized_label = normalize_label(item.get("label", ""))
        expected_quantity = int(item.get("expected_quantity", 0))
        detected_quantity = int(class_counts.get(normalized_label, class_counts.get(item.get("label", ""), 0)))
        rows.append(
            {
                "Article": item.get("label", "-"),
                "Attendu": expected_quantity,
                "Detecte": detected_quantity,
                "Ecart": detected_quantity - expected_quantity,
            }
        )
    return pd.DataFrame(rows)


def build_recommendations(
    metrics: dict[str, Any],
    compatibility: dict[str, list[str]],
) -> list[str]:
    """Generate business-facing recommendations from evaluation metrics."""
    recommendations: list[str] = []

    if compatibility.get("unsupported"):
        recommendations.append(
            "Aligner le manifeste avec les classes reconnues par le modele actuel ou entrainer un modele metier sur les marchandises cibles."
        )
    if metrics.get("no_detection_rate", 0.0) >= 0.4:
        recommendations.append(
            "Standardiser la prise de vue terrain: distance plus stable, meilleur eclairage et cadrage plus frontal des marchandises."
        )
    if metrics.get("review_required_rate", 0.0) >= 0.3:
        recommendations.append(
            "Monter le seuil de confiance pour l'exploitation operationnelle et maintenir une validation humaine sur les cas faibles."
        )
    if metrics.get("critical_rate", 0.0) >= 0.5:
        recommendations.append(
            "Ne pas utiliser le score de risque comme decision automatique tant que la couverture metier du modele reste insuffisante."
        )
    if not recommendations:
        recommendations.append(
            "La configuration actuelle est exploitable pour une demonstration pilote. La prochaine etape consiste a elargir le jeu d'images de validation."
        )

    recommendations.append(
        "Construire un dataset local Djibouti avec classes douanieres reelles: colis, carton, palette, bidon, telephone, sac, conteneur, boites."
    )
    return recommendations
