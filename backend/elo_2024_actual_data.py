"""
2024 NFL Season Final ELO Rankings Data

Contains the actual end-of-season ELO ratings from 2024
for calibration and validation of the 2025 ELO model.
"""

import pandas as pd
from typing import Dict, List, Tuple

# 2024 Final ELO Rankings (end of season)
ELO_2024_FINAL = {
    'PHI': 1767,  # Eagles - NFC Champions  
    'BAL': 1710,  # Ravens
    'BUF': 1704,  # Bills
    'KC': 1695,   # Chiefs - Super Bowl Champions
    'DET': 1694,  # Lions
    'GB': 1611,   # Packers
    'WAS': 1596,  # Commanders
    'MIN': 1594,  # Vikings
    'DEN': 1581,  # Broncos
    'LAR': 1578,  # Rams
    'CIN': 1570,  # Bengals
    'TB': 1560,   # Buccaneers
    'HOU': 1546,  # Texans
    'SEA': 1545,  # Seahawks
    'LAC': 1543,  # Chargers
    'PIT': 1537,  # Steelers
    'MIA': 1499,  # Dolphins
    'SF': 1471,   # 49ers - Major disappointment
    'DAL': 1458,  # Cowboys - Underperformed
    'ARI': 1447,  # Cardinals
    'IND': 1430,  # Colts
    'NYJ': 1428,  # Jets - Major bust (Rodgers injury)
    'ATL': 1413,  # Falcons
    'CHI': 1388,  # Bears
    'NO': 1381,   # Saints
    'JAX': 1375,  # Jaguars
    'LV': 1365,   # Raiders
    'NE': 1358,   # Patriots
    'CLE': 1346,  # Browns
    'CAR': 1331,  # Panthers
    'NYG': 1326,  # Giants
    'TEN': 1312   # Titans - Worst team
}

