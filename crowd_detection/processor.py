"""Image and video processing pipeline."""

from __future__ import annotations

import csv
import statistics
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

from .config import AreaConfig
from .density import DensityResult, calculate_density
from .detector import Detection, PersonDetector
from .roi import is_point_in_polygon, roi_to_polygon

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
VIDEO_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".m4v", ".webm"}
WINDOW_NAME = "Crowd Detection"


@dataclass(frozen=True)
class FrameRecord:
    frame: int
    timestamp_s: float
    person_count: int
    density: float
    level: str


@dataclass(frozen=True)
class ProcessResult:
    media_type: str
    input_path: Path
    output_path: Path
    person_count: int
    density: float
    level: str
    frames_processed: int
    count_min: int
    count_max: int
    count_mean: float
    count_median: float
    csv_path: Path | None = None


def infer_media_type(path: str | Path) -> str | None:
    suffix = Path(path).suffix.lower()
    if suffix in IMAGE_EXTENSIONS:
        return "image"
    if suffix in VIDEO_EXTENSIONS:
        return "video"
    return None


def _resize(frame: np.ndarray, config: AreaConfig) -> np.ndarray:
    width, height = config.resize
    return cv2.resize(frame, (width, height), interpolation=cv2.INTER_LINEAR)


def filter_detections_in_roi(
    detections: list[Detection], polygon: np.ndarray
) -> list[Detection]:
    return [
        detection
        for detection in detections
        if is_point_in_polygon(detection.center_x, detection.center_y, polygon)
    ]


def annotate_frame(
    frame: np.ndarray,
    detections: list[Detection],
    density_result: DensityResult,
) -> np.ndarray:
    """Draw bounding boxes and the density HUD on a copy of the frame."""
    annotated = frame.copy()
    height, width = annotated.shape[:2]
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = height / 720.0
    label_scale = 0.5
    font_thickness = max(1, int(height / 500))

    for detection in detections:
        x1, y1, x2, y2 = (
            int(detection.x1),
            int(detection.y1),
            int(detection.x2),
            int(detection.y2),
        )
        cv2.rectangle(annotated, (x1, y1), (x2, y2), (255, 0, 0), 2)
        label = f"person {detection.confidence:.2f}"
        cv2.putText(
            annotated,
            label,
            (x1, max(12, y1 - 10)),
            font,
            label_scale,
            (0, 255, 0),
            1,
            cv2.LINE_AA,
        )

    info = density_result.info_text
    (text_width, text_height), baseline = cv2.getTextSize(
        info, font, font_scale, font_thickness
    )
    box_x0, box_y0 = 10, 10
    box_x1 = box_x0 + text_width + 16
    box_y1 = box_y0 + text_height + baseline + 14
    cv2.rectangle(annotated, (box_x0, box_y0), (box_x1, box_y1), (0, 0, 0), -1)
    cv2.putText(
        annotated,
        info,
        (box_x0 + 8, box_y0 + text_height + 8),
        font,
        font_scale,
        density_result.color_bgr,
        font_thickness,
        cv2.LINE_AA,
    )
    return annotated


def _write_csv(records: list[FrameRecord], csv_path: Path) -> None:
    csv_path = Path(csv_path)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["frame", "timestamp_s", "person_count", "density", "level"])
        for record in records:
            writer.writerow(
                [
                    record.frame,
                    f"{record.timestamp_s:.3f}",
                    record.person_count,
                    f"{record.density:.6f}",
                    record.level,
                ]
            )


def _summary(
    media_type: str,
    input_path: Path,
    output_path: Path,
    records: list[FrameRecord],
    csv_path: Path | None,
) -> ProcessResult:
    counts = [record.person_count for record in records]
    last = records[-1]
    return ProcessResult(
        media_type=media_type,
        input_path=input_path,
        output_path=output_path,
        person_count=last.person_count,
        density=last.density,
        level=last.level,
        frames_processed=len(records),
        count_min=min(counts),
        count_max=max(counts),
        count_mean=float(statistics.mean(counts)),
        count_median=float(statistics.median(counts)),
        csv_path=csv_path,
    )


def process_image(
    input_path: str | Path,
    output_path: str | Path,
    config: AreaConfig,
    detector: PersonDetector,
    *,
    show: bool = False,
    csv_path: str | Path | None = None,
) -> ProcessResult:
    input_path = Path(input_path)
    output_path = Path(output_path)
    frame = cv2.imread(str(input_path))
    if frame is None:
        raise FileNotFoundError(f"could not read image: {input_path}")

    frame = _resize(frame, config)
    height, width = frame.shape[:2]
    polygon = roi_to_polygon(config.roi, width, height)
    detections = filter_detections_in_roi(detector.detect(frame), polygon)
    density_result = calculate_density(
        len(detections), config.area_m2, config.thresholds
    )
    annotated = annotate_frame(frame, detections, density_result)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(output_path), annotated):
        raise RuntimeError(f"failed to write image: {output_path}")

    records = [
        FrameRecord(
            frame=0,
            timestamp_s=0.0,
            person_count=density_result.person_count,
            density=density_result.density,
            level=density_result.level,
        )
    ]
    if csv_path is not None:
        _write_csv(records, Path(csv_path))

    if show:
        cv2.imshow(WINDOW_NAME, annotated)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

    return _summary(
        "image",
        input_path,
        output_path,
        records,
        Path(csv_path) if csv_path is not None else None,
    )


def process_video(
    input_path: str | Path,
    output_path: str | Path,
    config: AreaConfig,
    detector: PersonDetector,
    *,
    show: bool = False,
    csv_path: str | Path | None = None,
) -> ProcessResult:
    input_path = Path(input_path)
    output_path = Path(output_path)
    capture = cv2.VideoCapture(str(input_path))
    if not capture.isOpened():
        raise FileNotFoundError(f"could not open video: {input_path}")

    fps = capture.get(cv2.CAP_PROP_FPS)
    if not fps or fps <= 0 or fps != fps:  # NaN check
        fps = 30.0

    width, height = config.resize
    output_path.parent.mkdir(parents=True, exist_ok=True)
    writer: cv2.VideoWriter | None = None
    records: list[FrameRecord] = []
    frame_index = 0

    try:
        while True:
            ok, frame = capture.read()
            if not ok:
                break

            frame = _resize(frame, config)
            if writer is None:
                fourcc = cv2.VideoWriter_fourcc(*"mp4v")
                writer = cv2.VideoWriter(
                    str(output_path), fourcc, float(fps), (width, height)
                )
                if not writer.isOpened():
                    raise RuntimeError(f"failed to open video writer: {output_path}")

            polygon = roi_to_polygon(config.roi, width, height)
            detections = filter_detections_in_roi(detector.detect(frame), polygon)
            density_result = calculate_density(
                len(detections), config.area_m2, config.thresholds
            )
            annotated = annotate_frame(frame, detections, density_result)
            writer.write(annotated)

            records.append(
                FrameRecord(
                    frame=frame_index,
                    timestamp_s=frame_index / float(fps),
                    person_count=density_result.person_count,
                    density=density_result.density,
                    level=density_result.level,
                )
            )
            frame_index += 1

            if show:
                cv2.imshow(WINDOW_NAME, annotated)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    finally:
        capture.release()
        if writer is not None:
            writer.release()
        if show:
            cv2.destroyAllWindows()

    if not records:
        raise RuntimeError(f"no frames were processed from video: {input_path}")

    if csv_path is not None:
        _write_csv(records, Path(csv_path))

    return _summary(
        "video",
        input_path,
        output_path,
        records,
        Path(csv_path) if csv_path is not None else None,
    )
