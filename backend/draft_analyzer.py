import pandas as pd
import numpy as np
from data_processor import FantasyDataProcessor

class DraftAnalyzer:
    def __init__(self):
        # Set the data directory to the parent directory
        import os
        current_dir = os.path.dirname(os.path.abspath(__file__))
        data_dir = os.path.join(current_dir, "..")
        self.processor = FantasyDataProcessor(data_dir)
        self.data_loaded = False
        
    def load_data(self):
        """Load and process all data"""
        self.processor.load_performance_data()
        self.processor.load_adp_data()
        self.processor.load_rookie_data()
        self.processor.load_handcuff_data()
        self.processor.load_projections_2025()
        self.processor.load_adp_changes()
        self.processor.merge_data()
        self.processor.calculate_value_metrics()
        self.data_loaded = True
    
    def get_value_picks(self, round_num, league_size=12, position_filter=None):
        """Get best value picks for a specific round"""
        if not self.data_loaded:
            self.load_data()
        
        recommendations = self.processor.get_draft_recommendations(round_num, league_size)
        
        if position_filter:
            recommendations = recommendations[recommendations['position'] == position_filter]
        
        return recommendations.to_dict('records')
    
    def get_player_analysis(self, player_name):
        """Get detailed analysis for a specific player"""
        if not self.data_loaded:
            self.load_data()
        
        data = self.processor.merged_data
        player_data = data[data['Player'].str.contains(player_name, case=False, na=False)]
        
        if player_data.empty:
            return None
        
        player = player_data.iloc[0]
        
        analysis = {
            'name': player['Player'],
            'position': player['position'],
            'team': player.get('Team', 'Unknown'),
            'adp': player.get('adp', 'N/A'),
            'total_points_2024': player.get('total_points', 'N/A'),
            'avg_points_2024': player.get('avg_points', 'N/A'),
            'games_played': player.get('games_played', 'N/A'),
            'consistency': player.get('consistency', 'N/A'),
            'ceiling': player.get('ceiling', 'N/A'),
            'floor': player.get('floor', 'N/A'),
            'vor': player.get('vor', 'N/A'),
            'adp_value': player.get('adp_value', 'N/A'),
            'position_rank_2024': player.get('position_rank_2024', 'N/A')
        }
        
        return analysis
    
    def compare_adp_vs_performance(self, position=None):
        """Compare ADP rankings vs 2024 performance rankings"""
        if not self.data_loaded:
            self.load_data()
        
        data = self.processor.merged_data.copy()
        
        if position:
            data = data[data['position'] == position]
        
        # Filter players with both ADP and performance data
        valid_data = data[(data['adp'].notna()) & (data['total_points'].notna())].copy()
        
        # Sort by ADP and performance
        valid_data['adp_rank'] = valid_data['adp'].rank(method='min')
        valid_data['performance_rank'] = valid_data['total_points'].rank(method='min', ascending=False)
        
        # Calculate difference
        valid_data['rank_difference'] = valid_data['performance_rank'] - valid_data['adp_rank']
        
        # Get biggest steals (performed much better than ADP)
        steals = valid_data.nsmallest(10, 'rank_difference')[
            ['Player', 'position', 'adp', 'total_points', 'adp_rank', 'performance_rank', 'rank_difference']
        ]
        
        # Get biggest busts (performed much worse than ADP)
        busts = valid_data.nlargest(10, 'rank_difference')[
            ['Player', 'position', 'adp', 'total_points', 'adp_rank', 'performance_rank', 'rank_difference']
        ]
        
        return {
            'steals': steals.to_dict('records'),
            'busts': busts.to_dict('records')
        }
    
    def get_positional_tiers(self, position, tier_method='hybrid'):
        """Get positional tiers using advanced statistical methods"""
        if not self.data_loaded:
            self.load_data()
        
        try:
            from tier_analyzer import AdvancedTierAnalyzer
            
            # Create advanced tier analyzer
            tier_analyzer = AdvancedTierAnalyzer(self.processor)
            
            # Get tiers using specified method
            if tier_method == 'hybrid':
                tiers = tier_analyzer.create_tiers_hybrid(position)
            elif tier_method == 'kmeans':
                tiers = tier_analyzer.create_tiers_kmeans(position)
            elif tier_method == 'stddev':
                tiers = tier_analyzer.create_tiers_stddev(position)
            elif tier_method == 'gaps':
                tiers = tier_analyzer.create_tiers_value_gaps(position)
            else:
                # Fallback to hybrid
                tiers = tier_analyzer.create_tiers_hybrid(position)
            
            # Add tier value analysis
            value_analysis = tier_analyzer.analyze_tier_value(tiers)
            
            return {
                'tiers': tiers,
                'value_analysis': value_analysis,
                'method': tier_method,
                'position': position
            }
            
        except Exception as e:
            print(f"Error creating advanced tiers for {position}: {e}")
            # Fallback to simple tier system
            return self._get_simple_tiers(position)
    
    def _get_simple_tiers(self, position, tier_size=12):
        """Fallback simple tier system"""
        data = self.processor.merged_data
        pos_data = data[
            (data['position'] == position) & 
            (data['total_points'].notna())
        ].copy()
        
        pos_data = pos_data.sort_values('total_points', ascending=False)
        
        tiers = []
        for i in range(0, len(pos_data), tier_size):
            tier_players = pos_data.iloc[i:i+tier_size]
            tier_num = (i // tier_size) + 1
            
            players = []
            for _, player in tier_players.iterrows():
                players.append({
                    'name': player.get('display_name', player.get('Player', 'Unknown')),
                    'total_points': player.get('total_points', 0),
                    'avg_points': player.get('avg_points', 0),
                    'adp': player.get('adp', None),
                    'adp_value': player.get('adp_value', 0)
                })
            
            tier_info = {
                'tier': tier_num,
                'position': position,
                'method': 'Simple Equal-Size',
                'player_count': len(players),
                'avg_total_points': tier_players['total_points'].mean(),
                'avg_avg_points': tier_players['avg_points'].mean(),
                'point_range': f"{tier_players['total_points'].min():.1f} - {tier_players['total_points'].max():.1f}",
                'players': players
            }
            tiers.append(tier_info)
        
        return {
            'tiers': tiers,
            'value_analysis': {'best_values': [], 'adp_tier_mismatches': [], 'tier_summary': []},
            'method': 'simple',
            'position': position
        }
    
    def get_overall_rankings(self, position=None, top_n=50):
        """Get comprehensive overall rankings - includes all players (veterans, rookies, handcuffs)"""
        if not self.data_loaded:
            self.load_data()
        
        rankings = self.processor.get_overall_rankings(position, top_n)
        
        if rankings is not None and len(rankings) > 0:
            return rankings.to_dict('records')
        else:
            return []
    
    def simulate_draft_strategy(self, draft_strategy, league_size=12, num_rounds=16):
        """Simulate different draft strategies"""
        if not self.data_loaded:
            self.load_data()
        
        data = self.processor.merged_data
        available_players = data[data['total_points'].notna()].copy()
        available_players = available_players.sort_values('adp_value', ascending=False)
        
        strategies = {
            'value_based': self._draft_by_value,
            'position_based': self._draft_by_position,
            'adp_based': self._draft_by_adp,
            'robust_rb': self._draft_robust_rb
        }
        
        if draft_strategy not in strategies:
            return None
        
        return strategies[draft_strategy](available_players, league_size, num_rounds)
    
    def _draft_by_value(self, available_players, league_size, num_rounds):
        """Draft purely by value (VOR/ADP)"""
        drafted_team = []
        available = available_players.copy()
        
        for round_num in range(1, num_rounds + 1):
            if len(available) == 0:
                break
            
            # Pick highest value available player
            pick = available.iloc[0]
            drafted_team.append({
                'round': round_num,
                'player': pick['Player'],
                'position': pick['position'],
                'adp': pick['adp'],
                'total_points': pick['total_points'],
                'adp_value': pick['adp_value']
            })
            
            # Remove from available players
            available = available.iloc[1:]
        
        return {
            'strategy': 'Value Based (VOR/ADP)',
            'team': drafted_team,
            'total_points': sum([p['total_points'] for p in drafted_team if pd.notna(p['total_points'])]),
            'position_counts': pd.Series([p['position'] for p in drafted_team]).value_counts().to_dict()
        }
    
    def _draft_by_position(self, available_players, league_size, num_rounds):
        """Draft following positional requirements"""
        drafted_team = []
        available = available_players.copy()
        
        # Define positional strategy (rounds 1-16)
        position_strategy = ['RB', 'WR', 'RB', 'WR', 'WR', 'RB', 'TE', 'QB', 
                           'WR', 'RB', 'WR', 'RB', 'QB', 'K', 'DST', 'RB']
        
        for round_num in range(1, min(num_rounds + 1, len(position_strategy) + 1)):
            target_position = position_strategy[round_num - 1]
            
            # Find best available player at target position
            pos_players = available[available['position'] == target_position]
            
            if len(pos_players) == 0:
                # If no players at target position, take best available
                if len(available) == 0:
                    break
                pick = available.iloc[0]
            else:
                pick = pos_players.iloc[0]
            
            drafted_team.append({
                'round': round_num,
                'player': pick['Player'],
                'position': pick['position'],
                'adp': pick['adp'],
                'total_points': pick['total_points'],
                'adp_value': pick['adp_value']
            })
            
            # Remove from available players
            available = available[available['Player'] != pick['Player']]
        
        return {
            'strategy': 'Position Based (RB/WR Heavy)',
            'team': drafted_team,
            'total_points': sum([p['total_points'] for p in drafted_team if pd.notna(p['total_points'])]),
            'position_counts': pd.Series([p['position'] for p in drafted_team]).value_counts().to_dict()
        }
    
    def _draft_by_adp(self, available_players, league_size, num_rounds):
        """Draft following ADP rankings"""
        drafted_team = []
        available = available_players.copy()
        available = available.sort_values('adp')
        
        for round_num in range(1, num_rounds + 1):
            if len(available) == 0:
                break
            
            pick = available.iloc[0]
            drafted_team.append({
                'round': round_num,
                'player': pick['Player'],
                'position': pick['position'],
                'adp': pick['adp'],
                'total_points': pick['total_points'],
                'adp_value': pick['adp_value']
            })
            
            available = available.iloc[1:]
        
        return {
            'strategy': 'ADP Based (Follow Consensus)',
            'team': drafted_team,
            'total_points': sum([p['total_points'] for p in drafted_team if pd.notna(p['total_points'])]),
            'position_counts': pd.Series([p['position'] for p in drafted_team]).value_counts().to_dict()
        }
    
    def _draft_robust_rb(self, available_players, league_size, num_rounds):
        """Draft prioritizing RB early and often"""
        drafted_team = []
        available = available_players.copy()
        
        for round_num in range(1, num_rounds + 1):
            if len(available) == 0:
                break
            
            # Prioritize RB in first 6 rounds
            if round_num <= 6:
                rb_players = available[available['position'] == 'RB']
                if len(rb_players) > 0:
                    pick = rb_players.iloc[0]
                else:
                    pick = available.iloc[0]
            else:
                pick = available.iloc[0]
            
            drafted_team.append({
                'round': round_num,
                'player': pick['Player'],
                'position': pick['position'],
                'adp': pick['adp'],
                'total_points': pick['total_points'],
                'adp_value': pick['adp_value']
            })
            
            available = available[available['Player'] != pick['Player']]
        
        return {
            'strategy': 'Robust RB (RB Heavy Early)',
            'team': drafted_team,
            'total_points': sum([p['total_points'] for p in drafted_team if pd.notna(p['total_points'])]),
            'position_counts': pd.Series([p['position'] for p in drafted_team]).value_counts().to_dict()
        }
    
    def get_qb_zscore_analysis(self):
        """Get Z-Score analysis for QBs"""
        if not self.data_loaded:
            self.load_data()
        
        zscore_data = self.processor.get_qb_zscore_analysis()
        
        # Handle different return types
        if zscore_data is None:
            return []
        elif isinstance(zscore_data, dict):
            # New dictionary structure - return the dictionary as-is for Streamlit to handle
            return zscore_data
        elif hasattr(zscore_data, 'to_dict') and len(zscore_data) > 0:
            # Old DataFrame structure - convert to dict records
            return zscore_data.to_dict('records')
        else:
            return []
    
    def get_rb_zscore_analysis(self):
        """Get Z-Score analysis for RBs"""
        if not self.data_loaded:
            self.load_data()
        
        zscore_data = self.processor.get_rb_zscore_analysis()
        
        # Handle different return types
        if zscore_data is None:
            return []
        elif isinstance(zscore_data, dict):
            # New dictionary structure - return the dictionary as-is for Streamlit to handle
            return zscore_data
        elif hasattr(zscore_data, 'to_dict') and len(zscore_data) > 0:
            # Old DataFrame structure - convert to dict records
            return zscore_data.to_dict('records')
        else:
            return []
    
    def get_wr_zscore_analysis(self):
        """Get Z-Score analysis for WRs"""
        if not self.data_loaded:
            self.load_data()
        
        zscore_data = self.processor.get_wr_zscore_analysis()
        
        # Handle different return types
        if zscore_data is None:
            return []
        elif isinstance(zscore_data, dict):
            # New dictionary structure - return the dictionary as-is for Streamlit to handle
            return zscore_data
        elif hasattr(zscore_data, 'to_dict') and len(zscore_data) > 0:
            # Old DataFrame structure - convert to dict records
            return zscore_data.to_dict('records')
        else:
            return []
    
    def get_te_zscore_analysis(self):
        """Get Z-Score analysis for TEs"""
        if not self.data_loaded:
            self.load_data()
        
        zscore_data = self.processor.get_te_zscore_analysis()
        
        # Handle different return types
        if zscore_data is None:
            return []
        elif isinstance(zscore_data, dict):
            # New dictionary structure - return the dictionary as-is for Streamlit to handle
            return zscore_data
        elif hasattr(zscore_data, 'to_dict') and len(zscore_data) > 0:
            # Old DataFrame structure - convert to dict records
            return zscore_data.to_dict('records')
        else:
            return []
    
    def get_team_analysis(self):
        """Get team-level expected points analysis"""
        if not self.data_loaded:
            self.load_data()
            
        try:
            from team_analyzer import TeamAnalyzer
            
            # Create team analyzer with our data processor
            team_analyzer = TeamAnalyzer(self.processor)
            team_analyzer.load_data()
            
            # Get team analysis results
            team_results = team_analyzer.calculate_team_expected_points()
            qb_situations = team_analyzer.identify_qb_situations()
            summary = team_analyzer.get_team_summary()
            position_leaders = team_analyzer.get_position_leaders()
            qb_impact = team_analyzer.analyze_qb_impact()
            
            return {
                'team_results': team_results.to_dict('records') if len(team_results) > 0 else [],
                'qb_situations': qb_situations,
                'summary': summary,
                'position_leaders': position_leaders,
                'qb_impact': qb_impact.to_dict('records') if len(qb_impact) > 0 else []
            }
            
        except Exception as e:
            print(f"Error in team analysis: {e}")
            return {
                'team_results': [],
                'qb_situations': {},
                'summary': {},
                'position_leaders': {},
                'qb_impact': []
            }
    
    def get_team_roster(self, team_code: str):
        """Get detailed roster information for a specific team"""
        if not self.data_loaded:
            self.load_data()
            
        try:
            from team_analyzer import TeamAnalyzer
            
            team_analyzer = TeamAnalyzer(self.processor)
            team_analyzer.load_data()
            
            roster_data = team_analyzer.get_team_roster(team_code)
            
            # Add current QB starter information
            try:
                from qb_starter_data import get_current_qb_starter, is_qb_starter_surprise
                current_qb = get_current_qb_starter(team_code)
                qb_surprise = is_qb_starter_surprise(team_code)
                
                roster_data['current_qb_starter'] = current_qb
                roster_data['qb_starter_surprise'] = qb_surprise
            except:
                roster_data['current_qb_starter'] = None
                roster_data['qb_starter_surprise'] = False
            
            return roster_data
            
        except Exception as e:
            print(f"Error getting team roster: {e}")
            return {
                'team_code': team_code,
                'team_name': f"{team_code} Team", 
                'players': [],
                'summary': {},
                'error': f"Error loading team roster: {str(e)}"
            }
    
    def compare_team_rosters(self, team1: str, team2: str):
        """Compare rosters between two teams"""
        if not self.data_loaded:
            self.load_data()
            
        try:
            from team_analyzer import TeamAnalyzer
            
            team_analyzer = TeamAnalyzer(self.processor)
            team_analyzer.load_data()
            
            return team_analyzer.compare_teams(team1, team2)
            
        except Exception as e:
            print(f"Error comparing teams: {e}")
            return {
                'error': f"Error comparing teams: {str(e)}"
            }
    
    def get_projections_comparison(self, position=None, top_n=50):
        """Get comparison of 2025 projections vs 2024 performance vs ADP rankings"""
        if not self.data_loaded:
            self.load_data()
        
        data = self.processor.merged_data.copy()
        
        # Filter by position if specified
        if position:
            data = data[data['position'] == position]
        
        # Filter to players with valid data for comparison
        comparison_data = data[
            (data['projected_points'].notna()) | 
            (data['total_points'].notna()) | 
            (data['adp'].notna())
        ].copy()
        
        if len(comparison_data) == 0:
            return {
                'comparison_data': [],
                'insights': {},
                'position': position
            }
        
        # Calculate rankings for each data source
        # ADP Rankings (lower ADP = better rank)
        adp_players = comparison_data[comparison_data['adp'].notna()].copy()
        adp_players['adp_rank'] = adp_players['adp'].rank(method='min')
        
        # 2024 Performance Rankings (higher points = better rank) 
        perf_players = comparison_data[comparison_data['total_points'].notna()].copy()
        perf_players['performance_rank'] = perf_players['total_points'].rank(method='min', ascending=False)
        
        # 2025 Projection Rankings (higher projected points = better rank)
        proj_players = comparison_data[comparison_data['projected_points'].notna()].copy()
        proj_players['projection_rank'] = proj_players['projected_points'].rank(method='min', ascending=False)
        
        # Merge all rankings back to main data
        for df, col in [(adp_players, 'adp_rank'), (perf_players, 'performance_rank'), (proj_players, 'projection_rank')]:
            comparison_data = comparison_data.merge(
                df[['Player', col]], 
                on='Player', 
                how='left',
                suffixes=('', '_temp')
            )
        
        # Calculate rank differences
        comparison_data['proj_vs_adp_diff'] = comparison_data['projection_rank'] - comparison_data['adp_rank']
        comparison_data['proj_vs_perf_diff'] = comparison_data['projection_rank'] - comparison_data['performance_rank']
        comparison_data['perf_vs_adp_diff'] = comparison_data['performance_rank'] - comparison_data['adp_rank']
        
        # Sort by projection rank (or ADP if projection not available)
        sort_col = 'projection_rank'
        if comparison_data[sort_col].isna().all():
            sort_col = 'adp_rank'
        
        comparison_data = comparison_data.sort_values(sort_col, na_position='last')
        
        # Limit to top N players
        if top_n:
            comparison_data = comparison_data.head(top_n)
        
        # Prepare comparison results
        comparison_results = []
        for _, player in comparison_data.iterrows():
            player_data = {
                'name': player.get('display_name', player.get('Player', 'Unknown')),
                'position': player.get('position', ''),
                'team': player.get('Team', ''),
                'adp': player.get('adp', None),
                'adp_rank': player.get('adp_rank', None),
                'total_points_2024': player.get('total_points', None),
                'performance_rank': player.get('performance_rank', None),
                'projected_points_2025': player.get('projected_points', None),
                'projection_rank': player.get('projection_rank', None),
                'proj_vs_adp_diff': player.get('proj_vs_adp_diff', None),
                'proj_vs_perf_diff': player.get('proj_vs_perf_diff', None),
                'perf_vs_adp_diff': player.get('perf_vs_adp_diff', None)
            }
            comparison_results.append(player_data)
        
        # Generate insights
        insights = self._generate_comparison_insights(comparison_data, position)
        
        return {
            'comparison_data': comparison_results,
            'insights': insights,
            'position': position,
            'total_players': len(comparison_results)
        }
    
    def _generate_comparison_insights(self, data, position):
        """Generate insights from projection comparisons"""
        insights = {}
        
        # Players with projections significantly higher than ADP
        proj_vs_adp = data[data['proj_vs_adp_diff'].notna() & (data['proj_vs_adp_diff'] < -10)]
        if len(proj_vs_adp) > 0:
            insights['projected_sleepers'] = proj_vs_adp.nsmallest(5, 'proj_vs_adp_diff')[
                ['display_name', 'adp_rank', 'projection_rank', 'proj_vs_adp_diff']
            ].to_dict('records')
        
        # Players with projections significantly lower than ADP
        proj_busts = data[data['proj_vs_adp_diff'].notna() & (data['proj_vs_adp_diff'] > 10)]
        if len(proj_busts) > 0:
            insights['projected_busts'] = proj_busts.nlargest(5, 'proj_vs_adp_diff')[
                ['display_name', 'adp_rank', 'projection_rank', 'proj_vs_adp_diff']
            ].to_dict('records')
        
        # Players where 2024 performance vastly exceeded ADP
        perf_steals = data[data['perf_vs_adp_diff'].notna() & (data['perf_vs_adp_diff'] < -20)]
        if len(perf_steals) > 0:
            insights['performance_steals_2024'] = perf_steals.nsmallest(5, 'perf_vs_adp_diff')[
                ['display_name', 'adp_rank', 'performance_rank', 'perf_vs_adp_diff']
            ].to_dict('records')
        
        # Correlation analysis
        correlation_data = data[['adp_rank', 'performance_rank', 'projection_rank']].dropna()
        if len(correlation_data) > 10:
            corr_matrix = correlation_data.corr()
            insights['correlations'] = {
                'adp_vs_performance': corr_matrix.loc['adp_rank', 'performance_rank'],
                'adp_vs_projections': corr_matrix.loc['adp_rank', 'projection_rank'], 
                'performance_vs_projections': corr_matrix.loc['performance_rank', 'projection_rank']
            }
        
        return insights
    
    def get_adp_movement_analysis(self, position=None, movement_type=None, top_n=50):
        """Get analysis of ADP movement between old and new rankings"""
        if not self.data_loaded:
            self.load_data()
        
        if self.processor.adp_changes is None:
            return {
                'movement_data': [],
                'summary': {},
                'position': position,
                'error': 'ADP change data not available'
            }
        
        data = self.processor.adp_changes.copy()
        
        # Filter by position if specified
        if position:
            data = data[data['position'] == position]
        
        # Filter by movement type if specified
        if movement_type and movement_type != 'All':
            data = data[data['movement_type'] == movement_type]
        
        # Sort by absolute change (biggest movers first)
        data['abs_change'] = abs(data['adp_change'].fillna(0))
        data = data.sort_values('abs_change', ascending=False)
        
        # Limit results
        if top_n:
            data = data.head(top_n)
        
        # Prepare movement data
        movement_results = []
        for _, player in data.iterrows():
            player_data = {
                'name': player.get('player_name_new', player.get('player_name_old', 'Unknown')),
                'position': player.get('position', ''),
                'adp_old': player.get('adp_old', None),
                'adp_new': player.get('adp_new', None),
                'adp_change': player.get('adp_change', None),
                'adp_change_pct': player.get('adp_change_pct', None),
                'movement_type': player.get('movement_type', 'Unknown'),
                'movement_magnitude': player.get('movement_magnitude', 'Unknown'),
                'abs_change': player.get('abs_change', 0)
            }
            movement_results.append(player_data)
        
        # Generate summary statistics
        summary = self._generate_movement_summary(self.processor.adp_changes, position)
        
        return {
            'movement_data': movement_results,
            'summary': summary,
            'position': position,
            'movement_type': movement_type,
            'total_players': len(movement_results)
        }
    
    def _generate_movement_summary(self, data, position=None):
        """Generate summary statistics for ADP movements"""
        if position:
            data = data[data['position'] == position]
        
        # Remove rows with missing changes
        changes_data = data[data['adp_change'].notna() & (data['adp_change'] != 0)]
        
        summary = {
            'total_tracked': len(data),
            'players_with_changes': len(changes_data),
            'avg_absolute_change': abs(changes_data['adp_change']).mean() if len(changes_data) > 0 else 0,
            'max_riser': None,
            'max_faller': None,
            'movement_breakdown': {},
            'magnitude_breakdown': {}
        }
        
        if len(changes_data) > 0:
            # Biggest movements
            max_riser = changes_data.loc[changes_data['adp_change'].idxmin()]
            max_faller = changes_data.loc[changes_data['adp_change'].idxmax()]
            
            summary['max_riser'] = {
                'name': max_riser.get('player_name_new', max_riser.get('player_name_old')),
                'change': max_riser['adp_change'],
                'old_adp': max_riser['adp_old'],
                'new_adp': max_riser['adp_new']
            }
            
            summary['max_faller'] = {
                'name': max_faller.get('player_name_new', max_faller.get('player_name_old')),
                'change': max_faller['adp_change'],
                'old_adp': max_faller['adp_old'],
                'new_adp': max_faller['adp_new']
            }
            
            # Movement type breakdown
            summary['movement_breakdown'] = data['movement_type'].value_counts().to_dict()
            
            # Magnitude breakdown
            summary['magnitude_breakdown'] = changes_data['movement_magnitude'].value_counts().to_dict()
        
        return summary

if __name__ == "__main__":
    # Test the draft analyzer
    analyzer = DraftAnalyzer()
    analyzer.load_data()
    
    print("=== Top Value Picks Round 1 ===")
    round1_picks = analyzer.get_value_picks(1)
    for pick in round1_picks[:5]:
        print(f"{pick['Player']} ({pick['position']}) - ADP: {pick['adp']}, Value: {pick['adp_value']:.2f}")
    
    print("\n=== Player Analysis: Ja'Marr Chase ===")
    chase_analysis = analyzer.get_player_analysis("Ja'Marr Chase")
    if chase_analysis:
        for key, value in chase_analysis.items():
            print(f"{key}: {value}")
    
    print("\n=== ADP vs Performance Comparison (WR) ===")
    wr_comparison = analyzer.compare_adp_vs_performance('WR')
    print("Top Steals:")
    for steal in wr_comparison['steals'][:3]:
        print(f"{steal['Player']} - ADP: {steal['adp']}, Rank Diff: {steal['rank_difference']}")
    
    print("\n=== Draft Strategy Simulation ===")
    value_strategy = analyzer.simulate_draft_strategy('value_based')
    print(f"Value Strategy Total Points: {value_strategy['total_points']:.1f}")
    print(f"Position Breakdown: {value_strategy['position_counts']}")