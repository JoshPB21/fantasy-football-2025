#!/usr/bin/env python3
"""
Extract bye weeks from the 2025 NFL schedule PDF and populate the bye week analyzer.

Based on the actual 2025 NFL schedule from the PDF.
"""

def get_2025_bye_weeks():
    """
    Return the actual 2025 NFL bye weeks extracted from the official schedule PDF.
    
    Returns:
        dict: Week number -> list of team codes on bye
    """
    
    # Extracted from 2025 NFL Schedule PDF
    bye_weeks = {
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
    
    return bye_weeks

def get_team_code_mapping():
    """
    Return mapping of team codes to full names for the 2025 season.
    """
    
    team_mapping = {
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
    
    return team_mapping

def update_bye_week_analyzer():
    """
    Update the bye week analyzer with real 2025 data.
    """
    try:
        from bye_week_analyzer import ByeWeekAnalyzer
        
        # Create analyzer instance
        analyzer = ByeWeekAnalyzer()
        
        # Load real 2025 data
        bye_weeks = get_2025_bye_weeks()
        team_codes = get_team_code_mapping()
        
        # Manually set the data (bypass the nfl2025-matchups package)
        analyzer.bye_week_data = bye_weeks
        analyzer.team_codes = team_codes
        analyzer.data_loaded = True
        
        print("SUCCESS: Updated bye week analyzer with real 2025 data!")
        
        # Test the updated analyzer
        print("\n2025 NFL Bye Week Summary:")
        print("=" * 40)
        
        total_teams_on_bye = 0
        for week, teams in sorted(bye_weeks.items()):
            team_names = [team_codes.get(code, code) for code in teams]
            print(f"Week {week}: {len(teams)} teams")
            for team_code in teams:
                team_name = team_codes.get(team_code, team_code)
                print(f"  - {team_code}: {team_name}")
            total_teams_on_bye += len(teams)
            print()
        
        print(f"Total teams with bye weeks: {total_teams_on_bye}")
        print(f"Total bye week periods: {len(bye_weeks)}")
        
        # Test specific team lookups
        print("\nSample team bye week lookups:")
        test_teams = ['PHI', 'KC', 'DAL', 'BUF', 'SF']
        for team in test_teams:
            bye_week = analyzer.get_team_bye_week(team)
            team_name = team_codes.get(team, team)
            print(f"  {team} ({team_name}): Week {bye_week}" if bye_week else f"  {team} ({team_name}): No bye week found")
        
        return analyzer
        
    except Exception as e:
        print(f"ERROR: Failed to update bye week analyzer: {e}")
        return None

def create_real_bye_week_data_file():
    """
    Create a standalone data file with real 2025 bye week information.
    """
    
    data_content = '''#!/usr/bin/env python3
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
'''
    
    try:
        with open('C:\\Docs\\_AI Python Projects\\Fantasy Football 2025\\backend\\real_bye_week_data_2025.py', 'w') as f:
            f.write(data_content)
        print("SUCCESS: Created real_bye_week_data_2025.py with official 2025 data!")
        return True
    except Exception as e:
        print(f"ERROR: Failed to create data file: {e}")
        return False

if __name__ == "__main__":
    print("Extracting 2025 NFL Bye Week Data from Official Schedule")
    print("=" * 60)
    
    # Create the real data file
    create_real_bye_week_data_file()
    
    # Update the bye week analyzer
    analyzer = update_bye_week_analyzer()
    
    if analyzer:
        print("\nSUCCESS: Fantasy Football app now has real 2025 bye week data!")
        print("READY: Your Live Draft page will show actual bye weeks!")
    else:
        print("\nERROR: Failed to update bye week data!")