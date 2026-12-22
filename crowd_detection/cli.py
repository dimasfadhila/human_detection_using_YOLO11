"""Command-line interface for crowd density detection."""

from __future__ import annotations

import argparse
from pathlib import Path

from . import __version__
from .config import AreaConfig, ConfigError
from .processor import (
    ProcessResult,
    infer_media_type,
    process_image,
    process_video,
)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="crowd-detect",
        description=(
            "Detect people with YOLO11 and classify crowd density "
            "based on room area."
        ),
    )
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument(
        "--input",
        "-i",
        required=True,
        help="Path to an input image or video.",
    )
    parser.add_argument(
        "--config",
        "-c",
        required=True,
        help="Path to an area YAML configuration (area_m2, thresholds, ROI).",
    )
    parser.add_argument(
        "--output",
        "-o",
        default=None,
        help=(
            "Output file or directory. Defaults to "
            "outputs/<input_stem>_result.<ext>."
        ),
    )
    parser.add_argument(
        "--model",
        default="yolo11l.pt",
        help="YOLO11 weights path or model name (default: yolo11l.pt).",
    )
    parser.add_argument(
        "--conf",
        type=float,
        default=0.25,
        help="Confidence threshold (default: 0.25, Ultralytics default).",
    )
    parser.add_argument(
        "--iou",
        type=float,
        default=0.7,
        help="NMS IoU threshold (default: 0.7, Ultralytics default).",
    )
    parser.add_argument(
        "--device",
        default=None,
        help="Inference device, e.g. cpu, 0, or cuda:0 (optional).",
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="Display the annotated result in a window.",
    )
    parser.add_argument(
        "--csv",
        default=None,
        help="Optional CSV path for per-frame count/density logs.",
    )
    return parser


def _resolve_output(
    input_path: Path, output_arg: str | None, media_type: str
) -> Path:
    default_suffix = input_path.suffix if media_type == "image" else ".mp4"
    default_name = f"{input_path.stem}_result{default_suffix}"

    if output_arg is None:
        return Path("outputs") / default_name

    output = Path(output_arg)
    looks_like_dir = (
        output_arg.endswith(("/", "\\")) or output.is_dir() or output.suffix == ""
    )
    if looks_like_dir:
        return output / default_name
    return output


def _print_result(result: ProcessResult) -> None:
    print(f"Media       : {result.media_type}")
    print(f"Input       : {result.input_path}")
    print(f"Output      : {result.output_path}")
    if result.media_type == "image":
        print(f"Person count: {result.person_count}")
        print(f"Density     : {result.density:.4f} people/m2")
        print(f"Level       : {result.level}")
    else:
        print(f"Frames      : {result.frames_processed}")
        print(
            "Persons/frame: "
            f"min={result.count_min}, max={result.count_max}, "
            f"mean={result.count_mean:.2f}, median={result.count_median:.2f}"
        )
    if result.csv_path is not None:
        print(f"CSV log     : {result.csv_path}")


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    input_path = Path(args.input)
    if not input_path.is_file():
        parser.error(f"input file not found: {input_path}")

    media_type = infer_media_type(input_path)
    if media_type is None:
        parser.error(
            f"unsupported media type for {input_path.name!r}; "
            "use an image or video file"
        )

    try:
        config = AreaConfig.load(args.config)
    except ConfigError as exc:
        parser.error(str(exc))

    output_path = _resolve_output(input_path, args.output, media_type)

    try:
        from .detector import PersonDetector

        detector = PersonDetector(
            model_path=args.model,
            conf=args.conf,
            iou=args.iou,
            device=args.device,
        )
        if media_type == "image":
            result = process_image(
                input_path,
                output_path,
                config,
                detector,
                show=args.show,
                csv_path=args.csv,
            )
        else:
            result = process_video(
                input_path,
                output_path,
                config,
                detector,
                show=args.show,
                csv_path=args.csv,
            )
    except (FileNotFoundError, RuntimeError, ValueError) as exc:
        parser.exit(status=1, message=f"Error: {exc}\n")

    _print_result(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
