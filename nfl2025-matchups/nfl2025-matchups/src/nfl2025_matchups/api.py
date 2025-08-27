from __future__ import annotations
import csv, os, json
from typing import List
from .models import Game, TEAM_CODES

_DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "schedule_2025.csv")
_BYE_FILE = os.path.join(os.path.dirname(__file__), "data", "bye_weeks_2025.csv")

def _load_games() -> List[Game]:
    games: List[Game] = []
    if not os.path.exists(_DATA_FILE):
        return games
    with open(_DATA_FILE, newline="", encoding="utf-8") as f:
        rdr = csv.DictReader(f)
        for row in rdr:
            row["international_flag"] = str(row.get("international_flag","")).lower() in ("true","1","yes","y")
            games.append(Game(**row))
    return games

def _load_byes() -> dict[int, list[str]]:
    byes: dict[int, list[str]] = {}
    if not os.path.exists(_BYE_FILE):
        return byes
    with open(_BYE_FILE, newline="", encoding="utf-8") as f:
        rdr = csv.DictReader(f)
        for row in rdr:
            byes[int(row["week"])] = [t.strip() for t in row["teams"].split("|") if t.strip()]
    return byes

_GAMES = _load_games()
_BYES = _load_byes()

def get_all() -> List[Game]:
    return list(_GAMES)

def get_week(week: int) -> List[Game]:
    return [g for g in _GAMES if g.week == week]

def get_team(code: str) -> List[Game]:
    c = code.upper()
    if c not in TEAM_CODES:
        raise ValueError(f"Unknown team code: {code}")
    return [g for g in _GAMES if g.home_code == c or g.away_code == c]

def byes(week: int) -> list[str]:
    return _BYES.get(week, [])

def export(path: str, format: str = "csv") -> None:
    fmt = format.lower()
    games = get_all()
    if fmt == "csv":
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(Game.model_fields.keys()))
            w.writeheader()
            for g in games: w.writerow(g.model_dump())
    elif fmt == "json":
        with open(path, "w", encoding="utf-8") as f:
            json.dump([g.model_dump() for g in games], f, indent=2)
    else:
        raise ValueError("format must be 'csv' or 'json'")
