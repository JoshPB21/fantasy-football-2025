from __future__ import annotations
import typer
from .api import get_week, get_team, export, byes
from .models import TEAM_CODES

app = typer.Typer(help="NFL 2025 schedule helper")

@app.command()
def week(week: int):
    games = get_week(week)
    if not games:
        typer.echo(f"No games found for week {week}."); raise typer.Exit(1)
    for g in games:
        typer.echo(f"W{g.week} {g.date_local} {g.kickoff_et} ET  {g.away_code} @ {g.home_code}  [{g.network}]  {g.venue} ({g.city}){' *INTL*' if g.international_flag else ''}")

@app.command()
def team(code: str):
    code = code.upper()
    if code not in TEAM_CODES:
        typer.echo(f"Unknown team code: {code}"); raise typer.Exit(2)
    for g in get_team(code):
        side = "HOME" if g.home_code == code else "AWAY"
        opp = g.away_code if side=="HOME" else g.home_code
        typer.echo(f"W{g.week} {g.date_local} {g.kickoff_et} ET  {side} vs {opp}  [{g.network}]")

@app.command()
def export_cmd(out: str, format: str = "csv"):
    export(out, format); typer.echo(f"Exported to {out} ({format}).")

@app.command()
def bye(week: int):
    teams = byes(week)
    typer.echo(f"Week {week} byes: {', '.join(teams) if teams else '(none)'}")

if __name__ == "__main__":
    app()
