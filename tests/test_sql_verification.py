"""Integration tests verifying SQL analytics parity with Python ETL outputs."""

from src.sql_verification import run_sql_checks


def test_sql_top_batters_matches_kohli_lead():
    res = run_sql_checks()
    top = res["top_batters"]
    assert top.iloc[0]["player_name"] == "V Kohli"
    assert int(top.iloc[0]["total_runs"]) == 9336

def test_sql_bowler_rank_ties_handled():
    res = run_sql_checks()
    bowl = res["top_bowlers"]
    tied = bowl[bowl["total_wickets"] == 187]
    assert len(tied) == 2
    assert set(tied["wickets_rank"]) == {5}
    assert set(tied["wickets_dense_rank"]) == {5}
