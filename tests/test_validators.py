"""Tests for star-schema data quality validators."""

from pathlib import Path
import pandas as pd
from src.validators import validate_no_duplicate_matches

POWERBI_DIR = Path(__file__).resolve().parent.parent / "data" / "powerbi"


def test_dim_match_has_unique_match_ids():
    df = pd.read_csv(POWERBI_DIR / "dim_match.csv")
    assert validate_no_duplicate_matches(df)

from src.validators import validate_not_out_consistency


def test_not_out_consistency_on_career_batting():
    bat = pd.read_csv(POWERBI_DIR / "fact_batting_career.csv")
    assert validate_not_out_consistency(bat)

from src.validators import validate_overs_notation


def test_overs_notation_on_career_bowling():
    bowl = pd.read_csv(POWERBI_DIR / "fact_bowling_career.csv")
    assert validate_overs_notation(bowl)

from src.validators import run_all_validations


def test_all_star_schema_validations_pass():
    res = run_all_validations(
        pd.read_csv(POWERBI_DIR / "dim_match.csv"),
        pd.read_csv(POWERBI_DIR / "dim_season.csv"),
        pd.read_csv(POWERBI_DIR / "fact_batting_career.csv"),
        pd.read_csv(POWERBI_DIR / "fact_bowling_career.csv"),
    )
    assert all(res.values()), res
