"""Pydantic schemas for the inspection API."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ManifestItem(BaseModel):
    """One declared item from a manifest."""

    label: str = Field(..., description="Libelle declare dans le manifeste.")
    expected_quantity: int = Field(..., ge=0, description="Quantite attendue.")


class ManifestPayload(BaseModel):
    """Manifest metadata and expected items."""

    manifest_id: str = Field(..., description="Identifiant du manifeste.")
    operator: str = Field(default="Non renseigne")
    origin: str = Field(default="Non renseignee")
    destination: str = Field(default="Non renseignee")
    expected_items: list[ManifestItem] = Field(default_factory=list)


class DetectionRecord(BaseModel):
    """One retained detection."""

    class_name: str
    confidence: float
    bbox: list[float]


class DetectionSummaryResponse(BaseModel):
    """Normalized detection summary returned by the API."""

    total_objects: int
    class_counts: dict[str, int]
    detections: list[DetectionRecord]
    average_confidence: float
    filtered_out_detections: list[dict[str, Any]] = Field(default_factory=list)
    confidence_threshold: float = 0.0
    quality_flag: str = "UNKNOWN"


class AuditRow(BaseModel):
    """One audit comparison row."""

    label: str
    expected_quantity: int
    detected_quantity: int
    difference: int


class AuditSummaryResponse(BaseModel):
    """Audit output returned by the API."""

    matches: list[AuditRow] = Field(default_factory=list)
    mismatches: list[AuditRow] = Field(default_factory=list)
    missing_items: list[AuditRow] = Field(default_factory=list)
    unexpected_items: list[AuditRow] = Field(default_factory=list)
    risk_score: int = 0
    status: str = "NON EVALUE"


class ManifestCompatibilityResponse(BaseModel):
    """Compatibility between manifest labels and active model classes."""

    supported: list[str] = Field(default_factory=list)
    unsupported: list[str] = Field(default_factory=list)


class InspectionAnalyzeResponse(BaseModel):
    """Full response payload for one analysis request."""

    image_name: str
    model_path: str
    persisted: bool
    reports_generated: bool
    inspection_id: int | None = None
    image_path: str | None = None
    excel_report_path: str | None = None
    pdf_report_path: str | None = None
    detection_summary: DetectionSummaryResponse
    audit_summary: AuditSummaryResponse | None = None
    manifest_compatibility: ManifestCompatibilityResponse


class InspectionRecord(BaseModel):
    """Stored inspection record."""

    id: int
    inspection_time: str
    image_name: str
    image_path: str | None = None
    total_objects: int
    detection_summary: dict[str, Any]
    audit_summary: dict[str, Any] | None = None
    status: str
    risk_score: int
    report_path: str | None = None
    excel_report_path: str | None = None
    pdf_report_path: str | None = None


class HealthResponse(BaseModel):
    """Operational status of the API service."""

    status: str
    app_name: str
    api_version: str


class ApiMetaResponse(BaseModel):
    """Product-oriented API metadata."""

    app_name: str
    api_version: str
    objective: str
    capabilities: list[str]
