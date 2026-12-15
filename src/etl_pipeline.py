"""
IPL Player Performance Dashboard (Project #21) - ETL & Verification Pipeline.

Reads raw IPL match and ball-by-ball CSV files, cleans and normalizes fields,
handles cricket edge cases (not-out innings, rank ties, missing/zero balls),
exports star-schema CSVs ready for Power BI Desktop, and verifies 5 iconic
players against official IPL statistics.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
POWERBI_DIR = BASE_DIR / "data" / "powerbi"
REPORTS_DIR = BASE_DIR / "reports"

TEAM_NAME_MAP = {
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
    "Delhi Daredevils": "Delhi Capitals",
    "Kings XI Punjab": "Punjab Kings",
    "Rising Pune Supergiants": "Rising Pune Supergiant",
}

TEAM_SHORT_CODES = {
    "Chennai Super Kings": ("CSK", True),
    "Deccan Chargers": ("DCH", False),
    "Delhi Capitals": ("DC", True),
    "Gujarat Lions": ("GL", False),
    "Gujarat Titans": ("GT", True),
    "Kochi Tuskers Kerala": ("KTK", False),
    "Kolkata Knight Riders": ("KKR", True),
    "Lucknow Super Giants": ("LSG", True),
    "Mumbai Indians": ("MI", True),
    "Pune Warriors": ("PW", False),
    "Punjab Kings": ("PBKS", True),
    "Rajasthan Royals": ("RR", True),
    "Rising Pune Supergiant": ("RPS", False),
    "Royal Challengers Bengaluru": ("RCB", True),
    "Sunrisers Hyderabad": ("SRH", True),
}

NON_BOWLER_DISMISSALS = {
    "run out",
    "retired hurt",
    "retired out",
    "obstructing the field",
}

OFFICIAL_FIVE_PLAYERS = [
    {
        "player_name": "V Kohli",
        "full_name": "Virat Kohli",
        "official_runs": 9336,
        "official_batting_avg": 40.42,
        "official_strike_rate": 134.80,
        "official_wickets": 4,
        "official_economy": 8.80,
    },
    {
        "player_name": "RG Sharma",
        "full_name": "Rohit Sharma",
        "official_runs": 7329,
        "official_batting_avg": 29.91,
        "official_strike_rate": 132.92,
        "official_wickets": 15,
        "official_economy": 8.02,
    },
    {
        "player_name": "MS Dhoni",
        "full_name": "MS Dhoni",
        "official_runs": 5439,
        "official_batting_avg": 38.30,
        "official_strike_rate": 137.45,
        "official_wickets": 0,
        "official_economy": None,
    },
    {
        "player_name": "YS Chahal",
        "full_name": "Yuzvendra Chahal",
        "official_runs": 37,
        "official_batting_avg": 5.29,
        "official_strike_rate": 43.02,
        "official_wickets": 233,
        "official_economy": 8.05,
    },
    {
        "player_name": "JJ Bumrah",
        "full_name": "Jasprit Bumrah",
        "official_runs": 75,
        "official_batting_avg": 9.38,
        "official_strike_rate": 87.21,
        "official_wickets": 187,
        "official_economy": 7.34,
    },
]


def safe_divide(numerator: float, denominator: float, scale: float = 1.0, decimals: int = 2) -> float | None:
    """Safely divide numerator by denominator, returning None for missing or zero denominators."""
    if denominator is None or pd.isna(denominator) or denominator <= 0:
        return None
    if numerator is None or pd.isna(numerator):
        return None
    return round((float(numerator) * scale) / float(denominator), decimals)


def format_overs(legal_balls: int) -> str:
    """Convert legal ball count into standard cricket overs notation (e.g., 20 balls -> '3.2')."""
    balls = int(legal_balls)
    return f"{balls // 6}.{balls % 6}"


def normalize_team(series: pd.Series) -> pd.Series:
    """Standardize historical franchise names to current IPL names."""
    return series.astype("string").str.strip().replace(TEAM_NAME_MAP)


def parse_season_year(season_series: pd.Series, date_series: pd.Series) -> pd.Series:
    """Derive integer season year cleanly from match date or season string."""
    dates = pd.to_datetime(date_series, errors="coerce")
    years = dates.dt.year
    fallback = season_series.astype("string").str.extract(r"(\d{4})")[0].astype("Int64")
    return years.astype("Int64").fillna(fallback)


def clean_matches(matches: pd.DataFrame) -> pd.DataFrame:
    """Clean raw matches dataframe and normalize dates, teams, and missing strings."""
    df = matches.copy()
    df = df.drop_duplicates(subset=["match_id"])
    df["match_date"] = pd.to_datetime(df["date"], errors="coerce").dt.strftime("%Y-%m-%d")
    df["season_year"] = parse_season_year(df["season"], df["date"])
    df["season_label"] = df["season"].astype("string").str.strip()

    for col in ["team1", "team2", "toss_winner", "winner"]:
        df[col] = normalize_team(df[col])

    df["city"] = df["city"].fillna("Unknown").astype("string").str.strip()
    df["venue"] = df["venue"].fillna("Unknown").astype("string").str.strip()
    df["match_type"] = df["match_type"].fillna("League").astype("string").str.strip()
    df["result"] = df["result"].fillna("no result").astype("string").str.strip()
    df["super_over"] = df["super_over"].fillna("N").astype("string").str.strip().str.upper()
    return df


def clean_deliveries(deliveries: pd.DataFrame, matches_clean: pd.DataFrame) -> pd.DataFrame:
    """Clean raw ball-by-ball deliveries and attach match season metadata."""
    df = deliveries.copy()

    numeric_cols = [
        "batsman_runs",
        "extra_runs",
        "total_runs",
        "wide_runs",
        "noball_runs",
        "bye_runs",
        "legbye_runs",
        "penalty_runs",
        "is_wicket",
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)
        else:
            df[col] = 0

    df["batter"] = df["batter"].astype("string").str.strip()
    df["bowler"] = df["bowler"].astype("string").str.strip()
    df["non_striker"] = df["non_striker"].astype("string").str.strip()
    df["player_dismissed"] = df["player_dismissed"].astype("string").str.strip()
    df["dismissal_kind"] = df["dismissal_kind"].fillna("").astype("string").str.strip().str.lower()
    df["batting_team"] = normalize_team(df["batting_team"])
    df["bowling_team"] = normalize_team(df["bowling_team"])

    # Exclude Super Overs from standard batting and bowling aggregates
    super_over_flag = df["is_super_over"].fillna(False).astype(bool)
    df = df[(~super_over_flag) & (df["inning"].isin([1, 2]))].copy()

    # Merge season_year and match_date from cleaned matches
    match_meta = matches_clean[["match_id", "season_year", "match_date"]].drop_duplicates("match_id")
    df = df.merge(match_meta, on="match_id", how="inner")

    # Cricket delivery flags
    df["is_ball_faced"] = (df["wide_runs"] == 0).astype(int)
    df["is_legal_ball"] = ((df["wide_runs"] == 0) & (df["noball_runs"] == 0)).astype(int)
    df["bowler_runs_conceded"] = df["batsman_runs"] + df["wide_runs"] + df["noball_runs"]
    df["is_bowler_wicket"] = (
        (df["is_wicket"] == 1) & (~df["dismissal_kind"].isin(NON_BOWLER_DISMISSALS))
    ).astype(int)
    df["is_four"] = ((df["batsman_runs"] == 4) & (df["is_ball_faced"] == 1)).astype(int)
    df["is_six"] = ((df["batsman_runs"] == 6) & (df["is_ball_faced"] == 1)).astype(int)
    df["is_dot_ball"] = ((df["is_legal_ball"] == 1) & (df["bowler_runs_conceded"] == 0)).astype(int)
    return df


def compute_batting_innings(deliveries_clean: pd.DataFrame) -> pd.DataFrame:
    """Aggregate batting performance at (match_id, season_year, batter) grain."""
    bat_agg = (
        deliveries_clean.groupby(["match_id", "season_year", "match_date", "batting_team", "bowling_team", "batter"], as_index=False)
        .agg(
            runs=("batsman_runs", "sum"),
            balls_faced=("is_ball_faced", "sum"),
            fours=("is_four", "sum"),
            sixes=("is_six", "sum"),
        )
        .rename(columns={"batter": "player_name", "batting_team": "team", "bowling_team": "opponent"})
    )

    # Official dismissals (retired hurt does not count as a dismissal)
    dismissals_df = deliveries_clean[
        (deliveries_clean["is_wicket"] == 1)
        & (deliveries_clean["player_dismissed"].notna())
        & (deliveries_clean["dismissal_kind"] != "retired hurt")
    ]
    out_counts = (
        dismissals_df.groupby(["match_id", "player_dismissed"], as_index=False)
        .size()
        .rename(columns={"player_dismissed": "player_name", "size": "dismissed"})
    )
    out_counts["dismissed"] = out_counts["dismissed"].clip(upper=1)

    # Also capture rare cases where a non-striker was run out without facing a ball
    dismissed_only = dismissals_df[
        ["match_id", "season_year", "match_date", "batting_team", "bowling_team", "player_dismissed"]
    ].drop_duplicates(["match_id", "player_dismissed"]).rename(
        columns={"player_dismissed": "player_name", "batting_team": "team", "bowling_team": "opponent"}
    )
    bat_full = bat_agg.merge(
        dismissed_only,
        on=["match_id", "season_year", "match_date", "team", "opponent", "player_name"],
        how="outer",
    )
    for col in ["runs", "balls_faced", "fours", "sixes"]:
        bat_full[col] = bat_full[col].fillna(0).astype(int)

    bat_full = bat_full.merge(out_counts, on=["match_id", "player_name"], how="left")
    bat_full["dismissed"] = bat_full["dismissed"].fillna(0).astype(int)
    bat_full["batting_innings"] = 1
    bat_full["not_out"] = (1 - bat_full["dismissed"]).clip(lower=0)
    return bat_full


def compute_bowling_innings(deliveries_clean: pd.DataFrame) -> pd.DataFrame:
    """Aggregate bowling performance at (match_id, season_year, bowler) grain."""
    bowl_agg = (
        deliveries_clean.groupby(["match_id", "season_year", "match_date", "bowling_team", "batting_team", "bowler"], as_index=False)
        .agg(
            legal_balls=("is_legal_ball", "sum"),
            runs_conceded=("bowler_runs_conceded", "sum"),
            wickets=("is_bowler_wicket", "sum"),
            dot_balls=("is_dot_ball", "sum"),
        )
        .rename(columns={"bowler": "player_name", "bowling_team": "team", "batting_team": "opponent"})
    )
    bowl_agg["bowling_innings"] = 1
    return bowl_agg


def summarize_batting(df: pd.DataFrame, group_cols: list[str]) -> pd.DataFrame:
    """Compute batting KPIs (including not-out average & safe zero-ball strike rate) for any grain."""
    agg = (
        df.groupby(group_cols, as_index=False)
        .agg(
            batting_matches=("match_id", "nunique"),
            batting_innings=("batting_innings", "sum"),
            not_outs=("not_out", "sum"),
            dismissals=("dismissed", "sum"),
            runs=("runs", "sum"),
            balls_faced=("balls_faced", "sum"),
            highest_score=("runs", "max"),
            fours=("fours", "sum"),
            sixes=("sixes", "sum"),
            fifties=("runs", lambda s: int(((s >= 50) & (s < 100)).sum())),
            hundreds=("runs", lambda s: int((s >= 100).sum())),
        )
    )
    agg["boundary_runs"] = agg["fours"] * 4 + agg["sixes"] * 6
    agg["batting_average"] = [safe_divide(r, d) for r, d in zip(agg["runs"], agg["dismissals"])]
    agg["strike_rate"] = [safe_divide(r, b, scale=100.0) for r, b in zip(agg["runs"], agg["balls_faced"])]
    agg["boundary_pct"] = [safe_divide(br, r, scale=100.0) for br, r in zip(agg["boundary_runs"], agg["runs"])]
    return agg


def summarize_bowling(df: pd.DataFrame, group_cols: list[str]) -> pd.DataFrame:
    """Compute bowling KPIs (economy, bowling avg, strike rate, best figures) for any grain."""
    # Determine best bowling figures per group (highest wickets, then fewest runs conceded)
    sorted_df = df.sort_values(["wickets", "runs_conceded"], ascending=[False, True])
    best_figs = sorted_df.drop_duplicates(subset=group_cols)[group_cols + ["wickets", "runs_conceded"]].copy()
    best_figs["best_bowling_figures"] = (
        best_figs["wickets"].astype(int).astype(str) + "/" + best_figs["runs_conceded"].astype(int).astype(str)
    )
    best_figs = best_figs[group_cols + ["best_bowling_figures"]]

    agg = (
        df.groupby(group_cols, as_index=False)
        .agg(
            bowling_matches=("match_id", "nunique"),
            bowling_innings=("bowling_innings", "sum"),
            legal_balls=("legal_balls", "sum"),
            bowling_runs_conceded=("runs_conceded", "sum"),
            wickets=("wickets", "sum"),
            dot_balls=("dot_balls", "sum"),
        )
    )
    agg = agg.merge(best_figs, on=group_cols, how="left")
    agg["overs"] = agg["legal_balls"].apply(format_overs)
    agg["bowling_average"] = [safe_divide(rc, w) for rc, w in zip(agg["bowling_runs_conceded"], agg["wickets"])]
    agg["economy_rate"] = [safe_divide(rc, lb, scale=6.0) for rc, lb in zip(agg["bowling_runs_conceded"], agg["legal_balls"])]
    agg["bowling_strike_rate"] = [safe_divide(lb, w) for lb, w in zip(agg["legal_balls"], agg["wickets"])]
    return agg


def add_ranks(df: pd.DataFrame, metric_col: str, prefix: str, partition_col: str | None = None) -> pd.DataFrame:
    """Add standard RANK() (min) and DENSE_RANK() (dense) columns handling ties cleanly."""
    out = df.copy()
    if partition_col:
        grp = out.groupby(partition_col)[metric_col]
        out[f"{prefix}_rank"] = grp.rank(method="min", ascending=False).astype(int)
        out[f"{prefix}_dense_rank"] = grp.rank(method="dense", ascending=False).astype(int)
    else:
        out[f"{prefix}_rank"] = out[metric_col].rank(method="min", ascending=False).astype(int)
        out[f"{prefix}_dense_rank"] = out[metric_col].rank(method="dense", ascending=False).astype(int)
    return out


def build_dimensions(
    matches_clean: pd.DataFrame,
    bat_career: pd.DataFrame,
    bowl_career: pd.DataFrame,
    player_meta_path: Path,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Create dim_player, dim_season, dim_team, and dim_match tables."""
    all_players = sorted(set(bat_career["player_name"]).union(set(bowl_career["player_name"])))
    dim_player = pd.DataFrame({"player_name": all_players})
    dim_player.insert(0, "player_id", range(1, len(dim_player) + 1))

    if player_meta_path.exists():
        meta = pd.read_csv(player_meta_path).drop_duplicates("player_name")
        dim_player = dim_player.merge(meta, on="player_name", how="left")
    else:
        dim_player["full_name"] = dim_player["player_name"]
        dim_player["image_url"] = ""

    dim_player["full_name"] = dim_player["full_name"].fillna(dim_player["player_name"])
    dim_player["image_url"] = dim_player["image_url"].fillna("")

    # Classify primary role for Power BI slicers
    bat_set = set(bat_career[bat_career["runs"] >= 100]["player_name"])
    bowl_set = set(bowl_career[bowl_career["wickets"] >= 10]["player_name"])

    def classify_role(name: str) -> str:
        in_bat = name in bat_set
        in_bowl = name in bowl_set
        if in_bat and in_bowl:
            return "All-Rounder"
        if in_bowl:
            return "Bowler"
        if in_bat:
            return "Batter"
        # Fallback for players with modest appearances
        b_balls = int(bat_career.loc[bat_career["player_name"] == name, "balls_faced"].sum())
        w_balls = int(bowl_career.loc[bowl_career["player_name"] == name, "legal_balls"].sum())
        if w_balls > b_balls and b_balls < 30:
            return "Bowler"
        if w_balls > 0 and b_balls > 0:
            return "All-Rounder"
        return "Batter"

    dim_player["primary_role"] = dim_player["player_name"].apply(classify_role)
    dim_player = dim_player[["player_id", "player_name", "full_name", "primary_role", "image_url"]]

    # dim_season
    dim_season = (
        matches_clean[["season_year", "season_label"]]
        .drop_duplicates("season_year")
        .sort_values("season_year")
        .reset_index(drop=True)
    )
    dim_season.insert(0, "season_id", range(1, len(dim_season) + 1))

    # dim_team (normalized franchises)
    teams_sorted = sorted(TEAM_SHORT_CODES.keys())
    dim_team = pd.DataFrame(
        [
            {
                "team_id": idx,
                "team_name": t,
                "short_code": TEAM_SHORT_CODES[t][0],
                "is_active": TEAM_SHORT_CODES[t][1],
            }
            for idx, t in enumerate(teams_sorted, start=1)
        ]
    )

    # dim_match
    dim_match = matches_clean[
        [
            "match_id",
            "season_year",
            "match_date",
            "match_type",
            "city",
            "venue",
            "team1",
            "team2",
            "toss_winner",
            "toss_decision",
            "winner",
            "player_of_match",
            "result",
            "result_margin",
        ]
    ].sort_values(["match_date", "match_id"]).reset_index(drop=True)

    return dim_player, dim_season, dim_team, dim_match


