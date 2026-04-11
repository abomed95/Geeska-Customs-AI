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
                --gc-accent: #D7B56D;
                --gc-ink-soft: #5F7082;
                --gc-border: rgba(12, 59, 102, 0.10);
                --gc-text: #16202A;
            }}
            .block-container {{
                padding-top: 1.3rem;
                padding-bottom: 2rem;
            }}
            .stApp {{
                background:
                    radial-gradient(circle at top right, rgba(215, 181, 109, 0.24), transparent 26%),
                    radial-gradient(circle at top left, rgba(12, 59, 102, 0.05), transparent 22%),
                    linear-gradient(180deg, #FAFBFD 0%, #F3F6FA 100%);
                color: var(--gc-text);
            }}
            section[data-testid="stSidebar"] {{
                background:
                    linear-gradient(180deg, rgba(9, 44, 79, 0.98) 0%, rgba(14, 58, 92, 0.98) 58%, rgba(18, 72, 88, 0.98) 100%);
                color: white;
            }}
            section[data-testid="stSidebar"] * {{
                color: white !important;
            }}
            [data-testid="stSidebarNav"] {{
                padding-top: 0.5rem;
            }}
            [data-testid="stSidebarNav"] a {{
                border-radius: 12px;
                margin-bottom: 0.2rem;
                transition: all 0.18s ease;
            }}
            [data-testid="stSidebarNav"] a:hover {{
                background: rgba(255, 255, 255, 0.12);
            }}
            .gc-hero {{
                position: relative;
                overflow: hidden;
                padding: 1.55rem 1.7rem;
                border-radius: 24px;
                background:
                    radial-gradient(circle at 85% 20%, rgba(215, 181, 109, 0.22), transparent 20%),
                    linear-gradient(135deg, rgba(12, 59, 102, 0.99), rgba(16, 78, 92, 0.94));
                color: white;
                box-shadow: 0 22px 54px rgba(12, 59, 102, 0.18);
                margin-bottom: 1.1rem;
                border: 1px solid rgba(255, 255, 255, 0.08);
            }}
            .gc-hero::after {{
                content: "";
                position: absolute;
                inset: auto -10% -45% 40%;
                height: 140px;
                background: linear-gradient(90deg, rgba(255,255,255,0.00), rgba(255,255,255,0.08));
                transform: rotate(-8deg);
            }}
            .gc-card {{
                background: rgba(255, 255, 255, 0.95);
                border: 1px solid var(--gc-border);
                border-radius: 20px;
                padding: 1.15rem 1.2rem;
                box-shadow: 0 16px 32px rgba(12, 59, 102, 0.07);
                backdrop-filter: blur(10px);
            }}
            .gc-card-title {{
                margin: 0 0 0.35rem 0;
                font-size: 1rem;
                font-weight: 700;
                color: var(--gc-primary);
            }}
            .gc-card-subtitle {{
                margin: 0;
                color: var(--gc-ink-soft);
                font-size: 0.92rem;
                line-height: 1.55;
            }}
            .gc-section-header {{
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 1rem;
                margin: 0.45rem 0 0.75rem 0;
            }}
            .gc-section-title {{
                margin: 0;
                font-size: 1.08rem;
                font-weight: 700;
                color: var(--gc-primary);
            }}
            .gc-section-note {{
                color: var(--gc-ink-soft);
                font-size: 0.88rem;
                white-space: nowrap;
            }}
            .gc-shell {{
                background: rgba(255,255,255,0.62);
                border: 1px solid rgba(255,255,255,0.75);
                border-radius: 26px;
                padding: 1rem;
                box-shadow: 0 24px 48px rgba(12, 59, 102, 0.08);
            }}
            .gc-kpi {{
                background:
                    linear-gradient(180deg, rgba(255,255,255,0.98), rgba(247,250,253,0.98));
                border-radius: 18px;
                padding: 1rem 1rem 0.95rem 1rem;
                border: 1px solid var(--gc-border);
                box-shadow: 0 12px 26px rgba(12, 59, 102, 0.08);
                position: relative;
                overflow: hidden;
            }}
            .gc-kpi::before {{
                content: "";
                position: absolute;
                left: 0;
                top: 0;
                bottom: 0;
                width: 5px;
                background: linear-gradient(180deg, var(--gc-primary), #1D6178);
            }}
            .gc-kpi-label {{
                font-size: 0.86rem;
                color: #5B6B7B;
                margin-bottom: 0.35rem;
            }}
            .gc-kpi-value {{
                font-size: 1.8rem;
                font-weight: 700;
                color: var(--gc-primary);
                line-height: 1.1;
            }}
            .gc-button-row {{
                display: flex;
                gap: 0.75rem;
                align-items: center;
                margin-top: 0.25rem;
            }}
            .gc-chip {{
                display: inline-flex;
                align-items: center;
                gap: 0.4rem;
                padding: 0.38rem 0.72rem;
                border-radius: 999px;
                background: rgba(12, 59, 102, 0.08);
                color: var(--gc-primary);
                font-size: 0.82rem;
                font-weight: 600;
                margin-right: 0.4rem;
                margin-bottom: 0.45rem;
            }}
            .gc-badge {{
                display: inline-block;
                padding: 0.32rem 0.75rem;
                border-radius: 999px;
                font-size: 0.82rem;
                font-weight: 600;
                margin-right: 0.4rem;
                margin-bottom: 0.4rem;
            }}
            .gc-image-frame {{
                background: rgba(255,255,255,0.9);
                border: 1px solid var(--gc-border);
                border-radius: 18px;
                padding: 0.75rem;
                box-shadow: 0 12px 24px rgba(12, 59, 102, 0.06);
            }}
            div[data-testid="stButton"] > button,
            div[data-testid="stDownloadButton"] > button {{
                border-radius: 14px !important;
                min-height: 2.9rem;
                border: 1px solid rgba(12, 59, 102, 0.14) !important;
                box-shadow: 0 8px 16px rgba(12, 59, 102, 0.07);
                font-weight: 600 !important;
                transition: transform 0.18s ease, box-shadow 0.18s ease;
            }}
            div[data-testid="stButton"] > button:hover,
            div[data-testid="stDownloadButton"] > button:hover {{
                transform: translateY(-1px);
                box-shadow: 0 12px 22px rgba(12, 59, 102, 0.11);
            }}
            div[data-testid="stButton"] > button[kind="primary"] {{
                background: linear-gradient(135deg, var(--gc-primary), #165676) !important;
                color: white !important;
                border: 0 !important;
            }}
            div[data-testid="stFileUploader"] > section,
            div[data-testid="stFileUploaderDropzone"] {{
                border-radius: 18px !important;
                border: 1px dashed rgba(12, 59, 102, 0.22) !important;
                background: rgba(255,255,255,0.78) !important;
            }}
            div[data-testid="stDataFrame"] {{
                border-radius: 16px;
                overflow: hidden;
                border: 1px solid var(--gc-border);
                box-shadow: 0 8px 18px rgba(12, 59, 102, 0.05);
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


def section_header(title: str, note: str | None = None) -> None:
    """Render a section heading with an optional contextual note."""
    note_html = f'<div class="gc-section-note">{note}</div>' if note else ""
    st.markdown(
        f"""
        <div class="gc-section-header">
            <h3 class="gc-section-title">{title}</h3>
            {note_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def card_block(title: str, subtitle: str | None = None) -> None:
    """Render a simple card header."""
    subtitle_html = f'<p class="gc-card-subtitle">{subtitle}</p>' if subtitle else ""
    st.markdown(
        f"""
        <div class="gc-card">
            <div class="gc-card-title">{title}</div>
            {subtitle_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def info_chip(label: str) -> str:
    """Return a small inline chip."""
    return f'<span class="gc-chip">{label}</span>'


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
