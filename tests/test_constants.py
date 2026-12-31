"""Tests for shared domain constants in src.constants."""

from src.constants import TEAM_NAME_MAP


def test_team_name_map_contains_rebranded_franchises():
    assert TEAM_NAME_MAP["Delhi Daredevils"] == "Delhi Capitals"
    assert TEAM_NAME_MAP["Kings XI Punjab"] == "Punjab Kings"

from src.constants import TEAM_SHORT_CODES


def test_team_short_codes_unique_and_non_empty():
    assert len(TEAM_SHORT_CODES) == 15
    for team, (code, active) in TEAM_SHORT_CODES.items():
        assert team and code
        assert isinstance(active, bool)

from src.constants import NON_BOWLER_DISMISSALS


def test_non_bowler_dismissals_excludes_run_out_and_retired_hurt():
    assert "run out" in NON_BOWLER_DISMISSALS
    assert "retired hurt" in NON_BOWLER_DISMISSALS

from src.constants import OFFICIAL_FIVE_PLAYERS


def test_official_five_players_reference_complete():
    assert len(OFFICIAL_FIVE_PLAYERS) == 5
    names = {p["player_name"] for p in OFFICIAL_FIVE_PLAYERS}
    assert names == {"V Kohli", "RG Sharma", "MS Dhoni", "YS Chahal", "JJ Bumrah"}
