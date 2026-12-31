"""Tests for star-schema data quality validators."""

from pathlib import Path
import pandas as pd
from src.validators import validate_no_duplicate_matches

POWERBI_DIR = Path(__file__).resolve().parent.parent / "data" / "powerbi"


def test_dim_match_has_unique_match_ids():
    df = pd.read_csv(POWERBI_DIR / "dim_match.csv")
    assert validate_no_duplicate_matches(df)
