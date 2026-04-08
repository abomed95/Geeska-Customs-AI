"""Live inspection dashboard."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st
from PIL import Image

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.services.audit_service import compare_manifest_to_detection
from app.services.db_service import init_db, save_inspection, update_report_paths
from app.services.detector import CustomDetector
from app.services.report_gen import generate_excel_report, generate_pdf_report
from app.utils.config import APP_NAME, DEFAULT_MODEL_PATH, SAMPLE_MANIFEST_PATH, ensure_runtime_dirs
from app.utils.image_helpers import bgr_to_rgb, save_camera_image, save_uploaded_file
from app.utils.ui_helpers import configure_page, hero, kpi_card, render_sidebar, status_badge


configure_page(f"{APP_NAME} - Dashboard")
ensure_runtime_dirs()
init_db()


@st.cache_resource(show_spinner=False)
def get_detector(model_path: str) -> CustomDetector:
    """Cache detector instance across Streamlit reruns."""
    return CustomDetector(model_path=model_path)


def _load_manifest() -> dict[str, Any] | None:
    if not SAMPLE_MANIFEST_PATH.exists():
        return None
    return json.loads(SAMPLE_MANIFEST_PATH.read_text(encoding="utf-8"))


def _store_analysis(
    image_name: str,
    image_path: str,
    detection_summary: dict[str, Any],
    audit_results: dict[str, Any] | None,
) -> tuple[int, Path, Path]:
    inspection_id = save_inspection(
        image_name=image_name,
        image_path=image_path,
        total_objects=detection_summary.get("total_objects", 0),
        detection_summary=detection_summary,
        audit_summary=audit_results,
        report_path=None,
        excel_report_path=None,
        pdf_report_path=None,
    )
    excel_path = generate_excel_report(
        inspection_id=inspection_id,
        image_name=image_name,
        detection_summary=detection_summary,
        audit_results=audit_results,
    )
    pdf_path = generate_pdf_report(
        inspection_id=inspection_id,
        image_name=image_name,
        image_path=image_path,
        detection_summary=detection_summary,
        audit_results=audit_results,
    )
    update_report_paths(
        inspection_id=inspection_id,
        report_path=str(pdf_path),
        excel_report_path=str(excel_path),
        pdf_report_path=str(pdf_path),
    )
    return inspection_id, excel_path, pdf_path


def main() -> None:
    """Render the live inspection page."""
    render_sidebar()
    hero(
        "Inspection Live",
        "Chargez une image ou prenez une photo pour lancer une analyse visuelle assistee par IA.",
    )

    if "analysis_payload" not in st.session_state:
        st.session_state.analysis_payload = None
    if "latest_reports" not in st.session_state:
        st.session_state.latest_reports = None

    manifest = _load_manifest()

    with st.sidebar:
        st.markdown("### Parametres IA")
        model_path = st.text_input("Modele YOLO", value=DEFAULT_MODEL_PATH)
        run_audit = st.toggle("Activer l'audit douanier", value=manifest is not None)
        if manifest:
            st.caption(f"Manifeste de reference charge: {manifest.get('manifest_id', 'N/A')}")
        elif run_audit:
            st.warning("Le manifeste de demonstration est introuvable.")

    source_tab, manifest_tab = st.tabs(["Image d'inspection", "Manifeste & regles"])

    selected_image = None
    selected_name = ""
    image_path: Path | None = None

    with source_tab:
        upload_col, camera_col = st.columns(2)
        with upload_col:
            uploaded_file = st.file_uploader(
                "Importer une image",
                type=["jpg", "jpeg", "png"],
                accept_multiple_files=False,
            )
            if uploaded_file is not None:
                selected_image = Image.open(uploaded_file)
                selected_name = uploaded_file.name
                image_path = save_uploaded_file(uploaded_file, uploaded_file.name)

        with camera_col:
            camera_file = st.camera_input("Prendre une photo")
            if camera_file is not None and uploaded_file is None:
                selected_image = Image.open(camera_file)
                selected_name = "capture_camera.jpg"
                image_path = save_camera_image(selected_image)

        if selected_image is None:
            st.info("Aucune image selectionnee. Importez un fichier ou utilisez la camera.")

    with manifest_tab:
        if manifest:
            st.json(manifest)
        else:
            st.warning("Aucun manifeste de demonstration disponible dans le projet.")

    action_disabled = selected_image is None
    if st.button("Lancer l'analyse IA", type="primary", disabled=action_disabled):
        try:
            with st.spinner("Analyse en cours..."):
                detector = get_detector(model_path)
                analysis_payload = detector.predict(selected_image)
                audit_results = None
                if run_audit and manifest:
                    audit_results = compare_manifest_to_detection(manifest, analysis_payload["summary"])

                st.session_state.analysis_payload = {
                    "image_name": selected_name,
                    "image_path": str(image_path) if image_path else "",
                    "original_image": selected_image.copy(),
                    "annotated_image": analysis_payload["annotated_image"],
                    "summary": analysis_payload["summary"],
                    "audit_results": audit_results,
                }
        except Exception as exc:
            st.error(f"Analyse impossible: {exc}")

    payload = st.session_state.analysis_payload
    if not payload:
        return

    st.markdown("### Resultat de l'inspection")
    original_col, annotated_col = st.columns(2)
    with original_col:
        st.markdown("**Image originale**")
        st.image(payload["original_image"], use_container_width=True)
    with annotated_col:
        st.markdown("**Image annotee**")
        st.image(bgr_to_rgb(payload["annotated_image"]), use_container_width=True)

    summary = payload["summary"]
    audit_results = payload["audit_results"]

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        kpi_card("Objets detectes", summary["total_objects"])
    with kpi2:
        kpi_card("Classes detectees", len(summary["class_counts"]))
    with kpi3:
        kpi_card("Confiance moyenne", f"{summary['average_confidence']:.2f}")
    with kpi4:
        kpi_card("Statut audit", (audit_results or {}).get("status", "NON EVALUE"))

    classes_df = pd.DataFrame(
        [
            {"Classe": label, "Quantite": count}
            for label, count in summary["class_counts"].items()
        ]
    )
    detection_df = pd.DataFrame(summary["detections"])

    left_col, right_col = st.columns([0.9, 1.1])
    with left_col:
        st.markdown("### Resume par classe")
        if classes_df.empty:
            st.info("Aucun objet detecte sur l'image.")
        else:
            st.dataframe(classes_df, use_container_width=True, hide_index=True)
    with right_col:
        st.markdown("### Details des detections")
        if detection_df.empty:
            st.info("Aucun detail disponible.")
        else:
            st.dataframe(detection_df, use_container_width=True, hide_index=True)

    if audit_results:
        st.markdown("### Audit douanier")
        st.markdown(status_badge(audit_results["status"]), unsafe_allow_html=True)
        st.write(f"Score de risque: **{audit_results['risk_score']} / 100**")

        audit_columns = st.columns(4)
        audit_map = {
            "Concordances": audit_results["matches"],
            "Ecarts": audit_results["mismatches"],
            "Manquants": audit_results["missing_items"],
            "Inattendus": audit_results["unexpected_items"],
        }
        for column, (label, values) in zip(audit_columns, audit_map.items()):
            with column:
                kpi_card(label, len(values))

        for title, rows in audit_map.items():
            st.markdown(f"**{title}**")
            if rows:
                st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
            else:
                st.caption("Aucun element.")

    if st.button("Valider l'inspection"):
        try:
            with st.spinner("Generation des rapports et enregistrement..."):
                inspection_id, excel_path, pdf_path = _store_analysis(
                    image_name=payload["image_name"],
                    image_path=payload["image_path"],
                    detection_summary=summary,
                    audit_results=audit_results,
                )
                st.session_state.latest_reports = {
                    "inspection_id": inspection_id,
                    "excel_path": excel_path,
                    "pdf_path": pdf_path,
                }
            st.success(f"Inspection {inspection_id} enregistree avec succes.")
        except Exception as exc:
            st.error(f"Impossible d'enregistrer l'inspection: {exc}")

    if st.session_state.latest_reports:
        report_info = st.session_state.latest_reports
        st.markdown("### Rapports generes")
        excel_path = Path(report_info["excel_path"])
        pdf_path = Path(report_info["pdf_path"])
        download_col1, download_col2 = st.columns(2)
        with download_col1:
            with excel_path.open("rb") as excel_stream:
                st.download_button(
                    label="Telecharger le rapport Excel",
                    data=excel_stream.read(),
                    file_name=excel_path.name,
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
        with download_col2:
            with pdf_path.open("rb") as pdf_stream:
                st.download_button(
                    label="Telecharger le rapport PDF",
                    data=pdf_stream.read(),
                    file_name=pdf_path.name,
                    mime="application/pdf",
                )


if __name__ == "__main__":
    main()
