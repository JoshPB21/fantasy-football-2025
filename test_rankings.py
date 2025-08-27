#!/usr/bin/env python3
"""
Test script to check the ranking balance and ADP sorting
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.draft_analyzer import DraftAnalyzer
import pandas as pd

def main():
    print("Testing Fixed Rankings")
    print("=" * 40)
    
    analyzer = DraftAnalyzer()
    analyzer.load_data()
    
    # Get overall rankings
    rankings = analyzer.get_overall_rankings(top_n=30)
    df = pd.DataFrame(rankings)
    
    print("\nTop 30 Overall Rankings:")
    print("-" * 80)
    print(f"{'Rank':<4} {'Player':<30} {'Pos':<3} {'2024 Pts':<9} {'ADP':<6} {'Type':<10}")
    print("-" * 80)
    
    for i, player in enumerate(rankings[:30], 1):
        pts = f"{player['total_points']:.2f}" if pd.notna(player['total_points']) else "N/A"
        adp = f"{player['adp']:.2f}" if pd.notna(player['adp']) else "N/A"
        
        # Determine player type
        name = player['display_name']
        if '(R)' in name and '(H)' in name:
            player_type = "Rookie+HC"
        elif '(R)' in name:
            player_type = "Rookie"
        elif '(H)' in name:
            player_type = "Handcuff"
        else:
            player_type = "Veteran"
        
        print(f"{i:<4} {name:<30} {player['position']:<3} {pts:<9} {adp:<6} {player_type:<10}")
    
    # Check ADP sorting
    print(f"\nADP Sorting Test (First 10 by ADP):")
    print("-" * 50)
    
    # Sort by ADP numerically
    adp_sorted = sorted([p for p in rankings if pd.notna(p['adp'])], key=lambda x: x['adp'])
    
    print(f"{'Player':<25} {'ADP':<6} {'Expected':<8}")
    print("-" * 50)
    for i, player in enumerate(adp_sorted[:10]):
        print(f"{player['display_name']:<25} {player['adp']:<6.2f} {i+1:<8}")

if __name__ == "__main__":
    main()