"""Density calculation and crowd-level classification."""

from __future__ import annotations

from dataclasses import dataclass

from .config import DensityThresholds

LEVEL_LOW = "Rendah"
LEVEL_MEDIUM = "Sedang"
LEVEL_HIGH = "Tinggi"

# BGR colors used by OpenCV (matches the original thesis visualization)
COLOR_LOW = (0, 255, 0)
COLOR_MEDIUM = (0, 255, 255)
COLOR_HIGH = (0, 0, 255)


@dataclass(frozen=True)
class DensityResult:
    person_count: int
    area_m2: float
    density: float
    level: str
    color_bgr: tuple[int, int, int]

    @property
    def info_text(self) -> str:
        return (
            f"Jumlah: {self.person_count} | "
            f"Kepadatan: {self.density:.2f}/m2 | "
            f"Tingkat: {self.level}"
        )


def classify_density(
    density: float, thresholds: DensityThresholds | None = None
) -> tuple[str, tuple[int, int, int]]:
    """Return (level, BGR color) for a density in people/m2."""
    thresholds = thresholds or DensityThresholds()
    if density <= thresholds.low_max:
        return LEVEL_LOW, COLOR_LOW
    if density <= thresholds.medium_max:
        return LEVEL_MEDIUM, COLOR_MEDIUM
    return LEVEL_HIGH, COLOR_HIGH


def calculate_density(
    person_count: int,
    area_m2: float,
    thresholds: DensityThresholds | None = None,
) -> DensityResult:
    """Calculate density and classify the crowd level."""
    if person_count < 0:
        raise ValueError("person_count must not be negative")
    if area_m2 <= 0:
        raise ValueError("area_m2 must be greater than 0")

    density = person_count / area_m2
    level, color = classify_density(density, thresholds)
    return DensityResult(
        person_count=person_count,
        area_m2=area_m2,
        density=density,
        level=level,
        color_bgr=color,
    )
