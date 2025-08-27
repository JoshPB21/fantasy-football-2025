#!/usr/bin/env python3
"""
Test script to compare the old vs new expected points calculation.
"""

import pandas as pd
import numpy as np
from scipy.stats import linregress
from data_processor import FantasyDataProcessor

def test_expected_points_fix():
    """Test the fixed expected points calculation"""
    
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
    print("\n=== Testing RB Expected Points Fix ===")
    
    # Filter for RB position only
    pos_data = processor.merged_data[processor.merged_data['position'] == 'RB'].copy()
    veterans = pos_data[(pos_data['total_points'].notna()) & (pos_data['games_played'] >= 5)].copy()
    veteran_adp_data = veterans[veterans['adp'].notna()].copy()
    
    print(f"Total veteran RBs with ADP data: {len(veteran_adp_data)}")
    
    # OLD MODEL (all RBs)
    slope_old, intercept_old, r_old, p_old, std_err_old = linregress(veteran_adp_data['adp'], veteran_adp_data['avg_points'])
    
    # NEW MODEL (fantasy-relevant only)
    fantasy_relevant = veteran_adp_data[veteran_adp_data['adp'] <= 72].copy()
    print(f"Fantasy-relevant RBs (ADP 1-72): {len(fantasy_relevant)}")
    slope_new, intercept_new, r_new, p_new, std_err_new = linregress(fantasy_relevant['adp'], fantasy_relevant['avg_points'])
    
    print(f"\n=== Model Comparison ===")
    print(f"OLD MODEL (All RBs):")
    print(f"  Slope: {slope_old:.4f}, Intercept: {intercept_old:.4f}, R: {r_old:.4f}")
    print(f"NEW MODEL (Fantasy-Relevant Only):")
    print(f"  Slope: {slope_new:.4f}, Intercept: {intercept_new:.4f}, R: {r_new:.4f}")
    
    # Test with top RBs
    print(f"\n=== Expected Points for Top RBs ===")
    top_rbs = veteran_adp_data[veteran_adp_data['adp'] <= 20].sort_values('avg_points', ascending=False)
    
    print(f"{'Player':20s} | {'ADP':>6s} | {'Actual':>8s} | {'Old Exp':>8s} | {'New Exp':>8s} | {'Old Diff':>8s} | {'New Diff':>8s}")
    print("-" * 80)
    
    for _, player in top_rbs.head(10).iterrows():
        actual = player['avg_points']
        adp = player['adp']
        
        old_exp = max(slope_old * adp + intercept_old, 0)
        new_exp = max(slope_new * adp + intercept_new, 0)
        
        old_diff = actual - old_exp
        new_diff = actual - new_exp
        
        print(f"{player['display_name']:20s} | {adp:6.1f} | {actual:8.2f} | {old_exp:8.2f} | {new_exp:8.2f} | {old_diff:+8.2f} | {new_diff:+8.2f}")
    
    # Test typical ADP ranges
    print(f"\n=== Expected Points by ADP Range ===")
    test_adps = [2, 5, 10, 15, 20, 30, 40, 50, 60]
    print(f"{'ADP':>4s} | {'Old Model':>10s} | {'New Model':>10s} | {'Difference':>10s}")
    print("-" * 45)
    
    for adp in test_adps:
        old_exp = max(slope_old * adp + intercept_old, 0)
        new_exp = max(slope_new * adp + intercept_new, 0)
        diff = new_exp - old_exp
        print(f"{adp:4d} | {old_exp:10.2f} | {new_exp:10.2f} | {diff:+10.2f}")
    
    print(f"\n=== Summary ===")
    print(f"The new model uses only {len(fantasy_relevant)} fantasy-relevant RBs (ADP 1-72)")
    print(f"instead of all {len(veteran_adp_data)} RBs including waiver wire players.")
    print(f"This should provide more realistic expected points for draftable players.")

if __name__ == "__main__":
    test_expected_points_fix()