LOAD DATA
INFILE 'data/powerbi/dim_season.csv'
INTO TABLE dim_season
FIELDS TERMINATED BY "," OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(season_id, season_year, season_label)
