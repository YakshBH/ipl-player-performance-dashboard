LOAD DATA
INFILE 'data/powerbi/dim_player.csv'
INTO TABLE dim_player
FIELDS TERMINATED BY "," OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(player_id, player_name, full_name, primary_role, image_url)
