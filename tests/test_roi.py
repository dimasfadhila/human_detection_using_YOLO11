import pytest

from crowd_detection.roi import is_point_in_polygon, roi_to_polygon


def test_full_frame_roi_contains_any_point():
    polygon = roi_to_polygon([(0, 0), (1, 0), (1, 1), (0, 1)], 1280, 720)
    assert is_point_in_polygon(0, 0, polygon)
    assert is_point_in_polygon(640, 360, polygon)
    assert is_point_in_polygon(1279, 719, polygon)


def test_custom_roi_filters_points():
    roi = [(0.25, 0.25), (0.75, 0.25), (0.75, 0.75), (0.25, 0.75)]
    polygon = roi_to_polygon(roi, 100, 100)
    assert is_point_in_polygon(50, 50, polygon)
    assert is_point_in_polygon(25, 25, polygon)  # boundary counts as inside
    assert not is_point_in_polygon(10, 50, polygon)
    assert not is_point_in_polygon(90, 90, polygon)


def test_roi_requires_positive_dimensions():
    with pytest.raises(ValueError):
        roi_to_polygon([(0, 0), (1, 0), (1, 1)], 0, 720)
