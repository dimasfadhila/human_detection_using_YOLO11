"""YOLO11 person detector wrapper."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np


@dataclass(frozen=True)
class Detection:
    """One person bounding box in a processed frame."""

    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float
    class_id: int = 0

    @property
    def center_x(self) -> float:
        return (self.x1 + self.x2) / 2.0

    @property
    def center_y(self) -> float:
        return (self.y1 + self.y2) / 2.0


class PersonDetector:
    """Detect person objects (COCO class 0) with a pretrained YOLO11 model."""

    def __init__(
        self,
        model_path: str | Path = "yolo11l.pt",
        conf: float = 0.25,
        iou: float = 0.7,
        device: str | None = None,
    ) -> None:
        if not 0.0 < conf <= 1.0:
            raise ValueError("conf must be in the range (0, 1]")
        if not 0.0 < iou <= 1.0:
            raise ValueError("iou must be in the range (0, 1]")

        # Import lazily so configuration/density helpers work without PyTorch.
        from ultralytics import YOLO

        self.model_path = str(model_path)
        self.conf = conf
        self.iou = iou
        self.device = device
        self.model = YOLO(self.model_path)

    def detect(self, frame: np.ndarray) -> list[Detection]:
        """Run inference and return person detections for one frame."""
        kwargs: dict[str, Any] = {
            "conf": self.conf,
            "iou": self.iou,
            "classes": [0],
            "verbose": False,
        }
        if self.device:
            kwargs["device"] = self.device

        results = self.model.predict(frame, **kwargs)
        if not results:
            return []

        boxes = results[0].boxes
        if boxes is None or len(boxes) == 0:
            return []

        coordinates = boxes.xyxy.cpu().numpy()
        confidences = boxes.conf.cpu().numpy()
        classes = boxes.cls.cpu().numpy()

        detections: list[Detection] = []
        for xyxy, confidence, class_id in zip(coordinates, confidences, classes):
            if int(class_id) != 0:
                continue
            x1, y1, x2, y2 = (float(value) for value in xyxy)
            detections.append(
                Detection(
                    x1=x1,
                    y1=y1,
                    x2=x2,
                    y2=y2,
                    confidence=float(confidence),
                    class_id=0,
                )
            )
        return detections
