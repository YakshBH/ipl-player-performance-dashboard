"""Shared domain constants and benchmark reference stats for IPL Project #21."""

TEAM_NAME_MAP = {
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
    "Delhi Daredevils": "Delhi Capitals",
    "Kings XI Punjab": "Punjab Kings",
    "Rising Pune Supergiants": "Rising Pune Supergiant",
}

TEAM_SHORT_CODES = {
    "Chennai Super Kings": ("CSK", True),
    "Deccan Chargers": ("DCH", False),
    "Delhi Capitals": ("DC", True),
    "Gujarat Lions": ("GL", False),
    "Gujarat Titans": ("GT", True),
    "Kochi Tuskers Kerala": ("KTK", False),
    "Kolkata Knight Riders": ("KKR", True),
    "Lucknow Super Giants": ("LSG", True),
    "Mumbai Indians": ("MI", True),
    "Pune Warriors": ("PW", False),
    "Punjab Kings": ("PBKS", True),
    "Rajasthan Royals": ("RR", True),
    "Rising Pune Supergiant": ("RPS", False),
    "Royal Challengers Bengaluru": ("RCB", True),
    "Sunrisers Hyderabad": ("SRH", True),
}

NON_BOWLER_DISMISSALS = {
    "run out",
    "retired hurt",
    "retired out",
    "obstructing the field",
}

OFFICIAL_FIVE_PLAYERS = [
    {"player_name": "V Kohli", "full_name": "Virat Kohli", "official_runs": 9336, "official_batting_avg": 40.42, "official_strike_rate": 134.80, "official_wickets": 4, "official_economy": 8.80},
    {"player_name": "RG Sharma", "full_name": "Rohit Sharma", "official_runs": 7329, "official_batting_avg": 29.91, "official_strike_rate": 132.92, "official_wickets": 15, "official_economy": 8.02},
    {"player_name": "MS Dhoni", "full_name": "MS Dhoni", "official_runs": 5439, "official_batting_avg": 38.30, "official_strike_rate": 137.45, "official_wickets": 0, "official_economy": None},
    {"player_name": "YS Chahal", "full_name": "Yuzvendra Chahal", "official_runs": 37, "official_batting_avg": 5.29, "official_strike_rate": 43.02, "official_wickets": 233, "official_economy": 8.05},
    {"player_name": "JJ Bumrah", "full_name": "Jasprit Bumrah", "official_runs": 75, "official_batting_avg": 9.38, "official_strike_rate": 87.21, "official_wickets": 187, "official_economy": 7.34},
]