def verify_five_players(bat_career: pd.DataFrame, bowl_career: pd.DataFrame) -> pd.DataFrame:
    """Verify calculated totals for 5 iconic IPL players against official stats."""
    rows: list[dict[str, Any]] = []
    for ref in OFFICIAL_FIVE_PLAYERS:
        name = ref["player_name"]
        b_row = bat_career[bat_career["player_name"] == name]
        w_row = bowl_career[bowl_career["player_name"] == name]

        calc_runs = int(b_row["runs"].iloc[0]) if not b_row.empty else 0
        calc_avg = b_row["batting_average"].iloc[0] if not b_row.empty else None
        calc_sr = b_row["strike_rate"].iloc[0] if not b_row.empty else None
        calc_wkts = int(w_row["wickets"].iloc[0]) if not w_row.empty else 0
        calc_econ = w_row["economy_rate"].iloc[0] if not w_row.empty else None

        runs_match = calc_runs == ref["official_runs"]
        avg_match = (calc_avg == ref["official_batting_avg"]) or (pd.isna(calc_avg) and ref["official_batting_avg"] is None)
        sr_match = (calc_sr == ref["official_strike_rate"]) or (pd.isna(calc_sr) and ref["official_strike_rate"] is None)
        wkts_match = calc_wkts == ref["official_wickets"]
        econ_match = (calc_econ == ref["official_economy"]) or (
            (calc_econ is None or pd.isna(calc_econ)) and ref["official_economy"] is None
        )

        rows.append(
            {
                "player_name": name,
                "full_name": ref["full_name"],
                "calc_runs": calc_runs,
                "official_runs": ref["official_runs"],
                "calc_batting_avg": calc_avg,
                "official_batting_avg": ref["official_batting_avg"],
                "calc_strike_rate": calc_sr,
                "official_strike_rate": ref["official_strike_rate"],
                "calc_wickets": calc_wkts,
                "official_wickets": ref["official_wickets"],
                "calc_economy": calc_econ,
                "official_economy": ref["official_economy"],
                "status": "PASS" if all([runs_match, avg_match, sr_match, wkts_match, econ_match]) else "MISMATCH",
            }
        )
    return pd.DataFrame(rows)


