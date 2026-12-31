"""Unit tests for cricket KPI metric helpers in src.metrics."""

from src.metrics import compute_batting_average


def test_batting_average_normal_and_zero_dismissals():
    assert compute_batting_average(5439, 142) == 38.30
    assert compute_batting_average(45, 0) is None

from src.metrics import compute_strike_rate


def test_strike_rate_normal_and_zero_balls():
    assert compute_strike_rate(9336, 6926) == 134.80
    assert compute_strike_rate(0, 0) is None
