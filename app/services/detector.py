"""YOLOv8 detection service for inspection workflows."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image


@dataclass(slots=True)
class DetectionSummary:
    """Structured summary returned by the detector."""

    total_objects: int
    class_counts: dict[str, int]
    detections: list[dict[str, Any]]
    average_confidence: float

    def to_dict(self) -> dict[str, Any]:
        """Serialize the summary to a plain dictionary."""
        return {
            "total_objects": self.total_objects,
            "class_counts": self.class_counts,
            "detections": self.detections,
            "average_confidence": self.average_confidence,
        }


class CustomDetector:
    """Wrapper around Ultralytics YOLO models with resilient summarization."""

    def __init__(self, model_path: str) -> None:
        self.model_path = model_path
        self.model = None

    def load_model(self) -> None:
        """Load the YOLO model lazily."""
        if self.model is not None:
            return

        try:
            from ultralytics import YOLO

            chosen_path = self.model_path
            if Path(self.model_path).suffix and Path(self.model_path).exists():
                chosen_path = str(Path(self.model_path))
            self.model = YOLO(chosen_path)
        except Exception as exc:
            raise RuntimeError(
                "Impossible de charger le modele YOLO. "
                "Verifiez la disponibilite du fichier modele et des dependances."
            ) from exc

    def predict(self, image: Image.Image | np.ndarray | str | Path) -> dict[str, Any]:
        """Run object detection and return raw results, summary and annotated image."""
        self.load_model()

        image_input = self._normalize_image_input(image)
        try:
            results = self.model.predict(image_input, verbose=False)
        except Exception as exc:
            raise RuntimeError(
                "Echec de l'analyse IA. Veuillez verifier le format de l'image ou le modele."
            ) from exc

        if not results:
            summary = DetectionSummary(
                total_objects=0,
                class_counts={},
                detections=[],
                average_confidence=0.0,
            )
            return {
                "summary": summary.to_dict(),
                "raw_results": [],
                "annotated_image": image_input,
            }

        summary = self.summarize_results(results)
        annotated_image = results[0].plot()
        return {
            "summary": summary,
            "raw_results": results,
            "annotated_image": annotated_image,
        }

    def summarize_results(self, results: Any) -> dict[str, Any]:
        """Convert YOLO results into a stable application summary format."""
        class_counts: dict[str, int] = {}
        detections: list[dict[str, Any]] = []
        confidences: list[float] = []

        for result in results:
            names = getattr(result, "names", {})
            boxes = getattr(result, "boxes", None)
            if boxes is None:
                continue

            cls_values = boxes.cls.tolist() if boxes.cls is not None else []
            conf_values = boxes.conf.tolist() if boxes.conf is not None else []
            xyxy_values = boxes.xyxy.tolist() if boxes.xyxy is not None else []

            for class_id, confidence, bbox in zip(cls_values, conf_values, xyxy_values):
                label = names.get(int(class_id), str(int(class_id)))
                confidence_float = round(float(confidence), 4)
                class_counts[label] = class_counts.get(label, 0) + 1
                confidences.append(confidence_float)
                detections.append(
                    {
                        "class_name": label,
                        "confidence": confidence_float,
                        "bbox": [round(float(point), 2) for point in bbox],
                    }
                )

        total_objects = len(detections)
        average_confidence = round(
            sum(confidences) / len(confidences), 4
        ) if confidences else 0.0

        summary = DetectionSummary(
            total_objects=total_objects,
            class_counts=class_counts,
            detections=detections,
            average_confidence=average_confidence,
        )
        return summary.to_dict()

    @staticmethod
    def _normalize_image_input(image: Image.Image | np.ndarray | str | Path) -> np.ndarray | str:
        """Normalize supported input types into values accepted by YOLO."""
        if isinstance(image, (str, Path)):
            return str(image)

        if isinstance(image, Image.Image):
            return cv2.cvtColor(np.array(image.convert("RGB")), cv2.COLOR_RGB2BGR)

        if isinstance(image, np.ndarray):
            return image

        raise TypeError("Format d'image non supporte pour l'analyse.")
