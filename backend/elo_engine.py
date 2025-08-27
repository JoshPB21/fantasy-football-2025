"""
NFL Elo Rating System Engine

A comprehensive Elo rating system for NFL teams that provides:
- Team strength ratings with win probability calculations
- Margin of victory scaling and home field advantage
- QB and injury adjustments
- Season-to-season regression
- Survivor pool optimization
"""

import math
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Union
from dataclasses import dataclass
from datetime import datetime, timedelta
import json


@dataclass
class GameResult:
    """Represents a completed NFL game result"""
    home_team: str
    away_team: str
    home_score: int
    away_score: int
    date: str
    week: int
    season: int
    playoff: bool = False
    neutral_site: bool = False
    
    @property
    def home_win(self) -> bool:
        return self.home_score > self.away_score
    
    @property
    def margin(self) -> int:
        return abs(self.home_score - self.away_score)
    
    @property
    def result(self) -> float:
        """Home team result: 1.0 = win, 0.0 = loss, 0.5 = tie"""
        if self.home_score > self.away_score:
            return 1.0
        elif self.home_score < self.away_score:
            return 0.0
        else:
            return 0.5


@dataclass
class TeamAdjustments:
    """Holds temporary adjustments for a team's Elo rating"""
    qb_adjustment: float = 0.0
    injury_adjustment: float = 0.0
    rest_adjustment: float = 0.0
    travel_adjustment: float = 0.0
    
    @property
    def total_adjustment(self) -> float:
        return (self.qb_adjustment + self.injury_adjustment + 
                self.rest_adjustment + self.travel_adjustment)


