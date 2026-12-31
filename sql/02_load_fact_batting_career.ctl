LOAD DATA
INFILE 'data/powerbi/fact_batting_career.csv'
INTO TABLE fact_batting_career
FIELDS TERMINATED BY "," OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(player_id, player_name, batting_matches, batting_innings, not_outs, dismissals,
 runs, balls_faced, highest_score, fours, sixes, fifties, hundreds,
 boundary_runs, batting_average, strike_rate, boundary_pct, runs_rank, runs_dense_rank)
