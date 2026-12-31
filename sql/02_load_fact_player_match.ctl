LOAD DATA
INFILE 'data/powerbi/fact_player_match_stats.csv'
INTO TABLE fact_player_match_stats
FIELDS TERMINATED BY "," OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(match_id, season_year, match_date DATE "YYYY-MM-DD", team, opponent, player_name,
 runs, balls_faced, fours, sixes, dismissed, batting_innings, not_out,
 legal_balls, runs_conceded, wickets, dot_balls, bowling_innings, player_id, team_id)
