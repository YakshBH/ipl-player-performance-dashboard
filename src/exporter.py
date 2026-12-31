"""Additional export helpers for venue dimensions and JSON quality reports."""

from __future__ import annotations
import json
from pathlib import Path
import pandas as pd


def build_dim_venue(dim_match: pd.DataFrame) -> pd.DataFrame:
    """Build a clean dim_venue dimension table from cleaned matches."""
    venues = (
        dim_match.groupby(["venue", "city"], as_index=False)
        .agg(matches_hosted=("match_id", "nunique"))
        .sort_values(["matches_hosted", "venue"], ascending=[False, True])
        .reset_index(drop=True)
    )
    venues.insert(0, "venue_id", range(1, len(venues) + 1))
    return venues
