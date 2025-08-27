"""
Test Suite for NFL ELO Rating System

Tests the core functionality of the ELO engine and data processor
to ensure accurate calculations and proper data handling.
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from elo_engine import EloEngine, GameResult, TeamAdjustments
from elo_processor import EloDataProcessor
import unittest
import pandas as pd
import numpy as np


class TestEloEngine(unittest.TestCase):
    """Test cases for the core ELO engine"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.elo = EloEngine()
    
    def test_initialization(self):
        """Test ELO engine initialization"""
        self.assertEqual(self.elo.base_rating, 1500)
        self.assertEqual(self.elo.k_factor, 25)
        self.assertEqual(self.elo.hfa, 40)
        self.assertEqual(len(self.elo.ratings), 32)  # All NFL teams
        
        # Check that all teams start at base rating
        for team, rating in self.elo.ratings.items():
            self.assertEqual(rating, 1500)
    
    def test_win_probability_calculation(self):
        """Test win probability calculations"""
        # Equal teams at home should have >50% due to HFA
        home_prob = self.elo.calculate_win_probability('KC', 'NE')
        self.assertGreater(home_prob, 0.5)
        self.assertLess(home_prob, 1.0)
        
        # Neutral site should be 50-50 for equal teams
        neutral_prob = self.elo.calculate_win_probability('KC', 'NE', neutral_site=True)
        self.assertAlmostEqual(neutral_prob, 0.5, places=2)
        
        # Higher rated team should have higher probability
        self.elo.ratings['KC'] = 1600
        self.elo.ratings['NE'] = 1400
        
        kc_prob = self.elo.calculate_win_probability('KC', 'NE', neutral_site=True)
        ne_prob = self.elo.calculate_win_probability('NE', 'KC', neutral_site=True)
        
        self.assertGreater(kc_prob, 0.5)
        self.assertLess(ne_prob, 0.5)
        self.assertAlmostEqual(kc_prob + ne_prob, 1.0, places=5)
    
    def test_rating_updates(self):
        """Test rating updates after games"""
        # Store initial ratings
        initial_kc = self.elo.ratings['KC']
        initial_ne = self.elo.ratings['NE']
        
        # Create a game where KC wins at home
        game = GameResult('KC', 'NE', 28, 14, '2024-09-08', 1, 2024)
        
        # Update ratings
        self.elo.update_ratings(game)
        
        # KC should gain rating, NE should lose rating
        self.assertGreater(self.elo.ratings['KC'], initial_kc)
        self.assertLess(self.elo.ratings['NE'], initial_ne)
        
        # Total ratings should be conserved (zero-sum)
        total_change = (self.elo.ratings['KC'] - initial_kc) + (self.elo.ratings['NE'] - initial_ne)
        self.assertAlmostEqual(total_change, 0, places=5)
    
    def test_margin_of_victory_multiplier(self):
        """Test margin of victory affects rating changes"""
        # Reset ratings
        self.elo.ratings['KC'] = 1500
        self.elo.ratings['NE'] = 1500
        
        # Small margin game
        small_margin_game = GameResult('KC', 'NE', 21, 20, '2024-09-08', 1, 2024)
        self.elo.update_ratings(small_margin_game)
        small_change = self.elo.ratings['KC'] - 1500
        
        # Reset ratings
        self.elo.ratings['KC'] = 1500
        self.elo.ratings['NE'] = 1500
        
        # Large margin game
        large_margin_game = GameResult('KC', 'NE', 35, 7, '2024-09-08', 1, 2024)
        self.elo.update_ratings(large_margin_game)
        large_change = self.elo.ratings['KC'] - 1500
        
        # Large margin should result in bigger rating change
        self.assertGreater(abs(large_change), abs(small_change))
    
    def test_preseason_adjustments(self):
        """Test preseason adjustments and decay"""
        team = 'KC'
        initial_rating = self.elo.get_team_rating(team)
        
        # Add preseason adjustment
        self.elo.add_preseason_adjustment(team, 'QB', 50)
        adjusted_rating = self.elo.get_team_rating(team)
        
        # Rating should increase
        self.assertEqual(adjusted_rating, initial_rating + 50)
        
        # Simulate games played to test decay
        self.elo.games_played_this_season[team] = 8  # Half-life games
        decayed_rating = self.elo.get_team_rating(team)
        
        # Rating should be between initial and fully adjusted
        self.assertGreater(decayed_rating, initial_rating)
        self.assertLess(decayed_rating, adjusted_rating)
    
    def test_power_rankings(self):
        """Test power rankings generation"""
        # Adjust some team ratings
        self.elo.ratings['KC'] = 1600
        self.elo.ratings['NE'] = 1400
        self.elo.ratings['BUF'] = 1550
        
        rankings = self.elo.get_power_rankings()
        
        # Check that it's a proper DataFrame
        self.assertIsInstance(rankings, pd.DataFrame)
        self.assertEqual(len(rankings), 32)
        
        # Check that rankings are sorted correctly
        self.assertEqual(rankings.iloc[0]['Team'], 'KC')  # Highest rated
        self.assertTrue(rankings.iloc[0]['Elo_Rating'] >= rankings.iloc[1]['Elo_Rating'])
        
        # Check required columns
        required_columns = ['Rank', 'Team', 'Elo_Rating', 'Base_Rating']
        for col in required_columns:
            self.assertIn(col, rankings.columns)
    
    def test_game_predictions(self):
        """Test game prediction functionality"""
        matchups = [
            ('KC', 'NE', False),
            ('BUF', 'MIA', False),
            ('SF', 'LAR', True)  # Neutral site
        ]
        
        predictions = self.elo.predict_games(matchups)
        
        # Check DataFrame structure
        self.assertIsInstance(predictions, pd.DataFrame)
        self.assertEqual(len(predictions), 3)
        
        # Check required columns
        required_columns = ['Home_Team', 'Away_Team', 'Home_Win_Prob', 'Away_Win_Prob', 'Favorite']
        for col in required_columns:
            self.assertIn(col, predictions.columns)
        
        # Check probability constraints
        for _, row in predictions.iterrows():
            self.assertAlmostEqual(row['Home_Win_Prob'] + row['Away_Win_Prob'], 1.0, places=5)
            self.assertGreaterEqual(row['Home_Win_Prob'], 0.0)
            self.assertLessEqual(row['Home_Win_Prob'], 1.0)


