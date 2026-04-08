"""Inspection history and reports page."""

from __future__ import annotations

import sys
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.services.db_service import get_inspection_by_id, init_db, list_inspections
from app.utils.config import APP_NAME, ensure_runtime_dirs
from app.utils.ui_helpers import (
    configure_page,
    dataframe_for_display,
    hero,
    render_sidebar,
    status_badge,
)


configure_page(f"{APP_NAME} - Historique")
ensure_runtime_dirs()
init_db()


def main() -> None:
    """Render the inspection history page."""
    render_sidebar()
    hero(
        "Historique & Rapports",
        "Consultez les inspections effectuees, filtrez les dossiers et telechargez les rapports disponibles.",
    )

    filter_col1, filter_col2, filter_col3 = st.columns(3)
    with filter_col1:
        selected_status = st.selectbox("Statut", ["Tous", "OK", "ALERTE", "CRITIQUE", "NON EVALUE"])
    with filter_col2:
        date_from = st.date_input("Date de debut", value=date.today() - timedelta(days=30))
    with filter_col3:
        date_to = st.date_input("Date de fin", value=date.today())

    inspections = list_inspections(status=selected_status, date_from=date_from, date_to=date_to)

    st.markdown("### Tableau de suivi")
    display_df = dataframe_for_display(inspections)
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    st.markdown("### Dossiers d'inspection")
    if not inspections:
        st.info("Aucune inspection ne correspond aux filtres selectionnes.")
        return

    for inspection in inspections:
        with st.expander(
            f"Inspection #{inspection['id']} - {inspection['inspection_time']} - {inspection['image_name']}",
            expanded=False,
        ):
            st.markdown(status_badge(inspection["status"]), unsafe_allow_html=True)
            meta_col1, meta_col2, meta_col3 = st.columns(3)
            with meta_col1:
                st.metric("Objets detectes", inspection["total_objects"])
            with meta_col2:
                st.metric("Score de risque", inspection["risk_score"])
            with meta_col3:
                st.metric("Classes distinctes", len(inspection["detection_summary"].get("class_counts", {})))

            st.markdown("**Resume des detections**")
            summary_df = pd.DataFrame(
                [
                    {"Classe": label, "Quantite": count}
                    for label, count in inspection["detection_summary"].get("class_counts", {}).items()
                ]
            )
            if summary_df.empty:
                st.caption("Aucune detection enregistree.")
            else:
                st.dataframe(summary_df, use_container_width=True, hide_index=True)

            audit_summary = inspection.get("audit_summary")
            if audit_summary:
                st.markdown("**Audit de conformite**")
                st.write(f"Statut: **{audit_summary.get('status', inspection['status'])}**")
                st.write(f"Score de risque: **{audit_summary.get('risk_score', inspection['risk_score'])}**")

            pdf_report_path = inspection.get("pdf_report_path") or inspection.get("report_path")
            excel_report_path = inspection.get("excel_report_path")

            if pdf_report_path and Path(pdf_report_path).exists():
                with Path(pdf_report_path).open("rb") as pdf_stream:
                    st.download_button(
                        label="Telecharger le rapport PDF",
                        data=pdf_stream.read(),
                        file_name=Path(pdf_report_path).name,
                        mime="application/pdf",
                        key=f"pdf_{inspection['id']}",
                    )
            if excel_report_path and Path(excel_report_path).exists():
                with Path(excel_report_path).open("rb") as excel_stream:
                    st.download_button(
                        label="Telecharger le rapport Excel",
                        data=excel_stream.read(),
                        file_name=Path(excel_report_path).name,
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        key=f"excel_{inspection['id']}",
                    )

            full_record = get_inspection_by_id(inspection["id"])
            st.caption(f"Reference interne: {full_record['id'] if full_record else inspection['id']}")


if __name__ == "__main__":
    main()
