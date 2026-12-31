-- ============================================================================
-- IPL Player Performance Dashboard (Project #21) - Oracle Views
-- ============================================================================

CREATE OR REPLACE VIEW vw_player_career_card AS
SELECT
    p.player_id,
    p.player_name,
    p.full_name,
    p.primary_role,
    NVL(b.batting_matches, 0)      AS batting_matches,
    NVL(b.batting_innings, 0)      AS batting_innings,
    NVL(b.not_outs, 0)             AS not_outs,
    NVL(b.runs, 0)                 AS career_runs,
    NVL(b.highest_score, 0)        AS highest_score,
    b.batting_average              AS career_batting_avg,
    b.strike_rate                  AS career_strike_rate,
    NVL(b.fours, 0)                AS career_fours,
    NVL(b.sixes, 0)                AS career_sixes,
    NVL(b.fifties, 0)              AS career_fifties,
    NVL(b.hundreds, 0)             AS career_hundreds,
    b.runs_rank,
    NVL(w.wickets, 0)              AS career_wickets,
    w.overs                        AS career_overs,
    w.bowling_average              AS career_bowling_avg,
    w.economy_rate                 AS career_economy,
    w.best_bowling_figures,
    w.wickets_rank
FROM dim_player p
LEFT JOIN fact_batting_career b ON p.player_id = b.player_id
LEFT JOIN fact_bowling_career w ON p.player_id = w.player_id;

CREATE OR REPLACE VIEW vw_top_batters_by_season AS
SELECT
    s.season_year,
    s.player_name,
    s.team_name,
    s.batting_innings,
    s.not_outs,
    s.runs,
    s.highest_score,
    s.batting_average,
    s.strike_rate,
    s.fours,
    s.sixes,
    s.season_runs_rank,
    s.season_runs_dense_rank
FROM fact_player_season_stats s
WHERE s.runs > 0;

CREATE OR REPLACE VIEW vw_top_bowlers_by_season AS
SELECT
    s.season_year,
    s.player_name,
    s.team_name,
    s.bowling_innings,
    s.overs,
    s.bowling_runs_conceded,
    s.wickets,
    s.bowling_average,
    s.economy_rate,
    s.bowling_strike_rate,
    s.best_bowling_figures,
    s.season_wickets_rank,
    s.season_wickets_dense_rank
FROM fact_player_season_stats s
WHERE s.wickets > 0;

CREATE OR REPLACE VIEW vw_team_season_summary AS
SELECT season_year, team AS team_name,
       COUNT(DISTINCT match_id) AS matches,
       SUM(runs) AS total_runs,
       SUM(fours) AS total_fours,
       SUM(sixes) AS total_sixes,
       SUM(wickets) AS total_wickets
FROM fact_player_match_stats
GROUP BY season_year, team;

CREATE OR REPLACE VIEW vw_venue_scoring_summary AS
SELECT m.venue, m.city,
       COUNT(DISTINCT m.match_id) AS matches_hosted,
       SUM(pm.runs) AS total_runs,
       SUM(pm.sixes) AS total_sixes,
       ROUND(SUM(pm.runs) / NULLIF(COUNT(DISTINCT m.match_id), 0), 2) AS avg_runs_per_match
FROM dim_match m
JOIN fact_player_match_stats pm ON m.match_id = pm.match_id
GROUP BY m.venue, m.city;

CREATE OR REPLACE VIEW vw_player_comparison_season AS
SELECT p.player_id, p.player_name, p.full_name, p.primary_role,
       s.season_year, s.team_name, s.runs, s.batting_average, s.strike_rate,
       s.wickets, s.economy_rate, s.season_runs_rank, s.season_wickets_rank
FROM fact_player_season_stats s
JOIN dim_player p ON s.player_id = p.player_id;

CREATE OR REPLACE VIEW vw_all_rounder_leaders AS
SELECT p.player_id, p.player_name, p.full_name,
       b.runs, b.batting_average, b.strike_rate,
       w.wickets, w.economy_rate, w.bowling_average
FROM dim_player p
JOIN fact_batting_career b ON p.player_id = b.player_id
JOIN fact_bowling_career w ON p.player_id = w.player_id
WHERE b.runs >= 1000 AND w.wickets >= 50;

CREATE OR REPLACE VIEW vw_player_award_leaders AS
SELECT player_of_match AS player_name,
       COUNT(*) AS player_of_match_awards,
       MIN(season_year) AS first_award_season,
       MAX(season_year) AS latest_award_season
FROM dim_match
WHERE player_of_match IS NOT NULL
GROUP BY player_of_match;
