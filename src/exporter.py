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

def export_data_quality_summary(
    summary: dict[str, int],
    validations: dict[str, bool],
    bat_career: pd.DataFrame,
    bowl_career: pd.DataFrame,
    output_path: Path,
) -> Path:
    """Write machine-readable data quality and edge-case metrics to JSON."""
    payload = {
        "pipeline_counts": summary,
        "validations": validations,
        "edge_cases": {
            "not_out_only_batters": int((bat_career["dismissals"] == 0).sum()),
            "zero_balls_faced_batters": int((bat_career["balls_faced"] == 0).sum()),
            "zero_wicket_bowlers": int((bowl_career["wickets"] == 0).sum()),
        },
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return output_path
