"""Report generation utilities for Excel and PDF outputs."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Image as RLImage
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.utils.config import REPORTS_DIR, ensure_runtime_dirs


def generate_excel_report(
    inspection_id: int | None,
    image_name: str,
    detection_summary: dict[str, Any],
    audit_results: dict[str, Any] | None,
    output_dir: str | Path | None = None,
) -> Path:
    """Generate a formatted Excel report for one inspection."""
    ensure_runtime_dirs()
    report_dir = Path(output_dir) if output_dir else REPORTS_DIR
    report_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = report_dir / f"inspection_{inspection_id or 'draft'}_{timestamp}.xlsx"

    summary_df = pd.DataFrame(
        [
            {"Indicateur": "Image inspectee", "Valeur": image_name},
            {"Indicateur": "Total objets", "Valeur": detection_summary.get("total_objects", 0)},
            {"Indicateur": "Confiance moyenne", "Valeur": detection_summary.get("average_confidence", 0.0)},
            {"Indicateur": "Statut global", "Valeur": (audit_results or {}).get("status", "NON EVALUE")},
            {"Indicateur": "Score de risque", "Valeur": (audit_results or {}).get("risk_score", 0)},
        ]
    )

    detections_df = pd.DataFrame(
        [
            {"Classe": label, "Quantite": count}
            for label, count in detection_summary.get("class_counts", {}).items()
        ],
        columns=["Classe", "Quantite"],
    )

    audit_entries: list[dict[str, Any]] = []
    for group_name in ("matches", "mismatches", "missing_items", "unexpected_items"):
        for item in (audit_results or {}).get(group_name, []):
            audit_entries.append(
                {
                    "Categorie": group_name,
                    "Article": item.get("label"),
                    "Attendu": item.get("expected_quantity"),
                    "Detecte": item.get("detected_quantity"),
                    "Ecart": item.get("difference"),
                }
            )
    audit_df = pd.DataFrame(
        audit_entries,
        columns=["Categorie", "Article", "Attendu", "Detecte", "Ecart"],
    )

    with pd.ExcelWriter(report_path, engine="openpyxl") as writer:
        summary_df.to_excel(writer, index=False, sheet_name="Resume")
        detections_df.to_excel(writer, index=False, sheet_name="Detections")
        audit_df.to_excel(writer, index=False, sheet_name="Audit")

    workbook = load_workbook(report_path)
    for sheet_name in workbook.sheetnames:
        sheet = workbook[sheet_name]
        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="0C3B66")
        for column in sheet.columns:
            max_length = max(len(str(cell.value or "")) for cell in column)
            sheet.column_dimensions[column[0].column_letter].width = min(max_length + 4, 36)
    workbook.save(report_path)
    return report_path


def generate_pdf_report(
    inspection_id: int | None,
    image_name: str,
    image_path: str | Path | None,
    detection_summary: dict[str, Any],
    audit_results: dict[str, Any] | None,
    output_dir: str | Path | None = None,
) -> Path:
    """Generate a simple and polished PDF report."""
    ensure_runtime_dirs()
    report_dir = Path(output_dir) if output_dir else REPORTS_DIR
    report_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = report_dir / f"inspection_{inspection_id or 'draft'}_{timestamp}.pdf"

    document = SimpleDocTemplate(str(report_path), pagesize=A4, rightMargin=1.4 * cm, leftMargin=1.4 * cm)
    styles = getSampleStyleSheet()
    story: list[Any] = []

    story.append(Paragraph("Geeska Customs AI - Rapport d'inspection", styles["Title"]))
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph(f"Date: {datetime.now().strftime('%d/%m/%Y %H:%M')}", styles["BodyText"]))
    story.append(Paragraph(f"Image inspectee: {image_name}", styles["BodyText"]))
    story.append(Spacer(1, 0.35 * cm))

    if image_path and Path(image_path).exists():
        preview = RLImage(str(image_path), width=12 * cm, height=7 * cm)
        story.append(preview)
        story.append(Spacer(1, 0.35 * cm))

    summary_table = Table(
        [
            ["Indicateur", "Valeur"],
            ["Total objets", detection_summary.get("total_objects", 0)],
            ["Confiance moyenne", detection_summary.get("average_confidence", 0.0)],
            ["Statut global", (audit_results or {}).get("status", "NON EVALUE")],
            ["Score de risque", (audit_results or {}).get("risk_score", 0)],
        ],
        colWidths=[7 * cm, 8 * cm],
    )
    summary_table.setStyle(_table_style())
    story.append(summary_table)
    story.append(Spacer(1, 0.35 * cm))

    detections_data = [["Classe", "Quantite"]]
    for label, count in detection_summary.get("class_counts", {}).items():
        detections_data.append([label, count])
    if len(detections_data) == 1:
        detections_data.append(["Aucune detection", 0])
    detections_table = Table(detections_data, colWidths=[8 * cm, 7 * cm])
    detections_table.setStyle(_table_style())
    story.append(Paragraph("Resume des detections", styles["Heading2"]))
    story.append(detections_table)
    story.append(Spacer(1, 0.35 * cm))

    if audit_results:
        story.append(Paragraph("Resultats d'audit", styles["Heading2"]))
        audit_rows = [["Categorie", "Article", "Attendu", "Detecte", "Ecart"]]
        for group_name in ("matches", "mismatches", "missing_items", "unexpected_items"):
            for item in audit_results.get(group_name, []):
                audit_rows.append(
                    [
                        group_name,
                        str(item.get("label", "")),
                        item.get("expected_quantity", 0),
                        item.get("detected_quantity", 0),
                        item.get("difference", 0),
                    ]
                )
        if len(audit_rows) == 1:
            audit_rows.append(["audit", "Aucun ecart constate", "-", "-", "-"])
        audit_table = Table(audit_rows, colWidths=[3.1 * cm, 5.1 * cm, 2.1 * cm, 2.1 * cm, 2.1 * cm])
        audit_table.setStyle(_table_style())
        story.append(audit_table)

    document.build(story)
    return report_path


def _table_style() -> TableStyle:
    """Build a reusable reportlab table style."""
    return TableStyle(
        [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0C3B66")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#C8D2DD")),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F9FBFD")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F6F9")]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (2, 1), (-1, -1), "CENTER"),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
            ("TOPPADDING", (0, 0), (-1, 0), 8),
        ]
    )
