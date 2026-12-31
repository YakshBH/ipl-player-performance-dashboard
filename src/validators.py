"""Data quality and consistency validators for cleaned IPL star-schema outputs."""

from __future__ import annotations
import pandas as pd


def validate_no_duplicate_matches(dim_match: pd.DataFrame) -> bool:
    """Ensure match_id is unique in dim_match."""
    return bool(dim_match["match_id"].is_unique)

def validate_non_negative_metrics(fact_batting: pd.DataFrame, fact_bowling: pd.DataFrame) -> bool:
    """Verify core batting and bowling counts are non-negative."""
    bat_ok = bool((fact_batting[["runs", "balls_faced", "innings" if "innings" in fact_batting else "batting_innings"]] >= 0).all().all())
    bowl_ok = bool((fact_bowling[["wickets", "legal_balls", "bowling_runs_conceded"]] >= 0).all().all())
    return bat_ok and bowl_ok
