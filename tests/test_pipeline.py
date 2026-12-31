"""Unit tests covering the required IPL Project #21 edge cases and 5-player verification."""

import math
from pathlib import Path
import pandas as pd

from src.etl_pipeline import (
    add_ranks,
    clean_deliveries,
    clean_matches,
    compute_batting_innings,
    compute_bowling_innings,
    safe_divide,
    summarize_batting,
    summarize_bowling,
    verify_five_players,
)

BASE_DIR = Path(__file__).resolve().parent.parent


def test_not_out_innings_average():
    """Not-out innings should not count as dismissals; 0 dismissals yields None average."""
    matches = clean_matches(
        pd.DataFrame(
            [
                {
                    "match_id": 1,
                    "season": "2024",
                    "city": "Chennai",
                    "date": "2024-04-01",
                    "match_type": "League",
                    "player_of_match": "P1",
                    "venue": "Chepauk",
                    "team1": "Chennai Super Kings",
                    "team2": "Mumbai Indians",
                    "toss_winner": "Chennai Super Kings",
                    "toss_decision": "bat",
                    "winner": "Chennai Super Kings",
                    "result": "runs",
                    "result_margin": 10,
                    "target_runs": 180,
                    "target_overs": 20,
                    "super_over": "N",
                    "method": "",
                }
            ]
        )
    )
    deliveries = clean_deliveries(
        pd.DataFrame(
            [
                {
                    "match_id": 1,
                    "inning": 1,
                    "batting_team": "Chennai Super Kings",
                    "bowling_team": "Mumbai Indians",
                    "over": 19,
                    "ball": 1,
                    "batter": "MS Dhoni",
                    "bowler": "JJ Bumrah",
                    "non_striker": "RA Jadeja",
                    "batsman_runs": 6,
                    "extra_runs": 0,
                    "total_runs": 6,
                    "wide_runs": 0,
                    "noball_runs": 0,
                    "bye_runs": 0,
                    "legbye_runs": 0,
                    "penalty_runs": 0,
                    "extras_type": "",
                    "is_wicket": 0,
                    "player_dismissed": None,
                    "dismissal_kind": None,
                    "fielder": None,
                    "is_super_over": False,
                }
            ]
        ),
        matches,
    )
    bat_inn = compute_batting_innings(deliveries)
    summary = summarize_batting(bat_inn, ["player_name"])
    assert int(summary["not_outs"].iloc[0]) == 1
    assert int(summary["dismissals"].iloc[0]) == 0
    assert pd.isna(summary["batting_average"].iloc[0])
    assert float(summary["strike_rate"].iloc[0]) == 600.0


def test_ties_in_rank():
    """Tied players receive identical RANK and DENSE_RANK values."""
    df = pd.DataFrame(
        [
            {"player_name": "A", "wickets": 200},
            {"player_name": "B", "wickets": 187},
            {"player_name": "C", "wickets": 187},
            {"player_name": "D", "wickets": 170},
        ]
    )
    ranked = add_ranks(df, "wickets", "wickets")
    assert list(ranked["wickets_rank"]) == [1, 2, 2, 4]
    assert list(ranked["wickets_dense_rank"]) == [1, 2, 2, 3]


