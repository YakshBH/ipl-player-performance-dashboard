"""Unit tests for cricket KPI metric helpers in src.metrics."""

from src.metrics import compute_batting_average


def test_batting_average_normal_and_zero_dismissals():
    assert compute_batting_average(5439, 142) == 38.30
    assert compute_batting_average(45, 0) is None

from src.metrics import compute_strike_rate


def test_strike_rate_normal_and_zero_balls():
    assert compute_strike_rate(9336, 6926) == 134.80
    assert compute_strike_rate(0, 0) is None

from src.metrics import compute_boundary_percentage


def test_boundary_percentage_calculation():
    assert compute_boundary_percentage(10, 5, 100) == 70.0
    assert compute_boundary_percentage(0, 0, 0) is None

from src.metrics import compute_economy_rate


def test_economy_rate_normal_and_zero_balls():
    assert compute_economy_rate(4441, 3631) == 7.34
    assert compute_economy_rate(10, 0) is None

from src.metrics import compute_bowling_average


def test_bowling_average_normal_and_zero_wickets():
    assert compute_bowling_average(5417, 233) == 23.25
    assert compute_bowling_average(30, 0) is None

from src.metrics import compute_bowling_strike_rate


def test_bowling_strike_rate_normal_and_zero_wickets():
    assert compute_bowling_strike_rate(4037, 233) == 17.33
    assert compute_bowling_strike_rate(24, 0) is None

from src.metrics import format_overs


def test_format_overs_cricket_notation():
    assert format_overs(0) == "0.0"
    assert format_overs(20) == "3.2"
    assert format_overs(4037) == "672.5"

from src.metrics import compute_dot_ball_percentage


def test_dot_ball_percentage():
    assert compute_dot_ball_percentage(12, 24) == 50.0
    assert compute_dot_ball_percentage(0, 0) is None
