#!/usr/bin/env python3
"""
Real 2025 NFL Bye Week Data
Extracted from official 2025 NFL schedule PDF (5/14/25)
"""

# Official 2025 NFL Bye Weeks
BYE_WEEKS_2025 = {
    5: ['ATL', 'CHI', 'GB', 'PIT'],      # Week 5: Atlanta, Chicago, Green Bay, Pittsburgh
    6: ['HOU', 'MIN'],                   # Week 6: Houston, Minnesota  
    7: ['BAL', 'BUF'],                   # Week 7: Baltimore, Buffalo
    8: ['ARI', 'DET', 'JAX', 'LAR', 'LV', 'SEA'],  # Week 8: Arizona, Detroit, Jacksonville, L.A. Rams, Las Vegas, Seattle
    9: ['CLE', 'NYJ', 'PHI', 'TB'],      # Week 9: Cleveland, N.Y. Jets, Philadelphia, Tampa Bay
    10: ['CIN', 'DAL', 'KC', 'TEN'],     # Week 10: Cincinnati, Dallas, Kansas City, Tennessee
    11: ['IND', 'NO'],                   # Week 11: Indianapolis, New Orleans
    12: ['DEN', 'LAC', 'MIA', 'WSH'],    # Week 12: Denver, L.A. Chargers, Miami, Washington
    14: ['CAR', 'NE', 'NYG', 'SF']       # Week 14: Carolina, New England, N.Y. Giants, San Francisco
}

# NFL Team Codes to Full Names
TEAM_CODES_2025 = {
    'ARI': 'Arizona Cardinals',
    'ATL': 'Atlanta Falcons', 
    'BAL': 'Baltimore Ravens',
    'BUF': 'Buffalo Bills',
    'CAR': 'Carolina Panthers',
    'CHI': 'Chicago Bears',
    'CIN': 'Cincinnati Bengals',
    'CLE': 'Cleveland Browns',
    'DAL': 'Dallas Cowboys',
    'DEN': 'Denver Broncos',
    'DET': 'Detroit Lions',
    'GB': 'Green Bay Packers',
    'HOU': 'Houston Texans',
    'IND': 'Indianapolis Colts',
    'JAX': 'Jacksonville Jaguars',
    'KC': 'Kansas City Chiefs',
    'LV': 'Las Vegas Raiders',
    'LAC': 'Los Angeles Chargers',
    'LAR': 'Los Angeles Rams',
    'MIA': 'Miami Dolphins',
    'MIN': 'Minnesota Vikings',
    'NE': 'New England Patriots',
    'NO': 'New Orleans Saints',
    'NYG': 'New York Giants',
    'NYJ': 'New York Jets',
    'PHI': 'Philadelphia Eagles',
    'PIT': 'Pittsburgh Steelers',
    'SF': 'San Francisco 49ers',
    'SEA': 'Seattle Seahawks',
    'TB': 'Tampa Bay Buccaneers',
    'TEN': 'Tennessee Titans',
    'WSH': 'Washington Commanders'
}

def get_team_bye_week(team_code):
    """Get bye week for a specific team."""
    team_code = team_code.upper()
    for week, teams in BYE_WEEKS_2025.items():
        if team_code in teams:
            return week
    return None

def get_teams_on_bye(week):
    """Get teams on bye for a specific week."""
    return BYE_WEEKS_2025.get(week, [])

if __name__ == "__main__":
    print("2025 NFL Bye Week Data")
    print("=" * 30)
    
    for week, teams in sorted(BYE_WEEKS_2025.items()):
        print(f"Week {week}: {', '.join(teams)} ({len(teams)} teams)")
