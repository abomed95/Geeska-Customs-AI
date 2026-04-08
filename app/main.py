"""Streamlit entry point for Geeska Customs AI."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.services.db_service import init_db, list_inspections
from app.utils.config import APP_NAME, PAGE_TITLE, SAMPLE_MANIFEST_PATH, ensure_runtime_dirs
from app.utils.ui_helpers import configure_page, hero, kpi_card, render_sidebar


configure_page(APP_NAME)
ensure_runtime_dirs()
init_db()


def main() -> None:
    """Render the home page with product positioning and KPIs."""
    render_sidebar()
    hero(
        PAGE_TITLE,
        "Plateforme de demonstration pour l'inspection des marchandises, "
        "l'audit de conformite et la generation de rapports douaniers.",
    )

    inspections = list_inspections()
    total_inspections = len(inspections)
    critical_cases = sum(1 for item in inspections if item["status"] == "CRITIQUE")
    total_objects = sum(item["total_objects"] for item in inspections)

    col1, col2, col3 = st.columns(3)
    with col1:
        kpi_card("Inspections historisees", total_inspections)
    with col2:
        kpi_card("Objets detectes", total_objects)
    with col3:
        kpi_card("Cas critiques", critical_cases)

    st.markdown("### Modules disponibles")
    left_col, right_col = st.columns([1.15, 0.85])

    with left_col:
        st.markdown(
            """
            <div class="gc-card">
                <h3 style="margin-top:0;">Inspection Live</h3>
                <p>
                    Capture ou chargez une image, lancez l'analyse IA, obtenez un resume de detection,
                    comparez le resultat a un manifeste de reference et validez l'inspection.
                </p>
                <p>
                    Acces via la page <strong>Dashboard</strong> dans le menu Streamlit.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right_col:
        st.markdown(
            """
            <div class="gc-card">
                <h3 style="margin-top:0;">Historique & Rapports</h3>
                <p>
                    Consultez l'ensemble des inspections, appliquez des filtres et telechargez
                    les rapports PDF ou Excel deja generes.
                </p>
                <p>
                    Acces via la page <strong>Historique</strong>.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### Reference de demonstration")
    manifest_exists = "Disponible" if SAMPLE_MANIFEST_PATH.exists() else "Absent"
    st.info(
        "Le manifeste de demonstration permet d'activer l'audit douanier des la premiere inspection. "
        f"Etat du fichier de reference: {manifest_exists}."
    )

    st.markdown("### Orientation architecture")
    st.write(
        "Les services de detection, audit, reporting et persistance sont separes de l'interface "
        "afin de faciliter une migration future vers FastAPI, applications mobiles ou services batch."
    )


if __name__ == "__main__":
    main()
