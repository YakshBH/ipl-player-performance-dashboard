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

def test_sql_five_players_verification_parity():
    res = run_sql_checks()
    fp = res["five_players"].set_index("player_name")
    assert int(fp.loc["MS Dhoni", "career_runs"]) == 5439
    assert int(fp.loc["YS Chahal", "career_wickets"]) == 233
    assert int(fp.loc["JJ Bumrah", "career_wickets"]) == 187

def test_sql_season_leaders_coverage():
    res = run_sql_checks()
    leaders = res["season_leaders"]
    assert len(leaders) == 10
    assert int(leaders["season_year"].max()) == 2026

def test_sql_top_batters_and_bowlers_return_top_10():
    res = run_sql_checks()
    assert len(res["top_batters"]) == 10
    assert len(res["top_bowlers"]) == 10

def test_sql_nullif_prevents_economy_error_for_ms_dhoni():
    res = run_sql_checks()
    fp = res["five_players"].set_index("player_name")
    assert fp.loc["MS Dhoni", "economy_rate"] is None or str(fp.loc["MS Dhoni", "economy_rate"]) == "nan"
