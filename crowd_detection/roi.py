"""Region-of-interest (ROI) helpers."""

from __future__ import annotations

from typing import Sequence

import cv2
import numpy as np


def roi_to_polygon(
    roi: Sequence[tuple[float, float]], width: int, height: int
) -> np.ndarray:
    """Convert normalized ROI points to a pixel polygon for OpenCV."""
    if width <= 0 or height <= 0:
        raise ValueError("width and height must be greater than 0")
    points = [
        [int(round(x * width)), int(round(y * height))]
        for x, y in roi
    ]
    return np.asarray(points, dtype=np.int32).reshape((-1, 1, 2))


def is_point_in_polygon(x: float, y: float, polygon: np.ndarray) -> bool:
    """Return True when a point is inside or on the boundary of the polygon."""
    return cv2.pointPolygonTest(polygon, (float(x), float(y)), False) >= 0
