from nfl2025_matchups import get_week, get_team

def test_has_week_1():
    games = get_week(1)
    assert len(games) > 0

def test_team_codes():
    phi = get_team("PHI")
    assert isinstance(phi, list)