def run_pipeline(raw_dir: Path = RAW_DIR, powerbi_dir: Path = POWERBI_DIR, reports_dir: Path = REPORTS_DIR) -> dict[str, int]:
    """Run the complete IPL cleaning, aggregation, verification, and CSV export pipeline."""
    powerbi_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    matches_raw = pd.read_csv(raw_dir / "matches.csv")
    deliveries_raw = pd.read_csv(raw_dir / "deliveries.csv", low_memory=False)

    matches_clean = clean_matches(matches_raw)
    deliveries_clean = clean_deliveries(deliveries_raw, matches_clean)

    bat_match = compute_batting_innings(deliveries_clean)
    bowl_match = compute_bowling_innings(deliveries_clean)

    # Career aggregates + ranks (including tied-rank handling)
    bat_career = summarize_batting(bat_match, ["player_name"])
    bat_career = add_ranks(bat_career, "runs", "runs")
    bat_career = bat_career.sort_values(["runs", "strike_rate"], ascending=[False, False]).reset_index(drop=True)

    bowl_career = summarize_bowling(bowl_match, ["player_name"])
    bowl_career = add_ranks(bowl_career, "wickets", "wickets")
    bowl_career = bowl_career.sort_values(["wickets", "economy_rate"], ascending=[False, True]).reset_index(drop=True)

    # Dimensions
    dim_player, dim_season, dim_team, dim_match = build_dimensions(
        matches_clean, bat_career, bowl_career, raw_dir / "player_metadata.csv"
    )
    player_id_map = dict(zip(dim_player["player_name"], dim_player["player_id"]))
    team_id_map = dict(zip(dim_team["team_name"], dim_team["team_id"]))

    bat_career.insert(0, "player_id", bat_career["player_name"].map(player_id_map))
    bowl_career.insert(0, "player_id", bowl_career["player_name"].map(player_id_map))

    # Match-level combined fact table (for Power BI match drill-down & opponent/venue filters)
    match_combined = bat_match.merge(
        bowl_match,
        on=["match_id", "season_year", "match_date", "team", "opponent", "player_name"],
        how="outer",
    )
    for col in [
        "batting_innings",
        "not_out",
        "dismissed",
        "runs",
        "balls_faced",
        "fours",
        "sixes",
        "bowling_innings",
        "legal_balls",
        "runs_conceded",
        "wickets",
        "dot_balls",
    ]:
        match_combined[col] = match_combined[col].fillna(0).astype(int)
    match_combined["player_id"] = match_combined["player_name"].map(player_id_map)
    match_combined["team_id"] = match_combined["team"].map(team_id_map)

    # Season-level combined fact table (primary Power BI comparison & season leaderboard table)
    bat_season = summarize_batting(bat_match, ["season_year", "player_name"])
    bowl_season = summarize_bowling(bowl_match, ["season_year", "player_name"])
    player_season = bat_season.merge(bowl_season, on=["season_year", "player_name"], how="outer")

    # Determine each player's primary team in that season (most matches played for that team)
    primary_team = (
        match_combined.groupby(["season_year", "player_name", "team"], as_index=False)["match_id"]
        .nunique()
        .sort_values(["season_year", "player_name", "match_id"], ascending=[True, True, False])
        .drop_duplicates(["season_year", "player_name"])
        .rename(columns={"team": "team_name"})[["season_year", "player_name", "team_name"]]
    )
    player_season = player_season.merge(primary_team, on=["season_year", "player_name"], how="left")

    int_zero_cols = [
        "batting_matches",
        "batting_innings",
        "not_outs",
        "dismissals",
        "runs",
        "balls_faced",
        "highest_score",
        "fours",
        "sixes",
        "fifties",
        "hundreds",
        "boundary_runs",
        "bowling_matches",
        "bowling_innings",
        "legal_balls",
        "bowling_runs_conceded",
        "wickets",
        "dot_balls",
    ]
    for col in int_zero_cols:
        player_season[col] = player_season[col].fillna(0).astype(int)
    player_season["overs"] = player_season["overs"].fillna("0.0")

    player_season = add_ranks(player_season, "runs", "season_runs", partition_col="season_year")
    player_season = add_ranks(player_season, "wickets", "season_wickets", partition_col="season_year")
    player_season.insert(0, "player_id", player_season["player_name"].map(player_id_map))
    player_season["team_id"] = player_season["team_name"].map(team_id_map)
    player_season = player_season.sort_values(["season_year", "runs", "wickets"], ascending=[True, False, False]).reset_index(drop=True)

    # Export Power BI CSVs
    dim_player.to_csv(powerbi_dir / "dim_player.csv", index=False)
    dim_season.to_csv(powerbi_dir / "dim_season.csv", index=False)
    dim_team.to_csv(powerbi_dir / "dim_team.csv", index=False)
    dim_match.to_csv(powerbi_dir / "dim_match.csv", index=False)
    bat_career.to_csv(powerbi_dir / "fact_batting_career.csv", index=False)
    bowl_career.to_csv(powerbi_dir / "fact_bowling_career.csv", index=False)
    player_season.to_csv(powerbi_dir / "fact_player_season_stats.csv", index=False)
    match_combined.to_csv(powerbi_dir / "fact_player_match_stats.csv", index=False)

    # Five-player verification report
    verification_df = verify_five_players(bat_career, bowl_career)
    verification_df.to_csv(reports_dir / "five_player_verification.csv", index=False)

    return {
        "matches": len(dim_match),
        "deliveries_regular_innings": len(deliveries_clean),
        "players": len(dim_player),
        "seasons": len(dim_season),
        "player_season_rows": len(player_season),
        "player_match_rows": len(match_combined),
        "verification_passes": int((verification_df["status"] == "PASS").sum()),
    }


if __name__ == "__main__":
    summary = run_pipeline()
    print("ETL Pipeline Completed Successfully:")
    for k, v in summary.items():
        print(f"  - {k}: {v}")
