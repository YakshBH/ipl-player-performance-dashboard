"""
Local SQL Verification Runner for IPL Player Performance Dashboard (Project #21).

Loads the exported star-schema CSVs into an in-memory SQLite database and runs
the core SQL ranking, aggregation, edge-case (NULLIF), season top-performer,
and 5-player verification queries to prove SQL parity with the Python ETL.
"""

from __future__ import annotations

from pathlib import Path
import sqlite3
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
POWERBI_DIR = BASE_DIR / "data" / "powerbi"


def load_star_schema_to_sqlite(powerbi_dir: Path = POWERBI_DIR) -> sqlite3.Connection:
    """Load all 8 star-schema CSV tables into an in-memory SQLite database."""
    conn = sqlite3.connect(":memory:")
    for csv_path in sorted(powerbi_dir.glob("*.csv")):
        table_name = csv_path.stem
        df = pd.read_csv(csv_path)
        df.to_sql(table_name, conn, index=False, if_exists="replace")
    return conn


def run_sql_checks(powerbi_dir: Path = POWERBI_DIR) -> dict[str, pd.DataFrame]:
    """Execute analytical SQL queries and return result DataFrames."""
    conn = load_star_schema_to_sqlite(powerbi_dir)
    try:
        top_batters = pd.read_sql_query(
            """
            SELECT
                p.player_name,
                p.full_name,
                SUM(m.batting_innings) AS innings,
                SUM(m.not_out) AS not_outs,
                SUM(m.dismissed) AS dismissals,
                SUM(m.runs) AS total_runs,
                SUM(m.balls_faced) AS balls_faced,
                ROUND(CAST(SUM(m.runs) AS FLOAT) / NULLIF(SUM(m.dismissed), 0), 2) AS batting_average,
                ROUND((CAST(SUM(m.runs) AS FLOAT) * 100.0) / NULLIF(SUM(m.balls_faced), 0), 2) AS strike_rate,
                RANK() OVER (ORDER BY SUM(m.runs) DESC) AS runs_rank,
                DENSE_RANK() OVER (ORDER BY SUM(m.runs) DESC) AS runs_dense_rank
            FROM fact_player_match_stats m
            JOIN dim_player p ON m.player_id = p.player_id
            WHERE m.batting_innings > 0
            GROUP BY p.player_name, p.full_name
            ORDER BY total_runs DESC
            LIMIT 10;
            """,
            conn,
        )

        top_bowlers = pd.read_sql_query(
            """
            SELECT
                p.player_name,
                p.full_name,
                SUM(m.bowling_innings) AS innings,
                SUM(m.legal_balls) AS legal_balls,
                SUM(m.runs_conceded) AS runs_conceded,
                SUM(m.wickets) AS total_wickets,
                ROUND(CAST(SUM(m.runs_conceded) AS FLOAT) / NULLIF(SUM(m.wickets), 0), 2) AS bowling_average,
                ROUND((CAST(SUM(m.runs_conceded) AS FLOAT) * 6.0) / NULLIF(SUM(m.legal_balls), 0), 2) AS economy_rate,
                RANK() OVER (ORDER BY SUM(m.wickets) DESC) AS wickets_rank,
                DENSE_RANK() OVER (ORDER BY SUM(m.wickets) DESC) AS wickets_dense_rank
            FROM fact_player_match_stats m
            JOIN dim_player p ON m.player_id = p.player_id
            WHERE m.bowling_innings > 0
            GROUP BY p.player_name, p.full_name
            ORDER BY total_wickets DESC, economy_rate ASC
            LIMIT 10;
            """,
            conn,
        )

        season_leaders = pd.read_sql_query(
            """
            SELECT
                season_year,
                MAX(CASE WHEN season_runs_rank = 1 THEN player_name || ' (' || runs || ')' END) AS orange_cap_leader,
                MAX(CASE WHEN season_wickets_rank = 1 THEN player_name || ' (' || wickets || ')' END) AS purple_cap_leader
            FROM fact_player_season_stats
            GROUP BY season_year
            ORDER BY season_year DESC
            LIMIT 10;
            """,
            conn,
        )

        five_players = pd.read_sql_query(
            """
            SELECT
                p.player_name,
                p.full_name,
                COALESCE(b.runs, 0) AS career_runs,
                b.batting_average,
                b.strike_rate,
                COALESCE(w.wickets, 0) AS career_wickets,
                w.economy_rate
            FROM dim_player p
            LEFT JOIN fact_batting_career b ON p.player_id = b.player_id
            LEFT JOIN fact_bowling_career w ON p.player_id = w.player_id
            WHERE p.player_name IN ('V Kohli', 'RG Sharma', 'MS Dhoni', 'YS Chahal', 'JJ Bumrah')
            ORDER BY career_runs DESC;
            """,
            conn,
        )

        return {
            "top_batters": top_batters,
            "top_bowlers": top_bowlers,
            "season_leaders": season_leaders,
            "five_players": five_players,
        }
    finally:
        conn.close()


if __name__ == "__main__":
    results = run_sql_checks()
    print("=== SQL Verification: Top 5 Batters ===")
    print(results["top_batters"].head(5).to_string(index=False))
    print("\n=== SQL Verification: Top 7 Bowlers (showing tied rank #5) ===")
    print(results["top_bowlers"].head(7).to_string(index=False))
    print("\n=== SQL Verification: 5 Benchmark Players ===")
    print(results["five_players"].to_string(index=False))
