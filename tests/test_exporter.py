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

from src.exporter import export_data_quality_summary


def test_export_data_quality_summary_writes_valid_json(tmp_path: Path):
    bat = pd.DataFrame([{"dismissals": 0, "balls_faced": 0}, {"dismissals": 5, "balls_faced": 40}])
    bowl = pd.DataFrame([{"wickets": 0}, {"wickets": 10}])
    out_file = tmp_path / 'dq.json'
    export_data_quality_summary({"matches": 10}, {"unique_matches": True}, bat, bowl, out_file)
    data = json.loads(out_file.read_text(encoding="utf-8"))
    assert data["edge_cases"]["not_out_only_batters"] == 1
    assert data["edge_cases"]["zero_balls_faced_batters"] == 1
    assert data["edge_cases"]["zero_wicket_bowlers"] == 1
