"""HTTP routes for the FastAPI inspection API."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from app.api.dependencies import get_detector
from app.api.schemas import (
    ApiMetaResponse,
    AuditSummaryResponse,
    HealthResponse,
    InspectionAnalyzeResponse,
    InspectionRecord,
    ManifestCompatibilityResponse,
    ManifestPayload,
)
from app.services.audit_service import compare_manifest_to_detection
from app.services.db_service import (
    get_inspection_by_id,
    list_inspections,
    save_inspection,
    update_report_paths,
)
from app.services.model_eval_service import analyze_manifest_compatibility, load_manifest_data
from app.services.report_gen import generate_excel_report, generate_pdf_report
from app.utils.config import APP_NAME, DEFAULT_MODEL_PATH, SAMPLE_MANIFEST_PATH, resolve_model_path
from app.utils.image_helpers import load_uploaded_image, save_uploaded_file


router = APIRouter(prefix="/api/v1", tags=["inspection-api"])
API_VERSION = "0.1.0"


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    """Expose a lightweight health endpoint."""
    return HealthResponse(status="ok", app_name=APP_NAME, api_version=API_VERSION)


@router.get("/meta", response_model=ApiMetaResponse)
def api_meta() -> ApiMetaResponse:
    """Expose product-facing API metadata for demos and integration."""
    return ApiMetaResponse(
        app_name=APP_NAME,
        api_version=API_VERSION,
        objective=(
            "Comparer la marchandise observee a la marchandise declaree afin de "
            "renforcer la transparence et reduire les opportunites de corruption operationnelle."
        ),
        capabilities=[
            "analyse d'image",
            "comptage d'objets",
            "comparaison manifeste / realite",
            "generation de rapports",
            "historique d'inspection",
        ],
    )


@router.get("/inspections", response_model=list[InspectionRecord])
def fetch_inspections(status_filter: str | None = None) -> list[InspectionRecord]:
    """Return persisted inspection history."""
    inspections = list_inspections(status=status_filter)
    return [InspectionRecord(**inspection) for inspection in inspections]


@router.get("/inspections/{inspection_id}", response_model=InspectionRecord)
def fetch_inspection_by_id(inspection_id: int) -> InspectionRecord:
    """Return one persisted inspection."""
    inspection = get_inspection_by_id(inspection_id)
    if inspection is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Inspection introuvable.")
    return InspectionRecord(**inspection)


@router.post("/inspections/analyze", response_model=InspectionAnalyzeResponse)
def analyze_inspection(
    image: UploadFile = File(..., description="Image a inspecter."),
    manifest_file: UploadFile | None = File(default=None, description="Manifeste CSV ou JSON optionnel."),
    manifest_json: str | None = Form(default=None, description="Manifeste JSON brut optionnel."),
    model_path: str = Form(default=DEFAULT_MODEL_PATH),
    confidence_threshold: float = Form(default=0.4),
    iou_threshold: float = Form(default=0.45),
    persist_result: bool = Form(default=False),
    generate_reports: bool = Form(default=False),
) -> InspectionAnalyzeResponse:
    """Analyze one inspection image and optionally persist the dossier."""
    if not image.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Aucun fichier image fourni.")

    if image.content_type and not image.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Le fichier transmis n'est pas une image supportee.",
        )

    if not 0.0 < confidence_threshold <= 1.0:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Seuil de confiance invalide.")
    if not 0.0 < iou_threshold <= 1.0:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Seuil IoU invalide.")

    manifest = _resolve_manifest_payload(manifest_file=manifest_file, manifest_json=manifest_json)

    try:
        selected_image = load_uploaded_image(image.file)
        image_path = save_uploaded_file(image.file, image.filename)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    detector = get_detector(model_path)

    try:
        analysis_payload = detector.predict(
            selected_image,
            confidence_threshold=confidence_threshold,
            iou_threshold=iou_threshold,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc)) from exc

    summary = analysis_payload["summary"]
    supported_labels = {label.lower() for label in detector.get_supported_classes()}
    compatibility = analyze_manifest_compatibility(manifest, supported_labels)
    audit_summary = _build_audit_if_applicable(manifest, compatibility, summary)

    inspection_id: int | None = None
    excel_report_path: str | None = None
    pdf_report_path: str | None = None
    reports_generated = False

    if persist_result:
        inspection_id = save_inspection(
            image_name=image.filename,
            image_path=str(image_path),
            total_objects=summary.get("total_objects", 0),
            detection_summary=summary,
            audit_summary=audit_summary,
            report_path=None,
            excel_report_path=None,
            pdf_report_path=None,
        )
        if generate_reports:
            excel_path = generate_excel_report(
                inspection_id=inspection_id,
                image_name=image.filename,
                detection_summary=summary,
                audit_results=audit_summary,
            )
            pdf_path = generate_pdf_report(
                inspection_id=inspection_id,
                image_name=image.filename,
                image_path=image_path,
                detection_summary=summary,
                audit_results=audit_summary,
            )
            update_report_paths(
                inspection_id=inspection_id,
                report_path=str(pdf_path),
                excel_report_path=str(excel_path),
                pdf_report_path=str(pdf_path),
            )
            excel_report_path = str(excel_path)
            pdf_report_path = str(pdf_path)
            reports_generated = True

    return InspectionAnalyzeResponse(
        image_name=image.filename,
        model_path=resolve_model_path(model_path),
        persisted=persist_result,
        reports_generated=reports_generated,
        inspection_id=inspection_id,
        image_path=str(image_path),
        excel_report_path=excel_report_path,
        pdf_report_path=pdf_report_path,
        detection_summary=summary,
        audit_summary=AuditSummaryResponse(**audit_summary) if audit_summary else None,
        manifest_compatibility=ManifestCompatibilityResponse(**compatibility),
    )


def _resolve_manifest_payload(
    manifest_file: UploadFile | None,
    manifest_json: str | None,
) -> dict[str, Any] | None:
    """Resolve one optional manifest from upload or JSON form field."""
    if manifest_json:
        try:
            parsed_manifest = json.loads(manifest_json)
            return ManifestPayload(**parsed_manifest).model_dump()
        except json.JSONDecodeError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Le manifeste JSON est invalide.",
            ) from exc
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Le manifeste JSON ne respecte pas le schema attendu: {exc}",
            ) from exc

    if manifest_file is not None:
        try:
            manifest = load_manifest_data(manifest_file, None)
            if manifest is None:
                return None
            return ManifestPayload(**manifest).model_dump()
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Impossible de lire le manifeste: {exc}",
            ) from exc

    if SAMPLE_MANIFEST_PATH.exists():
        try:
            manifest = load_manifest_data(None, SAMPLE_MANIFEST_PATH)
            if manifest is None:
                return None
            return ManifestPayload(**manifest).model_dump()
        except Exception:
            return None
    return None


def _build_audit_if_applicable(
    manifest: dict[str, Any] | None,
    compatibility: dict[str, list[str]],
    summary: dict[str, Any],
) -> dict[str, Any] | None:
    """Run manifest-vs-detection comparison only when it is operationally meaningful."""
    quality_flag = summary.get("quality_flag")
    if manifest is None:
        return None
    if not compatibility.get("supported"):
        return None
    if quality_flag in {"LOW_CONFIDENCE_ONLY", "NO_DETECTION"}:
        return None
    return compare_manifest_to_detection(manifest, summary)
