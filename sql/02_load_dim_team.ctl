LOAD DATA
INFILE 'data/powerbi/dim_team.csv'
INTO TABLE dim_team
FIELDS TERMINATED BY "," OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(team_id, team_name, short_code, is_active)
