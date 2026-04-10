"""FastAPI smoke tests for the inspection API."""

from __future__ import annotations

import json
from io import BytesIO

import numpy as np
from fastapi.testclient import TestClient
from PIL import Image

from app.api.main import app


class _FakeDetector:
    def predict(
        self,
        image,
        confidence_threshold: float = 0.4,
        iou_threshold: float = 0.45,
    ) -> dict:
        return {
            "summary": {
                "total_objects": 2,
                "class_counts": {"truck": 1, "person": 1},
                "detections": [
                    {"class_name": "truck", "confidence": 0.88, "bbox": [1.0, 2.0, 3.0, 4.0]},
                    {"class_name": "person", "confidence": 0.82, "bbox": [5.0, 6.0, 7.0, 8.0]},
                ],
                "average_confidence": 0.85,
                "filtered_out_detections": [],
                "confidence_threshold": confidence_threshold,
                "quality_flag": "OK",
            },
            "annotated_image": np.zeros((10, 10, 3), dtype=np.uint8),
        }

    def get_supported_classes(self) -> list[str]:
        return ["truck", "person", "box"]


def _build_png_bytes() -> bytes:
    stream = BytesIO()
    Image.new("RGB", (32, 24), color="white").save(stream, format="PNG")
    return stream.getvalue()


def test_health_endpoint_returns_ok() -> None:
    client = TestClient(app)

    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_analyze_endpoint_returns_detection_and_audit(monkeypatch) -> None:
    monkeypatch.setattr("app.api.routes.get_detector", lambda model_path: _FakeDetector())
    client = TestClient(app)
    manifest_payload = {
        "manifest_id": "MAN-001",
        "operator": "Demo",
        "origin": "Djibouti",
        "destination": "Port",
        "expected_items": [
            {"label": "truck", "expected_quantity": 1},
            {"label": "person", "expected_quantity": 1},
        ],
    }

    response = client.post(
        "/api/v1/inspections/analyze",
        files={"image": ("inspection.png", _build_png_bytes(), "image/png")},
        data={
            "manifest_json": json.dumps(manifest_payload),
            "persist_result": "false",
            "generate_reports": "false",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["detection_summary"]["total_objects"] == 2
    assert payload["audit_summary"]["status"] == "OK"
    assert payload["manifest_compatibility"]["supported"] == ["truck", "person"]
