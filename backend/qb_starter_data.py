#!/usr/bin/env python3
"""
Current QB Starter Information parsed from 2025 game lineup data.

This data represents actual starting QBs as of the current point in the season,
which may differ from ADP/preseason projections.
"""

# Current QB Starters by Team (parsed from lineup data)
CURRENT_QB_STARTERS_2025 = {
    'DAL': 'Dak Prescott',
    'PHI': 'Jalen Hurts',
    'KC': 'P. Mahomes',  # Patrick Mahomes
    'LAC': 'J. Herbert',  # Justin Herbert  
    'TB': 'B. Mayfield',  # Baker Mayfield
    'ATL': 'M. Penix',    # Michael Penix Jr. - INTERESTING! Not Kirk Cousins
    'CIN': 'Joe Burrow',
    'CLE': 'Joe Flacco',  # INTERESTING! Not Deshaun Watson
    'MIA': 'T. Tagovailoa',  # Tua Tagovailoa
    'IND': 'Daniel Jones',   # INTERESTING! Not Anthony Richardson
    'CAR': 'Bryce Young',
    'JAX': 'T. Lawrence',    # Trevor Lawrence
    'LV': 'Geno Smith',      # INTERESTING! Not Aidan O'Connell
    'NE': 'Drake Maye',
    'ARI': 'Kyler Murray',
    'NO': 'S. Rattler',      # Spencer Rattler - INTERESTING! Not Derek Carr
    'PIT': 'A. Rodgers',     # Aaron Rodgers - INTERESTING! Listed under PIT but should be NYJ
    'NYJ': 'J. Fields',      # Justin Fields - INTERESTING! This seems backwards with Rodgers
    'NYG': 'R. Wilson',      # Russell Wilson - INTERESTING! Not Daniel Jones
    'WAS': 'J. Daniels',     # Jayden Daniels
    'TEN': 'Cameron Ward',   # INTERESTING! Rookie starting
    'DEN': 'Bo Nix',
    'SF': 'Brock Purdy', 
    'SEA': 'Sam Darnold',    # INTERESTING! Not Geno Smith
    'DET': 'Jared Goff',
    'GB': 'Jordan Love',
    'HOU': 'C.J. Stroud',
    'LAR': 'M. Stafford',    # Matthew Stafford
    'BAL': 'L. Jackson',     # Lamar Jackson
    'BUF': 'Josh Allen',
    'MIN': 'J. McCarthy',    # J.J. McCarthy - INTERESTING! Rookie starting
    'CHI': 'C. Williams'     # Caleb Williams
}

# Notable Changes from Preseason Expectations
QB_STARTER_SURPRISES = {
    'ATL': {
        'expected': 'Kirk Cousins',
        'actual': 'Michael Penix Jr.',
        'impact': 'Major change - rookie over veteran'
    },
    'CLE': {
        'expected': 'Deshaun Watson',
        'actual': 'Joe Flacco', 
        'impact': 'Veteran backup starting over Watson'
    },
    'IND': {
        'expected': 'Anthony Richardson',
        'actual': 'Daniel Jones',
        'impact': 'Veteran acquisition starting over young QB'
    },
    'LV': {
        'expected': 'Aidan O\'Connell',
        'actual': 'Geno Smith',
        'impact': 'Veteran acquisition starting'
    },
    'NO': {
        'expected': 'Derek Carr',
        'actual': 'Spencer Rattler',
        'impact': 'Young QB opportunity over veteran'
    },
    'NYG': {
        'expected': 'Daniel Jones',
        'actual': 'Russell Wilson',
        'impact': 'Veteran acquisition starting'
    },
    'SEA': {
        'expected': 'Geno Smith',
        'actual': 'Sam Darnold',
        'impact': 'QB competition resulted in change'
    },
    'TEN': {
        'expected': 'Will Levis',
        'actual': 'Cameron Ward',
        'impact': 'Rookie QB starting over second-year player'
    },
    'MIN': {
        'expected': 'Sam Darnold',
        'actual': 'J.J. McCarthy',
        'impact': 'Rookie starting over veteran'
    }
}

# Data inconsistencies that need clarification
LINEUP_DATA_ISSUES = [
    "Aaron Rodgers listed under PIT instead of NYJ - likely data error",
    "Justin Fields listed as NYJ starter - should be Aaron Rodgers", 
    "Some player positions may be incorrect in source data"
]

def get_current_qb_starter(team_code: str) -> str:
    """
    Get the current starting QB for a team based on actual lineup data.
    
    Args:
        team_code: NFL team code (e.g., 'KC', 'BUF')
        
    Returns:
        QB name or None if not found
    """
    return CURRENT_QB_STARTERS_2025.get(team_code.upper())

def get_qb_starter_changes() -> dict:
    """
    Get information about QB starter changes from preseason expectations.
    
    Returns:
        Dictionary of notable QB changes
    """
    return QB_STARTER_SURPRISES

def is_qb_starter_surprise(team_code: str) -> bool:
    """
    Check if a team has a surprising QB starter change.
    
    Args:
        team_code: NFL team code
        
    Returns:
        True if the starter is different from preseason expectations
    """
    return team_code.upper() in QB_STARTER_SURPRISES

if __name__ == "__main__":
    print("Current QB Starters by Team:")
    print("=" * 40)
    
    for team, qb in sorted(CURRENT_QB_STARTERS_2025.items()):
        surprise = " ⚠️" if is_qb_starter_surprise(team) else ""
        print(f"{team}: {qb}{surprise}")
    
    print(f"\nSurprises/Changes from Preseason:")
    print("=" * 40)
    
    for team, info in QB_STARTER_SURPRISES.items():
        print(f"{team}: {info['expected']} → {info['actual']}")
        print(f"     Impact: {info['impact']}")