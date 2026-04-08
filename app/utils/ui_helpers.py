"""Reusable Streamlit UI helpers."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

from app.utils.config import (
    APP_NAME,
    CRITICAL_COLOR,
    LIGHT_BG,
    PRIMARY_COLOR,
    SECONDARY_COLOR,
    SUCCESS_COLOR,
    WARNING_COLOR,
)


def configure_page(page_title: str) -> None:
    """Apply the shared Streamlit configuration and CSS theme."""
    st.set_page_config(
        page_title=page_title,
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_css()


def inject_css() -> None:
    """Inject a sober institutional theme for the app."""
    st.markdown(
        f"""
        <style>
            :root {{
                --gc-primary: {PRIMARY_COLOR};
                --gc-secondary: {SECONDARY_COLOR};
                --gc-success: {SUCCESS_COLOR};
                --gc-warning: {WARNING_COLOR};
                --gc-critical: {CRITICAL_COLOR};
                --gc-surface: {LIGHT_BG};
                --gc-text: #16202A;
            }}
            .stApp {{
                background:
                    radial-gradient(circle at top right, rgba(241, 226, 190, 0.32), transparent 28%),
                    linear-gradient(180deg, #FFFFFF 0%, #F6F8FB 100%);
                color: var(--gc-text);
            }}
            section[data-testid="stSidebar"] {{
                background: linear-gradient(180deg, #0C3B66 0%, #113E56 100%);
                color: white;
            }}
            section[data-testid="stSidebar"] * {{
                color: white !important;
            }}
            .gc-hero {{
                padding: 1.4rem 1.6rem;
                border-radius: 18px;
                background: linear-gradient(135deg, rgba(12, 59, 102, 0.98), rgba(17, 62, 86, 0.92));
                color: white;
                box-shadow: 0 18px 42px rgba(12, 59, 102, 0.18);
                margin-bottom: 1rem;
            }}
            .gc-card {{
                background: rgba(255, 255, 255, 0.92);
                border: 1px solid rgba(12, 59, 102, 0.08);
                border-radius: 18px;
                padding: 1rem 1.1rem;
                box-shadow: 0 10px 24px rgba(12, 59, 102, 0.07);
            }}
            .gc-kpi {{
                background: white;
                border-radius: 16px;
                padding: 1rem;
                border-left: 5px solid var(--gc-primary);
                box-shadow: 0 8px 20px rgba(12, 59, 102, 0.08);
            }}
            .gc-kpi-label {{
                font-size: 0.86rem;
                color: #536273;
                margin-bottom: 0.35rem;
            }}
            .gc-kpi-value {{
                font-size: 1.8rem;
                font-weight: 700;
                color: var(--gc-primary);
                line-height: 1.1;
            }}
            .gc-badge {{
                display: inline-block;
                padding: 0.25rem 0.65rem;
                border-radius: 999px;
                font-size: 0.82rem;
                font-weight: 600;
                margin-right: 0.4rem;
                margin-bottom: 0.4rem;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar() -> None:
    """Display branding and contextual information in the sidebar."""
    st.sidebar.markdown(f"## {APP_NAME}")
    st.sidebar.caption("Inspection douaniere intelligente")
    st.sidebar.markdown(
        """
        **Positionnement**

        - Controle visuel assiste par IA
        - Audit de conformite manifeste / realite
        - Reporting decisionnel et tracabilite
        """
    )
    st.sidebar.info(
        f"Session active\n\n{datetime.now().strftime('%d/%m/%Y %H:%M')}"
    )


def hero(title: str, subtitle: str) -> None:
    """Render a consistent hero banner."""
    st.markdown(
        f"""
        <div class="gc-hero">
            <h1 style="margin:0; font-size:2rem;">{title}</h1>
            <p style="margin:0.55rem 0 0 0; opacity:0.92;">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi_card(label: str, value: Any) -> None:
    """Render a compact KPI card."""
    st.markdown(
        f"""
        <div class="gc-kpi">
            <div class="gc-kpi-label">{label}</div>
            <div class="gc-kpi-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def status_badge(status: str) -> str:
    """Return HTML for a status badge."""
    colors = {
        "OK": ("#E5F4EC", SUCCESS_COLOR),
        "ALERTE": ("#FFF2D8", WARNING_COLOR),
        "CRITIQUE": ("#FBE5E4", CRITICAL_COLOR),
    }
    bg_color, text_color = colors.get(status, ("#EAF0F6", PRIMARY_COLOR))
    return (
        f'<span class="gc-badge" style="background:{bg_color}; color:{text_color};">'
        f"{status}</span>"
    )


def dataframe_for_display(records: list[dict[str, Any]]) -> pd.DataFrame:
    """Build a dashboard-friendly dataframe from inspection records."""
    if not records:
        return pd.DataFrame(
            columns=["ID", "Date", "Image", "Objets", "Statut", "Risque", "Rapport"]
        )

    return pd.DataFrame(
        [
            {
                "ID": record["id"],
                "Date": record["inspection_time"],
                "Image": Path(record["image_name"]).name if record["image_name"] else "-",
                "Objets": record["total_objects"],
                "Statut": record["status"],
                "Risque": record["risk_score"],
                "Rapport": record["report_path"] or "-",
            }
            for record in records
        ]
    )
