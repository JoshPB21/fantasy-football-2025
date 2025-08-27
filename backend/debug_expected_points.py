#!/usr/bin/env python3
"""
Debug script to investigate the expected points calculation discrepancy.
We need to understand why expected points are much lower than actual avg points.
"""

import pandas as pd
import numpy as np
from scipy.stats import linregress
import matplotlib.pyplot as plt
from data_processor import FantasyDataProcessor

def debug_expected_points():
    """Debug the expected points calculation for RBs"""
    
    # Initialize processor
    processor = FantasyDataProcessor()
    
    # Load all data
    print("Loading data...")
    processor.load_performance_data()
    processor.load_adp_data()
    processor.load_rookie_data()
    processor.load_handcuff_data()
    processor.merge_data()
    processor.calculate_value_metrics()
    
    # Get RB data for analysis
    print("\n=== Debugging RB Expected Points ===")
    
    # Filter for RB position only
    pos_data = processor.merged_data[processor.merged_data['position'] == 'RB'].copy()
    
    # Exclude specific players
    excluded_players = []  # No RB exclusions currently
    if excluded_players:
        pos_data = pos_data[~pos_data['display_name'].isin(excluded_players)].copy()
    
    # Separate veterans (with 2024 data) and rookies (no 2024 data)
    veterans = pos_data[(pos_data['total_points'].notna()) & (pos_data['games_played'] >= 5)].copy()
    rookies = pos_data[pos_data['total_points'].isna()].copy()
    
    print(f"Found {len(veterans)} veteran RBs with 5+ games")
    print(f"Found {len(rookies)} rookie RBs")
    
    # Analyze veteran data for regression
    veteran_adp_data = veterans[veterans['adp'].notna()].copy()
    print(f"\nFound {len(veteran_adp_data)} veterans with ADP data")
    
    if len(veteran_adp_data) > 0:
        # Create the linear regression
        slope, intercept, r_value, p_value, std_err = linregress(veteran_adp_data['adp'], veteran_adp_data['avg_points'])
        
        print(f"\n=== Regression Analysis ===")
        print(f"Slope: {slope:.4f}")
        print(f"Intercept: {intercept:.4f}")
        print(f"R-value: {r_value:.4f}")
        print(f"P-value: {p_value:.4f}")
        print(f"Standard Error: {std_err:.4f}")
        
        # Test the model with sample ADP values
        print(f"\n=== Expected Points Test ===")
        test_adps = [1, 5, 10, 20, 50, 100, 150]
        for adp in test_adps:
            expected = slope * adp + intercept
            expected = max(expected, 0)  # Don't allow negative
            print(f"ADP {adp:3d} -> Expected Points: {expected:.2f}")
        
        # Compare actual vs expected for top veterans
        print(f"\n=== Top Veterans: Actual vs Expected ===")
        veteran_adp_data_sorted = veteran_adp_data.sort_values('avg_points', ascending=False).head(10)
        
        for _, player in veteran_adp_data_sorted.iterrows():
            actual_avg = player['avg_points']
            adp = player['adp']
            expected = slope * adp + intercept
            expected = max(expected, 0)
            diff = actual_avg - expected
            
            print(f"{player['display_name']:20s} | ADP: {adp:6.1f} | Actual: {actual_avg:6.2f} | Expected: {expected:6.2f} | Diff: {diff:+6.2f}")
        
        # Analyze the relationship direction
        print(f"\n=== Relationship Analysis ===")
        print(f"Slope = {slope:.4f}")
        if slope < 0:
            print("CORRECT: Negative slope means lower ADP (better draft position) = higher expected points")
        else:
            print("PROBLEM: Positive slope means higher ADP (worse draft position) = higher expected points")
        
        # Check range of ADP and avg_points
        print(f"\n=== Data Range Analysis ===")
        print(f"ADP Range: {veteran_adp_data['adp'].min():.1f} to {veteran_adp_data['adp'].max():.1f}")
        print(f"Avg Points Range: {veteran_adp_data['avg_points'].min():.2f} to {veteran_adp_data['avg_points'].max():.2f}")
        
        # Check if the model predicts reasonable values for typical ADP ranges
        print(f"\n=== Model Validation for Typical RB ADPs ===")
        typical_rb_adps = [2, 5, 8, 12, 16, 20, 24, 30, 40, 50]  # Typical RB draft positions
        for adp in typical_rb_adps:
            expected = slope * adp + intercept
            expected = max(expected, 0)
            print(f"RB drafted at ADP {adp:2d} -> Expected: {expected:6.2f} pts/game")
        
        # Show correlation details
        veteran_copy = veteran_adp_data.copy()
        veteran_copy['expected_points'] = veteran_copy['adp'] * slope + intercept
        veteran_copy['expected_points'] = veteran_copy['expected_points'].clip(lower=0)
        
        print(f"\n=== Statistical Summary ===")
        print(f"Actual avg_points mean: {veteran_copy['avg_points'].mean():.2f}")
        print(f"Expected points mean: {veteran_copy['expected_points'].mean():.2f}")
        print(f"Difference in means: {veteran_copy['avg_points'].mean() - veteran_copy['expected_points'].mean():.2f}")
        
        # Look for potential issues
        print(f"\n=== Potential Issues ===")
        
        # Check if there are outliers affecting the regression
        outliers = veteran_adp_data[(veteran_adp_data['avg_points'] > veteran_adp_data['avg_points'].mean() + 2*veteran_adp_data['avg_points'].std()) |
                                   (veteran_adp_data['avg_points'] < veteran_adp_data['avg_points'].mean() - 2*veteran_adp_data['avg_points'].std())]
        if len(outliers) > 0:
            print(f"Found {len(outliers)} statistical outliers that might be affecting the regression:")
            for _, outlier in outliers.iterrows():
                print(f"  {outlier['display_name']}: {outlier['avg_points']:.2f} pts/game")
        
        # Check if ADP values seem reasonable
        very_low_adp = veteran_adp_data[veteran_adp_data['adp'] < 10]
        very_high_adp = veteran_adp_data[veteran_adp_data['adp'] > 100]
        print(f"Veterans with very low ADP (< 10): {len(very_low_adp)}")
        print(f"Veterans with very high ADP (> 100): {len(very_high_adp)}")
        
    else:
        print("ERROR: No veteran RB data with ADP found!")

if __name__ == "__main__":
    debug_expected_points()