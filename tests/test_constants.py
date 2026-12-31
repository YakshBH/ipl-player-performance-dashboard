"""Tests for shared domain constants in src.constants."""

from src.constants import TEAM_NAME_MAP


def test_team_name_map_contains_rebranded_franchises():
    assert TEAM_NAME_MAP["Delhi Daredevils"] == "Delhi Capitals"
    assert TEAM_NAME_MAP["Kings XI Punjab"] == "Punjab Kings"