def test_missing_or_zero_balls_data():
    """Zero or missing balls/wickets denominators must return None safely without ZeroDivisionError."""
    assert safe_divide(12, 0, scale=100.0) is None
    assert safe_divide(20, None, scale=6.0) is None
    assert safe_divide(20, float("nan"), scale=6.0) is None
    assert math.isclose(safe_divide(30, 15, scale=100.0), 200.0)

    # Wide-only delivery means 0 balls faced and 0 legal balls
    matches = clean_matches(
        pd.DataFrame(
            [
                {
                    "match_id": 2,
                    "season": "2024",
                    "city": None,
                    "date": "2024-04-02",
                    "match_type": "League",
                    "player_of_match": None,
                    "venue": "Wankhede",
                    "team1": "Mumbai Indians",
                    "team2": "Royal Challengers Bangalore",
                    "toss_winner": "Mumbai Indians",
                    "toss_decision": "field",
                    "winner": "Mumbai Indians",
                    "result": "wickets",
                    "result_margin": 5,
                    "target_runs": 150,
                    "target_overs": 20,
                    "super_over": "N",
                    "method": "",
                }
            ]
        )
    )
    deliveries = clean_deliveries(
        pd.DataFrame(
            [
                {
                    "match_id": 2,
                    "inning": 1,
                    "batting_team": "Royal Challengers Bangalore",
                    "bowling_team": "Mumbai Indians",
                    "over": 0,
                    "ball": 1,
                    "batter": "Batter X",
                    "bowler": "Bowler Y",
                    "non_striker": "Batter Z",
                    "batsman_runs": 0,
                    "extra_runs": 1,
                    "total_runs": 1,
                    "wide_runs": 1,
                    "noball_runs": 0,
                    "bye_runs": 0,
                    "legbye_runs": 0,
                    "penalty_runs": 0,
                    "extras_type": "wides",
                    "is_wicket": 0,
                    "player_dismissed": None,
                    "dismissal_kind": None,
                    "fielder": None,
                    "is_super_over": False,
                }
            ]
        ),
        matches,
    )
    bat = summarize_batting(compute_batting_innings(deliveries), ["player_name"])
    bowl = summarize_bowling(compute_bowling_innings(deliveries), ["player_name"])
    assert int(bat["balls_faced"].iloc[0]) == 0
    assert pd.isna(bat["strike_rate"].iloc[0])
    assert int(bowl["legal_balls"].iloc[0]) == 0
    assert pd.isna(bowl["economy_rate"].iloc[0])


def test_five_players_match_official_stats():
    """Generated career Power BI tables match the 5 benchmark players against official IPL stats."""
    powerbi_dir = BASE_DIR / "data" / "powerbi"
    bat_career = pd.read_csv(powerbi_dir / "fact_batting_career.csv")
    bowl_career = pd.read_csv(powerbi_dir / "fact_bowling_career.csv")
    verification = verify_five_players(bat_career, bowl_career)
    assert (verification["status"] == "PASS").all(), verification.to_string()

def test_super_overs_excluded_from_career_totals():
    """Super Over deliveries (inning > 2 or is_super_over=True) must not inflate career runs."""
    matches = clean_matches(
        pd.DataFrame(
            [
                {
                    "match_id": 99,
                    "season": "2020/21",
                    "city": "Dubai",
                    "date": "2020-10-18",
                    "match_type": "League",
                    "player_of_match": "P1",
                    "venue": "Dubai",
                    "team1": "Mumbai Indians",
                    "team2": "Kings XI Punjab",
                    "toss_winner": "Mumbai Indians",
                    "toss_decision": "bat",
                    "winner": "Kings XI Punjab",
                    "result": "tie",
                    "result_margin": 0,
                    "target_runs": 177,
                    "target_overs": 20,
                    "super_over": "Y",
                    "method": "",
                }
            ]
        )
    )
    deliveries = clean_deliveries(
        pd.DataFrame(
            [
                {
                    "match_id": 99,
                    "inning": 3,
                    "batting_team": "Kings XI Punjab",
                    "bowling_team": "Mumbai Indians",
                    "over": 0,
                    "ball": 1,
                    "batter": "KL Rahul",
                    "bowler": "JJ Bumrah",
                    "non_striker": "MA Agarwal",
                    "batsman_runs": 6,
                    "extra_runs": 0,
                    "total_runs": 6,
                    "wide_runs": 0,
                    "noball_runs": 0,
                    "bye_runs": 0,
                    "legbye_runs": 0,
                    "penalty_runs": 0,
                    "extras_type": "",
                    "is_wicket": 0,
                    "player_dismissed": None,
                    "dismissal_kind": None,
                    "fielder": None,
                    "is_super_over": True,
                }
            ]
        ),
        matches,
    )
    assert len(deliveries) == 0

