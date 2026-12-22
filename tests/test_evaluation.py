from pathlib import Path

import pytest

from crowd_detection.config import DensityThresholds
from crowd_detection.evaluation import (
    count_accuracy_pct,
    evaluate_rows,
    load_thesis_results,
    summarize,
)

ROOT = Path(__file__).resolve().parents[1]


def test_thesis_results_reproduce_reported_metrics():
    rows = load_thesis_results(ROOT / "data" / "thesis_results.csv")
    assert len(rows) == 9

    evaluated = evaluate_rows(rows, DensityThresholds(0.316, 0.474))
    summary = summarize(evaluated)

    assert summary.total == 9
    assert summary.mean_count_accuracy_pct == pytest.approx(61.3955, abs=1e-3)
    assert summary.crowd_level_accuracy_pct == pytest.approx(77.7778, abs=1e-3)
    assert summary.correct_levels == 7


def test_thesis_table_4_5_classifications():
    rows = load_thesis_results(ROOT / "data" / "thesis_results.csv")
    evaluated = evaluate_rows(rows, DensityThresholds(0.316, 0.474))

    assert [item.system_level for item in evaluated] == ["Rendah"] * 9
    assert [item.manual_level for item in evaluated] == [
        "Sedang",
        "Rendah",
        "Sedang",
        "Rendah",
        "Rendah",
        "Rendah",
        "Rendah",
        "Rendah",
        "Rendah",
    ]
    assert [item.level_correct for item in evaluated] == [
        False,
        True,
        False,
        True,
        True,
        True,
        True,
        True,
        True,
    ]


def test_count_accuracy_examples():
    assert count_accuracy_pct(12, 20) == pytest.approx(60.0)
    assert count_accuracy_pct(17, 40) == pytest.approx(42.5)
    with pytest.raises(ValueError):
        count_accuracy_pct(1, 0)
    with pytest.raises(ValueError):
        count_accuracy_pct(-1, 10)