class EloEngine:
    """Core Elo rating system for NFL teams"""
    
    def __init__(self, 
                 base_rating: float = 1500,
                 k_factor: float = 25,
                 home_field_advantage: float = 40,
                 scale_factor: float = 400,
                 mov_multiplier_base: float = 1.0,
                 carryover_factor: float = 0.6,
                 preseason_delta_cap: float = 80,
                 preseason_half_life: float = 8):
        """
        Initialize the Elo engine with configurable parameters.
        
        Args:
            base_rating: Starting rating for all teams (default: 1500)
            k_factor: Learning rate for rating updates (default: 25)
            home_field_advantage: Elo bonus for home teams (default: 40)
            scale_factor: Scaling factor for win probability (default: 400)
            mov_multiplier_base: Base multiplier for margin of victory (default: 1.0)
            carryover_factor: How much of last season's rating to carry over (default: 0.6)
            preseason_delta_cap: Maximum total preseason adjustment (default: 80)
            preseason_half_life: Games until preseason adjustments decay to half (default: 8)
        """
        self.base_rating = base_rating
        self.k_factor = k_factor
        self.hfa = home_field_advantage
        self.scale = scale_factor
        self.mov_base = mov_multiplier_base
        self.carryover = carryover_factor
        self.preseason_cap = preseason_delta_cap
        self.half_life = preseason_half_life
        
        # Team ratings: {team_name: current_elo_rating}
        self.ratings: Dict[str, float] = {}
        
        # Preseason adjustments that decay over time: {team_name: {adjustment_type: value}}
        self.preseason_deltas: Dict[str, Dict[str, float]] = {}
        
        # Game history for backtesting and analysis
        self.game_history: List[GameResult] = []
        
        # Current week/season tracking
        self.current_season: int = 2025
        self.current_week: int = 1
        self.games_played_this_season: Dict[str, int] = {}
        
        # Initialize all 32 NFL teams
        self._initialize_teams()
    
    def _initialize_teams(self):
        """Initialize all 32 NFL teams with base ratings"""
        nfl_teams = [
            'ARI', 'ATL', 'BAL', 'BUF', 'CAR', 'CHI', 'CIN', 'CLE',
            'DAL', 'DEN', 'DET', 'GB', 'HOU', 'IND', 'JAX', 'KC',
            'LV', 'LAC', 'LAR', 'MIA', 'MIN', 'NE', 'NO', 'NYG',
            'NYJ', 'PHI', 'PIT', 'SF', 'SEA', 'TB', 'TEN', 'WAS'
        ]
        
        for team in nfl_teams:
            self.ratings[team] = self.base_rating
            self.preseason_deltas[team] = {}
            self.games_played_this_season[team] = 0
    
    def get_team_rating(self, team: str, adjustments: Optional[TeamAdjustments] = None) -> float:
        """
        Get a team's current Elo rating with optional temporary adjustments.
        
        Args:
            team: Team abbreviation
            adjustments: Optional temporary adjustments for this calculation
            
        Returns:
            Adjusted Elo rating for the team
        """
        if team not in self.ratings:
            self.ratings[team] = self.base_rating
        
        base_elo = self.ratings[team]
        
        # Add decaying preseason adjustments
        preseason_total = 0.0
        games_played = self.games_played_this_season.get(team, 0)
        
        for adjustment_type, delta in self.preseason_deltas[team].items():
            decayed_delta = delta * (0.5 ** (games_played / self.half_life))
            preseason_total += decayed_delta
        
        # Add temporary adjustments if provided
        temp_adjustments = 0.0
        if adjustments:
            temp_adjustments = adjustments.total_adjustment
        
        return base_elo + preseason_total + temp_adjustments
    
    def calculate_win_probability(self, 
                                home_team: str, 
                                away_team: str,
                                neutral_site: bool = False,
                                home_adjustments: Optional[TeamAdjustments] = None,
                                away_adjustments: Optional[TeamAdjustments] = None) -> float:
        """
        Calculate the probability that the home team wins.
        
        Args:
            home_team: Home team abbreviation
            away_team: Away team abbreviation  
            neutral_site: Whether the game is at a neutral site
            home_adjustments: Optional adjustments for home team
            away_adjustments: Optional adjustments for away team
            
        Returns:
            Probability of home team winning (0.0 to 1.0)
        """
        home_elo = self.get_team_rating(home_team, home_adjustments)
        away_elo = self.get_team_rating(away_team, away_adjustments)
        
        # Apply home field advantage unless neutral site
        hfa_bonus = 0 if neutral_site else self.hfa
        elo_diff = home_elo - away_elo + hfa_bonus
        
        # Convert to win probability using logistic function
        win_prob = 1.0 / (1.0 + 10**(-elo_diff / self.scale))
        
        return win_prob
    
    def calculate_mov_multiplier(self, margin: int, elo_diff: float) -> float:
        """
        Calculate margin of victory multiplier for rating updates.
        
        Args:
            margin: Point margin of victory
            elo_diff: Elo difference (winner_elo - loser_elo)
            
        Returns:
            Multiplier for the K-factor based on margin and expected outcome
        """
        if margin == 0:
            return self.mov_base
        
        # Base logarithmic scaling for margin
        base_multiplier = math.log(margin + 1)
        
        # Reduce multiplier for expected blowouts (large elo_diff)
        # More surprising margins get higher multipliers
        expected_factor = 2.2 / (1.0 if margin == 0 else 
                                (abs(elo_diff) * 0.001 + 2.2))
        
        return base_multiplier * expected_factor * self.mov_base
    
    def update_ratings(self, game: GameResult):
        """
        Update team ratings based on game result.
        
        Args:
            game: GameResult object with game details
        """
        # Get current ratings
        home_elo = self.get_team_rating(game.home_team)
        away_elo = self.get_team_rating(game.away_team)
        
        # Calculate expected win probability
        expected_home_win = self.calculate_win_probability(
            game.home_team, game.away_team, game.neutral_site
        )
        
        # Calculate rating change
        elo_diff = home_elo - away_elo + (0 if game.neutral_site else self.hfa)
        mov_multiplier = self.calculate_mov_multiplier(game.margin, elo_diff)
        
        # Calculate the rating delta
        delta = self.k_factor * mov_multiplier * (game.result - expected_home_win)
        
        # Apply playoff multiplier if needed (optional enhancement)
        if game.playoff:
            delta *= 1.2
        
        # Update ratings
        self.ratings[game.home_team] += delta
        self.ratings[game.away_team] -= delta
        
        # Update games played counter
        self.games_played_this_season[game.home_team] += 1
        self.games_played_this_season[game.away_team] += 1
        
        # Store game in history
        self.game_history.append(game)
    
    def add_preseason_adjustment(self, team: str, adjustment_type: str, value: float):
        """
        Add a preseason adjustment that will decay over time.
        
        Args:
            team: Team abbreviation
            adjustment_type: Type of adjustment ('QB', 'HC', 'OC', 'OL', etc.)
            value: Elo points to adjust (positive or negative)
        """
        if team not in self.preseason_deltas:
            self.preseason_deltas[team] = {}
        
        self.preseason_deltas[team][adjustment_type] = value
        
        # Apply cap to total adjustments
        total_delta = sum(self.preseason_deltas[team].values())
        if abs(total_delta) > self.preseason_cap:
            # Proportionally scale down all adjustments
            scale_factor = self.preseason_cap / abs(total_delta)
            for adj_type in self.preseason_deltas[team]:
                self.preseason_deltas[team][adj_type] *= scale_factor
    
    def regress_ratings_new_season(self, new_season: int):
        """
        Regress all ratings toward the mean for a new season.
        
        Args:
            new_season: Year of the new season
        """
        self.current_season = new_season
        self.current_week = 1
        
        # Regress ratings toward mean
        for team in self.ratings:
            old_rating = self.ratings[team]
            self.ratings[team] = (self.base_rating + 
                                self.carryover * (old_rating - self.base_rating))
        
        # Reset games played
        for team in self.games_played_this_season:
            self.games_played_this_season[team] = 0
    
    def get_power_rankings(self) -> pd.DataFrame:
        """
        Get current power rankings sorted by Elo rating.
        
        Returns:
            DataFrame with team rankings and ratings
        """
        rankings_data = []
        
        for team, rating in self.ratings.items():
            current_rating = self.get_team_rating(team)
            preseason_total = current_rating - rating  # Difference shows preseason adjustments
            
            rankings_data.append({
                'Rank': 0,  # Will be filled after sorting
                'Team': team,
                'Elo_Rating': round(current_rating, 1),
                'Base_Rating': round(rating, 1),
                'Preseason_Adj': round(preseason_total, 1),
                'Games_Played': self.games_played_this_season.get(team, 0)
            })
        
        df = pd.DataFrame(rankings_data)
        df = df.sort_values('Elo_Rating', ascending=False)
        df['Rank'] = range(1, len(df) + 1)
        
        return df.reset_index(drop=True)
    
    def predict_games(self, matchups: List[Tuple[str, str, bool]]) -> pd.DataFrame:
        """
        Predict outcomes for a list of matchups.
        
        Args:
            matchups: List of (home_team, away_team, neutral_site) tuples
            
        Returns:
            DataFrame with game predictions and probabilities
        """
        predictions = []
        
        for home_team, away_team, neutral_site in matchups:
            home_win_prob = self.calculate_win_probability(
                home_team, away_team, neutral_site
            )
            away_win_prob = 1.0 - home_win_prob
            
            # Determine favorite
            if home_win_prob > 0.5:
                favorite = home_team
                favorite_prob = home_win_prob
                underdog = away_team
                underdog_prob = away_win_prob
            else:
                favorite = away_team
                favorite_prob = away_win_prob
                underdog = home_team
                underdog_prob = home_win_prob
            
            # Calculate implied Elo spread
            home_elo = self.get_team_rating(home_team)
            away_elo = self.get_team_rating(away_team)
            elo_diff = home_elo - away_elo + (0 if neutral_site else self.hfa)
            implied_spread = elo_diff / 25  # Rough conversion to point spread
            
            predictions.append({
                'Home_Team': home_team,
                'Away_Team': away_team,
                'Home_Elo': round(home_elo, 1),
                'Away_Elo': round(away_elo, 1),
                'Home_Win_Prob': round(home_win_prob, 3),
                'Away_Win_Prob': round(away_win_prob, 3),
                'Favorite': favorite,
                'Favorite_Prob': round(favorite_prob, 3),
                'Underdog': underdog,
                'Underdog_Prob': round(underdog_prob, 3),
                'Implied_Spread': round(implied_spread, 1),
                'Neutral_Site': neutral_site,
                'Confidence_Level': self._get_confidence_level(max(home_win_prob, away_win_prob))
            })
        
        return pd.DataFrame(predictions)
    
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
    
    def calculate_survivor_scores(self, 
                                matchups: List[Tuple[str, str, bool]],
                                future_value_weight: float = 0.3,
                                leverage_weight: float = 0.05,
                                crowd_picks: Optional[Dict[str, float]] = None) -> pd.DataFrame:
        """
        Calculate survivor pool scores for each team.
        
        Args:
            matchups: List of (home_team, away_team, neutral_site) tuples
            future_value_weight: How much to weight future value (lambda)
            leverage_weight: How much to weight leverage (mu)
            crowd_picks: Optional dict of {team: pick_percentage}
            
        Returns:
            DataFrame with survivor recommendations
        """
        predictions_df = self.predict_games(matchups)
        survivor_data = []
        
        for _, game in predictions_df.iterrows():
            # Evaluate both teams as potential survivor picks
            for team_type in ['Home', 'Away']:
                team = game[f'{team_type}_Team']
                win_prob = game[f'{team_type}_Win_Prob']
                
                # Skip teams with low win probability
                if win_prob < 0.55:
                    continue
                
                # Estimate future value (simplified - could be enhanced with schedule analysis)
                team_elo = game[f'{team_type}_Elo']
                future_value = max(0, (team_elo - self.base_rating) / 1000)  # Normalize to 0-1 range
                
                # Calculate leverage from crowd picks
                leverage = 0.0
                if crowd_picks and team in crowd_picks:
                    pick_percentage = crowd_picks[team]
                    # Higher leverage for less popular picks
                    leverage = leverage_weight * (1.0 - pick_percentage / 100.0)
                
                # Calculate survivor score
                score = (win_prob - 
                        future_value_weight * future_value + 
                        leverage)
                
                survivor_data.append({
                    'Team': team,
                    'Opponent': game['Away_Team'] if team_type == 'Home' else game['Home_Team'],
                    'Location': 'Home' if team_type == 'Home' else 'Away',
                    'Win_Prob': round(win_prob, 3),
                    'Elo_Rating': round(team_elo, 1),
                    'Future_Value': round(future_value, 3),
                    'Leverage': round(leverage, 3),
                    'Survivor_Score': round(score, 3),
                    'Crowd_Pick_Pct': crowd_picks.get(team, 0) if crowd_picks else 0,
                    'Recommendation': self._get_survivor_recommendation(score, win_prob)
                })
        
        df = pd.DataFrame(survivor_data)
        return df.sort_values('Survivor_Score', ascending=False).reset_index(drop=True)
    
    def _get_survivor_recommendation(self, score: float, win_prob: float) -> str:
        """Convert survivor score to recommendation level"""
        if score >= 0.75 and win_prob >= 0.75:
            return "Excellent"
        elif score >= 0.65 and win_prob >= 0.70:
            return "Very Good"
        elif score >= 0.55 and win_prob >= 0.65:
            return "Good"
        elif score >= 0.50:
            return "Consider"
        else:
            return "Avoid"
    
    def export_ratings(self) -> Dict:
        """Export current state for saving/loading"""
        return {
            'ratings': self.ratings.copy(),
            'preseason_deltas': self.preseason_deltas.copy(),
            'games_played': self.games_played_this_season.copy(),
            'current_season': self.current_season,
            'current_week': self.current_week,
            'parameters': {
                'base_rating': self.base_rating,
                'k_factor': self.k_factor,
                'hfa': self.hfa,
                'scale': self.scale,
                'mov_base': self.mov_base,
                'carryover': self.carryover,
                'preseason_cap': self.preseason_cap,
                'half_life': self.half_life
            }
        }
    
    def import_ratings(self, data: Dict):
        """Import state from saved data"""
        self.ratings = data['ratings'].copy()
        self.preseason_deltas = data['preseason_deltas'].copy()
        self.games_played_this_season = data['games_played'].copy()
        self.current_season = data['current_season']
        self.current_week = data['current_week']
        
        # Update parameters if provided
        if 'parameters' in data:
            params = data['parameters']
            self.base_rating = params.get('base_rating', self.base_rating)
            self.k_factor = params.get('k_factor', self.k_factor)
            self.hfa = params.get('hfa', self.hfa)
            self.scale = params.get('scale', self.scale)
            self.mov_base = params.get('mov_base', self.mov_base)
            self.carryover = params.get('carryover', self.carryover)
            self.preseason_cap = params.get('preseason_cap', self.preseason_cap)
            self.half_life = params.get('half_life', self.half_life)


# Example usage and testing
if __name__ == "__main__":
    # Initialize Elo engine
    elo = EloEngine()
    
    # Add some preseason adjustments
    elo.add_preseason_adjustment('KC', 'QB', 50)  # Elite QB
    elo.add_preseason_adjustment('KC', 'HC', 15)  # Good coaching
    
    elo.add_preseason_adjustment('NE', 'QB', -40)  # QB downgrade
    elo.add_preseason_adjustment('NE', 'HC', 10)   # New coach
    
    # Print power rankings
    print("Initial Power Rankings:")
    print(elo.get_power_rankings().head(10))
    
    # Predict some games
    sample_matchups = [
        ('KC', 'NE', False),
        ('SF', 'DAL', False),
        ('BUF', 'MIA', False)
    ]
    
    print("\nGame Predictions:")
    predictions = elo.predict_games(sample_matchups)
    print(predictions[['Home_Team', 'Away_Team', 'Favorite', 'Favorite_Prob', 'Confidence_Level']])
    
    # Survivor pool recommendations
    print("\nSurvivor Pool Recommendations:")
    survivor_picks = elo.calculate_survivor_scores(sample_matchups)
    print(survivor_picks[['Team', 'Win_Prob', 'Survivor_Score', 'Recommendation']].head())