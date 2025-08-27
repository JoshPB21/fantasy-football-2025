#!/usr/bin/env python3
"""
Standalone Bye Week Analyzer module for Fantasy Football 2025.

This module provides bye week planning functionality without affecting
the existing Z-Score analysis code. Designed for safe integration.

Author: Claude
Date: 2025-08-20
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple

class ByeWeekAnalyzer:
    """Standalone analyzer for bye week planning and analysis"""
    
    def __init__(self):
        self.bye_week_data = None
        self.team_schedules = None
        self.data_loaded = False
    
    def load_bye_week_data(self) -> bool:
        """
        Load bye week data. First try real 2025 data, then fall back to nfl2025-matchups package.
        Returns True if successful, False otherwise.
        """
        # Try to load real 2025 data first
        try:
            from real_bye_week_data_2025 import BYE_WEEKS_2025, TEAM_CODES_2025
            
            self.bye_week_data = BYE_WEEKS_2025
            self.team_codes = TEAM_CODES_2025
            self.data_loaded = True
            
            print(f"Loaded real 2025 bye week data for {len(BYE_WEEKS_2025)} weeks")
            return True
            
        except ImportError:
            print("Real 2025 data not found, trying nfl2025-matchups package...")
            
        # Fall back to nfl2025-matchups package
        try:
            import nfl2025_matchups
            from nfl2025_matchups import byes, get_all
            from nfl2025_matchups.models import TEAM_CODES
            
            # Load all bye weeks (1-18)
            bye_weeks = {}
            for week in range(1, 19):
                teams_on_bye = byes(week)
                if teams_on_bye:
                    bye_weeks[week] = teams_on_bye
            
            self.bye_week_data = bye_weeks
            self.team_codes = TEAM_CODES
            self.data_loaded = True
            
            print(f"Loaded bye week data for {len(bye_weeks)} weeks from nfl2025-matchups")
            return True
            
        except ImportError:
            print("Warning: nfl2025-matchups package not installed. Bye week features disabled.")
            return False
        except Exception as e:
            print(f"Error loading bye week data: {e}")
            return False
    
    def get_team_bye_week(self, team_code: str) -> Optional[int]:
        """
        Get the bye week for a specific team.
        
        Args:
            team_code: NFL team code (e.g., 'PHI', 'KC')
            
        Returns:
            Bye week number (1-18) or None if not found
        """
        if not self.data_loaded or not self.bye_week_data:
            return None
        
        team_code = team_code.upper()
        
        # Handle team code variations between data sources
        team_code_mapping = {
            'WAS': 'WSH',  # Washington Commanders - ADP data uses WAS, bye week data uses WSH
        }
        
        # Check original code first
        for week, teams in self.bye_week_data.items():
            if team_code in teams:
                return week
                
        # Check mapped code
        mapped_code = team_code_mapping.get(team_code)
        if mapped_code:
            for week, teams in self.bye_week_data.items():
                if mapped_code in teams:
                    return week
        
        return None
    
    def get_teams_on_bye(self, week: int) -> List[str]:
        """
        Get all teams on bye for a specific week.
        
        Args:
            week: Week number (1-18)
            
        Returns:
            List of team codes on bye
        """
        if not self.data_loaded or not self.bye_week_data:
            return []
        
        return self.bye_week_data.get(week, [])
    
    def add_bye_week_to_dataframe(self, df: pd.DataFrame, team_column: str = 'Team') -> pd.DataFrame:
        """
        Safely add bye week information to an existing DataFrame.
        
        Args:
            df: DataFrame with player data
            team_column: Name of the column containing team codes
            
        Returns:
            Copy of DataFrame with bye_week column added (original unchanged)
        """
        if not self.data_loaded:
            # If bye week data not available, return copy with empty bye_week column
            df_copy = df.copy()
            df_copy['bye_week'] = 'N/A'
            return df_copy
        
        df_copy = df.copy()
        
        # Add bye week column
        df_copy['bye_week'] = df_copy[team_column].apply(
            lambda team: self.get_team_bye_week(team) if pd.notna(team) else None
        )
        
        # Convert to string for display, handle None values
        df_copy['bye_week'] = df_copy['bye_week'].apply(
            lambda x: f"Week {x}" if x is not None else "N/A"
        )
        
        return df_copy
    
    def get_bye_week_summary(self) -> Dict[int, Dict]:
        """
        Get a summary of all bye weeks with team counts and names.
        
        Returns:
            Dictionary with week numbers as keys and summary info as values
        """
        if not self.data_loaded or not self.bye_week_data:
            return {}
        
        summary = {}
        
        for week, teams in self.bye_week_data.items():
            team_names = []
            for team_code in teams:
                if team_code in self.team_codes:
                    team_names.append(self.team_codes[team_code])
                else:
                    team_names.append(team_code)
            
            summary[week] = {
                'team_count': len(teams),
                'team_codes': teams,
                'team_names': team_names
            }
        
        return summary
    
    def analyze_bye_week_impact(self, players_df: pd.DataFrame, team_column: str = 'Team') -> Dict:
        """
        Analyze the impact of bye weeks on a fantasy roster.
        
        Args:
            players_df: DataFrame with player data including team information
            team_column: Name of the column containing team codes
            
        Returns:
            Dictionary with bye week impact analysis
        """
        if not self.data_loaded:
            return {
                'error': 'Bye week data not available',
                'weeks_with_byes': {},
                'max_players_out': 0,
                'problematic_weeks': []
            }
        
        # Add bye week info to players
        df_with_byes = self.add_bye_week_to_dataframe(players_df, team_column)
        
        # Count players out each week
        weeks_impact = {}
        
        for week in range(1, 19):
            players_out = df_with_byes[df_with_byes['bye_week'] == f"Week {week}"]
            
            if len(players_out) > 0:
                weeks_impact[week] = {
                    'players_out': len(players_out),
                    'players': players_out['display_name'].tolist() if 'display_name' in players_out.columns else players_out.index.tolist(),
                    'positions': players_out['position'].value_counts().to_dict() if 'position' in players_out.columns else {}
                }
        
        # Find problematic weeks (4+ players out)
        problematic_weeks = [week for week, data in weeks_impact.items() if data['players_out'] >= 4]
        
        max_players_out = max([data['players_out'] for data in weeks_impact.values()]) if weeks_impact else 0
        
        return {
            'weeks_with_byes': weeks_impact,
            'max_players_out': max_players_out,
            'problematic_weeks': problematic_weeks,
            'total_bye_weeks': len(weeks_impact)
        }
    
    def get_safe_streaming_weeks(self, position: str = None) -> List[int]:
        """
        Get weeks that are good for streaming (fewer teams on bye).
        
        Args:
            position: Optional position filter
            
        Returns:
            List of week numbers with fewer bye teams
        """
        if not self.data_loaded or not self.bye_week_data:
            return []
        
        # Count teams on bye each week
        week_counts = [(week, len(teams)) for week, teams in self.bye_week_data.items()]
        week_counts.sort(key=lambda x: x[1])  # Sort by number of teams on bye
        
        # Return weeks with 2 or fewer teams on bye (good for streaming)
        safe_weeks = [week for week, count in week_counts if count <= 2]
        
        return safe_weeks
    
    def get_status(self) -> Dict:
        """Get the current status of the bye week analyzer"""
        return {
            'data_loaded': self.data_loaded,
            'total_bye_weeks': len(self.bye_week_data) if self.bye_week_data else 0,
            'total_teams': len(self.team_codes) if hasattr(self, 'team_codes') else 0
        }

# Convenience function for easy integration
def get_bye_week_analyzer() -> ByeWeekAnalyzer:
    """
    Get a configured ByeWeekAnalyzer instance.
    Handles initialization and data loading safely.
    """
    analyzer = ByeWeekAnalyzer()
    
    try:
        analyzer.load_bye_week_data()
    except Exception as e:
        print(f"Warning: Could not load bye week data: {e}")
    
    return analyzer

# Test the module independently
if __name__ == "__main__":
    print("Testing ByeWeekAnalyzer module...")
    
    analyzer = get_bye_week_analyzer()
    status = analyzer.get_status()
    
    print(f"Status: {status}")
    
    if status['data_loaded']:
        print("\nBye Week Summary:")
        summary = analyzer.get_bye_week_summary()
        for week, info in summary.items():
            print(f"  Week {week}: {info['team_count']} teams - {', '.join(info['team_codes'])}")
        
        print(f"\nTest: PHI bye week: {analyzer.get_team_bye_week('PHI')}")
        print(f"Test: Teams on bye week 5: {analyzer.get_teams_on_bye(5)}")
        
        safe_weeks = analyzer.get_safe_streaming_weeks()
        print(f"Safe streaming weeks: {safe_weeks}")
    
    print("\nByeWeekAnalyzer module test complete!")