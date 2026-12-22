"""Configuration models and YAML loader for crowd-density detection."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping, Sequence

import yaml

DEFAULT_ROI: tuple[tuple[float, float], ...] = (
    (0.0, 0.0),
    (1.0, 0.0),
    (1.0, 1.0),
    (0.0, 1.0),
)


class ConfigError(ValueError):
    """Raised when a configuration file or value is invalid."""


@dataclass(frozen=True)
class DensityThresholds:
    """Density thresholds in people per square metre.

    Values follow the thesis methodology (Permen PU No. 26/PRT/M/2008):
    Dmax = 1 / 1.9 = 0.526 people/m2.
    - Rendah (low):     density <= 60% of Dmax  -> 0.316
    - Sedang (medium):  density <= 90% of Dmax  -> 0.474
    - Tinggi (high):    density >  90% of Dmax
    """

    low_max: float = 0.316
    medium_max: float = 0.474

    def __post_init__(self) -> None:
        if self.low_max <= 0:
            raise ConfigError("thresholds.low_max must be greater than 0")
        if self.medium_max <= self.low_max:
            raise ConfigError("thresholds.medium_max must be greater than thresholds.low_max")


@dataclass(frozen=True)
class AreaConfig:
    """Configuration for one monitored area."""

    name: str
    area_m2: float
    thresholds: DensityThresholds = field(default_factory=DensityThresholds)
    resize: tuple[int, int] = (1280, 720)
    roi: tuple[tuple[float, float], ...] = DEFAULT_ROI

    def __post_init__(self) -> None:
        if not self.name or not str(self.name).strip():
            raise ConfigError("name must not be empty")
        if self.area_m2 <= 0:
            raise ConfigError("area_m2 must be greater than 0")
        width, height = self.resize
        if width <= 0 or height <= 0:
            raise ConfigError("resize width and height must be greater than 0")
        if len(self.roi) < 3:
            raise ConfigError("roi must contain at least 3 points")
        for x, y in self.roi:
            if not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0):
                raise ConfigError("roi points must be normalized coordinates between 0 and 1")

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "AreaConfig":
        if not isinstance(data, Mapping):
            raise ConfigError("configuration root must be a mapping")
        if "name" not in data or "area_m2" not in data:
            raise ConfigError("configuration requires 'name' and 'area_m2'")

        thresholds_raw = data.get("thresholds") or {}
        if not isinstance(thresholds_raw, Mapping):
            raise ConfigError("thresholds must be a mapping")
        defaults = DensityThresholds()
        thresholds = DensityThresholds(
            low_max=float(thresholds_raw.get("low_max", defaults.low_max)),
            medium_max=float(thresholds_raw.get("medium_max", defaults.medium_max)),
        )

        resize_raw = data.get("resize", (1280, 720))
        if not isinstance(resize_raw, Sequence) or isinstance(resize_raw, (str, bytes)) or len(resize_raw) != 2:
            raise ConfigError("resize must be a sequence of two positive integers")
        resize = (int(resize_raw[0]), int(resize_raw[1]))

        roi_raw = data.get("roi", DEFAULT_ROI)
        if not isinstance(roi_raw, Sequence) or isinstance(roi_raw, (str, bytes)):
            raise ConfigError("roi must be a sequence of [x, y] points")
        roi: list[tuple[float, float]] = []
        for point in roi_raw:
            if (
                not isinstance(point, Sequence)
                or isinstance(point, (str, bytes))
                or len(point) != 2
            ):
                raise ConfigError("each roi point must be [x, y]")
            roi.append((float(point[0]), float(point[1])))

        return cls(
            name=str(data["name"]),
            area_m2=float(data["area_m2"]),
            thresholds=thresholds,
            resize=resize,
            roi=tuple(roi),
        )

    @classmethod
    def load(cls, path: str | Path) -> "AreaConfig":
        config_path = Path(path)
        if not config_path.is_file():
            raise ConfigError(f"configuration file not found: {config_path}")
        try:
            data = yaml.safe_load(config_path.read_text(encoding="utf-8"))
        except yaml.YAMLError as exc:
            raise ConfigError(f"failed to parse YAML configuration: {exc}") from exc
        return cls.from_dict(data)
