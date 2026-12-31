# Star Schema Design (Power BI & Oracle SQL)

The Power BI model uses a clean **Star Schema** centered on three player/match fact tables connected to shared dimension tables (`dim_player`, `dim_season`, `dim_team`, `dim_match`).

```mermaid
erDiagram
    DIM_PLAYER ||--o{ FACT_PLAYER_SEASON_STATS : "player_id (1:*)"
    DIM_SEASON ||--o{ FACT_PLAYER_SEASON_STATS : "season_year (1:*)"
    DIM_TEAM ||--o{ FACT_PLAYER_SEASON_STATS : "team_id (1:*)"

    DIM_PLAYER ||--o{ FACT_PLAYER_MATCH_STATS : "player_id (1:*)"
    DIM_MATCH ||--o{ FACT_PLAYER_MATCH_STATS : "match_id (1:*)"
    DIM_TEAM ||--o{ FACT_PLAYER_MATCH_STATS : "team_id (1:*)"
    DIM_SEASON ||--o{ DIM_MATCH : "season_year (1:*)"

    DIM_PLAYER ||--o| FACT_BATTING_CAREER : "player_id (1:1)"
    DIM_PLAYER ||--o| FACT_BOWLING_CAREER : "player_id (1:1)"

    DIM_PLAYER {
        int player_id PK
        string player_name
        string full_name
        string primary_role
        string image_url
    }

    DIM_SEASON {
        int season_id PK
        int season_year
        string season_label
    }

    DIM_TEAM {
        int team_id PK
        string team_name
        string short_code
        bool is_active
    }

    DIM_MATCH {
        int match_id PK
        int season_year FK
        date match_date
        string venue
        string team1
        string team2
        string winner
        string player_of_match
    }

    FACT_PLAYER_SEASON_STATS {
        int player_id FK
        int season_year FK
        int team_id FK
        int runs
        float batting_average
        float strike_rate
        int wickets
        float economy_rate
        int season_runs_rank
        int season_wickets_rank
    }

    FACT_PLAYER_MATCH_STATS {
        int match_id FK
        int player_id FK
        int team_id FK
        int runs
        int balls_faced
        int wickets
        int legal_balls
        int runs_conceded
    }
```

## Relationship Cardinality Notes
- `DIM_PLAYER (1) -> (*) FACT_PLAYER_SEASON_STATS`: enables slicing season performance by player role or name.
- `DIM_PLAYER (1) -> (*) FACT_PLAYER_MATCH_STATS`: powers dynamic date, opponent, and venue drill-downs.
- `DIM_SEASON (1) -> (*) DIM_MATCH` and `DIM_SEASON (1) -> (*) FACT_PLAYER_SEASON_STATS`: keeps season-level filtering consistent across all visuals.
- `DIM_TEAM (1) -> (*) FACT_PLAYER_SEASON_STATS`: groups historical franchise iterations under unified team keys.
