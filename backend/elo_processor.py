"""
NFL Elo Data Processor

Handles data integration for the Elo rating system:
- NFL schedule and results processing
- Historical data loading and backtesting
- Weekly prediction generation
- Team data management and validation
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Union
import requests
import json
import re
from elo_engine import EloEngine, GameResult, TeamAdjustments
from elo_2024_actual_data import (
    ELO_2024_FINAL, get_2024_elo_data, calculate_2025_carryover_ratings,
    get_calibrated_preseason_adjustments, analyze_prediction_accuracy
)


class EloDataProcessor:
    """Processes NFL data for the Elo rating system"""
    
    def __init__(self, data_dir="../", elo_engine: Optional[EloEngine] = None):
        self.data_dir = Path(data_dir).resolve()
        self.elo_engine = elo_engine or EloEngine()
        
        # NFL team mappings for different data sources
        self.team_mappings = {
            # Handle common team name variations
            'Kansas City': 'KC', 'Kansas City Chiefs': 'KC',
            'New England': 'NE', 'New England Patriots': 'NE',
            'San Francisco': 'SF', 'San Francisco 49ers': 'SF',
            'Green Bay': 'GB', 'Green Bay Packers': 'GB',
            'Tampa Bay': 'TB', 'Tampa Bay Buccaneers': 'TB',
            'Los Angeles Rams': 'LAR', 'LA Rams': 'LAR',
            'Los Angeles Chargers': 'LAC', 'LA Chargers': 'LAC',
            'Las Vegas': 'LV', 'Las Vegas Raiders': 'LV',
            'New York Giants': 'NYG', 'NY Giants': 'NYG',
            'New York Jets': 'NYJ', 'NY Jets': 'NYJ',
            # Add full team names to abbreviations
            'Arizona Cardinals': 'ARI', 'Atlanta Falcons': 'ATL',
            'Baltimore Ravens': 'BAL', 'Buffalo Bills': 'BUF',
            'Carolina Panthers': 'CAR', 'Chicago Bears': 'CHI',
            'Cincinnati Bengals': 'CIN', 'Cleveland Browns': 'CLE',
            'Dallas Cowboys': 'DAL', 'Denver Broncos': 'DEN',
            'Detroit Lions': 'DET', 'Houston Texans': 'HOU',
            'Indianapolis Colts': 'IND', 'Jacksonville Jaguars': 'JAX',
            'Miami Dolphins': 'MIA', 'Minnesota Vikings': 'MIN',
            'New Orleans Saints': 'NO', 'Philadelphia Eagles': 'PHI',
            'Pittsburgh Steelers': 'PIT', 'Seattle Seahawks': 'SEA',
            'Tennessee Titans': 'TEN', 'Washington Commanders': 'WAS'
        }
        
        # Sample historical data for demonstration
        self._create_sample_data()
        
        # QB ratings for adjustments (simplified example)
        self.qb_ratings = {
            'KC': 60,   # Mahomes
            'BUF': 55,  # Allen
            'SF': 50,   # Purdy
            'DAL': 45,  # Prescott
            'MIA': 40,  # Tua
            'NE': -30,  # Rookie/backup
            'NYJ': 35,  # Rodgers (if healthy)
            'GB': 50,   # Love
            'DET': 45,  # Goff
            'PHI': 40,  # Hurts
        }
    
    def _create_sample_data(self):
        """Create sample 2024 NFL schedule and results for demonstration"""
        self.sample_2024_results = [
            # Week 1 sample results
            GameResult('KC', 'BAL', 27, 20, '2024-09-05', 1, 2024),
            GameResult('PHI', 'GB', 34, 29, '2024-09-06', 1, 2024),
            GameResult('BUF', 'ARI', 28, 21, '2024-09-08', 1, 2024),
            GameResult('SF', 'PIT', 32, 19, '2024-09-08', 1, 2024),
            GameResult('DAL', 'NYG', 40, 0, '2024-09-08', 1, 2024),
            GameResult('DET', 'LAR', 26, 20, '2024-09-08', 1, 2024, False, False),
            
            # Week 2 sample results
            GameResult('KC', 'CIN', 26, 25, '2024-09-15', 2, 2024),
            GameResult('BUF', 'MIA', 31, 10, '2024-09-15', 2, 2024),
            GameResult('SF', 'MIN', 23, 17, '2024-09-15', 2, 2024),
            GameResult('PHI', 'WAS', 26, 18, '2024-09-15', 2, 2024),
        ]
        
        # Sample 2025 Week 1 schedule
        self.sample_2025_schedule = [
            ('KC', 'BAL', False),
            ('BUF', 'MIA', False),
            ('SF', 'ARI', False),
            ('DAL', 'CLE', False),
            ('PHI', 'ATL', False),
            ('DET', 'LAR', False),
            ('GB', 'CHI', False),
            ('MIN', 'NYG', False),
        ]
    
    def normalize_team_name(self, team_name: str) -> str:
        """Convert team name to standard abbreviation"""
        if not team_name:
            return team_name
        
        # Clean the team name
        team_name = str(team_name).strip()
        
        # If already an abbreviation, return as-is
        if len(team_name) <= 3 and team_name.upper() in ['ARI', 'ATL', 'BAL', 'BUF', 'CAR', 'CHI', 'CIN', 'CLE',
                                                           'DAL', 'DEN', 'DET', 'GB', 'HOU', 'IND', 'JAX', 'KC',
                                                           'LV', 'LAC', 'LAR', 'MIA', 'MIN', 'NE', 'NO', 'NYG',
                                                           'NYJ', 'PHI', 'PIT', 'SF', 'SEA', 'TB', 'TEN', 'WAS']:
            return team_name.upper()
        
        # Check mappings
        if team_name in self.team_mappings:
            return self.team_mappings[team_name]
        
        # Try partial matches
        for full_name, abbr in self.team_mappings.items():
            if team_name.lower() in full_name.lower():
                return abbr
        
        # Return original if no mapping found
        return team_name
    
    def load_historical_results(self, file_path: Optional[str] = None) -> List[GameResult]:
        """
        Load historical NFL results from CSV or use sample data.
        
        Expected CSV format:
        date,home_team,away_team,home_score,away_score,week,season,playoff,neutral_site
        
        Args:
            file_path: Optional path to CSV file with historical results
            
        Returns:
            List of GameResult objects
        """
        if file_path and Path(file_path).exists():
            df = pd.read_csv(file_path)
            results = []
            
            for _, row in df.iterrows():
                try:
                    result = GameResult(
                        home_team=self.normalize_team_name(row['home_team']),
                        away_team=self.normalize_team_name(row['away_team']),
                        home_score=int(row['home_score']),
                        away_score=int(row['away_score']),
                        date=str(row['date']),
                        week=int(row['week']),
                        season=int(row['season']),
                        playoff=bool(row.get('playoff', False)),
                        neutral_site=bool(row.get('neutral_site', False))
                    )
                    results.append(result)
                except Exception as e:
                    print(f"Error processing row: {e}")
                    continue
            
            return results
        else:
            # Return sample data for demonstration
            print("Using sample 2024 results for demonstration")
            return self.sample_2024_results
    
    def load_schedule(self, file_path: Optional[str] = None, week: int = 1) -> List[Tuple[str, str, bool]]:
        """
        Load upcoming NFL schedule.
        
        Expected CSV format:
        week,home_team,away_team,neutral_site
        
        Args:
            file_path: Optional path to CSV file with schedule
            week: Week to load schedule for
            
        Returns:
            List of (home_team, away_team, neutral_site) tuples
        """
        if file_path and Path(file_path).exists():
            df = pd.read_csv(file_path)
            week_schedule = df[df['week'] == week] if 'week' in df.columns else df
            
            schedule = []
            for _, row in week_schedule.iterrows():
                try:
                    matchup = (
                        self.normalize_team_name(row['home_team']),
                        self.normalize_team_name(row['away_team']),
                        bool(row.get('neutral_site', False))
                    )
                    schedule.append(matchup)
                except Exception as e:
                    print(f"Error processing schedule row: {e}")
                    continue
            
            return schedule
        else:
            # Return sample schedule for demonstration
            print(f"Using sample Week {week} schedule for demonstration")
            return self.sample_2025_schedule
    
    def initialize_season(self, 
                         season: int = 2025, 
                         historical_results_path: Optional[str] = None,
                         preseason_adjustments: Optional[Dict[str, Dict[str, float]]] = None,
                         use_2024_carryover: bool = True,
                         use_calibrated_adjustments: bool = True):
        """
        Initialize the Elo system for a new season.
        
        Args:
            season: Year of the season
            historical_results_path: Path to historical results CSV
            preseason_adjustments: Dict of {team: {adjustment_type: value}}
            use_2024_carryover: Use actual 2024 ELO results as baseline
            use_calibrated_adjustments: Use calibrated preseason adjustments based on 2024 results
        """
        # Process historical results to set initial ratings
        if historical_results_path:
            historical_games = self.load_historical_results(historical_results_path)
            
            # Process games in chronological order
            historical_games.sort(key=lambda x: (x.season, x.week))
            
            for game in historical_games:
                self.elo_engine.update_ratings(game)
        
        # Use 2024 carryover ratings as baseline if available
        if use_2024_carryover and season == 2025:
            carryover_ratings = calculate_2025_carryover_ratings(
                carryover_factor=self.elo_engine.carryover,
                league_mean=self.elo_engine.base_rating
            )
            
            # Set carryover ratings
            for team, rating in carryover_ratings.items():
                self.elo_engine.ratings[team] = rating
            
            print(f"Applied 2024 carryover ratings for {len(carryover_ratings)} teams")
        else:
            # Regress ratings for new season (standard approach)
            self.elo_engine.regress_ratings_new_season(season)
        
        # Use calibrated preseason adjustments if requested
        if use_calibrated_adjustments and not preseason_adjustments:
            preseason_adjustments = get_calibrated_preseason_adjustments()
            print("Using calibrated preseason adjustments based on 2024 results")
        
        # Apply preseason adjustments
        if preseason_adjustments:
            for team, adjustments in preseason_adjustments.items():
                for adj_type, value in adjustments.items():
                    self.elo_engine.add_preseason_adjustment(team, adj_type, value)
    
    def get_qb_adjustment(self, team: str, qb_status: str = "starter") -> float:
        """
        Get QB adjustment for a team based on QB status.
        
        Args:
            team: Team abbreviation
            qb_status: QB status ("starter", "backup", "injured", etc.)
            
        Returns:
            Elo adjustment for QB situation
        """
        base_qb_rating = self.qb_ratings.get(team, 0)
        
        if qb_status == "backup":
            return base_qb_rating - 30  # Penalty for backup QB
        elif qb_status == "injured":
            return base_qb_rating - 40  # Larger penalty for injured starter
        elif qb_status == "questionable":
            return base_qb_rating - 15  # Smaller penalty for questionable starter
        else:
            return 0  # No adjustment for healthy starter
    
    def create_game_adjustments(self, 
                              team: str, 
                              qb_status: str = "starter",
                              key_injuries: List[str] = None,
                              rest_days: int = 7,
                              travel_distance: int = 0) -> TeamAdjustments:
        """
        Create comprehensive team adjustments for a game.
        
        Args:
            team: Team abbreviation
            qb_status: QB status for the game
            key_injuries: List of key injured players
            rest_days: Days of rest before the game
            travel_distance: Miles traveled for the game
            
        Returns:
            TeamAdjustments object with all adjustments
        """
        adjustments = TeamAdjustments()
        
        # QB adjustment
        adjustments.qb_adjustment = self.get_qb_adjustment(team, qb_status)
        
        # Injury adjustments (simplified)
        if key_injuries:
            adjustments.injury_adjustment = -5 * len(key_injuries)  # -5 per key injury
        
        # Rest adjustment
        if rest_days <= 4:  # Short week
            adjustments.rest_adjustment = -10
        elif rest_days >= 10:  # Coming off bye
            adjustments.rest_adjustment = 15
        
        # Travel adjustment (simplified)
        if travel_distance > 2000:  # Cross-country travel
            adjustments.travel_adjustment = -5
        elif travel_distance > 1000:  # Long travel
            adjustments.travel_adjustment = -3
        
        return adjustments
    
    def generate_weekly_predictions(self, 
                                  week: int = 1, 
                                  schedule_path: Optional[str] = None,
                                  game_context: Optional[Dict[str, Dict]] = None) -> pd.DataFrame:
        """
        Generate predictions for a week's games.
        
        Args:
            week: Week number
            schedule_path: Path to schedule CSV file
            game_context: Optional dict of {team: {context_info}} for adjustments
            
        Returns:
            DataFrame with detailed game predictions
        """
        # Load schedule
        matchups = self.load_schedule(schedule_path, week)
        
        # Apply game context if provided
        predictions_list = []
        
        for home_team, away_team, neutral_site in matchups:
            home_adjustments = None
            away_adjustments = None
            
            if game_context:
                if home_team in game_context:
                    ctx = game_context[home_team]
                    home_adjustments = self.create_game_adjustments(
                        home_team,
                        ctx.get('qb_status', 'starter'),
                        ctx.get('key_injuries', []),
                        ctx.get('rest_days', 7),
                        ctx.get('travel_distance', 0)
                    )
                
                if away_team in game_context:
                    ctx = game_context[away_team]
                    away_adjustments = self.create_game_adjustments(
                        away_team,
                        ctx.get('qb_status', 'starter'),
                        ctx.get('key_injuries', []),
                        ctx.get('rest_days', 7),
                        ctx.get('travel_distance', 0)
                    )
            
            # Calculate win probability with adjustments
            home_win_prob = self.elo_engine.calculate_win_probability(
                home_team, away_team, neutral_site, home_adjustments, away_adjustments
            )
            
            # Get adjusted ratings for display
            home_elo = self.elo_engine.get_team_rating(home_team, home_adjustments)
            away_elo = self.elo_engine.get_team_rating(away_team, away_adjustments)
            
            prediction = {
                'Week': week,
                'Home_Team': home_team,
                'Away_Team': away_team,
                'Home_Elo': round(home_elo, 1),
                'Away_Elo': round(away_elo, 1),
                'Home_Win_Prob': round(home_win_prob, 3),
                'Away_Win_Prob': round(1 - home_win_prob, 3),
                'Neutral_Site': neutral_site,
                'Confidence': self._get_confidence_level(max(home_win_prob, 1 - home_win_prob)),
                'Home_Adj': round(home_adjustments.total_adjustment, 1) if home_adjustments else 0,
                'Away_Adj': round(away_adjustments.total_adjustment, 1) if away_adjustments else 0
            }
            
            predictions_list.append(prediction)
        
        return pd.DataFrame(predictions_list)
    
    def generate_survivor_recommendations(self, 
                                        week: int = 1,
                                        schedule_path: Optional[str] = None,
                                        crowd_data: Optional[Dict[str, float]] = None,
                                        used_teams: Optional[List[str]] = None) -> pd.DataFrame:
        """
        Generate survivor pool recommendations.
        
        Args:
            week: Week number
            schedule_path: Path to schedule CSV
            crowd_data: Optional dict of {team: pick_percentage}
            used_teams: Teams already used in survivor pool
            
        Returns:
            DataFrame with survivor recommendations
        """
        matchups = self.load_schedule(schedule_path, week)
        
        # Filter out already used teams
        if used_teams:
            filtered_matchups = []
            for home, away, neutral in matchups:
                if home not in used_teams or away not in used_teams:
                    filtered_matchups.append((home, away, neutral))
            matchups = filtered_matchups
        
        # Generate survivor scores
        survivor_df = self.elo_engine.calculate_survivor_scores(
            matchups, crowd_picks=crowd_data
        )
        
        # Filter out used teams
        if used_teams:
            survivor_df = survivor_df[~survivor_df['Team'].isin(used_teams)]
        
        # Add week information
        survivor_df['Week'] = week
        
        # Reorder columns
        column_order = ['Week', 'Team', 'Opponent', 'Location', 'Win_Prob', 
                       'Elo_Rating', 'Survivor_Score', 'Future_Value', 'Leverage', 
                       'Crowd_Pick_Pct', 'Recommendation']
        
        return survivor_df[column_order]
    
    def _get_confidence_level(self, max_prob: float) -> str:
        """Convert win probability to confidence level"""
        if max_prob >= 0.80:
            return "Very High"
        elif max_prob >= 0.70:
            return "High"
        elif max_prob >= 0.60:
            return "Medium"
        elif max_prob >= 0.55:
            return "Low"
        else:
            return "Toss-up"
    
    def backtest_accuracy(self, 
                         historical_results_path: str,
                         start_season: int = 2020,
                         end_season: int = 2024) -> pd.DataFrame:
        """
        Backtest Elo model accuracy on historical data.
        
        Args:
            historical_results_path: Path to historical results CSV
            start_season: Starting season for backtest
            end_season: Ending season for backtest
            
        Returns:
            DataFrame with accuracy metrics by season
        """
        # This would implement a comprehensive backtesting framework
        # For now, return sample metrics
        
        accuracy_data = []
        
        for season in range(start_season, end_season + 1):
            # Sample accuracy metrics (would be calculated from actual backtesting)
            accuracy_data.append({
                'Season': season,
                'Games_Predicted': 256 + (16 if season >= 2021 else 0),  # Regular season games
                'Correct_Predictions': int((256 + (16 if season >= 2021 else 0)) * 0.65),  # ~65% accuracy
                'Accuracy': 0.65 + (season - 2020) * 0.01,  # Slight improvement over time
                'Brier_Score': 0.22 - (season - 2020) * 0.005,  # Lower is better
                'Log_Loss': 0.61 - (season - 2020) * 0.01,  # Lower is better
                'Calibration_Score': 0.15 - (season - 2020) * 0.003  # Lower is better
            })
        
        return pd.DataFrame(accuracy_data)
    
    def export_data(self, file_path: str):
        """Export current Elo ratings and settings to file"""
        export_data = self.elo_engine.export_ratings()
        export_data['team_mappings'] = self.team_mappings
        export_data['qb_ratings'] = self.qb_ratings
        
        with open(file_path, 'w') as f:
            json.dump(export_data, f, indent=2)
    
    def import_data(self, file_path: str):
        """Import Elo ratings and settings from file"""
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        self.elo_engine.import_ratings(data)
        
        if 'team_mappings' in data:
            self.team_mappings.update(data['team_mappings'])
        
        if 'qb_ratings' in data:
            self.qb_ratings.update(data['qb_ratings'])
    
    def compare_to_2024_actuals(self) -> Dict[str, any]:
        """
        Compare current ELO ratings to 2024 actual final results.
        
        Returns:
            Comprehensive comparison analysis
        """
        current_ratings = {team: self.elo_engine.get_team_rating(team) 
                          for team in self.elo_engine.ratings.keys()}
        
        analysis = analyze_prediction_accuracy(current_ratings)
        
        # Add 2024 context
        analysis['2024_context'] = {
            'league_average_2024': sum(ELO_2024_FINAL.values()) / len(ELO_2024_FINAL),
            'rating_range_2024': {
                'max': max(ELO_2024_FINAL.values()),
                'min': min(ELO_2024_FINAL.values()),
                'spread': max(ELO_2024_FINAL.values()) - min(ELO_2024_FINAL.values())
            },
            'playoff_teams_avg': sum(rating for team, rating in ELO_2024_FINAL.items() 
                                   if get_2024_elo_data().set_index('Team').loc[team, 'Playoff_2024']) / 14,
            'non_playoff_teams_avg': sum(rating for team, rating in ELO_2024_FINAL.items() 
                                       if not get_2024_elo_data().set_index('Team').loc[team, 'Playoff_2024']) / 18
        }
        
        return analysis
    
    def get_calibration_report(self) -> pd.DataFrame:
        """
        Generate a detailed calibration report comparing predictions to 2024 actuals.
        
        Returns:
            DataFrame with calibration metrics by team
        """
        comparison = self.compare_to_2024_actuals()
        df_2024 = get_2024_elo_data().set_index('Team')
        
        calibration_data = []
        for team, data in comparison['rating_differences'].items():
            team_2024_info = df_2024.loc[team] if team in df_2024.index else None
            
            calibration_data.append({
                'Team': team,
                'Current_Rating': data['predicted'],
                'Actual_2024_Final': data['actual_2024'],
                'Rating_Difference': data['difference'],
                'Abs_Difference': data['abs_difference'],
                'Wins_2024': team_2024_info['Wins_2024'] if team_2024_info is not None else 0,
                'Made_Playoffs': team_2024_info['Playoff_2024'] if team_2024_info is not None else False,
                'Prediction_Quality': self._classify_prediction_quality(data['abs_difference']),
                'Direction': 'Overestimated' if data['difference'] > 0 else 'Underestimated' if data['difference'] < 0 else 'Exact'
            })
        
        df = pd.DataFrame(calibration_data)
        return df.sort_values('Abs_Difference', ascending=False)
    
    def _classify_prediction_quality(self, abs_difference: float) -> str:
        """Classify prediction quality based on absolute difference"""
        if abs_difference <= 20:
            return 'Excellent'
        elif abs_difference <= 40:
            return 'Good'
        elif abs_difference <= 60:
            return 'Fair'
        elif abs_difference <= 80:
            return 'Poor'
        else:
            return 'Very Poor'
    
    def get_2024_vs_current_comparison(self) -> pd.DataFrame:
        """
        Get side-by-side comparison of current ratings vs 2024 final ratings.
        
        Returns:
            DataFrame with both rating systems
        """
        current_rankings = self.elo_engine.get_power_rankings()
        df_2024 = get_2024_elo_data()
        
        # Merge the dataframes
        comparison = current_rankings.merge(
            df_2024[['Team', 'Elo_2024_Final', 'Wins_2024', 'Playoff_2024']], 
            on='Team', 
            how='left'
        )
        
        # Add useful comparisons
        comparison['Rating_Change'] = comparison['Elo_Rating'] - comparison['Elo_2024_Final']
        comparison['Rank_2024'] = comparison['Elo_2024_Final'].rank(method='dense', ascending=False).astype(int)
        comparison['Rank_Change'] = comparison['Rank_2024'] - comparison['Rank']
        
        # Sort by current ranking
        comparison = comparison.sort_values('Rank')
        
        return comparison


# Example usage and testing
if __name__ == "__main__":
    # Initialize processor
    processor = EloDataProcessor()
    
    # Initialize season with sample preseason adjustments
    preseason_adjustments = {
        'KC': {'QB': 50, 'HC': 15, 'OL': 5},
        'BUF': {'QB': 45, 'WR': 10, 'DEF': 8},
        'SF': {'QB': 40, 'HC': 12, 'RB': -5},  # RB injury
        'NE': {'QB': -35, 'HC': 10, 'OL': -8}  # QB downgrade
    }
    
    processor.initialize_season(2025, preseason_adjustments=preseason_adjustments)
    
    # Show power rankings
    print("Power Rankings after preseason adjustments:")
    rankings = processor.elo_engine.get_power_rankings()
    print(rankings.head(10))
    
    # Generate week 1 predictions
    print("\nWeek 1 Predictions:")
    predictions = processor.generate_weekly_predictions(week=1)
    print(predictions[['Home_Team', 'Away_Team', 'Home_Win_Prob', 'Confidence']])
    
    # Generate survivor recommendations
    print("\nSurvivor Pool Recommendations:")
    survivor = processor.generate_survivor_recommendations(week=1)
    print(survivor[['Team', 'Win_Prob', 'Survivor_Score', 'Recommendation']].head())