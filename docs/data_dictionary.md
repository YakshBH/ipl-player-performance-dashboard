# Data Dictionary (`data/powerbi/*.csv`)

## 1. `dim_player.csv` (806 rows)
| Column | Type | Description |
|---|---|---|
| `player_id` | int | Surrogate primary key |
| `player_name` | str | Official abbreviated Cricsheet player name |
| `full_name` | str | Display full name |
| `primary_role` | str | Derived role (`Batter`, `Bowler`, or `All-Rounder`) |
| `image_url` | str | Optional player headshot URL |

## 2. `dim_season.csv` (19 rows)
| Column | Type | Description |
|---|---|---|
| `season_id` | int | Surrogate season key |
| `season_year` | int | Calendar IPL year (`2008`–`2026`) |
| `season_label` | str | Official season label (e.g., `2007/08`, `2020/21`) |

## 3. `dim_team.csv` (15 rows)
| Column | Type | Description |
|---|---|---|
| `team_id` | int | Surrogate team key |
| `team_name` | str | Normalized IPL franchise name |
| `short_code` | str | 2-4 letter franchise abbreviation |
| `is_active` | bool | Whether franchise is active in IPL 2026 |

## 4. `dim_match.csv` (1,243 rows)
| Column | Type | Description |
|---|---|---|
| `match_id` | int | Unique match identifier |
| `season_year` | int | Foreign key to `dim_season` |
| `match_date` | date | Match date (`YYYY-MM-DD`) |
| `venue` / `city` | str | Stadium and host city |
| `team1` / `team2` | str | Normalized participating franchises |
| `winner` / `player_of_match` | str | Match winner and award recipient |

## 5. `fact_batting_career.csv` (739 rows)
| Column | Type | Description |
|---|---|---|
| `player_id` / `player_name` | int / str | Player keys |
| `batting_innings` / `not_outs` / `dismissals` | int | Career batting appearance & dismissal counts |
| `runs` / `balls_faced` / `highest_score` | int | Core batting volume metrics |
| `batting_average` / `strike_rate` / `boundary_pct` | float | Safe-divided KPI ratios (`NULL` when undefined) |
| `runs_rank` / `runs_dense_rank` | int | Tied-rank aware career run rankings |

## 6. `fact_bowling_career.csv` (577 rows)
| Column | Type | Description |
|---|---|---|
| `player_id` / `player_name` | int / str | Player keys |
| `legal_balls` / `overs` / `bowling_runs_conceded` | int / str | Workload and runs conceded (excluding byes/legbyes) |
| `wickets` / `dot_balls` / `best_bowling_figures` | int / str | Wicket-taking and dot-ball stats |
| `bowling_average` / `economy_rate` / `bowling_strike_rate` | float | Safe-divided bowling ratios |
| `wickets_rank` / `wickets_dense_rank` | int | Tied-rank aware wicket rankings |

## 7. `fact_player_season_stats.csv` (3,340 rows)
- Grain: one row per `(season_year, player_id)` combining batting stats, bowling stats, primary team (`team_name`, `team_id`), and `season_runs_rank` / `season_wickets_rank`.

## 8. `fact_player_match_stats.csv` (26,719 rows)
- Grain: one row per `(match_id, player_id)` storing additive match-level batting & bowling counters for DAX/Streamlit dynamic slicing.

## 9. `dim_venue.csv`
| Column | Type | Description |
|---|---|---|
| `venue_id` | int | Surrogate venue key |
| `venue` | str | Stadium name |
| `city` | str | Host city |
| `matches_hosted` | int | Total IPL matches hosted at this venue |