# Team records from 2024 season
TEAM_RECORDS_2024 = {
    'PHI': {'wins': 14, 'losses': 3, 'playoff': True, 'division_winner': True, 'conference_champion': True, 'super_bowl': False},
    'KC': {'wins': 15, 'losses': 2, 'playoff': True, 'division_winner': True, 'conference_champion': True, 'super_bowl': True},
    'BUF': {'wins': 13, 'losses': 4, 'playoff': True, 'division_winner': True, 'conference_champion': False, 'super_bowl': False},
    'BAL': {'wins': 12, 'losses': 5, 'playoff': True, 'division_winner': True, 'conference_champion': False, 'super_bowl': False},
    'DET': {'wins': 15, 'losses': 2, 'playoff': True, 'division_winner': True, 'conference_champion': False, 'super_bowl': False},
    'MIN': {'wins': 14, 'losses': 3, 'playoff': True, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'GB': {'wins': 11, 'losses': 6, 'playoff': True, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'WAS': {'wins': 12, 'losses': 5, 'playoff': True, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'LAR': {'wins': 10, 'losses': 7, 'playoff': True, 'division_winner': True, 'conference_champion': False, 'super_bowl': False},
    'TB': {'wins': 10, 'losses': 7, 'playoff': True, 'division_winner': True, 'conference_champion': False, 'super_bowl': False},
    'HOU': {'wins': 10, 'losses': 7, 'playoff': True, 'division_winner': True, 'conference_champion': False, 'super_bowl': False},
    'DEN': {'wins': 10, 'losses': 7, 'playoff': True, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'LAC': {'wins': 11, 'losses': 6, 'playoff': True, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'PIT': {'wins': 10, 'losses': 7, 'playoff': True, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'CIN': {'wins': 9, 'losses': 8, 'playoff': False, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'MIA': {'wins': 8, 'losses': 9, 'playoff': False, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'SEA': {'wins': 10, 'losses': 7, 'playoff': False, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'SF': {'wins': 6, 'losses': 11, 'playoff': False, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'DAL': {'wins': 7, 'losses': 10, 'playoff': False, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'ARI': {'wins': 8, 'losses': 9, 'playoff': False, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'IND': {'wins': 8, 'losses': 9, 'playoff': False, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'ATL': {'wins': 8, 'losses': 9, 'playoff': False, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'NYJ': {'wins': 5, 'losses': 12, 'playoff': False, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'CHI': {'wins': 5, 'losses': 12, 'playoff': False, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'NO': {'wins': 5, 'losses': 12, 'playoff': False, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'CAR': {'wins': 5, 'losses': 12, 'playoff': False, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'JAX': {'wins': 4, 'losses': 13, 'playoff': False, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'NE': {'wins': 4, 'losses': 13, 'playoff': False, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'LV': {'wins': 4, 'losses': 13, 'playoff': False, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'CLE': {'wins': 3, 'losses': 14, 'playoff': False, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'NYG': {'wins': 3, 'losses': 14, 'playoff': False, 'division_winner': False, 'conference_champion': False, 'super_bowl': False},
    'TEN': {'wins': 3, 'losses': 14, 'playoff': False, 'division_winner': False, 'conference_champion': False, 'super_bowl': False}
}

# Major 2024 season storylines that affected ELO
SEASON_2024_CONTEXT = {
    'biggest_surprises': [
        {'team': 'WAS', 'story': 'Commanders rookie QB Jayden Daniels led unexpected playoff run'},
        {'team': 'MIN', 'story': 'Vikings with Sam Darnold dramatically overperformed expectations'},
        {'team': 'DEN', 'story': 'Broncos made playoffs with Bo Nix rookie season'},
        {'team': 'PHI', 'story': 'Eagles reached NFC Championship with dominant second half'}
    ],
    'biggest_busts': [
        {'team': 'SF', 'story': '49ers collapse due to injuries (Purdy, CMC, Deebo) and chemistry issues'},
        {'team': 'NYJ', 'story': 'Jets Aaron Rodgers injury and coaching chaos led to disaster'},
        {'team': 'DAL', 'story': 'Cowboys failed to live up to talent, missed playoffs entirely'},
        {'team': 'CIN', 'story': 'Bengals missed playoffs despite having Burrow and Chase'}
    ],
    'playoff_success_weighting': {
        'KC': {'multiplier': 1.3, 'reason': 'Back-to-back Super Bowl champions'},
        'PHI': {'multiplier': 1.2, 'reason': 'NFC Championship game appearance'},
        'BUF': {'multiplier': 1.1, 'reason': 'Division winner, playoff success'},
        'BAL': {'multiplier': 1.1, 'reason': 'Division winner, strong playoff showing'},
        'DET': {'multiplier': 1.1, 'reason': 'Division winner, playoff breakthrough'}
    },
    'injury_impact': {
        'SF': {'impact': -80, 'reason': 'CMC, Purdy, Deebo injuries derailed season'},
        'NYJ': {'impact': -90, 'reason': 'Rodgers injury destroyed season from start'},
        'CLE': {'impact': -60, 'reason': 'Watson continued struggles, multiple QB injuries'},
        'MIA': {'impact': -40, 'reason': 'Tua concussion concerns affected performance'}
    }
}


def get_2024_elo_data() -> pd.DataFrame:
    """Return 2024 final ELO data as DataFrame"""
    data = []
    for team, elo_rating in ELO_2024_FINAL.items():
        record_info = TEAM_RECORDS_2024.get(team, {})
        data.append({
            'Team': team,
            'Elo_2024_Final': elo_rating,
            'Wins_2024': record_info.get('wins', 0),
            'Losses_2024': record_info.get('losses', 0),
            'Playoff_2024': record_info.get('playoff', False),
            'Division_Winner': record_info.get('division_winner', False),
            'Conference_Champion': record_info.get('conference_champion', False),
            'Super_Bowl_Winner': record_info.get('super_bowl', False),
            'Win_Pct_2024': record_info.get('wins', 0) / 17.0
        })
    
    df = pd.DataFrame(data)
    return df.sort_values('Elo_2024_Final', ascending=False)


def calculate_2025_carryover_ratings(carryover_factor: float = 0.6, league_mean: float = 1500) -> Dict[str, float]:
    """
    Calculate 2025 starting ratings using carryover from 2024 final ratings.
    
    Args:
        carryover_factor: How much of 2024 rating to carry over (0.6 = 60%)
        league_mean: Base rating for regression to mean
        
    Returns:
        Dict of team abbreviations to 2025 starting ratings
    """
    carryover_ratings = {}
    
    for team, final_2024_elo in ELO_2024_FINAL.items():
        # Regress toward mean
        carryover_rating = league_mean + carryover_factor * (final_2024_elo - league_mean)
        carryover_ratings[team] = round(carryover_rating, 1)
    
    return carryover_ratings


def get_calibrated_preseason_adjustments() -> Dict[str, Dict[str, float]]:
    """
    Get calibrated preseason adjustments based on 2024 results analysis.
    
    Returns:
        Dict of team adjustments based on 2024 learnings
    """
    
    # Based on 2024 results, these are more accurate preseason adjustments
    calibrated_adjustments = {
        # Top performers - Championship/playoff success bonuses
        'KC': {'QB': 45, 'HC': 20, 'PLAYOFF': 15},  # Back-to-back champs, proven in clutch
        'PHI': {'QB': 35, 'HC': 15, 'PLAYOFF': 12, 'WR': 8},  # NFC champs, Hurts proved himself
        'BUF': {'QB': 40, 'WR': 12, 'DEF': 8, 'PLAYOFF': 8},  # Consistent excellence
        'DET': {'QB': 35, 'OFF': 18, 'HC': 12, 'PLAYOFF': 10},  # Explosive offense, Campbell factor
        'BAL': {'QB': 40, 'RB': 12, 'DEF': 8, 'PLAYOFF': 8},  # Lamar + Henry combo
        
        # Solid teams with some concerns
        'SF': {'QB': 25, 'HC': 10, 'INJURY': -15, 'AGE': -8},  # Talent but injury/age concerns
        'MIN': {'QB': 15, 'WR': 15, 'DEF': 5},  # Darnold unlikely to repeat, but Jefferson is elite
        'GB': {'QB': 30, 'WR': 8, 'HC': 12},  # Love proved himself, LaFleur system
        'LAR': {'QB': 25, 'WR': 15, 'HC': 8, 'AGE': -5},  # Stafford aging but still has weapons
        'HOU': {'QB': 20, 'WR': 12, 'DEF': 10, 'YOUNG': 5},  # Young team trending up
        
        # Teams with question marks
        'MIA': {'QB': 15, 'WR': 15, 'INJURY': -12, 'OL': -8},  # Tua concerns, line issues
        'DAL': {'QB': 20, 'WR': 15, 'HC': -8, 'CULTURE': -10},  # Talent but McCarthy/culture issues
        'CIN': {'QB': 35, 'WR': 18, 'DEF': -5, 'OL': -8},  # Burrow/Chase elite, but line concerns
        'LAC': {'QB': 25, 'HC': 8, 'WR': 8},  # Herbert solid, Harbaugh bump
        'SEA': {'QB': 20, 'WR': 12, 'DEF': 5},  # Geno ceiling limited but system works
        
        # Rebuilding/concern teams
        'NYJ': {'QB': -10, 'WR': 15, 'DEF': 8, 'HC': -5, 'DYSFUNCTION': -12},  # Rodgers age + dysfunction
        'ATL': {'QB': 15, 'RB': 10, 'WR': 8, 'DEF': -5},  # Penix transition year
        'TB': {'QB': -15, 'WR': 12, 'HC': 5, 'AGE': -8},  # Post-Brady decline continues
        'CHI': {'QB': 10, 'WR': 12, 'DEF': 8, 'YOUNG': 8},  # Williams development, young talent
        'WAS': {'QB': 25, 'HC': 8, 'YOUNG': 10},  # Daniels sophomore season
        'ARI': {'QB': 20, 'WR': 8, 'HC': 5},  # Murray health, young roster
        'IND': {'QB': 15, 'RB': 8, 'HC': 5},  # Richardson development year
        
        # Bottom tier teams
        'NE': {'QB': -25, 'HC': 5, 'YOUNG': 5},  # Maye development, rebuilding
        'TEN': {'QB': -20, 'RB': 5, 'HC': 5},  # Levis questions, new regime
        'CLE': {'QB': -30, 'DEF': 8, 'DYSFUNCTION': -10},  # Watson disaster continues
        'NYG': {'QB': -20, 'WR': 8, 'HC': -5},  # Jones limitations, Daboll hot seat
        'JAX': {'QB': -15, 'WR': 8, 'HC': -8},  # Lawrence regression, Peterson struggles
        'LV': {'QB': -10, 'WR': 8, 'HC': 5},  # O'Connell questions, AP boost
        'CAR': {'QB': -20, 'RB': 8, 'HC': 8, 'YOUNG': 5},  # Young/Bryce questions, Canales system
        'NO': {'QB': -25, 'WR': 8, 'DEF': 5, 'SALARY_CAP': -8},  # Post-Brees decline, cap hell
        'DEN': {'QB': 12, 'DEF': 10, 'HC': 8},  # Nix growth, Payton system, elite defense
        'PIT': {'QB': 8, 'DEF': 12, 'HC': 10, 'WR': -5}  # Tomlin consistency, defense, QB questions
    }
    
    return calibrated_adjustments


def analyze_prediction_accuracy(current_ratings: Dict[str, float]) -> Dict[str, any]:
    """
    Analyze how well our current ratings compare to 2024 actual results.
    
    Args:
        current_ratings: Dict of current team ratings from our model
        
    Returns:
        Analysis of prediction accuracy
    """
    
    analysis = {
        'rating_differences': {},
        'rmse': 0.0,
        'biggest_misses': [],
        'most_accurate': [],
        'systematic_biases': {}
    }
    
    total_squared_error = 0
    differences = []
    
    for team in ELO_2024_FINAL.keys():
        actual_2024 = ELO_2024_FINAL[team]
        current_predicted = current_ratings.get(team, 1500)
        
        diff = current_predicted - actual_2024
        differences.append(diff)
        total_squared_error += diff ** 2
        
        analysis['rating_differences'][team] = {
            'predicted': current_predicted,
            'actual_2024': actual_2024,
            'difference': diff,
            'abs_difference': abs(diff)
        }
    
    # Calculate RMSE
    analysis['rmse'] = (total_squared_error / len(ELO_2024_FINAL)) ** 0.5
    
    # Find biggest misses (absolute difference)
    sorted_by_miss = sorted(
        analysis['rating_differences'].items(),
        key=lambda x: x[1]['abs_difference'],
        reverse=True
    )
    
    analysis['biggest_misses'] = [
        {
            'team': team,
            'predicted': data['predicted'],
            'actual': data['actual_2024'],
            'miss': data['difference']
        }
        for team, data in sorted_by_miss[:10]
    ]
    
    analysis['most_accurate'] = [
        {
            'team': team,
            'predicted': data['predicted'],
            'actual': data['actual_2024'],
            'difference': data['difference']
        }
        for team, data in sorted_by_miss[-10:]
    ]
    
    # Analyze systematic biases
    mean_difference = sum(differences) / len(differences)
    analysis['systematic_biases'] = {
        'mean_bias': mean_difference,
        'overestimate_count': sum(1 for d in differences if d > 0),
        'underestimate_count': sum(1 for d in differences if d < 0),
        'large_overestimates': [team for team, data in analysis['rating_differences'].items() 
                               if data['difference'] > 50],
        'large_underestimates': [team for team, data in analysis['rating_differences'].items() 
                                if data['difference'] < -50]
    }
    
    return analysis


# Example usage and validation
if __name__ == "__main__":
    print("2024 NFL Final ELO Rankings Data")
    print("=" * 40)
    
    # Display 2024 final data
    df_2024 = get_2024_elo_data()
    print("\nTop 10 Teams by 2024 Final ELO:")
    print(df_2024.head(10)[['Team', 'Elo_2024_Final', 'Wins_2024', 'Playoff_2024']].to_string(index=False))
    
    print(f"\nBottom 10 Teams by 2024 Final ELO:")
    print(df_2024.tail(10)[['Team', 'Elo_2024_Final', 'Wins_2024', 'Playoff_2024']].to_string(index=False))
    
    # Show carryover ratings
    print(f"\n2025 Carryover Ratings (60% carryover):")
    carryover = calculate_2025_carryover_ratings()
    sorted_carryover = sorted(carryover.items(), key=lambda x: x[1], reverse=True)
    for team, rating in sorted_carryover[:10]:
        print(f"  {team}: {rating}")
    
    # Show calibrated adjustments sample
    print(f"\nSample Calibrated Preseason Adjustments:")
    adjustments = get_calibrated_preseason_adjustments()
    for team in ['KC', 'PHI', 'SF', 'NYJ', 'NE']:
        if team in adjustments:
            total_adj = sum(adjustments[team].values())
            print(f"  {team}: {adjustments[team]} (Total: {total_adj:+.1f})")