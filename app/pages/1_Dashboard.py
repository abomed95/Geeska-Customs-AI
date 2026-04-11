"""Live inspection dashboard."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.services.audit_service import compare_manifest_to_detection
from app.services.db_service import init_db, save_inspection, update_report_paths
from app.services.detector import CustomDetector
from app.services.model_eval_service import (
    analyze_manifest_compatibility,
    build_manifest_table,
    load_manifest_data,
)
from app.services.report_gen import generate_excel_report, generate_pdf_report
from app.utils.config import (
    APP_NAME,
    DEFAULT_MODEL_PATH,
    SAMPLE_MANIFEST_PATH,
    ensure_runtime_dirs,
    resolve_model_path,
)
from app.utils.image_helpers import (
    bgr_to_rgb,
    load_uploaded_image,
    save_camera_image,
    save_uploaded_file,
)
from app.utils.ui_helpers import (
    card_block,
    configure_page,
    hero,
    info_chip,
    kpi_card,
    render_sidebar,
    section_header,
    status_badge,
)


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

def _render_manifest_panel(
    manifest: dict[str, Any] | None,
    compatibility: dict[str, list[str]],
) -> None:
    """Render a stable manifest preview without relying on heavy JSON widgets."""
    section_header("Manifeste & regles", "Base documentaire de comparaison")
    if not manifest:
        st.warning("Aucun manifeste de demonstration disponible dans le projet.")
        return

    top_level_rows = [
        {"Champ": "Reference", "Valeur": manifest.get("manifest_id", "-")},
        {"Champ": "Operateur", "Valeur": manifest.get("operator", "-")},
        {"Champ": "Origine", "Valeur": manifest.get("origin", "-")},
        {"Champ": "Destination", "Valeur": manifest.get("destination", "-")},
    ]
    st.dataframe(pd.DataFrame(top_level_rows), use_container_width=True, hide_index=True)

    manifest_table = build_manifest_table(manifest)
    if not manifest_table.empty:
        st.markdown("**Articles declares**")
        st.dataframe(manifest_table, use_container_width=True, hide_index=True)
    else:
        st.info("Le manifeste ne contient aucun article declare.")

    if compatibility["unsupported"]:
        st.warning(
            "Articles non pris en charge par le modele YOLO generique: "
            + ", ".join(compatibility["unsupported"])
        )
    if compatibility["supported"]:
        st.caption(
            "Articles compatibles avec le modele actuel: "
            + ", ".join(compatibility["supported"])
        )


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
        "Capturez une preuve visuelle, comparez la realite au manifeste et produisez un dossier d'inspection traceable.",
    )
    st.markdown(
        """
        <div class="gc-shell">
        """,
        unsafe_allow_html=True,
    )

    if "analysis_payload" not in st.session_state:
        st.session_state.analysis_payload = None
    if "latest_reports" not in st.session_state:
        st.session_state.latest_reports = None
    manifest = _load_manifest()

    with st.sidebar:
        st.markdown("### Parametres IA")
        model_path = st.text_input("Modele YOLO", value=DEFAULT_MODEL_PATH)
        resolved_model_path = resolve_model_path(model_path)
        confidence_threshold = st.slider(
            "Seuil de confiance",
            min_value=0.10,
            max_value=0.90,
            value=0.40,
            step=0.05,
            help="Les detections sous ce seuil sont ignorees dans le resume et l'audit.",
        )
        iou_threshold = st.slider(
            "Seuil IoU",
            min_value=0.10,
            max_value=0.90,
            value=0.45,
            step=0.05,
        )
        run_audit = st.toggle("Activer l'audit douanier", value=manifest is not None)
        if manifest:
            st.caption(f"Manifeste de reference charge: {manifest.get('manifest_id', 'N/A')}")
        elif run_audit:
            st.warning("Le manifeste de demonstration est introuvable.")
        st.caption(
            "Le modele YOLO par defaut est generique. Pour des marchandises douanieres "
            "specifiques, un modele entraine metier sera necessaire."
        )
        st.caption(f"Modele resolu: {resolved_model_path}")

    detector = get_detector(model_path)
    supported_labels = {label.lower() for label in detector.get_supported_classes()}

    selected_image = None
    selected_name = ""
    image_path: Path | None = None
    source_mode = st.radio(
        "Source de l'image",
        options=["Fichier image", "Camera"],
        horizontal=True,
        key="image_source_mode",
    )

    input_col, manifest_col = st.columns([1.1, 0.9])
    with input_col:
        section_header("Acquisition de la preuve", "Image terrain ou capture camera")
        card_block(
            "Source d'image",
            "Chargez une image JPG/PNG ou utilisez la camera pour lancer une inspection visuelle.",
        )
        if source_mode == "Fichier image":
            uploaded_file = st.file_uploader(
                "Importer une image",
                type=["jpg", "jpeg", "png"],
                accept_multiple_files=False,
                key="inspection_upload",
            )
            if uploaded_file is not None:
                try:
                    selected_image = load_uploaded_image(uploaded_file)
                    selected_name = uploaded_file.name
                    image_path = save_uploaded_file(uploaded_file, uploaded_file.name)
                except ValueError as exc:
                    st.error(f"Image invalide: {exc}")
        else:
            camera_file = st.camera_input("Prendre une photo", key="inspection_camera")
            if camera_file is not None:
                try:
                    selected_image = load_uploaded_image(camera_file)
                    selected_name = "capture_camera.jpg"
                    image_path = save_camera_image(selected_image)
                except ValueError as exc:
                    st.error(f"Capture invalide: {exc}")

        if selected_image is None:
            st.info("Aucune image selectionnee. Importez un fichier ou utilisez la camera.")
        else:
            st.markdown(
                info_chip(f"Source: {source_mode}") + info_chip(f"Image: {selected_name}"),
                unsafe_allow_html=True,
            )

    with manifest_col:
        section_header("Configuration de reference", "Manifeste charge et compatibilite modele")
        uploaded_manifest = st.file_uploader(
            "Importer un manifeste CSV ou JSON",
            type=["csv", "json"],
            accept_multiple_files=False,
            key="manifest_upload",
        )
        manifest_error = None
        manifest = None
        try:
            manifest = (
                load_manifest_data(uploaded_manifest, SAMPLE_MANIFEST_PATH)
                if uploaded_manifest is not None
                else _load_manifest()
            )
        except Exception as exc:
            manifest_error = str(exc)

        compatibility = analyze_manifest_compatibility(manifest, supported_labels)
        if manifest_error:
            st.error(f"Manifeste invalide: {manifest_error}")
        _render_manifest_panel(manifest, compatibility)

    section_header("Execution de l'inspection", "Pipeline IA, audit et reporting")
    action_col, note_col = st.columns([0.35, 0.65])
    with action_col:
        action_disabled = selected_image is None
        launch_analysis = st.button("Lancer l'analyse IA", type="primary", disabled=action_disabled)
    with note_col:
        card_block(
            "Lecture operationnelle",
            "Le moteur analyse l'image, filtre les detections faibles et suspend l'audit si la fiabilite n'est pas suffisante.",
        )

    if launch_analysis:
        try:
            with st.spinner("Analyse en cours..."):
                analysis_payload = detector.predict(
                    selected_image,
                    confidence_threshold=confidence_threshold,
                    iou_threshold=iou_threshold,
                )
                audit_results = None
                if (
                    run_audit
                    and manifest
                    and compatibility["supported"]
                    and analysis_payload["summary"].get("quality_flag") != "LOW_CONFIDENCE_ONLY"
                    and analysis_payload["summary"].get("quality_flag") != "NO_DETECTION"
                ):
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
        st.markdown("</div>", unsafe_allow_html=True)
        return

    section_header("Resultat de l'inspection", "Preuve visuelle et synthese executive")
    original_col, annotated_col = st.columns(2)
    with original_col:
        st.markdown('<div class="gc-image-frame">', unsafe_allow_html=True)
        st.markdown("**Image originale**")
        st.image(payload["original_image"], use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
    with annotated_col:
        st.markdown('<div class="gc-image-frame">', unsafe_allow_html=True)
        st.markdown("**Image annotee**")
        st.image(bgr_to_rgb(payload["annotated_image"]), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    summary = payload["summary"]
    audit_results = payload["audit_results"]

    if summary.get("quality_flag") == "LOW_CONFIDENCE_ONLY":
        st.warning(
            "Aucune detection fiable n'a ete retenue. Le modele a produit uniquement "
            "des predictions sous le seuil de confiance choisi."
        )
        if audit_results is None:
            st.info(
                "L'audit automatique a ete suspendu pour cette image, car l'IA n'est pas assez fiable "
                "sur ce resultat. Une revue humaine ou un modele metier est recommandee."
            )
    elif summary.get("quality_flag") == "REVIEW_REQUIRED":
        st.warning(
            "Les detections retenues restent peu fiables. Une verification humaine est recommandee."
        )
    elif summary.get("quality_flag") == "NO_DETECTION":
        st.info("Aucun objet n'a ete detecte avec le seuil actuel.")
        if run_audit and manifest:
            if compatibility["unsupported"] and not compatibility["supported"]:
                st.info(
                    "L'audit automatique est suspendu: le manifeste courant contient des articles "
                    "que le modele YOLO generique ne sait pas reconnaitre."
                )
            else:
                st.info(
                    "L'audit automatique est suspendu tant qu'aucune detection fiable n'est obtenue."
                )

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        kpi_card("Objets detectes", summary["total_objects"])
    with kpi2:
        kpi_card("Classes detectees", len(summary["class_counts"]))
    with kpi3:
        kpi_card("Confiance moyenne", f"{summary['average_confidence']:.2f}")
    with kpi4:
        kpi_card("Statut audit", (audit_results or {}).get("status", "NON EVALUE"))

    status_row = [
        info_chip(f"Qualite: {summary.get('quality_flag', 'N/A')}"),
        info_chip(f"Seuil confiance: {summary.get('confidence_threshold', confidence_threshold):.2f}"),
        info_chip(f"Audit: {'active' if audit_results else 'suspendu / non evalue'}"),
    ]
    st.markdown("".join(status_row), unsafe_allow_html=True)

    classes_df = pd.DataFrame(
        [
            {"Classe": label, "Quantite": count}
            for label, count in summary["class_counts"].items()
        ]
    )
    detection_df = pd.DataFrame(summary["detections"])

    left_col, right_col = st.columns([0.9, 1.1])
    with left_col:
        section_header("Resume par classe")
        if classes_df.empty:
            st.info("Aucun objet detecte sur l'image.")
        else:
            st.dataframe(classes_df, use_container_width=True, hide_index=True)
    with right_col:
        section_header("Details des detections")
        if detection_df.empty:
            st.info("Aucun detail disponible.")
        else:
            st.dataframe(detection_df, use_container_width=True, hide_index=True)

    filtered_out = summary.get("filtered_out_detections", [])
    if filtered_out:
        with st.expander("Detections ignorees car confiance insuffisante", expanded=False):
            st.dataframe(pd.DataFrame(filtered_out), use_container_width=True, hide_index=True)

    if audit_results:
        section_header("Audit douanier", "Comparaison manifeste / realite detectee")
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

    section_header("Cloture & rapports", "Validation du dossier et export")
    if st.button("Valider l'inspection et generer les rapports"):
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
        section_header("Rapports generes", "Exports exploitables pour revue et supervision")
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
    st.markdown("</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
