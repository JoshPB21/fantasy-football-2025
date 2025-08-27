#!/usr/bin/env python3
"""
Test script to verify Z-Score analysis works for all positions: QB, RB, WR, TE
"""

from data_processor import FantasyDataProcessor

def test_all_positions_zscore():
    """Test Z-Score analysis for all positions"""
    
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
    
    positions = ['QB', 'RB', 'WR', 'TE']
    
    for position in positions:
        print(f"\n{'='*50}")
        print(f"Testing {position} Z-Score Analysis")
        print(f"{'='*50}")
        
        # Test the position-specific method
        if position == 'QB':
            results = processor.get_qb_zscore_analysis()
        elif position == 'RB':
            results = processor.get_rb_zscore_analysis()
        elif position == 'WR':
            results = processor.get_wr_zscore_analysis()
        elif position == 'TE':
            results = processor.get_te_zscore_analysis()
        
        if results and isinstance(results, dict):
            veterans_df = results.get('veterans')
            rookies_df = results.get('rookies')
            combined_df = results.get('combined')
            
            print(f"SUCCESS: {position} Analysis Successful!")
            print(f"   Veterans with 5+ games: {len(veterans_df) if veterans_df is not None else 0}")
            print(f"   Rookies: {len(rookies_df) if rookies_df is not None else 0}")
            print(f"   Total combined: {len(combined_df) if combined_df is not None else 0}")
            
            # Show sample veteran
            if veterans_df is not None and len(veterans_df) > 0:
                sample_vet = veterans_df.iloc[0]
                print(f"\n   Sample Veteran {position}:")
                print(f"   PLAYER: {sample_vet['display_name']}")
                print(f"      ADP: {sample_vet['adp']:.2f}")
                print(f"      Avg Points: {sample_vet['avg_points']:.2f}")
                print(f"      Z-Score Mean: {sample_vet['z_score_mean']:.2f}")
                print(f"      Z-Score Median: {sample_vet['z_score_median']:.2f}")
                print(f"      Z-Score Delta: {sample_vet['z_score_delta']:.2f}")
                print(f"      Expected Points: {sample_vet.get('expected_points', 'N/A')}")
            
            # Show sample rookie
            if rookies_df is not None and len(rookies_df) > 0:
                sample_rookie = rookies_df.iloc[0]
                print(f"\n   Sample Rookie {position}:")
                print(f"   ROOKIE: {sample_rookie['display_name']}")
                print(f"      ADP: {sample_rookie['adp']:.2f}")
                print(f"      Expected Points: {sample_rookie.get('expected_points', 'N/A')}")
            
            # Check data quality
            if veterans_df is not None and len(veterans_df) > 0:
                # Check decimal formatting
                sample_adp = veterans_df.iloc[0]['adp']
                sample_zscore = veterans_df.iloc[0]['z_score_mean']
                
                print(f"\n   Data Quality Check:")
                print(f"      ADP decimal places: {str(sample_adp).split('.')[-1] if '.' in str(sample_adp) else 'No decimals'}")
                print(f"      Z-Score decimal places: {str(sample_zscore).split('.')[-1] if '.' in str(sample_zscore) else 'No decimals'}")
                
                # Check expected points for veterans
                has_expected = 'expected_points' in veterans_df.columns and veterans_df['expected_points'].notna().any()
                print(f"      Veterans have expected points: {'YES' if has_expected else 'NO'}")
        
        else:
            print(f"FAILED: {position} Analysis Failed or No Data")
            print(f"   Result type: {type(results)}")
            print(f"   Result: {results}")
    
    print(f"\n{'='*50}")
    print("Test Complete!")
    print(f"{'='*50}")

if __name__ == "__main__":
    test_all_positions_zscore()