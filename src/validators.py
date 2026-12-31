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

def validate_season_range(dim_season: pd.DataFrame, min_year: int = 2008, max_year: int = 2026) -> bool:
    """Verify season_year values lie within expected IPL history."""
    years = dim_season["season_year"]
    return bool((years >= min_year).all() and (years <= max_year).all())

def validate_not_out_consistency(fact_batting: pd.DataFrame) -> bool:
    """Verify not_outs + dismissals equals batting_innings for every batter."""
    lhs = fact_batting["not_outs"] + fact_batting["dismissals"]
    return bool((lhs == fact_batting["batting_innings"]).all())

def validate_overs_notation(fact_bowling: pd.DataFrame) -> bool:
    """Verify cricket overs string matches legal_balls (e.g., 672.5 -> 672*6 + 5 == 4037)."""
    for balls, ov in zip(fact_bowling['legal_balls'], fact_bowling['overs']):
        whole, rem = str(ov).split('.')
        if int(whole) * 6 + int(rem) != int(balls):
            return False
    return True

def validate_rank_ordering(fact_batting: pd.DataFrame, fact_bowling: pd.DataFrame) -> bool:
    """Verify DENSE_RANK never exceeds standard RANK when ties exist."""
    bat_ok = bool((fact_batting["runs_dense_rank"] <= fact_batting["runs_rank"]).all())
    bowl_ok = bool((fact_bowling["wickets_dense_rank"] <= fact_bowling["wickets_rank"]).all())
    return bat_ok and bowl_ok

def run_all_validations(
    dim_match: pd.DataFrame,
    dim_season: pd.DataFrame,
    fact_batting: pd.DataFrame,
    fact_bowling: pd.DataFrame,
) -> dict[str, bool]:
    """Run all dataset validation assertions and return a status mapping."""
    return {
        "unique_matches": validate_no_duplicate_matches(dim_match),
        "non_negative_metrics": validate_non_negative_metrics(fact_batting, fact_bowling),
        "season_range": validate_season_range(dim_season),
        "not_out_consistency": validate_not_out_consistency(fact_batting),
        "overs_notation": validate_overs_notation(fact_bowling),
        "rank_ordering": validate_rank_ordering(fact_batting, fact_bowling),
    }
