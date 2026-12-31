# Data Dictionary (`data/powerbi/*.csv`)

## 1. `dim_player.csv` (806 rows)
| Column | Type | Description |
|---|---|---|
| `player_id` | int | Surrogate primary key |
| `player_name` | str | Official abbreviated Cricsheet player name |
| `full_name` | str | Display full name |
| `primary_role` | str | Derived role (`Batter`, `Bowler`, or `All-Rounder`) |
| `image_url` | str | Optional player headshot URL |
