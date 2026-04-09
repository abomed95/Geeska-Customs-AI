"""Unit tests for the detection summarization service."""

from __future__ import annotations

from types import SimpleNamespace

from app.services.detector import CustomDetector


def test_summarize_results_returns_expected_counts() -> None:
    detector = CustomDetector(model_path="yolov8n.pt")

    fake_boxes = SimpleNamespace(
        cls=SimpleNamespace(tolist=lambda: [0, 0, 2]),
        conf=SimpleNamespace(tolist=lambda: [0.91, 0.73, 0.81]),
        xyxy=SimpleNamespace(tolist=lambda: [[10, 10, 20, 20], [30, 30, 40, 40], [5, 5, 12, 12]]),
    )
    fake_result = SimpleNamespace(names={0: "person", 2: "car"}, boxes=fake_boxes)

    summary = detector.summarize_results([fake_result], confidence_threshold=0.4)

    assert summary["total_objects"] == 3
    assert summary["class_counts"] == {"person": 2, "car": 1}
    assert summary["average_confidence"] == 0.8167
    assert len(summary["detections"]) == 3
    assert summary["quality_flag"] == "OK"
    assert summary["filtered_out_detections"] == []


def test_summarize_results_handles_empty_boxes() -> None:
    detector = CustomDetector(model_path="yolov8n.pt")
    fake_result = SimpleNamespace(names={}, boxes=None)

    summary = detector.summarize_results([fake_result], confidence_threshold=0.4)

    assert summary["total_objects"] == 0
    assert summary["class_counts"] == {}
    assert summary["detections"] == []
    assert summary["average_confidence"] == 0.0
    assert summary["quality_flag"] == "NO_DETECTION"


def test_summarize_results_filters_low_confidence_detections() -> None:
    detector = CustomDetector(model_path="yolov8n.pt")

    fake_boxes = SimpleNamespace(
        cls=SimpleNamespace(tolist=lambda: [0]),
        conf=SimpleNamespace(tolist=lambda: [0.25]),
        xyxy=SimpleNamespace(tolist=lambda: [[10, 10, 20, 20]]),
    )
    fake_result = SimpleNamespace(names={0: "tie"}, boxes=fake_boxes)

    summary = detector.summarize_results([fake_result], confidence_threshold=0.4)

    assert summary["total_objects"] == 0
    assert summary["class_counts"] == {}
    assert len(summary["filtered_out_detections"]) == 1
    assert summary["quality_flag"] == "LOW_CONFIDENCE_ONLY"