def test_retired_hurt_not_counted_as_dismissal():
    """A batter leaving retired hurt keeps not_out=1 and dismissed=0."""
    matches = clean_matches(
        pd.DataFrame(
            [
                {
                    "match_id": 100,
                    "season": "2024",
                    "city": "Mumbai",
                    "date": "2024-04-10",
                    "match_type": "League",
                    "player_of_match": "P1",
                    "venue": "Wankhede",
                    "team1": "Mumbai Indians",
                    "team2": "Delhi Daredevils",
                    "toss_winner": "Mumbai Indians",
                    "toss_decision": "bat",
                    "winner": "Mumbai Indians",
                    "result": "runs",
                    "result_margin": 12,
                    "target_runs": 190,
                    "target_overs": 20,
                    "super_over": "N",
                    "method": "",
                }
            ]
        )
    )
    deliveries = clean_deliveries(
        pd.DataFrame(
            [
                {
                    "match_id": 100,
                    "inning": 1,
                    "batting_team": "Mumbai Indians",
                    "bowling_team": "Delhi Daredevils",
                    "over": 5,
                    "ball": 2,
                    "batter": "SA Yadav",
                    "bowler": "AR Patel",
                    "non_striker": "RG Sharma",
                    "batsman_runs": 4,
                    "extra_runs": 0,
                    "total_runs": 4,
                    "wide_runs": 0,
                    "noball_runs": 0,
                    "bye_runs": 0,
                    "legbye_runs": 0,
                    "penalty_runs": 0,
                    "extras_type": "",
                    "is_wicket": 1,
                    "player_dismissed": "SA Yadav",
                    "dismissal_kind": "retired hurt",
                    "fielder": None,
                    "is_super_over": False,
                }
            ]
        ),
        matches,
    )
    bat = summarize_batting(compute_batting_innings(deliveries), ['player_name'])
    assert int(bat["dismissals"].iloc[0]) == 0
    assert int(bat["not_outs"].iloc[0]) == 1

def test_run_out_does_not_credit_bowler_wicket():
    """Run-outs count as batter dismissals but not bowler wickets."""
    matches = clean_matches(
        pd.DataFrame(
            [
                {
                    "match_id": 101,
                    "season": "2024",
                    "city": "Bengaluru",
                    "date": "2024-04-12",
                    "match_type": "League",
                    "player_of_match": "P1",
                    "venue": "Chinnaswamy",
                    "team1": "Royal Challengers Bangalore",
                    "team2": "Chennai Super Kings",
                    "toss_winner": "Chennai Super Kings",
                    "toss_decision": "field",
                    "winner": "Chennai Super Kings",
                    "result": "wickets",
                    "result_margin": 4,
                    "target_runs": 175,
                    "target_overs": 20,
                    "super_over": "N",
                    "method": "",
                }
            ]
        )
    )
    deliveries = clean_deliveries(
        pd.DataFrame(
            [
                {
                    "match_id": 101,
                    "inning": 1,
                    "batting_team": "Royal Challengers Bangalore",
                    "bowling_team": "Chennai Super Kings",
                    "over": 10,
                    "ball": 4,
                    "batter": "V Kohli",
                    "bowler": "RA Jadeja",
                    "non_striker": "F du Plessis",
                    "batsman_runs": 1,
                    "extra_runs": 0,
                    "total_runs": 1,
                    "wide_runs": 0,
                    "noball_runs": 0,
                    "bye_runs": 0,
                    "legbye_runs": 0,
                    "penalty_runs": 0,
                    "extras_type": "",
                    "is_wicket": 1,
                    "player_dismissed": "V Kohli",
                    "dismissal_kind": "run out",
                    "fielder": "MS Dhoni",
                    "is_super_over": False,
                }
            ]
        ),
        matches,
    )
    bat = summarize_batting(compute_batting_innings(deliveries), ['player_name'])
    bowl = summarize_bowling(compute_bowling_innings(deliveries), ['player_name'])
    assert int(bat["dismissals"].iloc[0]) == 1
    assert int(bowl["wickets"].iloc[0]) == 0

