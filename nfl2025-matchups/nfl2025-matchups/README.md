# nfl2025-matchups

A tiny, typed Python package that ships **weekly NFL 2025 regular-season matchups** and exposes a simple API + CLI.

## Install (editable dev)
```bash
pip install -e .
```

## CLI
```bash
nfl25 week 1
nfl25 team PHI
nfl25 export --format csv --out ./schedule_2025.csv
```

## Python API
```python
from nfl2025_matchups import get_week, get_team, byes

games = get_week(1)
birds = get_team("PHI")
bye_list = byes(5)
```

## Schema (CSV)
```
week,date_local,kickoff_et,away_code,away_team,home_code,home_team,venue,city,country,network,international_flag,notes,game_id,season_type
```

**License:** MIT
