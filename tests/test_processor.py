import csv

import cv2
import numpy as np

from crowd_detection.config import AreaConfig
from crowd_detection.detector import Detection
from crowd_detection.processor import process_image, process_video


class FakeDetector:
    def __init__(self, detections):
        self._detections = detections

    def detect(self, frame):
        return list(self._detections)


def test_process_image_filters_roi_and_writes_outputs(tmp_path):
    input_path = tmp_path / "input.png"
    output_path = tmp_path / "out.png"
    csv_path = tmp_path / "out.csv"
    frame = np.full((80, 120, 3), 255, dtype=np.uint8)
    assert cv2.imwrite(str(input_path), frame)

    config = AreaConfig(
        name="Test",
        area_m2=10,
        resize=(100, 100),
        roi=((0.0, 0.0), (0.5, 0.0), (0.5, 1.0), (0.0, 1.0)),
    )
    detector = FakeDetector(
        [
            Detection(0, 0, 20, 20, 0.9),     # center (10, 10): inside left half
            Detection(70, 70, 90, 90, 0.8),   # center (80, 80): outside ROI
        ]
    )

    result = process_image(
        input_path, output_path, config, detector, csv_path=csv_path
    )

    assert result.person_count == 1
    assert result.density == 0.1
    assert result.level == "Rendah"
    assert result.frames_processed == 1
    assert output_path.is_file()
    assert csv_path.is_file()

    with csv_path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 1
    assert rows[0]["person_count"] == "1"
    assert rows[0]["level"] == "Rendah"


def test_process_image_raises_for_missing_file(tmp_path):
    config = AreaConfig(name="Test", area_m2=10, resize=(100, 100))
    try:
        process_image(
            tmp_path / "missing.png",
            tmp_path / "out.png",
            config,
            FakeDetector([]),
        )
    except FileNotFoundError:
        pass
    else:
        raise AssertionError("expected FileNotFoundError")


def test_process_video_writes_output_and_per_frame_csv(tmp_path):
    input_path = tmp_path / "input.mp4"
    output_path = tmp_path / "output.mp4"
    csv_path = tmp_path / "frames.csv"

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(input_path), fourcc, 10.0, (64, 48))
    assert writer.isOpened()
    for value in (0, 80, 160):
        frame = np.full((48, 64, 3), value, dtype=np.uint8)
        writer.write(frame)
    writer.release()

    config = AreaConfig(name="Test", area_m2=10, resize=(64, 48))
    detections = [
        Detection(0, 0, 20, 20, 0.9),
        Detection(30, 20, 50, 40, 0.8),
    ]

    result = process_video(
        input_path,
        output_path,
        config,
        FakeDetector(detections),
        csv_path=csv_path,
    )

    assert result.frames_processed == 3
    assert result.person_count == 2
    assert result.count_min == result.count_max == 2
    assert result.count_mean == 2
    assert result.count_median == 2
    assert output_path.is_file()
    assert output_path.stat().st_size > 0

    with csv_path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 3
    assert [row["person_count"] for row in rows] == ["2", "2", "2"]
    assert float(rows[0]["density"]) == 0.2
