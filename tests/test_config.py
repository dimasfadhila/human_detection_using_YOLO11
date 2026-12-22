from pathlib import Path

import pytest

from crowd_detection.config import AreaConfig, ConfigError, DensityThresholds

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    ("filename", "area", "name"),
    [
        ("kelas.yaml", 58, "Ruang Kelas"),
        ("lobi_lantai_dasar.yaml", 180, "Lobi Lantai Dasar"),
        ("selasar_lantai_7.yaml", 98, "Selasar Lantai 7"),
    ],
)
def test_load_area_configs(filename, area, name):
    config = AreaConfig.load(ROOT / "configs" / filename)
    assert config.name == name
    assert config.area_m2 == area
    assert config.thresholds == DensityThresholds(0.316, 0.474)
    assert config.resize == (1280, 720)
    assert len(config.roi) == 4


def test_from_dict_defaults():
    config = AreaConfig.from_dict({"name": "Test", "area_m2": 10})
    assert config.thresholds == DensityThresholds()
    assert config.resize == (1280, 720)
    assert config.roi[0] == (0.0, 0.0)


@pytest.mark.parametrize(
    "data",
    [
        {},
        {"name": "", "area_m2": 10},
        {"name": "Test", "area_m2": 0},
        {"name": "Test", "area_m2": 10, "resize": [0, 720]},
        {"name": "Test", "area_m2": 10, "roi": [[0, 0], [1, 0]]},
        {"name": "Test", "area_m2": 10, "roi": [[0, 0], [1, 0], [1.2, 1.0]]},
        {"name": "Test", "area_m2": 10, "thresholds": {"low_max": 0.5, "medium_max": 0.4}},
    ],
)
def test_invalid_configs_raise(data):
    with pytest.raises(ConfigError):
        AreaConfig.from_dict(data)


def test_missing_config_file_raises(tmp_path):
    with pytest.raises(ConfigError):
        AreaConfig.load(tmp_path / "missing.yaml")
