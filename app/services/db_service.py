"""SQLite service for local inspection history."""

from __future__ import annotations

import json
import sqlite3
from datetime import date
from pathlib import Path
from typing import Any

from app.utils.config import DB_PATH, ensure_runtime_dirs


def init_db(db_path: str | Path = DB_PATH) -> None:
    """Initialize the local SQLite database."""
    ensure_runtime_dirs()
    connection = sqlite3.connect(str(db_path))
    try:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS inspections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                inspection_time TEXT NOT NULL,
                image_name TEXT NOT NULL,
                image_path TEXT,
                total_objects INTEGER NOT NULL,
                detection_summary TEXT NOT NULL,
                audit_summary TEXT,
                status TEXT NOT NULL,
                risk_score INTEGER NOT NULL DEFAULT 0,
                report_path TEXT,
                excel_report_path TEXT,
                pdf_report_path TEXT
            )
            """
        )
        existing_columns = {
            row[1] for row in connection.execute("PRAGMA table_info(inspections)").fetchall()
        }
        if "excel_report_path" not in existing_columns:
            connection.execute("ALTER TABLE inspections ADD COLUMN excel_report_path TEXT")
        if "pdf_report_path" not in existing_columns:
            connection.execute("ALTER TABLE inspections ADD COLUMN pdf_report_path TEXT")
        connection.commit()
    finally:
        connection.close()


def save_inspection(
    image_name: str,
    image_path: str | None,
    total_objects: int,
    detection_summary: dict[str, Any],
    audit_summary: dict[str, Any] | None,
    report_path: str | None = None,
    excel_report_path: str | None = None,
    pdf_report_path: str | None = None,
    db_path: str | Path = DB_PATH,
) -> int:
    """Persist a validated inspection and return its identifier."""
    init_db(db_path)
    status = (audit_summary or {}).get("status", "NON EVALUE")
    risk_score = int((audit_summary or {}).get("risk_score", 0))

    connection = sqlite3.connect(str(db_path))
    try:
        cursor = connection.execute(
            """
            INSERT INTO inspections (
                inspection_time,
                image_name,
                image_path,
                total_objects,
                detection_summary,
                audit_summary,
                status,
                risk_score,
                report_path,
                excel_report_path,
                pdf_report_path
            ) VALUES (datetime('now'), ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                image_name,
                image_path,
                total_objects,
                json.dumps(detection_summary, ensure_ascii=False),
                json.dumps(audit_summary, ensure_ascii=False) if audit_summary else None,
                status,
                risk_score,
                report_path,
                excel_report_path,
                pdf_report_path,
            ),
        )
        connection.commit()
        return int(cursor.lastrowid)
    finally:
        connection.close()


def list_inspections(
    status: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    db_path: str | Path = DB_PATH,
) -> list[dict[str, Any]]:
    """Return inspection history with optional filters."""
    init_db(db_path)
    clauses: list[str] = []
    params: list[Any] = []

    if status and status != "Tous":
        clauses.append("status = ?")
        params.append(status)
    if date_from:
        clauses.append("date(inspection_time) >= date(?)")
        params.append(date_from.isoformat())
    if date_to:
        clauses.append("date(inspection_time) <= date(?)")
        params.append(date_to.isoformat())

    query = "SELECT * FROM inspections"
    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    query += " ORDER BY inspection_time DESC"

    connection = sqlite3.connect(str(db_path))
    connection.row_factory = sqlite3.Row
    try:
        rows = connection.execute(query, params).fetchall()
        return [_row_to_dict(row) for row in rows]
    finally:
        connection.close()


def get_inspection_by_id(
    inspection_id: int,
    db_path: str | Path = DB_PATH,
) -> dict[str, Any] | None:
    """Fetch one inspection by its identifier."""
    init_db(db_path)
    connection = sqlite3.connect(str(db_path))
    connection.row_factory = sqlite3.Row
    try:
        row = connection.execute(
            "SELECT * FROM inspections WHERE id = ?",
            (inspection_id,),
        ).fetchone()
        return _row_to_dict(row) if row else None
    finally:
        connection.close()


def update_report_path(
    inspection_id: int,
    report_path: str,
    db_path: str | Path = DB_PATH,
) -> None:
    """Update the stored report path after generating a final document."""
    init_db(db_path)
    connection = sqlite3.connect(str(db_path))
    try:
        connection.execute(
            "UPDATE inspections SET report_path = ? WHERE id = ?",
            (report_path, inspection_id),
        )
        connection.commit()
    finally:
        connection.close()


def update_report_paths(
    inspection_id: int,
    report_path: str,
    excel_report_path: str,
    pdf_report_path: str,
    db_path: str | Path = DB_PATH,
) -> None:
    """Update all report locations after generating final documents."""
    init_db(db_path)
    connection = sqlite3.connect(str(db_path))
    try:
        connection.execute(
            """
            UPDATE inspections
            SET report_path = ?, excel_report_path = ?, pdf_report_path = ?
            WHERE id = ?
            """,
            (report_path, excel_report_path, pdf_report_path, inspection_id),
        )
        connection.commit()
    finally:
        connection.close()


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    """Convert a SQLite row into a typed inspection record."""
    return {
        "id": row["id"],
        "inspection_time": row["inspection_time"],
        "image_name": row["image_name"],
        "image_path": row["image_path"],
        "total_objects": row["total_objects"],
        "detection_summary": json.loads(row["detection_summary"]),
        "audit_summary": json.loads(row["audit_summary"]) if row["audit_summary"] else None,
        "status": row["status"],
        "risk_score": row["risk_score"],
        "report_path": row["report_path"],
        "excel_report_path": row["excel_report_path"] if "excel_report_path" in row.keys() else None,
        "pdf_report_path": row["pdf_report_path"] if "pdf_report_path" in row.keys() else None,
    }
