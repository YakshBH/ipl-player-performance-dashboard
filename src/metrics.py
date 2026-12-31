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