class TestEloProcessor(unittest.TestCase):
    """Test cases for the ELO data processor"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.processor = EloDataProcessor()
    
    def test_initialization(self):
        """Test processor initialization"""
        self.assertIsInstance(self.processor.elo_engine, EloEngine)
        self.assertIsInstance(self.processor.team_mappings, dict)
        self.assertIsInstance(self.processor.qb_ratings, dict)
        
        # Check that sample data exists
        self.assertGreater(len(self.processor.sample_2024_results), 0)
        self.assertGreater(len(self.processor.sample_2025_schedule), 0)
    
    def test_team_name_normalization(self):
        """Test team name normalization"""
        # Test abbreviations
        self.assertEqual(self.processor.normalize_team_name('KC'), 'KC')
        self.assertEqual(self.processor.normalize_team_name('kc'), 'KC')
        
        # Test full names
        self.assertEqual(self.processor.normalize_team_name('Kansas City'), 'KC')
        self.assertEqual(self.processor.normalize_team_name('Kansas City Chiefs'), 'KC')
        
        # Test edge cases
        self.assertEqual(self.processor.normalize_team_name(''), '')
        self.assertEqual(self.processor.normalize_team_name('Unknown Team'), 'Unknown Team')
    
    def test_qb_adjustments(self):
        """Test QB adjustment calculations"""
        team = 'KC'
        
        # Test different QB statuses
        starter_adj = self.processor.get_qb_adjustment(team, 'starter')
        backup_adj = self.processor.get_qb_adjustment(team, 'backup')
        injured_adj = self.processor.get_qb_adjustment(team, 'injured')
        
        # Backup and injured should be penalties
        self.assertLess(backup_adj, starter_adj)
        self.assertLess(injured_adj, starter_adj)
        self.assertLess(injured_adj, backup_adj)
    
    def test_game_adjustments(self):
        """Test comprehensive game adjustments"""
        team = 'KC'
        
        # Test with various contexts
        adjustments = self.processor.create_game_adjustments(
            team=team,
            qb_status='backup',
            key_injuries=['WR1', 'OL1'],
            rest_days=4,  # Short week
            travel_distance=2500  # Cross-country
        )
        
        self.assertIsInstance(adjustments, TeamAdjustments)
        
        # Should have penalties for backup QB, injuries, short rest, and travel
        total_adj = adjustments.total_adjustment
        self.assertLess(total_adj, 0)  # Overall penalty
        
        # Test individual components
        self.assertLess(adjustments.qb_adjustment, 0)
        self.assertLess(adjustments.injury_adjustment, 0)
        self.assertLess(adjustments.rest_adjustment, 0)
        self.assertLess(adjustments.travel_adjustment, 0)
    
    def test_weekly_predictions(self):
        """Test weekly prediction generation"""
        predictions = self.processor.generate_weekly_predictions(week=1)
        
        # Check DataFrame structure
        self.assertIsInstance(predictions, pd.DataFrame)
        self.assertGreater(len(predictions), 0)
        
        # Check required columns
        required_columns = ['Week', 'Home_Team', 'Away_Team', 'Home_Win_Prob', 'Confidence']
        for col in required_columns:
            self.assertIn(col, predictions.columns)
        
        # Check data validity
        for _, row in predictions.iterrows():
            self.assertEqual(row['Week'], 1)
            self.assertGreaterEqual(row['Home_Win_Prob'], 0.0)
            self.assertLessEqual(row['Home_Win_Prob'], 1.0)
            self.assertIn(row['Confidence'], ['Very High', 'High', 'Medium', 'Low', 'Toss-up'])
    
    def test_survivor_recommendations(self):
        """Test survivor pool recommendations"""
        survivor_recs = self.processor.generate_survivor_recommendations(week=1)
        
        # Check DataFrame structure
        self.assertIsInstance(survivor_recs, pd.DataFrame)
        
        if len(survivor_recs) > 0:
            # Check required columns
            required_columns = ['Team', 'Win_Prob', 'Survivor_Score', 'Recommendation']
            for col in required_columns:
                self.assertIn(col, survivor_recs.columns)
            
            # Check that recommendations are sorted by score
            scores = survivor_recs['Survivor_Score'].values
            self.assertTrue(all(scores[i] >= scores[i+1] for i in range(len(scores)-1)))
            
            # Check recommendation validity
            valid_recommendations = ['Excellent', 'Very Good', 'Good', 'Consider', 'Avoid']
            for rec in survivor_recs['Recommendation']:
                self.assertIn(rec, valid_recommendations)
    
    def test_season_initialization(self):
        """Test season initialization with preseason adjustments"""
        preseason_adj = {
            'KC': {'QB': 50, 'HC': 15},
            'NE': {'QB': -30, 'DEF': 10}
        }
        
        # Initialize season
        self.processor.initialize_season(2025, preseason_adjustments=preseason_adj)
        
        # Check that adjustments were applied
        kc_rating = self.processor.elo_engine.get_team_rating('KC')
        ne_rating = self.processor.elo_engine.get_team_rating('NE')
        
        # KC should be boosted, NE should have mixed adjustment
        self.assertGreater(kc_rating, 1500)
        self.assertNotEqual(ne_rating, 1500)  # Could be higher or lower due to mixed adjustments
    
    def test_backtest_accuracy(self):
        """Test backtesting functionality"""
        # Note: This uses sample data, not real backtesting
        backtest_results = self.processor.backtest_accuracy()
        
        # Check DataFrame structure
        self.assertIsInstance(backtest_results, pd.DataFrame)
        self.assertGreater(len(backtest_results), 0)
        
        # Check required columns
        required_columns = ['Season', 'Accuracy', 'Brier_Score', 'Log_Loss']
        for col in required_columns:
            self.assertIn(col, backtest_results.columns)
        
        # Check data validity
        for _, row in backtest_results.iterrows():
            self.assertGreaterEqual(row['Accuracy'], 0.0)
            self.assertLessEqual(row['Accuracy'], 1.0)
            self.assertGreaterEqual(row['Brier_Score'], 0.0)
            self.assertGreaterEqual(row['Log_Loss'], 0.0)


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete ELO system"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.processor = EloDataProcessor()
    
    def test_full_workflow(self):
        """Test the complete ELO workflow"""
        # Initialize season
        preseason_adj = {
            'KC': {'QB': 50},
            'NE': {'QB': -30}
        }
        self.processor.initialize_season(2025, preseason_adjustments=preseason_adj)
        
        # Get initial power rankings
        initial_rankings = self.processor.elo_engine.get_power_rankings()
        
        # Simulate some games
        for game in self.processor.sample_2024_results[:5]:
            self.processor.elo_engine.update_ratings(game)
        
        # Get updated rankings
        updated_rankings = self.processor.elo_engine.get_power_rankings()
        
        # Rankings should have changed
        self.assertFalse(initial_rankings['Elo_Rating'].equals(updated_rankings['Elo_Rating']))
        
        # Generate predictions
        predictions = self.processor.generate_weekly_predictions(week=1)
        self.assertGreater(len(predictions), 0)
        
        # Generate survivor recommendations
        survivor_recs = self.processor.generate_survivor_recommendations(week=1)
        # May be empty if no suitable picks, but should not error
        self.assertIsInstance(survivor_recs, pd.DataFrame)
    
    def test_export_import_data(self):
        """Test data export and import functionality"""
        # Make some changes to the system
        self.processor.elo_engine.ratings['KC'] = 1600
        self.processor.elo_engine.add_preseason_adjustment('KC', 'QB', 50)
        
        # Export data to memory (simulated file)
        import tempfile
        import json
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            export_data = self.processor.elo_engine.export_ratings()
            json.dump(export_data, f)
            temp_file = f.name
        
        # Create new processor and import data
        new_processor = EloDataProcessor()
        new_processor.elo_engine.import_ratings(export_data)
        
        # Check that data was imported correctly
        self.assertEqual(new_processor.elo_engine.ratings['KC'], 1600)
        
        # Clean up
        os.unlink(temp_file)


def run_elo_tests():
    """Run all ELO system tests"""
    print("Running ELO System Tests...")
    print("=" * 50)
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestEloEngine))
    suite.addTests(loader.loadTestsFromTestCase(TestEloProcessor))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Summary
    print("\n" + "=" * 50)
    if result.wasSuccessful():
        print("All ELO tests passed!")
    else:
        print(f"{len(result.failures)} test(s) failed, {len(result.errors)} error(s)")
        
        if result.failures:
            print("\nFailures:")
            for test, traceback in result.failures:
                print(f"  - {test}: {traceback.split('AssertionError:')[-1].strip()}")
        
        if result.errors:
            print("\nErrors:")
            for test, traceback in result.errors:
                print(f"  - {test}: {traceback.split('Exception:')[-1].strip()}")
    
    return result.wasSuccessful()


if __name__ == "__main__":
    # Run basic functionality test
    print("Testing NFL ELO Rating System")
    print("=" * 40)
    
    try:
        # Test basic engine functionality
        print("Testing ELO Engine...")
        elo = EloEngine()
        print(f"Initialized with {len(elo.ratings)} teams")
        
        # Test prediction
        prob = elo.calculate_win_probability('KC', 'NE')
        print(f"KC vs NE win probability: {prob:.1%}")
        
        # Test processor
        print("\nTesting ELO Processor...")
        processor = EloDataProcessor()
        processor.initialize_season(2025)
        rankings = processor.elo_engine.get_power_rankings()
        print(f"Generated power rankings for {len(rankings)} teams")
        
        # Test predictions
        predictions = processor.generate_weekly_predictions(week=1)
        print(f"Generated {len(predictions)} game predictions")
        
        print("\nBasic ELO system functionality verified!")
        print("\nRun 'python test_elo_system.py' with unittest for comprehensive testing.")
        
    except Exception as e:
        print(f"Error during basic testing: {e}")
        import traceback
        traceback.print_exc()
    
    # Run full test suite if called directly
    if "--full-test" in sys.argv:
        print("\n" + "=" * 60)
        run_elo_tests()