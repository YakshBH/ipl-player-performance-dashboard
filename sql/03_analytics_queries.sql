-- ============================================================================
-- IPL Player Performance Dashboard (Project #21) - Oracle Analytics Queries
-- Demonstrates GROUP BY, RANK(), DENSE_RANK(), NULLIF (edge-case safety),
-- not-out average calculation, tied ranks, and 5-player verification.
-- ============================================================================

-- 1. Career Batting Leaderboard computed from match-level grain
--    Handles Not-Out Innings (NULLIF on dismissals) & Missing Balls (NULLIF on balls_faced)
SELECT
    p.player_name,
    p.full_name,
    SUM(m.batting_innings) AS innings,
    SUM(m.not_out)         AS not_outs,
    SUM(m.dismissed)       AS dismissals,
    SUM(m.runs)            AS total_runs,
    SUM(m.balls_faced)     AS balls_faced,
    ROUND(SUM(m.runs) / NULLIF(SUM(m.dismissed), 0), 2)         AS batting_average,
    ROUND((SUM(m.runs) * 100.0) / NULLIF(SUM(m.balls_faced), 0), 2) AS strike_rate,
    RANK()       OVER (ORDER BY SUM(m.runs) DESC)               AS runs_rank,
    DENSE_RANK() OVER (ORDER BY SUM(m.runs) DESC)               AS runs_dense_rank
FROM fact_player_match_stats m
JOIN dim_player p ON m.player_id = p.player_id
WHERE m.batting_innings > 0
GROUP BY p.player_name, p.full_name
ORDER BY total_runs DESC
FETCH FIRST 15 ROWS ONLY;

-- 2. Career Bowling Leaderboard showing Tied Ranks (e.g., Ashwin & Bumrah tied at 187 wkts)
SELECT
    p.player_name,
    p.full_name,
    SUM(m.bowling_innings) AS innings,
    SUM(m.legal_balls)     AS legal_balls,
    SUM(m.runs_conceded)   AS runs_conceded,
    SUM(m.wickets)         AS total_wickets,
    ROUND(SUM(m.runs_conceded) / NULLIF(SUM(m.wickets), 0), 2)        AS bowling_average,
    ROUND((SUM(m.runs_conceded) * 6.0) / NULLIF(SUM(m.legal_balls), 0), 2) AS economy_rate,
    RANK()       OVER (ORDER BY SUM(m.wickets) DESC)                  AS wickets_rank,
    DENSE_RANK() OVER (ORDER BY SUM(m.wickets) DESC)                  AS wickets_dense_rank
FROM fact_player_match_stats m
JOIN dim_player p ON m.player_id = p.player_id
WHERE m.bowling_innings > 0
GROUP BY p.player_name, p.full_name
ORDER BY total_wickets DESC, economy_rate ASC
FETCH FIRST 15 ROWS ONLY;

-- 3. Top 3 Batters (Orange Cap Contenders) per Season
SELECT *
FROM (
    SELECT
        season_year,
        player_name,
        team_name,
        runs,
        batting_average,
        strike_rate,
        RANK() OVER (PARTITION BY season_year ORDER BY runs DESC) AS season_rank
    FROM fact_player_season_stats
    WHERE runs > 0
)
WHERE season_rank <= 3
ORDER BY season_year DESC, season_rank ASC;

-- 4. Top 3 Bowlers (Purple Cap Contenders) per Season
SELECT *
FROM (
    SELECT
        season_year,
        player_name,
        team_name,
        wickets,
        economy_rate,
        bowling_average,
        RANK() OVER (PARTITION BY season_year ORDER BY wickets DESC, economy_rate ASC) AS season_rank
    FROM fact_player_season_stats
    WHERE wickets > 0
)
WHERE season_rank <= 3
ORDER BY season_year DESC, season_rank ASC;

-- 5. Five-Player Verification Query (Cross-check against Official IPL Career Stats)
SELECT
    p.player_name,
    p.full_name,
    NVL(b.runs, 0)         AS career_runs,
    b.batting_average,
    b.strike_rate,
    NVL(w.wickets, 0)      AS career_wickets,
    w.economy_rate
FROM dim_player p
LEFT JOIN fact_batting_career b ON p.player_id = b.player_id
LEFT JOIN fact_bowling_career w ON p.player_id = w.player_id
WHERE p.player_name IN ('V Kohli', 'RG Sharma', 'MS Dhoni', 'YS Chahal', 'JJ Bumrah')
ORDER BY NVL(b.runs, 0) DESC;

-- 6. Edge-Case Audit Query: Players with 0 Dismissals (Not-Out Only) or 0 Balls Faced
SELECT
    player_name,
    batting_innings,
    not_outs,
    dismissals,
    runs,
    balls_faced,
    batting_average,
    strike_rate
FROM fact_batting_career
WHERE dismissals = 0 OR balls_faced = 0
ORDER BY runs DESC;

-- 7. Top 10 All-Time Six Hitters
SELECT player_name, batting_innings, runs, sixes, fours, boundary_pct,
       RANK() OVER (ORDER BY sixes DESC) AS sixes_rank
FROM fact_batting_career
ORDER BY sixes DESC
FETCH FIRST 10 ROWS ONLY;

-- 8. Highest Boundary Percentage (Minimum 1,000 Career Runs)
SELECT player_name, runs, boundary_runs, boundary_pct, strike_rate
FROM fact_batting_career
WHERE runs >= 1000
ORDER BY boundary_pct DESC
FETCH FIRST 10 ROWS ONLY;

-- 9. Most Economical Bowlers (Minimum 500 Legal Balls Bowled)
SELECT player_name, overs, wickets, economy_rate, bowling_average, bowling_strike_rate
FROM fact_bowling_career
WHERE legal_balls >= 500
ORDER BY economy_rate ASC
FETCH FIRST 10 ROWS ONLY;

-- 10. Franchise-Level Aggregate Runs, Sixes, and Wickets
SELECT team, COUNT(DISTINCT match_id) AS matches_played,
       SUM(runs) AS total_runs, SUM(sixes) AS total_sixes, SUM(wickets) AS total_wickets
FROM fact_player_match_stats
GROUP BY team
ORDER BY total_runs DESC;

-- 11. Top Scoring Venues by Total Runs Across All Matches
SELECT m.venue, COUNT(DISTINCT m.match_id) AS total_matches,
       SUM(pm.runs) AS total_batter_runs, SUM(pm.sixes) AS total_sixes
FROM dim_match m
JOIN fact_player_match_stats pm ON m.match_id = pm.match_id
GROUP BY m.venue
ORDER BY total_matches DESC
FETCH FIRST 15 ROWS ONLY;

-- 12. Head-to-Head Season Comparison (V Kohli vs RG Sharma)
SELECT season_year, player_name, team_name, runs, batting_average, strike_rate, wickets
FROM fact_player_season_stats
WHERE player_name IN ('V Kohli', 'RG Sharma')
ORDER BY season_year DESC, runs DESC;

-- 13. Elite IPL All-Rounders (1,000+ Career Runs AND 50+ Career Wickets)
SELECT b.player_name, b.runs, b.batting_average, b.strike_rate,
       w.wickets, w.economy_rate, w.bowling_average
FROM fact_batting_career b
JOIN fact_bowling_career w ON b.player_id = w.player_id
WHERE b.runs >= 1000 AND w.wickets >= 50
ORDER BY b.runs DESC;

-- 14. Most Player of the Match Awards Across IPL History
SELECT player_of_match AS player_name, COUNT(*) AS awards,
       RANK() OVER (ORDER BY COUNT(*) DESC) AS award_rank
FROM dim_match
WHERE player_of_match IS NOT NULL
GROUP BY player_of_match
ORDER BY awards DESC
FETCH FIRST 15 ROWS ONLY;

-- 15. Season-over-Season Boundary Growth (Total Fours & Sixes)
SELECT season_year, SUM(fours) AS total_fours, SUM(sixes) AS total_sixes,
       SUM(runs) AS total_runs
FROM fact_player_season_stats
GROUP BY season_year
ORDER BY season_year ASC;
