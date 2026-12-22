import pytest

from crowd_detection.config import DensityThresholds
from crowd_detection.density import (
    COLOR_HIGH,
    COLOR_LOW,
    COLOR_MEDIUM,
    LEVEL_HIGH,
    LEVEL_LOW,
    LEVEL_MEDIUM,
    calculate_density,
    classify_density,
)


def test_threshold_boundaries_follow_thesis():
    thresholds = DensityThresholds()
    assert thresholds.low_max == pytest.approx(0.316)
    assert thresholds.medium_max == pytest.approx(0.474)

    assert classify_density(0.316, thresholds) == (LEVEL_LOW, COLOR_LOW)
    assert classify_density(0.3161, thresholds) == (LEVEL_MEDIUM, COLOR_MEDIUM)
    assert classify_density(0.474, thresholds) == (LEVEL_MEDIUM, COLOR_MEDIUM)
    assert classify_density(0.4741, thresholds) == (LEVEL_HIGH, COLOR_HIGH)


@pytest.mark.parametrize(
    ("count", "area", "expected_level"),
    [
        (12, 58, LEVEL_LOW),      # 0.207
        (20, 58, LEVEL_MEDIUM),   # 0.345
        (30, 58, LEVEL_HIGH),     # 0.517
        (22, 180, LEVEL_LOW),     # 0.122
        (40, 180, LEVEL_LOW),     # 0.222
    ],
)
def test_calculate_density_examples(count, area, expected_level):
    result = calculate_density(count, area)
    assert result.person_count == count
    assert result.area_m2 == area
    assert result.density == pytest.approx(count / area)
    assert result.level == expected_level
    assert "Jumlah:" in result.info_text
    assert "Kepadatan:" in result.info_text


def test_calculate_density_rejects_invalid_values():
    with pytest.raises(ValueError):
        calculate_density(1, 0)
    with pytest.raises(ValueError):
        calculate_density(-1, 10)
