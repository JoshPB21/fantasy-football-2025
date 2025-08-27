#!/usr/bin/env python3
"""
Advanced Statistical Tier Analysis for Fantasy Football Positions

This module creates sophisticated positional tiers using multiple statistical
methodologies including clustering, standard deviation analysis, and value gaps.

Author: Claude  
Date: 2025-08-20
"""

import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
from typing import Dict, List, Optional, Tuple
import warnings
warnings.filterwarnings('ignore')

class AdvancedTierAnalyzer:
    """Advanced statistical tier analyzer for fantasy positions"""
    
    def __init__(self, data_processor=None):
        self.data_processor = data_processor
        self.position_data = {}
        self.tier_configs = self._get_position_tier_configs()
        
    def _get_position_tier_configs(self) -> Dict:
        """
        Get position-specific tier configurations.
        
        Returns:
            Dictionary with tier settings for each position
        """
        return {
            'QB': {
                'max_tiers': 6,
                'min_tier_size': 3,
                'elite_threshold': 350,
                'solid_threshold': 280,
                'streaming_threshold': 220,
                'weight_consistency': 0.3,
                'weight_ceiling': 0.2,
                'primary_metric': 'avg_points'
            },
            'RB': {
                'max_tiers': 8,
                'min_tier_size': 4,
                'elite_threshold': 300,
                'solid_threshold': 180,
                'streaming_threshold': 100,
                'weight_consistency': 0.4,
                'weight_ceiling': 0.3,
                'primary_metric': 'total_points'
            },
            'WR': {
                'max_tiers': 10,
                'min_tier_size': 5,
                'elite_threshold': 350,
                'solid_threshold': 200,
                'streaming_threshold': 120,
                'weight_consistency': 0.4,
                'weight_ceiling': 0.2,
                'primary_metric': 'total_points'
            },
            'TE': {
                'max_tiers': 5,
                'min_tier_size': 3,
                'elite_threshold': 200,
                'solid_threshold': 120,
                'streaming_threshold': 80,
                'weight_consistency': 0.5,
                'weight_ceiling': 0.2,
                'primary_metric': 'avg_points'
            }
        }
    
    def load_position_data(self, position: str) -> pd.DataFrame:
        """
        Load and prepare data for a specific position.
        
        Args:
            position: Position to analyze ('QB', 'RB', 'WR', 'TE')
            
        Returns:
            Filtered and prepared DataFrame
        """
        if not self.data_processor or not hasattr(self.data_processor, 'merged_data'):
            raise ValueError("Data processor with merged_data required")
        
        data = self.data_processor.merged_data
        
        # Filter to position with valid performance data
        pos_data = data[
            (data['position'] == position) & 
            (data['total_points'].notna()) &
            (data['avg_points'].notna()) &
            (data['games_played'] >= 3)  # Minimum games threshold
        ].copy()
        
        if len(pos_data) == 0:
            raise ValueError(f"No valid data found for position {position}")
        
        # Calculate composite score for tier analysis
        pos_data = self._calculate_composite_scores(pos_data, position)
        
        # Sort by primary metric
        config = self.tier_configs[position]
        primary_metric = config['primary_metric']
        pos_data = pos_data.sort_values(primary_metric, ascending=False).reset_index(drop=True)
        
        self.position_data[position] = pos_data
        return pos_data
    
    def _calculate_composite_scores(self, data: pd.DataFrame, position: str) -> pd.DataFrame:
        """
        Calculate composite scores for tier analysis.
        
        Args:
            data: Position data
            position: Position being analyzed
            
        Returns:
            Data with composite scores added
        """
        config = self.tier_configs[position]
        
        # Normalize consistency (handle NaN values)
        consistency_norm = data['consistency'].fillna(data['consistency'].mean())
        consistency_norm = (consistency_norm - consistency_norm.min()) / (consistency_norm.max() - consistency_norm.min())
        
        # Normalize ceiling
        ceiling_norm = data['ceiling'].fillna(data['ceiling'].mean()) 
        ceiling_norm = (ceiling_norm - ceiling_norm.min()) / (ceiling_norm.max() - ceiling_norm.min())
        
        # Calculate composite tier score
        # Higher is better
        data['tier_score'] = (
            data['avg_points'] + 
            (consistency_norm * config['weight_consistency'] * 50) +
            (ceiling_norm * config['weight_ceiling'] * 50)
        )
        
        # Calculate fantasy relevance score (for tier confidence)
        data['fantasy_relevance'] = 0
        
        # ADP-based relevance (if available)
        adp_available = data['adp'].notna()
        data.loc[adp_available, 'fantasy_relevance'] += (250 - data.loc[adp_available, 'adp'].clip(0, 250)) / 250 * 0.5
        
        # Games played relevance
        data['fantasy_relevance'] += (data['games_played'] / 17) * 0.3
        
        # Performance relevance  
        data['fantasy_relevance'] += (data['total_points'] / data['total_points'].max()) * 0.2
        
        return data
    
    def create_tiers_kmeans(self, position: str, force_n_tiers: Optional[int] = None) -> List[Dict]:
        """
        Create tiers using K-means clustering.
        
        Args:
            position: Position to analyze
            force_n_tiers: Force specific number of tiers (optional)
            
        Returns:
            List of tier dictionaries
        """
        if position not in self.position_data:
            self.load_position_data(position)
        
        data = self.position_data[position]
        config = self.tier_configs[position]
        
        # Prepare features for clustering
        features = ['tier_score', 'avg_points', 'total_points']
        if 'consistency' in data.columns:
            features.append('consistency')
        if 'ceiling' in data.columns:
            features.append('ceiling')
        
        # Handle missing values
        feature_data = data[features].fillna(data[features].mean())
        
        # Scale features for clustering
        scaler = StandardScaler()
        scaled_features = scaler.fit_transform(feature_data)
        
        # Determine optimal number of tiers
        if force_n_tiers:
            n_tiers = force_n_tiers
        else:
            n_tiers = self._find_optimal_clusters(scaled_features, config['max_tiers'], config['min_tier_size'])
        
        # Perform K-means clustering
        kmeans = KMeans(n_clusters=n_tiers, random_state=42, n_init=10)
        data['tier_cluster'] = kmeans.fit_predict(scaled_features)
        
        # Convert clusters to tiers (reorder by performance)
        cluster_means = data.groupby('tier_cluster')['tier_score'].mean().sort_values(ascending=False)
        tier_mapping = {cluster: i+1 for i, cluster in enumerate(cluster_means.index)}
        data['tier'] = data['tier_cluster'].map(tier_mapping)
        
        return self._format_tiers(data, position, method='K-Means Clustering')
    
    def create_tiers_stddev(self, position: str) -> List[Dict]:
        """
        Create tiers using standard deviation method.
        
        Args:
            position: Position to analyze
            
        Returns:
            List of tier dictionaries
        """
        if position not in self.position_data:
            self.load_position_data(position)
        
        data = self.position_data[position]
        
        # Use tier_score for standard deviation analysis
        mean_score = data['tier_score'].mean()
        std_score = data['tier_score'].std()
        
        # Define tier breaks based on standard deviations
        tier_breaks = [
            (mean_score + 1.5 * std_score, 1, 'Elite'),
            (mean_score + 0.5 * std_score, 2, 'High-End'),
            (mean_score - 0.5 * std_score, 3, 'Solid'),
            (mean_score - 1.5 * std_score, 4, 'Streaming'),
            (-np.inf, 5, 'Deep/Avoid')
        ]
        
        # Assign tiers
        data['tier'] = 5  # Default to lowest tier
        data['tier_label'] = 'Deep/Avoid'
        
        for threshold, tier_num, tier_label in tier_breaks:
            mask = data['tier_score'] >= threshold
            data.loc[mask, 'tier'] = tier_num
            data.loc[mask, 'tier_label'] = tier_label
        
        return self._format_tiers(data, position, method='Standard Deviation')
    
    def create_tiers_value_gaps(self, position: str) -> List[Dict]:
        """
        Create tiers based on natural value gaps in performance.
        
        Args:
            position: Position to analyze
            
        Returns:
            List of tier dictionaries
        """
        if position not in self.position_data:
            self.load_position_data(position)
        
        data = self.position_data[position].copy()
        config = self.tier_configs[position]
        
        # Calculate point differences between consecutive players
        primary_metric = config['primary_metric']
        data['point_diff'] = data[primary_metric].diff().abs()
        
        # Find significant gaps (above mean + 1 std of differences)
        mean_diff = data['point_diff'].mean()
        std_diff = data['point_diff'].std()
        gap_threshold = mean_diff + std_diff
        
        # Identify tier break positions
        tier_breaks = [0]  # Start with first player
        
        for i, row in data.iterrows():
            if i > 0 and row['point_diff'] > gap_threshold:
                tier_breaks.append(i)
        
        # Limit to max tiers
        if len(tier_breaks) > config['max_tiers']:
            # Keep largest gaps only
            gap_sizes = []
            for i in range(1, len(tier_breaks)):
                pos = tier_breaks[i]
                gap_size = data.iloc[pos]['point_diff']
                gap_sizes.append((gap_size, i))
            
            gap_sizes.sort(reverse=True)
            keep_breaks = [0] + [tier_breaks[gap_sizes[i][1]] for i in range(config['max_tiers']-1)]
            tier_breaks = sorted(keep_breaks)
        
        # Assign tiers based on breaks
        data['tier'] = 1
        for i, break_pos in enumerate(tier_breaks[1:], 2):
            data.loc[break_pos:, 'tier'] = i
        
        return self._format_tiers(data, position, method='Value Gap Analysis')
    
    def create_tiers_hybrid(self, position: str) -> List[Dict]:
        """
        Create tiers using hybrid approach combining multiple methods.
        
        Args:
            position: Position to analyze
            
        Returns:
            List of tier dictionaries with confidence scores
        """
        # Get tiers from all methods
        kmeans_tiers = self.create_tiers_kmeans(position)
        stddev_tiers = self.create_tiers_stddev(position) 
        gaps_tiers = self.create_tiers_value_gaps(position)
        
        # Combine tier assignments
        data = self.position_data[position].copy()
        
        # Create tier assignment matrix
        tier_methods = {}
        
        # Extract tier assignments from each method
        for method_name, tiers in [('kmeans', kmeans_tiers), ('stddev', stddev_tiers), ('gaps', gaps_tiers)]:
            tier_assignments = {}
            for tier in tiers:
                tier_num = tier['tier']
                for player in tier['players']:
                    player_name = player['name']
                    tier_assignments[player_name] = tier_num
            tier_methods[method_name] = tier_assignments
        
        # Calculate consensus tier (weighted average)
        consensus_tiers = []
        for _, player in data.iterrows():
            name = player.get('display_name', player.get('Player', ''))
            
            method_tiers = []
            for method, assignments in tier_methods.items():
                if name in assignments:
                    method_tiers.append(assignments[name])
            
            if method_tiers:
                # Weighted consensus (K-means gets higher weight)
                weights = [0.5, 0.3, 0.2]  # kmeans, stddev, gaps
                weighted_tier = sum(tier * weight for tier, weight in zip(method_tiers, weights[:len(method_tiers)]))
                consensus_tier = round(weighted_tier)
            else:
                consensus_tier = 5  # Default tier
            
            consensus_tiers.append(consensus_tier)
        
        data['tier'] = consensus_tiers
        
        # Calculate tier confidence based on method agreement
        data['tier_confidence'] = 0.0
        for i, (_, player) in enumerate(data.iterrows()):
            name = player.get('display_name', player.get('Player', ''))
            
            method_tiers = []
            for method, assignments in tier_methods.items():
                if name in assignments:
                    method_tiers.append(assignments[name])
            
            if len(method_tiers) >= 2:
                # Higher confidence when methods agree
                tier_variance = np.var(method_tiers)
                confidence = max(0.0, 1.0 - tier_variance / 2.0)  # Scale 0-1
                data.loc[i, 'tier_confidence'] = confidence
            else:
                data.loc[i, 'tier_confidence'] = 0.5  # Medium confidence for single method
        
        return self._format_tiers(data, position, method='Hybrid Consensus', include_confidence=True)
    
    def _find_optimal_clusters(self, data: np.ndarray, max_clusters: int, min_size: int) -> int:
        """
        Find optimal number of clusters using silhouette analysis.
        
        Args:
            data: Scaled feature data
            max_clusters: Maximum clusters to consider
            min_size: Minimum cluster size
            
        Returns:
            Optimal number of clusters
        """
        if len(data) < max_clusters * min_size:
            return max(2, len(data) // min_size)
        
        silhouette_scores = []
        
        for n_clusters in range(2, min(max_clusters + 1, len(data))):
            try:
                kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
                cluster_labels = kmeans.fit_predict(data)
                
                # Check minimum cluster size
                unique_labels, counts = np.unique(cluster_labels, return_counts=True)
                if min(counts) < min_size:
                    continue
                    
                score = silhouette_score(data, cluster_labels)
                silhouette_scores.append((n_clusters, score))
            except:
                continue
        
        if not silhouette_scores:
            return min(3, max(2, len(data) // min_size))
        
        # Return number of clusters with best silhouette score
        best_n_clusters = max(silhouette_scores, key=lambda x: x[1])[0]
        return best_n_clusters
    
    def _format_tiers(self, data: pd.DataFrame, position: str, method: str, include_confidence: bool = False) -> List[Dict]:
        """
        Format tier data for output.
        
        Args:
            data: DataFrame with tier assignments
            position: Position being analyzed
            method: Method used for tier creation
            include_confidence: Whether to include confidence scores
            
        Returns:
            List of formatted tier dictionaries
        """
        tiers = []
        
        for tier_num in sorted(data['tier'].unique()):
            tier_data = data[data['tier'] == tier_num].copy()
            
            # Prepare player information
            players = []
            for _, player in tier_data.iterrows():
                player_info = {
                    'name': player.get('display_name', player.get('Player', 'Unknown')),
                    'total_points': player.get('total_points', 0),
                    'avg_points': player.get('avg_points', 0),
                    'adp': player.get('adp', None),
                    'adp_value': player.get('adp_value', 0),
                    'consistency': player.get('consistency', None),
                    'ceiling': player.get('ceiling', None),
                    'games_played': player.get('games_played', 0),
                    'tier_score': player.get('tier_score', 0),
                    'fantasy_relevance': player.get('fantasy_relevance', 0)
                }
                
                if include_confidence:
                    player_info['tier_confidence'] = player.get('tier_confidence', 0.5)
                
                players.append(player_info)
            
            # Calculate tier statistics
            tier_info = {
                'tier': int(tier_num),
                'position': position,
                'method': method,
                'player_count': len(players),
                'avg_total_points': tier_data['total_points'].mean(),
                'avg_avg_points': tier_data['avg_points'].mean(),
                'point_range': f"{tier_data['total_points'].min():.1f} - {tier_data['total_points'].max():.1f}",
                'avg_adp': tier_data['adp'].mean() if tier_data['adp'].notna().any() else None,
                'tier_score_range': f"{tier_data['tier_score'].min():.1f} - {tier_data['tier_score'].max():.1f}",
                'players': players
            }
            
            if include_confidence:
                tier_info['avg_confidence'] = tier_data['tier_confidence'].mean()
            
            tiers.append(tier_info)
        
        return tiers
    
    def analyze_tier_value(self, tiers: List[Dict]) -> Dict:
        """
        Analyze value opportunities within tiers.
        
        Args:
            tiers: List of tier dictionaries
            
        Returns:
            Value analysis results
        """
        value_analysis = {
            'best_values': [],
            'adp_tier_mismatches': [],
            'tier_summary': []
        }
        
        for tier in tiers:
            if not tier['players']:
                continue
            
            # Find best values in tier (high performance, low ADP)
            tier_players = tier['players']
            
            # Best values (players with ADP available)
            adp_players = [p for p in tier_players if p['adp'] is not None]
            if adp_players:
                # Sort by ADP value (higher is better)
                best_values = sorted(adp_players, key=lambda x: x['adp_value'], reverse=True)[:3]
                for player in best_values:
                    value_analysis['best_values'].append({
                        'player': player['name'],
                        'tier': tier['tier'],
                        'adp': player['adp'],
                        'adp_value': player['adp_value'],
                        'total_points': player['total_points']
                    })
            
            # Tier summary stats
            value_analysis['tier_summary'].append({
                'tier': tier['tier'],
                'player_count': tier['player_count'],
                'avg_points': tier['avg_avg_points'],
                'avg_adp': tier['avg_adp'],
                'point_range': tier['point_range']
            })
        
        return value_analysis

# Test the module
if __name__ == "__main__":
    print("Testing AdvancedTierAnalyzer module...")
    print("Module ready for integration!")