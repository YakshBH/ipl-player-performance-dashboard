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
