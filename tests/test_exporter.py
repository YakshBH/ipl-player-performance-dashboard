"""Unit tests for src.exporter helpers."""

import json
from pathlib import Path
import pandas as pd
from src.exporter import build_dim_venue


def test_build_dim_venue_aggregates_matches_hosted():
    df = pd.DataFrame(
        [
            {"match_id": 1, "venue": "Wankhede", "city": "Mumbai"},
            {"match_id": 2, "venue": "Wankhede", "city": "Mumbai"},
            {"match_id": 3, "venue": "Chepauk", "city": "Chennai"},
        ]
    )
    out = build_dim_venue(df)
    assert list(out["venue"]) == ["Wankhede", "Chepauk"]
    assert list(out["matches_hosted"]) == [2, 1]
