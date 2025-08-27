#!/usr/bin/env python3
"""
Test script to verify rookie and handcuff designations are working
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.draft_analyzer import DraftAnalyzer
import pandas as pd

def main():
    print("Testing Rookie and Handcuff Designations")
    print("=" * 50)
    
    # Initialize and load data
    analyzer = DraftAnalyzer()
    analyzer.load_data()
    
    # Check for rookies in the merged data
    merged_data = analyzer.processor.merged_data
    
    # Look for players with rookie designation
    rookies = merged_data[merged_data['is_rookie'] == True]
    print(f"\nFound {len(rookies)} rookies in the merged data:")
    
    if len(rookies) > 0:
        print(rookies[['display_name', 'position', 'total_points', 'adp']].head(10).to_string(index=False))
    else:
        print("No rookies found in merged data. Checking rookie data separately...")
        
        # Check if rookie data loaded correctly
        if analyzer.processor.rookie_data is not None:
            print(f"Rookie data loaded: {len(analyzer.processor.rookie_data)} players")
            print("\nTop 5 rookies from file:")
            print(analyzer.processor.rookie_data[['player_name', 'position']].head().to_string(index=False))
    
    # Check for handcuffs in the merged data
    handcuffs = merged_data[merged_data['is_handcuff'] == True]
    print(f"\nFound {len(handcuffs)} handcuffs in the merged data:")
    
    if len(handcuffs) > 0:
        print(handcuffs[['display_name', 'position', 'total_points', 'adp']].head(10).to_string(index=False))
    else:
        print("No handcuffs found in merged data. Checking handcuff data separately...")
        
        # Check if handcuff data loaded correctly
        if analyzer.processor.handcuff_data is not None:
            print(f"Handcuff data loaded: {len(analyzer.processor.handcuff_data)} players")
            print("\nTop 5 handcuffs from file:")
            print(analyzer.processor.handcuff_data[['player_name']].head().to_string(index=False))
    
    # Test specific player lookups
    print(f"\nTesting specific player lookups:")
    
    # Look for some known handcuffs from the 2024 data
    test_players = ['Tyler Allgeier', 'Keaton Mitchell', 'Ray Davis', 'Rico Dowdle']
    
    for player in test_players:
        player_data = merged_data[merged_data['Player'].str.contains(player, case=False, na=False)]
        if len(player_data) > 0:
            player_info = player_data.iloc[0]
            print(f"{player}: {player_info['display_name']} - Handcuff: {player_info.get('is_handcuff', 'Unknown')}")
        else:
            print(f"{player}: Not found in 2024 data")

if __name__ == "__main__":
    main()