def test_team_normalization_merges_historical_franchises():
    """Historical team names map to standardized franchise names."""
    from src.etl_pipeline import normalize_team
    s = pd.Series(["Royal Challengers Bangalore", "Delhi Daredevils", "Kings XI Punjab"])
    out = list(normalize_team(s))
    assert out == ["Royal Challengers Bengaluru", "Delhi Capitals", "Punjab Kings"]

def test_byes_and_legbyes_excluded_from_bowler_runs_conceded():
    """Byes and legbyes do not count against bowler runs_conceded."""
    matches = clean_matches(
        pd.DataFrame(
            [
                {
                    "match_id": 102,
                    "season": "2024",
                    "city": "Kolkata",
                    "date": "2024-04-14",
                    "match_type": "League",
                    "player_of_match": "P1",
                    "venue": "Eden Gardens",
                    "team1": "Kolkata Knight Riders",
                    "team2": "Mumbai Indians",
                    "toss_winner": "Kolkata Knight Riders",
                    "toss_decision": "bat",
                    "winner": "Kolkata Knight Riders",
                    "result": "runs",
                    "result_margin": 8,
                    "target_runs": 180,
                    "target_overs": 20,
                    "super_over": "N",
                    "method": "",
                }
            ]
        )
    )
    deliveries = clean_deliveries(
        pd.DataFrame(
            [
                {
                    "match_id": 102,
                    "inning": 1,
                    "batting_team": "Kolkata Knight Riders",
                    "bowling_team": "Mumbai Indians",
                    "over": 1,
                    "ball": 1,
                    "batter": "SP Narine",
                    "bowler": "JJ Bumrah",
                    "non_striker": "PD Salt",
                    "batsman_runs": 0,
                    "extra_runs": 4,
                    "total_runs": 4,
                    "wide_runs": 0,
                    "noball_runs": 0,
                    "bye_runs": 0,
                    "legbye_runs": 4,
                    "penalty_runs": 0,
                    "extras_type": "legbyes",
                    "is_wicket": 0,
                    "player_dismissed": None,
                    "dismissal_kind": None,
                    "fielder": None,
                    "is_super_over": False,
                }
            ]
        ),
        matches,
    )
    bowl = summarize_bowling(compute_bowling_innings(deliveries), ['player_name'])
    assert int(bowl["bowling_runs_conceded"].iloc[0]) == 0
    assert int(bowl["dot_balls"].iloc[0]) == 1

def test_non_striker_run_out_without_facing_ball():
    """A non-striker run out without facing a ball counts as an innings and dismissal."""
    matches = clean_matches(
        pd.DataFrame(
            [
                {
                    "match_id": 103,
                    "season": "2024",
                    "city": "Jaipur",
                    "date": "2024-04-16",
                    "match_type": "League",
                    "player_of_match": "P1",
                    "venue": "SMS",
                    "team1": "Rajasthan Royals",
                    "team2": "Punjab Kings",
                    "toss_winner": "Rajasthan Royals",
                    "toss_decision": "bat",
                    "winner": "Rajasthan Royals",
                    "result": "runs",
                    "result_margin": 5,
                    "target_runs": 170,
                    "target_overs": 20,
                    "super_over": "N",
                    "method": "",
                }
            ]
        )
    )
    deliveries = clean_deliveries(
        pd.DataFrame(
            [
                {
                    "match_id": 103,
                    "inning": 1,
                    "batting_team": "Rajasthan Royals",
                    "bowling_team": "Punjab Kings",
                    "over": 19,
                    "ball": 6,
                    "batter": "SV Samson",
                    "bowler": "Arshdeep Singh",
                    "non_striker": "R Parag",
                    "batsman_runs": 1,
                    "extra_runs": 0,
                    "total_runs": 1,
                    "wide_runs": 0,
                    "noball_runs": 0,
                    "bye_runs": 0,
                    "legbye_runs": 0,
                    "penalty_runs": 0,
                    "extras_type": "",
                    "is_wicket": 1,
                    "player_dismissed": "R Parag",
                    "dismissal_kind": "run out",
                    "fielder": "JM Sharma",
                    "is_super_over": False,
                }
            ]
        ),
        matches,
    )
    bat = summarize_batting(compute_batting_innings(deliveries), ['player_name']).set_index('player_name')
    assert int(bat.loc["R Parag", "batting_innings"]) == 1
    assert int(bat.loc["R Parag", "dismissals"]) == 1
    assert int(bat.loc["R Parag", "balls_faced"]) == 0
    assert pd.isna(bat.loc["R Parag", "strike_rate"])

