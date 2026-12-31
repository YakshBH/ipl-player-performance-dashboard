"""Unit tests for cricket KPI metric helpers in src.metrics."""

from src.metrics import compute_batting_average


def test_batting_average_normal_and_zero_dismissals():
    assert compute_batting_average(5439, 142) == 38.30
    assert compute_batting_average(45, 0) is None
