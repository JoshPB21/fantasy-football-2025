#!/usr/bin/env python3
"""
Fantasy Football Draft Strategy Analyzer - Demo Script
======================================================

This script demonstrates the key functionality of the fantasy football
draft analyzer system using your 2024 performance data and 2025 ADP rankings.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.draft_analyzer import DraftAnalyzer
import pandas as pd

def main():
    print("Fantasy Football Draft Strategy Analyzer")
    print("=" * 50)
    
    # Initialize and load data
    print("Loading and processing data...")
    analyzer = DraftAnalyzer()
    analyzer.load_data()
    print("Data loaded successfully!\n")
    
    # Demo 1: Top Value Picks for Round 1
    print("TOP VALUE PICKS - ROUND 1")
    print("-" * 30)
    round1_picks = analyzer.get_value_picks(1)
    for i, pick in enumerate(round1_picks[:8], 1):
        print(f"{i:2d}. {pick['display_name']:<25} ({pick['position']}) - "
              f"ADP: {pick['adp']:4.1f}, Points: {pick['total_points']:5.1f}, "
              f"Value: {pick['adp_value']:6.2f}")
    
    # Demo 2: Player Analysis
    print(f"\nPLAYER ANALYSIS - Ja'Marr Chase")
    print("-" * 35)
    chase_analysis = analyzer.get_player_analysis("Ja'Marr Chase")
    if chase_analysis:
        print(f"Position: {chase_analysis['position']}")
        print(f"Team: {chase_analysis['team']}")
        print(f"2025 ADP: {chase_analysis['adp']}")
        print(f"2024 Total Points: {chase_analysis['total_points_2024']:.1f}")
        print(f"2024 Average: {chase_analysis['avg_points_2024']:.1f} per game")
        print(f"Games Played: {chase_analysis['games_played']}")
        print(f"Ceiling (Best Game): {chase_analysis['ceiling']:.1f}")
        print(f"Floor (Worst Game): {chase_analysis['floor']:.1f}")
        print(f"Value Score: {chase_analysis['adp_value']:.2f}")
    
    # Demo 3: Draft Strategy Comparison
    print(f"\nDRAFT STRATEGY COMPARISON")
    print("-" * 30)
    strategies = ['value_based', 'position_based', 'adp_based', 'robust_rb']
    strategy_names = {
        'value_based': 'Value Based (VOR/ADP)',
        'position_based': 'Position Based',
        'adp_based': 'ADP Based',
        'robust_rb': 'Robust RB Strategy'
    }
    
    results = []
    for strategy in strategies:
        result = analyzer.simulate_draft_strategy(strategy)
        if result:
            results.append({
                'Strategy': strategy_names[strategy],
                'Total Points': result['total_points'],
                'RB Count': result['position_counts'].get('RB', 0),
                'WR Count': result['position_counts'].get('WR', 0),
                'QB Count': result['position_counts'].get('QB', 0),
                'TE Count': result['position_counts'].get('TE', 0)
            })
    
    # Sort by total points
    results.sort(key=lambda x: x['Total Points'], reverse=True)
    
    print(f"{'Strategy':<25} {'Points':<8} {'RB':<3} {'WR':<3} {'QB':<3} {'TE':<3}")
    print("-" * 50)
    for result in results:
        print(f"{result['Strategy']:<25} {result['Total Points']:<8.1f} "
              f"{result['RB Count']:<3} {result['WR Count']:<3} "
              f"{result['QB Count']:<3} {result['TE Count']:<3}")
    
    # Demo 4: ADP vs Performance Analysis
    print(f"\nADP vs PERFORMANCE - TOP STEALS & BUSTS")
    print("-" * 45)
    wr_comparison = analyzer.compare_adp_vs_performance('WR')
    
    print("TOP 5 STEALS (Outperformed ADP):")
    for i, steal in enumerate(wr_comparison['steals'][:5], 1):
        print(f"{i}. {steal['Player']:<20} - ADP: {steal['adp']:6.1f}, "
              f"Points: {steal['total_points']:5.1f}")
    
    print("\nTOP 5 BUSTS (Underperformed ADP):")
    for i, bust in enumerate(wr_comparison['busts'][:5], 1):
        print(f"{i}. {bust['Player']:<20} - ADP: {bust['adp']:6.1f}, "
              f"Points: {bust['total_points']:5.1f}")
    
    # Demo 5: Late Round Gems
    print(f"\nLATE ROUND VALUE PICKS (Rounds 10-12)")
    print("-" * 40)
    late_round_picks = []
    for round_num in range(10, 13):
        picks = analyzer.get_value_picks(round_num)
        for pick in picks[:3]:  # Top 3 from each round
            if pick['adp_value'] > 2:  # Only show good value
                late_round_picks.append({
                    'Round': round_num,
                    'Player': pick['Player'],
                    'Position': pick['position'],
                    'ADP': pick['adp'],
                    'Points': pick['total_points'],
                    'Value': pick['adp_value']
                })
    
    # Sort by value score
    late_round_picks.sort(key=lambda x: x['Value'], reverse=True)
    
    for pick in late_round_picks[:8]:
        print(f"R{pick['Round']:2d}: {pick['Player']:<20} ({pick['Position']}) - "
              f"ADP: {pick['ADP']:5.1f}, Value: {pick['Value']:5.2f}")
    
    # Demo 6: Overall Rankings with Rookie/Handcuff Designations
    print(f"\nOVERALL RANKINGS - TOP 20 PLAYERS (Veterans + Rookies)")
    print("-" * 70)
    overall_rankings = analyzer.get_overall_rankings(top_n=20)
    
    print(f"{'Rank':<4} {'Player':<30} {'Pos':<3} {'Pts':<7} {'Gms':<4} {'Avg':<6} {'30+':<3}")
    print("-" * 70)
    for player in overall_rankings:
        pts = f"{player['total_points']:.2f}" if pd.notna(player['total_points']) else "N/A"
        gms = f"{player['games_played']:.0f}" if pd.notna(player['games_played']) else "N/A"
        avg = f"{player['avg_points']:.2f}" if pd.notna(player['avg_points']) else "N/A"
        games_30 = f"{player['games_30_plus']:.0f}" if pd.notna(player['games_30_plus']) else "N/A"
        
        print(f"{player['overall_rank']:<4} {player['display_name']:<30} "
              f"{player['position']:<3} {pts:<7} "
              f"{gms:<4} {avg:<6} "
              f"{games_30:<3}")
    
    # Demo 7: Rookie and Handcuff Highlights
    print(f"\nROOKIE AND HANDCUFF HIGHLIGHTS")
    print("-" * 35)
    
    # Show top rookies with ADP
    data = analyzer.processor.merged_data
    rookies_with_adp = data[(data['is_rookie'] == True) & (data['adp'].notna())].copy()
    rookies_with_adp = rookies_with_adp.sort_values('adp').head(8)
    
    print("Top Rookie ADP:")
    for _, rookie in rookies_with_adp.iterrows():
        print(f"  {rookie['display_name']:<25} - ADP: {rookie['adp']:5.1f}")
    
    # Show handcuffs with 2024 performance
    handcuffs_with_data = data[(data['is_handcuff'] == True) & (data['total_points'].notna())].copy()
    handcuffs_with_data = handcuffs_with_data.sort_values('total_points', ascending=False).head(5)
    
    print("\nTop Handcuff Performances 2024:")
    for _, handcuff in handcuffs_with_data.iterrows():
        print(f"  {handcuff['display_name']:<25} - {handcuff['total_points']:5.1f} pts")
    
    print(f"\nKEY INSIGHTS:")
    print("=" * 20)
    print("1. Ja'Marr Chase provides exceptional value at ADP #1")
    print("2. Value-based drafting typically outperforms other strategies")
    print("3. Look for players who outperformed their 2024 ADP in 2025")
    print("4. Late rounds (10-12) offer significant value opportunities")
    print("5. RB scarcity makes early RB picks valuable")
    print("6. (R) designates rookies - target early ADP rookies for upside")
    print("7. (H) designates handcuffs - valuable insurance picks")
    print("8. Track 30+ point games to identify ceiling players")
    
    print(f"\nHOW TO USE THIS SYSTEM:")
    print("=" * 30)
    print("1. Run the Streamlit dashboard: python -m streamlit run backend/simple_dashboard.py")
    print("2. Use the Flask API: python backend/app.py")
    print("3. Analyze specific players before your draft")
    print("4. Compare different draft strategies")
    print("5. Identify value picks for each round")
    
    print(f"\nAnalysis complete! Good luck with your 2025 fantasy draft!")

if __name__ == "__main__":
    main()