def test_best_bowling_figures_tiebreaker_prefers_fewer_runs():
    """When wickets are tied across spells, fewer runs conceded is chosen as best figures."""
    df = pd.DataFrame(
        [
            {"match_id": 1, "player_name": "Bowler A", "bowling_innings": 1, "legal_balls": 24, "runs_conceded": 28, "wickets": 3, "dot_balls": 10},
            {"match_id": 2, "player_name": "Bowler A", "bowling_innings": 1, "legal_balls": 24, "runs_conceded": 14, "wickets": 3, "dot_balls": 12},
        ]
    )
    out = summarize_bowling(df, ["player_name"])
    assert out.iloc[0]["best_bowling_figures"] == "3/14"

def test_noball_counts_as_ball_faced_while_wide_does_not():
    """Cricket rules: no-balls count as balls faced for batters; wides do not."""
    matches = clean_matches(
        pd.DataFrame(
            [
                {
                    "match_id": 104,
                    "season": "2024",
                    "city": "Delhi",
                    "date": "2024-04-20",
                    "match_type": "League",
                    "player_of_match": "P1",
                    "venue": "Kotla",
                    "team1": "Delhi Capitals",
                    "team2": "Sunrisers Hyderabad",
                    "toss_winner": "Delhi Capitals",
                    "toss_decision": "bat",
                    "winner": "Sunrisers Hyderabad",
                    "result": "runs",
                    "result_margin": 10,
                    "target_runs": 200,
                    "target_overs": 20,
                    "super_over": "N",
                    "method": "",
                }
            ]
        )
    )
    deliveries = clean_deliveries(
        pd.DataFrame(
            [
                {"match_id": 104, "inning": 1, "batting_team": "Delhi Capitals", "bowling_team": "Sunrisers Hyderabad", "over": 0, "ball": 1, "batter": "J Fraser-McGurk", "bowler": "B Kumar", "non_striker": "DA Warner", "batsman_runs": 0, "extra_runs": 1, "total_runs": 1, "wide_runs": 1, "noball_runs": 0, "bye_runs": 0, "legbye_runs": 0, "penalty_runs": 0, "extras_type": "wides", "is_wicket": 0, "player_dismissed": None, "dismissal_kind": None, "fielder": None, "is_super_over": False},
                {"match_id": 104, "inning": 1, "batting_team": "Delhi Capitals", "bowling_team": "Sunrisers Hyderabad", "over": 0, "ball": 2, "batter": "J Fraser-McGurk", "bowler": "B Kumar", "non_striker": "DA Warner", "batsman_runs": 6, "extra_runs": 1, "total_runs": 7, "wide_runs": 0, "noball_runs": 1, "bye_runs": 0, "legbye_runs": 0, "penalty_runs": 0, "extras_type": "noballs", "is_wicket": 0, "player_dismissed": None, "dismissal_kind": None, "fielder": None, "is_super_over": False},
            ]
        ),
        matches,
    )
    bat = summarize_batting(compute_batting_innings(deliveries), ['player_name'])
    bowl = summarize_bowling(compute_bowling_innings(deliveries), ['player_name'])
    assert int(bat.iloc[0]["balls_faced"]) == 1
    assert int(bowl.iloc[0]["legal_balls"]) == 0
    assert int(bowl.iloc[0]["bowling_runs_conceded"]) == 8

def test_career_boundary_runs_formula_invariant():
    """Boundary runs must equal 4*fours + 6*sixes for every career batter."""
    bat = pd.read_csv(BASE_DIR / "data" / "powerbi" / "fact_batting_career.csv")
    assert (bat["boundary_runs"] == bat["fours"] * 4 + bat["sixes"] * 6).all()
