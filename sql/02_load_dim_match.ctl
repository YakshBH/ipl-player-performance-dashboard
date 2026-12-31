LOAD DATA
INFILE 'data/powerbi/dim_match.csv'
INTO TABLE dim_match
FIELDS TERMINATED BY "," OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(match_id, season_year, match_date DATE "YYYY-MM-DD", match_type, city, venue, team1, team2, toss_winner, toss_decision, winner, player_of_match, result, result_margin)
