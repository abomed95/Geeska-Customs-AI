"""Professional model evaluation page."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.services.db_service import init_db, list_inspections
from app.services.detector import CustomDetector
from app.services.model_eval_service import (
    analyze_manifest_compatibility,
    build_inspection_comparison,
    build_manifest_table,
    build_recommendations,
    compute_evaluation_metrics,
    load_manifest_data,
)
from app.utils.config import APP_NAME, DEFAULT_MODEL_PATH, SAMPLE_MANIFEST_PATH, ensure_runtime_dirs
from app.utils.ui_helpers import configure_page, hero, kpi_card, render_sidebar, status_badge


configure_page(f"{APP_NAME} - Evaluation")
ensure_runtime_dirs()
init_db()


@st.cache_resource(show_spinner=False)
def get_detector(model_path: str) -> CustomDetector:
    """Cache detector instance across reruns."""
    return CustomDetector(model_path=model_path)


def main() -> None:
    """Render an executive model evaluation dashboard."""
    render_sidebar()
    hero(
        "Evaluation du modele",
        "Lecture executive de la fiabilite du moteur IA, de la compatibilite manifeste/modele et des recommandations de deploiement.",
    )

    with st.sidebar:
        st.markdown("### Evaluation")
        model_path = st.text_input("Modele evalue", value=DEFAULT_MODEL_PATH, key="evaluation_model_path")
        uploaded_manifest = st.file_uploader(
            "Manifeste de reference",
            type=["csv", "json"],
            accept_multiple_files=False,
            key="evaluation_manifest_upload",
        )

    detector = get_detector(model_path)
    supported_labels = {label.lower() for label in detector.get_supported_classes()}

    manifest_error = None
    manifest = None
    try:
        manifest = load_manifest_data(uploaded_manifest, SAMPLE_MANIFEST_PATH)
    except Exception as exc:
        manifest_error = str(exc)

    inspections = list_inspections()
    compatibility = analyze_manifest_compatibility(manifest, supported_labels)
    metrics = compute_evaluation_metrics(inspections, compatibility)
    latest_inspection = metrics["latest_inspection"]
    recommendations = build_recommendations(metrics, compatibility)

    if manifest_error:
        st.error(f"Erreur manifeste: {manifest_error}")

    top_col1, top_col2, top_col3, top_col4 = st.columns(4)
    with top_col1:
        kpi_card("Inspections evaluees", metrics["total_inspections"])
    with top_col2:
        kpi_card("Confiance moyenne utile", f"{metrics['average_confidence']:.2f}")
    with top_col3:
        kpi_card("Taux sans detection", f"{metrics['no_detection_rate'] * 100:.0f}%")
    with top_col4:
        kpi_card("Compatibilite manifeste", f"{metrics['compatible_manifest_ratio'] * 100:.0f}%")

    synth_col, advice_col = st.columns([1.2, 0.8])
    with synth_col:
        st.markdown("### Synthese executive")
        synthesis_rows = [
            {
                "Axe": "Modele",
                "Lecture": "Generique" if compatibility["unsupported"] else "Compatible avec le scope courant",
            },
            {
                "Axe": "Aptitude terrain",
                "Lecture": "A confirmer" if metrics["no_detection_rate"] > 0.0 else "Demonstration acceptable",
            },
            {
                "Axe": "Utilisation decisionnelle",
                "Lecture": "Assistance a l'agent" if metrics["critical_rate"] > 0.0 else "Observation assistive",
            },
            {
                "Axe": "Besoin prioritaire",
                "Lecture": "Dataset metier et modele entraine localement",
            },
        ]
        st.dataframe(pd.DataFrame(synthesis_rows), use_container_width=True, hide_index=True)

    with advice_col:
        st.markdown("### Recommandations metier")
        for recommendation in recommendations:
            st.markdown(f"- {recommendation}")

    manifest_col, support_col = st.columns(2)
    with manifest_col:
        st.markdown("### Manifeste de reference")
        manifest_df = build_manifest_table(manifest)
        if manifest_df.empty:
            st.info("Aucun manifeste disponible pour l'evaluation.")
        else:
            st.dataframe(manifest_df, use_container_width=True, hide_index=True)

    with support_col:
        st.markdown("### Couverture du modele")
        support_df = pd.DataFrame(
            [
                {"Categorie": "Articles compatibles", "Valeur": len(compatibility["supported"])},
                {"Categorie": "Articles non compatibles", "Valeur": len(compatibility["unsupported"])},
                {"Categorie": "Classes connues du modele", "Valeur": len(supported_labels)},
            ]
        )
        st.dataframe(support_df, use_container_width=True, hide_index=True)
        if compatibility["unsupported"]:
            st.warning(
                "Le modele actuel ne couvre pas integralement le manifeste. "
                + ", ".join(compatibility["unsupported"])
            )
        else:
            st.success("Le manifeste courant est coherent avec les classes supportees par le modele.")

    st.markdown("### Evaluation par inspection")
    if not inspections:
        st.info("Aucune inspection n'est encore disponible dans l'historique.")
        return

    inspection_options = {
        f"#{inspection['id']} - {inspection['inspection_time']} - {inspection['image_name']}": inspection
        for inspection in inspections
    }
    selected_label = st.selectbox("Inspection a analyser", list(inspection_options.keys()))
    selected_inspection = inspection_options[selected_label]

    inspection_col, comparison_col = st.columns([0.9, 1.1])
    with inspection_col:
        st.markdown("### Dossier selectionne")
        st.markdown(status_badge(selected_inspection["status"]), unsafe_allow_html=True)
        st.metric("Score de risque", selected_inspection["risk_score"])
        st.metric("Objets detectes", selected_inspection["total_objects"])
        st.metric(
            "Confiance moyenne",
            f"{selected_inspection['detection_summary'].get('average_confidence', 0.0):.2f}",
        )
        image_path = selected_inspection.get("image_path")
        if image_path and Path(image_path).exists():
            st.image(str(image_path), caption="Image source de l'inspection", use_container_width=True)
        else:
            st.info("Image source non disponible localement.")

    with comparison_col:
        st.markdown("### Comparaison manifeste / resultat")
        comparison_df = build_inspection_comparison(selected_inspection, manifest)
        if comparison_df.empty:
            st.info("Impossible de comparer cette inspection sans manifeste actif.")
        else:
            st.dataframe(comparison_df, use_container_width=True, hide_index=True)

        summary = selected_inspection["detection_summary"]
        summary_rows = [
            {"Indicateur": "Quality flag", "Valeur": summary.get("quality_flag", "N/A")},
            {"Indicateur": "Seuil de confiance", "Valeur": summary.get("confidence_threshold", "N/A")},
            {"Indicateur": "Classes detectees", "Valeur": len(summary.get("class_counts", {}))},
            {"Indicateur": "Detections filtrees", "Valeur": len(summary.get("filtered_out_detections", []))},
        ]
        st.markdown("**Lecture technique**")
        st.dataframe(pd.DataFrame(summary_rows), use_container_width=True, hide_index=True)

    st.markdown("### Conclusion de deploiement")
    if metrics["compatible_manifest_ratio"] < 0.5:
        st.error(
            "Le prototype est convaincant comme demonstrateur produit, mais le modele doit etre specialise avant tout usage metier douanier."
        )
    elif metrics["no_detection_rate"] > 0.3:
        st.warning(
            "Le modele peut illustrer le workflow, mais la robustesse terrain reste insuffisante. Un protocole de prise de vue et un re-entrainement sont recommandes."
        )
    else:
        st.success(
            "Le prototype est coherent pour une phase pilote de demonstration, sous supervision humaine."
        )


if __name__ == "__main__":
    main()
