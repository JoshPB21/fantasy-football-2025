#!/usr/bin/env python3
"""
Team Analysis Module for Fantasy Football 2025

Analyzes expected points by NFL team, accounting for QB situations
and position group contributions.

Author: Claude
Date: 2025-08-20
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from pathlib import Path

class TeamAnalyzer:
    """Analyzer for team-level fantasy expected points and position breakdowns"""
    
    def __init__(self, data_processor=None):
        self.data_processor = data_processor
        self.team_data = None
        self.qb_situations = None
        self.bye_week_analyzer = None
        
    def load_data(self):
        """Load data from the data processor"""
        if self.data_processor and hasattr(self.data_processor, 'merged_data'):
            self.team_data = self.data_processor.merged_data.copy()
            print(f"Loaded {len(self.team_data)} players for team analysis")
        else:
            print("Error: No data processor or merged data available")
            
    def identify_qb_situations(self) -> Dict:
        """
        Identify QB competition vs established starter situations.
        
        Returns:
            Dict with team QB situation analysis
        """
        if self.team_data is None:
            self.load_data()
            
        # Filter to QBs only
        qbs = self.team_data[self.team_data['position'] == 'QB'].copy()
        
        if len(qbs) == 0:
            return {}
            
        # Sort by ADP (lower is better)
        qbs = qbs.sort_values('adp', na_position='last')
        
        qb_situations = {}
        
        # Group QBs by team
        for team in qbs['Team'].unique():
            if pd.isna(team) or team == '':
                continue
                
            team_qbs = qbs[qbs['Team'] == team].copy()
            
            # Categorize the QB situation
            fantasy_relevant_qbs = team_qbs[team_qbs['adp'] <= 150]
            
            if len(fantasy_relevant_qbs) == 0:
                # No fantasy-relevant QBs
                situation_type = 'no_fantasy_qb'
                primary_qb = team_qbs.iloc[0] if len(team_qbs) > 0 else None
                competition_factor = 0.0
                
            elif len(fantasy_relevant_qbs) == 1:
                # Clear starter situation
                situation_type = 'established_starter'
                primary_qb = fantasy_relevant_qbs.iloc[0]
                competition_factor = 1.0
                
            else:
                # Multiple fantasy-relevant QBs - competition
                situation_type = 'qb_competition'
                primary_qb = fantasy_relevant_qbs.iloc[0]  # Best ADP
                
                # Calculate competition factor based on ADP gap
                qb1_adp = fantasy_relevant_qbs.iloc[0]['adp']
                qb2_adp = fantasy_relevant_qbs.iloc[1]['adp']
                adp_gap = qb2_adp - qb1_adp
                
                # If gap > 50 ADP spots, treat as established (0.9)
                # If gap < 20 ADP spots, treat as true competition (0.5)
                if adp_gap > 50:
                    competition_factor = 0.9
                elif adp_gap > 30:
                    competition_factor = 0.7
                else:
                    competition_factor = 0.5
                    
            qb_situations[team] = {
                'situation_type': situation_type,
                'primary_qb': primary_qb['display_name'] if primary_qb is not None else None,
                'primary_qb_adp': primary_qb['adp'] if primary_qb is not None else None,
                'primary_qb_expected': primary_qb['avg_points'] if primary_qb is not None else 0,
                'competition_factor': competition_factor,
                'all_qbs': team_qbs[['display_name', 'adp', 'avg_points']].to_dict('records'),
                'fantasy_relevant_count': len(fantasy_relevant_qbs)
            }
            
        self.qb_situations = qb_situations
        return qb_situations
        
    def calculate_team_expected_points(self, method='qb_adjusted') -> pd.DataFrame:
        """
        Calculate expected points by team using different methods.
        
        Args:
            method: 'raw', 'qb_adjusted', or 'position_weighted'
            
        Returns:
            DataFrame with team expected points analysis
        """
        if self.team_data is None:
            self.load_data()
            
        if self.qb_situations is None:
            self.identify_qb_situations()
            
        # Filter to players with valid expected points and teams
        team_data = self.team_data[
            (pd.notna(self.team_data['avg_points'])) & 
            (pd.notna(self.team_data['Team'])) &
            (self.team_data['Team'] != '')
        ].copy()
        
        team_results = []
        
        for team in team_data['Team'].unique():
            team_players = team_data[team_data['Team'] == team].copy()
            
            # Raw calculation - sum all expected points
            raw_expected = team_players['avg_points'].sum()
            
            # Position breakdowns
            position_breakdown = team_players.groupby('position')['avg_points'].agg(['sum', 'count']).round(2)
            
            # QB-adjusted calculation
            if method == 'qb_adjusted' and team in self.qb_situations:
                qb_situation = self.qb_situations[team]
                qb_players = team_players[team_players['position'] == 'QB']
                
                if len(qb_players) > 0:
                    # Apply competition factor to QB points
                    qb_expected = qb_players['avg_points'].sum()
                    adjusted_qb_expected = qb_expected * qb_situation['competition_factor']
                    
                    # Replace QB points with adjusted amount
                    non_qb_expected = team_players[team_players['position'] != 'QB']['avg_points'].sum()
                    qb_adjusted_expected = non_qb_expected + adjusted_qb_expected
                else:
                    qb_adjusted_expected = raw_expected
            else:
                qb_adjusted_expected = raw_expected
                
            # Get bye week info
            bye_week = self.get_team_bye_week(team) if hasattr(self, 'get_team_bye_week') else None
            
            team_result = {
                'team': team,
                'raw_expected_points': round(raw_expected, 2),
                'qb_adjusted_expected': round(qb_adjusted_expected, 2),
                'total_players': len(team_players),
                'qb_situation': self.qb_situations.get(team, {}).get('situation_type', 'unknown'),
                'qb_competition_factor': self.qb_situations.get(team, {}).get('competition_factor', 1.0),
                'primary_qb': self.qb_situations.get(team, {}).get('primary_qb', 'None'),
                'bye_week': bye_week,
                'qb_expected': position_breakdown.loc['QB']['sum'] if 'QB' in position_breakdown.index else 0,
                'rb_expected': position_breakdown.loc['RB']['sum'] if 'RB' in position_breakdown.index else 0,
                'wr_expected': position_breakdown.loc['WR']['sum'] if 'WR' in position_breakdown.index else 0,
                'te_expected': position_breakdown.loc['TE']['sum'] if 'TE' in position_breakdown.index else 0,
                'qb_count': position_breakdown.loc['QB']['count'] if 'QB' in position_breakdown.index else 0,
                'rb_count': position_breakdown.loc['RB']['count'] if 'RB' in position_breakdown.index else 0,
                'wr_count': position_breakdown.loc['WR']['count'] if 'WR' in position_breakdown.index else 0,
                'te_count': position_breakdown.loc['TE']['count'] if 'TE' in position_breakdown.index else 0
            }
            
            team_results.append(team_result)
            
        # Convert to DataFrame and sort by adjusted expected points
        team_df = pd.DataFrame(team_results)
        team_df = team_df.sort_values('qb_adjusted_expected', ascending=False).reset_index(drop=True)
        team_df['rank'] = team_df.index + 1
        
        return team_df
        
    def get_team_bye_week(self, team_code: str) -> Optional[int]:
        """Get bye week for a team (integrate with bye week analyzer if available)"""
        try:
            if self.bye_week_analyzer is None:
                from bye_week_analyzer import get_bye_week_analyzer
                self.bye_week_analyzer = get_bye_week_analyzer()
            
            return self.bye_week_analyzer.get_team_bye_week(team_code)
        except:
            return None
            
    def analyze_qb_impact(self) -> pd.DataFrame:
        """
        Analyze the impact of QB situation adjustments on team rankings.
        
        Returns:
            DataFrame showing teams most affected by QB adjustments
        """
        team_df = self.calculate_team_expected_points()
        
        # Calculate impact of QB adjustments
        team_df['qb_adjustment_impact'] = team_df['qb_adjusted_expected'] - team_df['raw_expected_points']
        team_df['qb_adjustment_pct'] = (team_df['qb_adjustment_impact'] / team_df['raw_expected_points'] * 100).round(2)
        
        # Sort by biggest negative impact (most affected by QB uncertainty)
        qb_impact_df = team_df.sort_values('qb_adjustment_impact').reset_index(drop=True)
        
        return qb_impact_df[['team', 'primary_qb', 'qb_situation', 'qb_competition_factor', 
                           'raw_expected_points', 'qb_adjusted_expected', 'qb_adjustment_impact', 
                           'qb_adjustment_pct']]
        
    def get_team_summary(self) -> Dict:
        """
        Get a summary of team analysis findings.
        
        Returns:
            Dictionary with key insights
        """
        if self.qb_situations is None:
            self.identify_qb_situations()
            
        team_df = self.calculate_team_expected_points()
        
        # Count situation types
        situation_counts = {}
        for team, info in self.qb_situations.items():
            situation = info['situation_type']
            situation_counts[situation] = situation_counts.get(situation, 0) + 1
            
        # Find top and bottom teams
        top_teams = team_df.head(5)[['team', 'qb_adjusted_expected', 'primary_qb']].to_dict('records')
        bottom_teams = team_df.tail(5)[['team', 'qb_adjusted_expected', 'primary_qb']].to_dict('records')
        
        # Find teams most affected by QB uncertainty
        qb_impact_df = self.analyze_qb_impact()
        most_affected = qb_impact_df.head(5)[['team', 'qb_adjustment_impact', 'qb_situation']].to_dict('records')
        
        return {
            'total_teams': len(team_df),
            'qb_situation_breakdown': situation_counts,
            'top_teams': top_teams,
            'bottom_teams': bottom_teams,
            'most_affected_by_qb_uncertainty': most_affected,
            'average_team_expected_points': round(team_df['qb_adjusted_expected'].mean(), 2),
            'total_expected_points': round(team_df['qb_adjusted_expected'].sum(), 2)
        }
        
    def get_position_leaders(self) -> Dict:
        """
        Get teams that lead in each position group.
        
        Returns:
            Dict with position group leaders
        """
        team_df = self.calculate_team_expected_points()
        
        position_leaders = {}
        
        for pos in ['qb', 'rb', 'wr', 'te']:
            expected_col = f'{pos}_expected'
            if expected_col in team_df.columns:
                leader = team_df.loc[team_df[expected_col].idxmax()]
                position_leaders[pos.upper()] = {
                    'team': leader['team'],
                    'expected_points': round(leader[expected_col], 2),
                    'player_count': leader[f'{pos}_count']
                }
                
        return position_leaders
    
    def get_team_roster(self, team_code: str) -> Dict:
        """
        Get detailed roster information for a specific NFL team.
        
        Args:
            team_code: NFL team code (e.g., 'WAS', 'KC', 'PHI')
            
        Returns:
            Dictionary with comprehensive team roster data
        """
        if self.team_data is None:
            self.load_data()
            
        team_code = team_code.upper()
        
        # Get all players for this team
        team_players = self.team_data[
            (self.team_data['Team'] == team_code) & 
            (pd.notna(self.team_data['display_name']))
        ].copy()
        
        if len(team_players) == 0:
            return {
                'team_code': team_code,
                'team_name': f"{team_code} Team",
                'players': [],
                'summary': {},
                'error': f"No players found for team {team_code}"
            }
        
        # Sort players by fantasy relevance (ADP first, then avg_points for non-ADP players)
        team_players['sort_key'] = team_players.apply(
            lambda row: row['adp'] if pd.notna(row['adp']) else 999 + (50 - (row['avg_points'] if pd.notna(row['avg_points']) else 0)),
            axis=1
        )
        team_players = team_players.sort_values('sort_key').reset_index(drop=True)
        
        # Prepare player data
        players_data = []
        for _, player in team_players.iterrows():
            player_info = {
                'name': player['display_name'],
                'position': player['position'],
                'adp': player['adp'] if pd.notna(player['adp']) else None,
                'avg_points_2024': player['avg_points'] if pd.notna(player['avg_points']) else 0,
                'total_points_2024': player['total_points'] if pd.notna(player['total_points']) else 0,
                'games_played': player['games_played'] if pd.notna(player['games_played']) else 0,
                'consistency': player['consistency'] if pd.notna(player['consistency']) else 0,
                'ceiling': player['ceiling'] if pd.notna(player['ceiling']) else 0,
                'floor': player['floor'] if pd.notna(player['floor']) else 0,
                'vor': player['vor'] if pd.notna(player['vor']) else 0,
                'adp_value': player['adp_value'] if pd.notna(player['adp_value']) else 0,
                'is_rookie': player['is_rookie'] if pd.notna(player['is_rookie']) else False,
                'is_handcuff': player['is_handcuff'] if pd.notna(player['is_handcuff']) else False,
                'position_rank_2024': player['position_rank_2024'] if pd.notna(player['position_rank_2024']) else None,
                'overall_rank_2024': player['overall_rank_2024'] if pd.notna(player['overall_rank_2024']) else None,
                'fantasy_relevant': pd.notna(player['adp']) and player['adp'] <= 200,  # Fantasy relevant threshold
                'games_30_plus': player['games_30_plus'] if pd.notna(player['games_30_plus']) else 0
            }
            players_data.append(player_info)
        
        # Calculate team summary
        fantasy_relevant_players = [p for p in players_data if p['fantasy_relevant']]
        
        # Position breakdown
        position_summary = {}
        for pos in ['QB', 'RB', 'WR', 'TE']:
            pos_players = team_players[team_players['position'] == pos]
            fantasy_pos_players = [p for p in players_data if p['position'] == pos and p['fantasy_relevant']]
            
            if len(pos_players) > 0:
                position_summary[pos] = {
                    'total_players': len(pos_players),
                    'fantasy_relevant': len(fantasy_pos_players),
                    'total_expected_points': pos_players['avg_points'].sum() if 'avg_points' in pos_players.columns else 0,
                    'best_adp': pos_players['adp'].min() if pos_players['adp'].notna().any() else None,
                    'top_player': pos_players.iloc[0]['display_name'] if len(pos_players) > 0 else None
                }
        
        # Get bye week
        bye_week = self.get_team_bye_week(team_code) if hasattr(self, 'get_team_bye_week') else None
        
        # Team insights
        insights = []
        
        # Check for strong position groups
        for pos, data in position_summary.items():
            if data['fantasy_relevant'] >= 2:
                insights.append(f"Strong {pos} depth: {data['fantasy_relevant']} fantasy-relevant players")
        
        # Check for potential stacks
        if position_summary.get('QB', {}).get('fantasy_relevant', 0) >= 1:
            passing_options = position_summary.get('WR', {}).get('fantasy_relevant', 0) + position_summary.get('TE', {}).get('fantasy_relevant', 0)
            if passing_options >= 2:
                insights.append(f"Stack potential: Fantasy QB with {passing_options} receiving options")
        
        # Check for handcuffs
        handcuff_players = [p for p in players_data if p['is_handcuff']]
        if handcuff_players:
            insights.append(f"Handcuff opportunities: {len(handcuff_players)} backup RBs")
        
        # Check for rookies
        rookie_players = [p for p in players_data if p['is_rookie'] and p['fantasy_relevant']]
        if rookie_players:
            insights.append(f"Rookie upside: {len(rookie_players)} fantasy-relevant rookies")
        
        summary = {
            'total_players': len(players_data),
            'fantasy_relevant_players': len(fantasy_relevant_players),
            'bye_week': bye_week,
            'position_breakdown': position_summary,
            'best_adp': min([p['adp'] for p in players_data if p['adp']], default=None),
            'total_expected_points': sum([p['avg_points_2024'] for p in players_data]),
            'insights': insights
        }
        
        return {
            'team_code': team_code,
            'team_name': f"{team_code} Team",
            'players': players_data,
            'summary': summary,
            'error': None
        }
    
    def compare_teams(self, team1: str, team2: str) -> Dict:
        """
        Compare rosters between two teams.
        
        Args:
            team1, team2: NFL team codes to compare
            
        Returns:
            Dictionary with comparison data
        """
        roster1 = self.get_team_roster(team1)
        roster2 = self.get_team_roster(team2)
        
        if roster1['error'] or roster2['error']:
            return {
                'error': f"Could not load data for one or both teams: {roster1.get('error', '')} {roster2.get('error', '')}"
            }
        
        comparison = {
            'team1': roster1,
            'team2': roster2,
            'comparison_summary': {
                'fantasy_players': {
                    'team1': roster1['summary']['fantasy_relevant_players'],
                    'team2': roster2['summary']['fantasy_relevant_players'],
                    'winner': team1 if roster1['summary']['fantasy_relevant_players'] > roster2['summary']['fantasy_relevant_players'] else team2
                },
                'expected_points': {
                    'team1': roster1['summary']['total_expected_points'],
                    'team2': roster2['summary']['total_expected_points'],
                    'winner': team1 if roster1['summary']['total_expected_points'] > roster2['summary']['total_expected_points'] else team2
                },
                'best_player': {
                    'team1': roster1['summary']['best_adp'],
                    'team2': roster2['summary']['best_adp'],
                    'winner': team1 if (roster1['summary']['best_adp'] or 999) < (roster2['summary']['best_adp'] or 999) else team2
                }
            }
        }
        
        return comparison

# Test the module
if __name__ == "__main__":
    print("Testing TeamAnalyzer module...")
    
    # This would normally be called with a loaded data processor
    # analyzer = TeamAnalyzer(data_processor)
    # analyzer.load_data()
    # results = analyzer.calculate_team_expected_points()
    
    print("TeamAnalyzer module ready for integration!")