# Loading CSVs into Oracle Database

After running `python -m src.etl_pipeline`, all cleaned star-schema CSVs are generated in `data/powerbi/`.

## Recommended Load Order (Foreign Key Safe)
Load dimensions first, then fact tables:
1. `dim_season.csv` -> `DIM_SEASON`
2. `dim_team.csv` -> `DIM_TEAM`
3. `dim_player.csv` -> `DIM_PLAYER`
4. `dim_match.csv` -> `DIM_MATCH` (use date format `YYYY-MM-DD`)
5. `fact_batting_career.csv` -> `FACT_BATTING_CAREER`
6. `fact_bowling_career.csv` -> `FACT_BOWLING_CAREER`
7. `fact_player_season_stats.csv` -> `FACT_PLAYER_SEASON_STATS`
8. `fact_player_match_stats.csv` -> `FACT_PLAYER_MATCH_STATS` (use date format `YYYY-MM-DD`)

## Option A: Oracle SQL Developer (Easiest)
1. Run `sql/01_ddl.sql` to create the tables.
2. In SQL Developer's Connections pane, expand **Tables**.
3. Right-click a table -> **Import Data...** -> browse to the matching CSV in `data/powerbi/`.
4. Map columns by name, set Date Format to `YYYY-MM-DD` for `DIM_MATCH` and `FACT_PLAYER_MATCH_STATS`, and click **Finish**.
5. Run `sql/04_views.sql` and test `sql/03_analytics_queries.sql`.

## Option B: SQL*Loader (`sqlldr`)
Example control file snippet for `fact_player_season_stats.csv`:
```text
LOAD DATA
INFILE 'data/powerbi/fact_player_season_stats.csv'
INTO TABLE fact_player_season_stats
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
  player_id, season_year, player_name, team_name, team_id,
  batting_matches, batting_innings, not_outs, dismissals, runs,
  balls_faced, highest_score, fours, sixes, fifties, hundreds,
  boundary_runs, batting_average, strike_rate, boundary_pct,
  bowling_matches, bowling_innings, legal_balls, bowling_runs_conceded,
  wickets, dot_balls, best_bowling_figures, overs,
  bowling_average, economy_rate, bowling_strike_rate,
  season_runs_rank, season_runs_dense_rank,
  season_wickets_rank, season_wickets_dense_rank
)
```
