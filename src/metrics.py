"""Reusable cricket KPI calculation functions with divide-by-zero protection."""

from __future__ import annotations
import pandas as pd


def safe_divide(numerator: float, denominator: float, scale: float = 1.0, decimals: int = 2) -> float | None:
    """Safely divide numerator by denominator, returning None for missing or zero denominators."""
    if denominator is None or pd.isna(denominator) or denominator <= 0:
        return None
    if numerator is None or pd.isna(numerator):
        return None
    return round((float(numerator) * scale) / float(denominator), decimals)

def compute_batting_average(runs: int | float, dismissals: int | float) -> float | None:
    """Return batting average (runs / dismissals), or None if never dismissed."""
    return safe_divide(runs, dismissals, scale=1.0, decimals=2)

def compute_strike_rate(runs: int | float, balls_faced: int | float) -> float | None:
    """Return batting strike rate ((runs * 100) / balls_faced), or None if zero balls."""
    return safe_divide(runs, balls_faced, scale=100.0, decimals=2)

def compute_boundary_percentage(fours: int, sixes: int, total_runs: int) -> float | None:
    """Return percentage of total runs scored via 4s and 6s."""
    boundary_runs = int(fours) * 4 + int(sixes) * 6
    return safe_divide(boundary_runs, total_runs, scale=100.0, decimals=2)

def compute_economy_rate(runs_conceded: int | float, legal_balls: int | float) -> float | None:
    """Return bowling economy rate ((runs_conceded * 6) / legal_balls)."""
    return safe_divide(runs_conceded, legal_balls, scale=6.0, decimals=2)

def compute_bowling_average(runs_conceded: int | float, wickets: int | float) -> float | None:
    """Return bowling average (runs_conceded / wickets), or None when wickets is zero."""
    return safe_divide(runs_conceded, wickets, scale=1.0, decimals=2)

def compute_bowling_strike_rate(legal_balls: int | float, wickets: int | float) -> float | None:
    """Return balls bowled per wicket (legal_balls / wickets)."""
    return safe_divide(legal_balls, wickets, scale=1.0, decimals=2)

def format_overs(legal_balls: int) -> str:
    """Convert legal ball count into standard cricket overs notation (e.g., 20 -> '3.2')."""
    balls = int(legal_balls)
    return f"{balls // 6}.{balls % 6}"

def compute_dot_ball_percentage(dot_balls: int | float, legal_balls: int | float) -> float | None:
    """Return percentage of legal deliveries that were dot balls."""
    return safe_divide(dot_balls, legal_balls, scale=100.0, decimals=2)
