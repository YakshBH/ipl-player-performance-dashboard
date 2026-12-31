"""Data quality and consistency validators for cleaned IPL star-schema outputs."""

from __future__ import annotations
import pandas as pd


def validate_no_duplicate_matches(dim_match: pd.DataFrame) -> bool:
    """Ensure match_id is unique in dim_match."""
    return bool(dim_match["match_id"].is_unique)
