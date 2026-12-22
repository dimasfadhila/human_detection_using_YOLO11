#!/usr/bin/env python3
"""Recompute the thesis result tables from ``data/thesis_results.csv``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from crowd_detection.config import AreaConfig  # noqa: E402
from crowd_detection.evaluation import (  # noqa: E402
    evaluate_rows,
    load_thesis_results,
    summarize,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Evaluate the recorded thesis results using the thesis thresholds."
    )
    parser.add_argument(
        "--csv",
        default=str(ROOT / "data" / "thesis_results.csv"),
        help="CSV file with the recorded thesis test results.",
    )
    parser.add_argument(
        "--config",
        default=str(ROOT / "configs" / "kelas.yaml"),
        help="YAML config used only for its density thresholds.",
    )
    parser.add_argument(
        "--json",
        default=None,
        help="Optional path to write a machine-readable JSON evaluation summary.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    config = AreaConfig.load(args.config)
    rows = load_thesis_results(args.csv)
    evaluated = evaluate_rows(rows, config.thresholds)
    summary = summarize(evaluated)

    print(
        f"Thresholds: Rendah <= {config.thresholds.low_max:.3f}, "
        f"Sedang <= {config.thresholds.medium_max:.3f}, "
        f"Tinggi > {config.thresholds.medium_max:.3f} people/m2"
    )
    print()
    print(
        "ID  Area                 Type   Actual  Detected  Accuracy(%)  "
        "System  Manual   Match"
    )
    for item in evaluated:
        row = item.row
        print(
            f"{row.test_id:<3} {row.area:<20} {row.data_type:<6} "
            f"{row.actual_count:>6} {row.detected_count:>9} "
            f"{item.count_accuracy_pct:>11.2f}  "
            f"{item.system_level:<7} {item.manual_level:<8} "
            f"{'yes' if item.level_correct else 'no'}"
        )
    print()
    print(f"Test cases                 : {summary.total}")
    print(
        "Mean count accuracy        : "
        f"{summary.mean_count_accuracy_pct:.2f}%"
    )
    print(
        "Crowd-level accuracy       : "
        f"{summary.crowd_level_accuracy_pct:.2f}% "
        f"({summary.correct_levels}/{summary.total} correct)"
    )

    if args.json:
        payload = {
            "thresholds": {
                "low_max": config.thresholds.low_max,
                "medium_max": config.thresholds.medium_max,
            },
            "summary": {
                "total": summary.total,
                "mean_count_accuracy_pct": round(
                    summary.mean_count_accuracy_pct, 2
                ),
                "crowd_level_accuracy_pct": round(
                    summary.crowd_level_accuracy_pct, 2
                ),
                "correct_levels": summary.correct_levels,
            },
            "rows": [
                {
                    "test_id": item.row.test_id,
                    "area": item.row.area,
                    "area_m2": item.row.area_m2,
                    "data_type": item.row.data_type,
                    "file": item.row.file,
                    "actual_count": item.row.actual_count,
                    "detected_count": item.row.detected_count,
                    "count_accuracy_pct": round(item.count_accuracy_pct, 2),
                    "system_density": round(item.detected_density, 4),
                    "manual_density": round(item.manual_density, 4),
                    "system_level": item.system_level,
                    "manual_level": item.manual_level,
                    "level_correct": item.level_correct,
                }
                for item in evaluated
            ],
        }
        json_path = Path(args.json)
        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print(f"JSON summary written to: {json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
