#!/usr/bin/env python3
"""
Test script to verify the updated Z-Score analysis with:
1. Fixed decimal formatting (2 decimal places)
2. Expected points for both veterans and rookies
"""

from data_processor import FantasyDataProcessor

def test_zscore_analysis():
    """Test the updated Z-Score analysis functionality"""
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
    
    # Test QB analysis
    print("\n=== Testing QB Z-Score Analysis ===")
    qb_results = processor.get_qb_zscore_analysis()
    
    if qb_results and isinstance(qb_results, dict):
        veterans_df = qb_results.get('veterans')
        rookies_df = qb_results.get('rookies')
        
        print(f"Found {len(veterans_df)} veteran QBs with 5+ games")
        print(f"Found {len(rookies_df)} rookie QBs")
        
        # Check veteran formatting and expected points
        if len(veterans_df) > 0:
            print("\n--- Sample Veteran QB ---")
            sample_vet = veterans_df.iloc[0]
            print(f"Name: {sample_vet['display_name']}")
            print(f"ADP: {sample_vet['adp']} (should be 2 decimals)")
            print(f"Z-Score Mean: {sample_vet['z_score_mean']} (should be 2 decimals)")
            print(f"Z-Score Median: {sample_vet['z_score_median']} (should be 2 decimals)")
            print(f"Z-Score Delta: {sample_vet['z_score_delta']} (should be 2 decimals)")
            print(f"ADP Efficiency: {sample_vet['adp_efficiency']} (should be 2 decimals)")
            print(f"Total Points: {sample_vet['total_points']} (should be 2 decimals)")
            print(f"Expected Points: {sample_vet['expected_points']} (NEW - should exist for veterans)")
        
        # Check rookie formatting and expected points
        if len(rookies_df) > 0:
            print("\n--- Sample Rookie QB ---")
            sample_rookie = rookies_df.iloc[0]
            print(f"Name: {sample_rookie['display_name']}")
            print(f"ADP: {sample_rookie['adp']} (should be 2 decimals)")
            print(f"Expected Points: {sample_rookie['expected_points']} (should exist for rookies)")
    
    # Test RB analysis
    print("\n=== Testing RB Z-Score Analysis ===")
    rb_results = processor.get_rb_zscore_analysis()
    
    if rb_results and isinstance(rb_results, dict):
        veterans_df = rb_results.get('veterans')
        rookies_df = rb_results.get('rookies')
        
        print(f"Found {len(veterans_df)} veteran RBs with 5+ games")
        print(f"Found {len(rookies_df)} rookie RBs")
        
        # Check veteran formatting and expected points
        if len(veterans_df) > 0:
            print("\n--- Sample Veteran RB ---")
            sample_vet = veterans_df.iloc[0]
            print(f"Name: {sample_vet['display_name']}")
            print(f"ADP: {sample_vet['adp']} (should be 2 decimals)")
            print(f"Z-Score Mean: {sample_vet['z_score_mean']} (should be 2 decimals)")
            print(f"Z-Score Median: {sample_vet['z_score_median']} (should be 2 decimals)")
            print(f"Z-Score Delta: {sample_vet['z_score_delta']} (should be 2 decimals)")
            print(f"ADP Efficiency: {sample_vet['adp_efficiency']} (should be 2 decimals)")
            print(f"Total Points: {sample_vet['total_points']} (should be 2 decimals)")
            print(f"Expected Points: {sample_vet['expected_points']} (NEW - should exist for veterans)")
        
        # Check rookie formatting and expected points
        if len(rookies_df) > 0:
            print("\n--- Sample Rookie RB ---")
            sample_rookie = rookies_df.iloc[0]
            print(f"Name: {sample_rookie['display_name']}")
            print(f"ADP: {sample_rookie['adp']} (should be 2 decimals)")
            print(f"Expected Points: {sample_rookie['expected_points']} (should exist for rookies)")
    
    print("\n=== Test Complete ===")

if __name__ == "__main__":
    test_zscore_analysis()