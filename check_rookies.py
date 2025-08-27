#!/usr/bin/env python3
"""
Check where rookies are ranking in the new system
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.draft_analyzer import DraftAnalyzer
import pandas as pd

def main():
    analyzer = DraftAnalyzer()
    analyzer.load_data()
    
    # Get top 100 rankings to see rookie placement
    rankings = analyzer.get_overall_rankings(top_n=100)
    
    # Find rookies in the rankings
    rookies = [p for p in rankings if '(R)' in p['display_name']]
    
    print("Rookie Rankings in Overall List:")
    print("-" * 60)
    print(f"{'Overall Rank':<12} {'Player':<30} {'ADP':<6}")
    print("-" * 60)
    
    for rookie in rookies[:15]:  # Show top 15 rookies
        rank = rookie['overall_rank']
        print(f"{rank:<12} {rookie['display_name']:<30} {rookie['adp']:<6.2f}")

if __name__ == "__main__":
    main()