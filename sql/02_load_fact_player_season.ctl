LOAD DATA
INFILE 'data/powerbi/fact_player_season_stats.csv'
INTO TABLE fact_player_season_stats
FIELDS TERMINATED BY "," OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(player_id, season_year, player_name, team_name, team_id,
 batting_matches, batting_innings, not_outs, dismissals, runs,
 balls_faced, highest_score, fours, sixes, fifties, hundreds,
 boundary_runs, batting_average, strike_rate, boundary_pct,
 bowling_matches, bowling_innings, legal_balls, bowling_runs_conceded,
 wickets, dot_balls, best_bowling_figures, overs,
 bowling_average, economy_rate, bowling_strike_rate,
 season_runs_rank, season_runs_dense_rank, season_wickets_rank, season_wickets_dense_rank)
