-- ============================================================================
-- IPL Player Performance Dashboard (Project #21) - Oracle SQL Schema DDL
-- Compatible with Oracle Database 19c / 21c / 23c
-- ============================================================================

CREATE TABLE dim_player (
    player_id     NUMBER(10)     PRIMARY KEY,
    player_name   VARCHAR2(100)  NOT NULL UNIQUE,
    full_name     VARCHAR2(150)  NOT NULL,
    primary_role  VARCHAR2(30)   NOT NULL,
    image_url     VARCHAR2(500)
);

CREATE TABLE dim_season (
    season_id     NUMBER(5)      PRIMARY KEY,
    season_year   NUMBER(4)      NOT NULL UNIQUE,
    season_label  VARCHAR2(20)   NOT NULL
);

CREATE TABLE dim_team (
    team_id       NUMBER(5)      PRIMARY KEY,
    team_name     VARCHAR2(100)  NOT NULL UNIQUE,
    short_code    VARCHAR2(10)   NOT NULL,
    is_active     VARCHAR2(10)   NOT NULL
);

CREATE TABLE dim_match (
    match_id        NUMBER(12)     PRIMARY KEY,
    season_year     NUMBER(4)      NOT NULL,
    match_date      DATE           NOT NULL,
    match_type      VARCHAR2(50),
    city            VARCHAR2(100),
    venue           VARCHAR2(200),
    team1           VARCHAR2(100)  NOT NULL,
    team2           VARCHAR2(100)  NOT NULL,
    toss_winner     VARCHAR2(100),
    toss_decision   VARCHAR2(20),
    winner          VARCHAR2(100),
    player_of_match VARCHAR2(100),
    result          VARCHAR2(30),
    result_margin   NUMBER(10, 2),
    CONSTRAINT fk_match_season FOREIGN KEY (season_year) REFERENCES dim_season(season_year)
);

CREATE TABLE fact_batting_career (
    player_id        NUMBER(10)     PRIMARY KEY,
    player_name      VARCHAR2(100)  NOT NULL,
    batting_matches  NUMBER(6)      NOT NULL,
    batting_innings  NUMBER(6)      NOT NULL,
    not_outs         NUMBER(6)      NOT NULL,
    dismissals       NUMBER(6)      NOT NULL,
    runs             NUMBER(10)     NOT NULL,
    balls_faced      NUMBER(10)     NOT NULL,
    highest_score    NUMBER(5)      NOT NULL,
    fours            NUMBER(6)      NOT NULL,
    sixes            NUMBER(6)      NOT NULL,
    fifties          NUMBER(5)      NOT NULL,
    hundreds         NUMBER(5)      NOT NULL,
    boundary_runs    NUMBER(10)     NOT NULL,
    batting_average  NUMBER(8, 2),
    strike_rate      NUMBER(8, 2),
    boundary_pct     NUMBER(6, 2),
    runs_rank        NUMBER(6)      NOT NULL,
    runs_dense_rank  NUMBER(6)      NOT NULL,
    CONSTRAINT fk_bat_career_player FOREIGN KEY (player_id) REFERENCES dim_player(player_id)
);

CREATE TABLE fact_bowling_career (
    player_id              NUMBER(10)     PRIMARY KEY,
    player_name            VARCHAR2(100)  NOT NULL,
    bowling_matches        NUMBER(6)      NOT NULL,
    bowling_innings        NUMBER(6)      NOT NULL,
    legal_balls            NUMBER(10)     NOT NULL,
    bowling_runs_conceded  NUMBER(10)     NOT NULL,
    wickets                NUMBER(6)      NOT NULL,
    dot_balls              NUMBER(10)     NOT NULL,
    best_bowling_figures   VARCHAR2(20),
    overs                  VARCHAR2(20)   NOT NULL,
    bowling_average        NUMBER(8, 2),
    economy_rate           NUMBER(8, 2),
    bowling_strike_rate    NUMBER(8, 2),
    wickets_rank           NUMBER(6)      NOT NULL,
    wickets_dense_rank     NUMBER(6)      NOT NULL,
    CONSTRAINT fk_bowl_career_player FOREIGN KEY (player_id) REFERENCES dim_player(player_id)
);

CREATE TABLE fact_player_season_stats (
    player_id                  NUMBER(10)     NOT NULL,
    season_year                NUMBER(4)      NOT NULL,
    player_name                VARCHAR2(100)  NOT NULL,
    team_name                  VARCHAR2(100),
    team_id                    NUMBER(5),
    batting_matches            NUMBER(6)      DEFAULT 0,
    batting_innings            NUMBER(6)      DEFAULT 0,
    not_outs                   NUMBER(6)      DEFAULT 0,
    dismissals                 NUMBER(6)      DEFAULT 0,
    runs                       NUMBER(10)     DEFAULT 0,
    balls_faced                NUMBER(10)     DEFAULT 0,
    highest_score              NUMBER(5)      DEFAULT 0,
    fours                      NUMBER(6)      DEFAULT 0,
    sixes                      NUMBER(6)      DEFAULT 0,
    fifties                    NUMBER(5)      DEFAULT 0,
    hundreds                   NUMBER(5)      DEFAULT 0,
    boundary_runs              NUMBER(10)     DEFAULT 0,
    batting_average            NUMBER(8, 2),
    strike_rate                NUMBER(8, 2),
    boundary_pct               NUMBER(6, 2),
    bowling_matches            NUMBER(6)      DEFAULT 0,
    bowling_innings            NUMBER(6)      DEFAULT 0,
    legal_balls                NUMBER(10)     DEFAULT 0,
    bowling_runs_conceded      NUMBER(10)     DEFAULT 0,
    wickets                    NUMBER(6)      DEFAULT 0,
    dot_balls                  NUMBER(10)     DEFAULT 0,
    best_bowling_figures       VARCHAR2(20),
    overs                      VARCHAR2(20)   DEFAULT '0.0',
    bowling_average            NUMBER(8, 2),
    economy_rate               NUMBER(8, 2),
    bowling_strike_rate        NUMBER(8, 2),
    season_runs_rank           NUMBER(6),
    season_runs_dense_rank     NUMBER(6),
    season_wickets_rank        NUMBER(6),
    season_wickets_dense_rank  NUMBER(6),
    CONSTRAINT pk_player_season PRIMARY KEY (player_id, season_year),
    CONSTRAINT fk_ps_player FOREIGN KEY (player_id) REFERENCES dim_player(player_id),
    CONSTRAINT fk_ps_season FOREIGN KEY (season_year) REFERENCES dim_season(season_year),
    CONSTRAINT fk_ps_team FOREIGN KEY (team_id) REFERENCES dim_team(team_id)
);

CREATE TABLE fact_player_match_stats (
    match_id         NUMBER(12)     NOT NULL,
    season_year      NUMBER(4)      NOT NULL,
    match_date       DATE           NOT NULL,
    team             VARCHAR2(100)  NOT NULL,
    opponent         VARCHAR2(100)  NOT NULL,
    player_name      VARCHAR2(100)  NOT NULL,
    player_id        NUMBER(10)     NOT NULL,
    team_id          NUMBER(5),
    batting_innings  NUMBER(2)      DEFAULT 0,
    not_out          NUMBER(2)      DEFAULT 0,
    dismissed        NUMBER(2)      DEFAULT 0,
    runs             NUMBER(5)      DEFAULT 0,
    balls_faced      NUMBER(5)      DEFAULT 0,
    fours            NUMBER(4)      DEFAULT 0,
    sixes            NUMBER(4)      DEFAULT 0,
    bowling_innings  NUMBER(2)      DEFAULT 0,
    legal_balls      NUMBER(5)      DEFAULT 0,
    runs_conceded    NUMBER(5)      DEFAULT 0,
    wickets          NUMBER(3)      DEFAULT 0,
    dot_balls        NUMBER(5)      DEFAULT 0,
    CONSTRAINT pk_player_match PRIMARY KEY (match_id, player_id),
    CONSTRAINT fk_pm_match FOREIGN KEY (match_id) REFERENCES dim_match(match_id),
    CONSTRAINT fk_pm_player FOREIGN KEY (player_id) REFERENCES dim_player(player_id),
    CONSTRAINT fk_pm_team FOREIGN KEY (team_id) REFERENCES dim_team(team_id)
);

-- Performance Indexes for Star-Schema Filtering
CREATE INDEX idx_match_season ON dim_match (season_year);
CREATE INDEX idx_ps_season ON fact_player_season_stats (season_year);
CREATE INDEX idx_ps_team ON fact_player_season_stats (team_id);
CREATE INDEX idx_pm_season ON fact_player_match_stats (season_year);
CREATE INDEX idx_pm_player ON fact_player_match_stats (player_id);

-- Data Integrity Check Constraints
ALTER TABLE fact_batting_career ADD CONSTRAINT chk_bat_nonneg CHECK (runs >= 0 AND balls_faced >= 0 AND dismissals >= 0);
ALTER TABLE fact_bowling_career ADD CONSTRAINT chk_bowl_nonneg CHECK (wickets >= 0 AND legal_balls >= 0 AND bowling_runs_conceded >= 0);
