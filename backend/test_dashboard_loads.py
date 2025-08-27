#!/usr/bin/env python3
"""
Test script to verify the dashboard loads without errors after adding bye week features.
"""

def test_dashboard_imports():
    """Test that all dashboard imports work correctly"""
    
    print("Testing dashboard imports...")
    
    try:
        # Test basic imports
        import streamlit as st
        import pandas as pd
        import numpy as np
        import plotly.graph_objects as go
        import plotly.express as px
        print("SUCCESS: Basic imports successful")
        
        # Test our modules
        from draft_analyzer import DraftAnalyzer
        print("SUCCESS: DraftAnalyzer import successful")
        
        from bye_week_analyzer import get_bye_week_analyzer
        print("SUCCESS: ByeWeekAnalyzer import successful")
        
        # Test initializing the analyzer
        analyzer = DraftAnalyzer()
        print("SUCCESS: DraftAnalyzer initialization successful")
        
        # Test initializing bye week analyzer
        bye_analyzer = get_bye_week_analyzer()
        status = bye_analyzer.get_status()
        print(f"SUCCESS: ByeWeekAnalyzer initialization successful - Status: {status}")
        
        print("\nSUCCESS: All dashboard components can be imported and initialized!")
        return True
        
    except ImportError as e:
        print(f"IMPORT ERROR: {e}")
        return False
    except Exception as e:
        print(f"UNEXPECTED ERROR: {e}")
        return False

if __name__ == "__main__":
    success = test_dashboard_imports()
    if success:
        print("\nSUCCESS: Dashboard is ready to run with bye week features!")
        print("You can now run: streamlit run simple_dashboard.py")
    else:
        print("\nFAILED: Dashboard has import/initialization issues!")