#!/usr/bin/env python3
"""Create privacy-blurred demo assets from local test media.

Detected person regions are pixelated and any remaining faces found by
OpenCV Haar cascades are blurred before the detection overlay is drawn.
Use this for public README/demo media; never publish raw test footage.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from crowd_detection.config import AreaConfig  # noqa: E402
from crowd_detection.density import calculate_density  # noqa: E402
from crowd_detection.detector import Detection, PersonDetector  # noqa: E402
from crowd_detection.processor import (  # noqa: E402
    annotate_frame,
    filter_detections_in_roi,
    infer_media_type,
)
from crowd_detection.roi import roi_to_polygon  # noqa: E402


def _pixelate_region(
    image: np.ndarray,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    blocks: int = 14,
) -> None:
    height, width = image.shape[:2]
    x1i = max(0, min(width - 1, int(round(x1))))
    y1i = max(0, min(height - 1, int(round(y1))))
    x2i = max(0, min(width, int(round(x2))))
    y2i = max(0, min(height, int(round(y2))))
    if x2i - x1i < 2 or y2i - y1i < 2:
        return
    region = image[y1i:y2i, x1i:x2i]
    small_w = max(1, (x2i - x1i) // blocks)
    small_h = max(1, (y2i - y1i) // blocks)
    small = cv2.resize(region, (small_w, small_h), interpolation=cv2.INTER_AREA)
    pixelated = cv2.resize(
        small, (x2i - x1i, y2i - y1i), interpolation=cv2.INTER_NEAREST
    )
    image[y1i:y2i, x1i:x2i] = pixelated


def _load_haar_cascades() -> list[cv2.CascadeClassifier]:
    if not hasattr(cv2, "CascadeClassifier"):
        return []
    cascades: list[cv2.CascadeClassifier] = []
    for name in (
        "haarcascade_frontalface_default.xml",
        "haarcascade_profileface.xml",
    ):
        path = Path(cv2.data.haarcascades) / name
        cascade = cv2.CascadeClassifier(str(path))
        if not cascade.empty():
            cascades.append(cascade)
    return cascades


def _create_face_detector(
    model_path: str | None, width: int, height: int
) -> cv2.FaceDetectorYN | None:
    if not model_path:
        return None
    model_file = Path(model_path)
    if not model_file.is_file():
        raise FileNotFoundError(f"face detection model not found: {model_file}")
    return cv2.FaceDetectorYN.create(
        str(model_file), "", (width, height), 0.45, 0.3, 5000
    )


def _detect_faces(
    frame: np.ndarray, face_detector: cv2.FaceDetectorYN | None
) -> list[tuple[int, int, int, int]]:
    if face_detector is not None:
        height, width = frame.shape[:2]
        face_detector.setInputSize((width, height))
        _, faces = face_detector.detect(frame)
        if faces is None:
            return []
        return [
            (int(face[0]), int(face[1]), int(face[2]), int(face[3]))
            for face in faces
        ]
    if not hasattr(cv2, "CascadeClassifier"):
        return []
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces: list[tuple[int, int, int, int]] = []
    for cascade in _load_haar_cascades():
        found = cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(24, 24)
        )
        faces.extend(tuple(int(value) for value in face) for face in found)
    return faces


def apply_privacy_blur(
    frame: np.ndarray,
    detections: list[Detection],
    face_detector: cv2.FaceDetectorYN | None = None,
) -> np.ndarray:
    """Pixelate all detected people and blur any remaining detected faces."""
    protected = frame.copy()
    height, width = protected.shape[:2]

    for detection in detections:
        box_w = detection.x2 - detection.x1
        box_h = detection.y2 - detection.y1
        _pixelate_region(
            protected,
            detection.x1 - 0.05 * box_w,
            detection.y1 - 0.08 * box_h,
            detection.x2 + 0.05 * box_w,
            detection.y2 + 0.05 * box_h,
            blocks=12,
        )

    # Face detector runs on the original frame so undetected people are covered too.
    for x, y, w, h in _detect_faces(frame, face_detector):
        pad_x = 0.25 * w
        pad_y = 0.25 * h
        x1 = max(0, int(x - pad_x))
        y1 = max(0, int(y - pad_y))
        x2 = min(width, int(x + w + pad_x))
        y2 = min(height, int(y + h + pad_y))
        _pixelate_region(protected, x1, y1, x2, y2, blocks=9)
        if x2 - x1 >= 2 and y2 - y1 >= 2:
            region = protected[y1:y2, x1:x2]
            protected[y1:y2, x1:x2] = cv2.GaussianBlur(
                region, (0, 0), sigmaX=14, sigmaY=14
            )

    return protected


def _process_frame(
    frame: np.ndarray,
    config: AreaConfig,
    detector: PersonDetector,
    face_detector: cv2.FaceDetectorYN | None,
) -> np.ndarray:
    width, height = config.resize
    frame = cv2.resize(frame, (width, height), interpolation=cv2.INTER_LINEAR)
    polygon = roi_to_polygon(config.roi, width, height)
    all_detections = detector.detect(frame)
    detections = filter_detections_in_roi(all_detections, polygon)
    # Blur every detected person, including those outside the counting ROI.
    protected = apply_privacy_blur(frame, all_detections, face_detector)
    density = calculate_density(
        len(detections), config.area_m2, config.thresholds
    )
    return annotate_frame(protected, detections, density)


def _resize_for_display(frame: np.ndarray, target_width: int) -> np.ndarray:
    if target_width <= 0 or frame.shape[1] <= target_width:
        return frame
    scale = target_width / frame.shape[1]
    height = max(1, int(round(frame.shape[0] * scale)))
    return cv2.resize(frame, (target_width, height), interpolation=cv2.INTER_AREA)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Create a privacy-blurred annotated demo image or GIF."
    )
    parser.add_argument("--input", "-i", required=True)
    parser.add_argument("--config", "-c", required=True)
    parser.add_argument("--output", "-o", required=True)
    parser.add_argument("--model", default="yolo11l.pt")
    parser.add_argument("--conf", type=float, default=0.25)
    parser.add_argument("--iou", type=float, default=0.7)
    parser.add_argument("--device", default=None)
    parser.add_argument(
        "--face-model",
        default=None,
        help=(
            "Optional YuNet ONNX face detector model for extra face blurring. "
            "Recommended for public demo assets."
        ),
    )
    parser.add_argument(
        "--width",
        type=int,
        default=640,
        help="Resize the saved demo media to this width (0 keeps original).",
    )
    parser.add_argument(
        "--start-frame",
        type=int,
        default=0,
        help="First source video frame to consider (default: 0).",
    )
    parser.add_argument(
        "--frame-step",
        type=int,
        default=15,
        help="Take every Nth source frame for a GIF (default: 15).",
    )
    parser.add_argument(
        "--max-frames",
        type=int,
        default=12,
        help="Maximum number of GIF frames (default: 12).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    input_path = Path(args.input)
    output_path = Path(args.output)
    config = AreaConfig.load(args.config)
    detector = PersonDetector(
        model_path=args.model,
        conf=args.conf,
        iou=args.iou,
        device=args.device,
    )
    face_detector = _create_face_detector(
        args.face_model, *config.resize
    )
    media_type = infer_media_type(input_path)
    if media_type is None:
        raise SystemExit(f"Unsupported media type: {input_path}")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if media_type == "image":
        frame = cv2.imread(str(input_path))
        if frame is None:
            raise SystemExit(f"Could not read image: {input_path}")
        demo = _process_frame(
            frame, config, detector, face_detector
        )
        demo = _resize_for_display(demo, args.width)
        if not cv2.imwrite(str(output_path), demo):
            raise SystemExit(f"Could not write image: {output_path}")
        print(f"Saved demo image: {output_path}")
        return 0

    capture = cv2.VideoCapture(str(input_path))
    if not capture.isOpened():
        raise SystemExit(f"Could not open video: {input_path}")
    fps = capture.get(cv2.CAP_PROP_FPS) or 30.0
    if fps <= 0:
        fps = 30.0

    pil_frames: list[Image.Image] = []
    frame_index = 0
    try:
        while len(pil_frames) < args.max_frames:
            ok, frame = capture.read()
            if not ok:
                break
            if frame_index < args.start_frame:
                frame_index += 1
                continue
            if (frame_index - args.start_frame) % args.frame_step != 0:
                frame_index += 1
                continue
            demo = _resize_for_display(
                _process_frame(
                    frame, config, detector, face_detector
                ),
                args.width,
            )
            rgb = cv2.cvtColor(demo, cv2.COLOR_BGR2RGB)
            pil_frames.append(Image.fromarray(rgb))
            frame_index += 1
    finally:
        capture.release()

    if not pil_frames:
        raise SystemExit("No frames were processed.")

    duration_ms = max(60, int(round(1000 * args.frame_step / fps)))
    pil_frames[0].save(
        output_path,
        format="GIF",
        save_all=True,
        append_images=pil_frames[1:],
        duration=duration_ms,
        loop=0,
        optimize=True,
    )
    print(
        f"Saved demo GIF: {output_path} "
        f"({len(pil_frames)} frames, {duration_ms} ms/frame)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
