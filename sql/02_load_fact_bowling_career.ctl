LOAD DATA
INFILE 'data/powerbi/fact_bowling_career.csv'
INTO TABLE fact_bowling_career
FIELDS TERMINATED BY "," OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(player_id, player_name, bowling_matches, bowling_innings, legal_balls,
 bowling_runs_conceded, wickets, dot_balls, best_bowling_figures, overs,
 bowling_average, economy_rate, bowling_strike_rate, wickets_rank, wickets_dense_rank)
