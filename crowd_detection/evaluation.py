"""Evaluation helpers for the thesis test results."""

from __future__ import annotations

import csv
import statistics
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from .config import DensityThresholds
from .density import classify_density


@dataclass(frozen=True)
class ThesisResultRow:
    test_id: int
    area: str
    area_m2: float
    data_type: str
    file: str
    actual_count: int
    detected_count: int
    detected_min: int | None = None
    detected_max: int | None = None
    manual_density: float | None = None
    manual_level: str | None = None
    notes: str = ""


@dataclass(frozen=True)
class EvaluatedRow:
    row: ThesisResultRow
    detected_density: float
    manual_density: float
    system_level: str
    manual_level: str
    level_correct: bool
    count_accuracy_pct: float


@dataclass(frozen=True)
class EvaluationSummary:
    total: int
    mean_count_accuracy_pct: float
    crowd_level_accuracy_pct: float
    correct_levels: int


def _optional_int(value: str | None) -> int | None:
    if value is None or str(value).strip() == "":
        return None
    return int(float(value))


def _optional_float(value: str | None) -> float | None:
    if value is None or str(value).strip() == "":
        return None
    return float(value)


def load_thesis_results(path: str | Path) -> list[ThesisResultRow]:
    csv_path = Path(path)
    rows: list[ThesisResultRow] = []
    with csv_path.open(newline="", encoding="utf-8") as handle:
        for raw in csv.DictReader(handle):
            rows.append(
                ThesisResultRow(
                    test_id=int(raw["test_id"]),
                    area=raw["area"].strip(),
                    area_m2=float(raw["area_m2"]),
                    data_type=raw["data_type"].strip().lower(),
                    file=raw["file"].strip(),
                    actual_count=int(raw["actual_count"]),
                    detected_count=int(raw["detected_count"]),
                    detected_min=_optional_int(raw.get("detected_min")),
                    detected_max=_optional_int(raw.get("detected_max")),
                    manual_density=_optional_float(raw.get("manual_density")),
                    manual_level=(raw.get("manual_level") or "").strip() or None,
                    notes=(raw.get("notes") or "").strip(),
                )
            )
    return rows


def count_accuracy_pct(detected_count: int, actual_count: int) -> float:
    """Count-based accuracy used in the thesis: detected / actual * 100."""
    if actual_count <= 0:
        raise ValueError("actual_count must be greater than 0")
    if detected_count < 0:
        raise ValueError("detected_count must not be negative")
    return detected_count / actual_count * 100.0


def evaluate_rows(
    rows: Iterable[ThesisResultRow],
    thresholds: DensityThresholds | None = None,
) -> list[EvaluatedRow]:
    thresholds = thresholds or DensityThresholds()
    evaluated: list[EvaluatedRow] = []
    for row in rows:
        detected_density = row.detected_count / row.area_m2
        manual_density = row.actual_count / row.area_m2
        system_level, _ = classify_density(detected_density, thresholds)
        manual_level, _ = classify_density(manual_density, thresholds)
        evaluated.append(
            EvaluatedRow(
                row=row,
                detected_density=detected_density,
                manual_density=manual_density,
                system_level=system_level,
                manual_level=manual_level,
                level_correct=system_level == manual_level,
                count_accuracy_pct=count_accuracy_pct(
                    row.detected_count, row.actual_count
                ),
            )
        )
    return evaluated


def summarize(evaluated: Iterable[EvaluatedRow]) -> EvaluationSummary:
    rows = list(evaluated)
    if not rows:
        raise ValueError("cannot summarize an empty evaluation")
    correct_levels = sum(1 for item in rows if item.level_correct)
    return EvaluationSummary(
        total=len(rows),
        mean_count_accuracy_pct=statistics.fmean(
            item.count_accuracy_pct for item in rows
        ),
        crowd_level_accuracy_pct=correct_levels / len(rows) * 100.0,
        correct_levels=correct_levels,
    )
