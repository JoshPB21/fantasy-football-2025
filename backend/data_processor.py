import pandas as pd
import numpy as np
from pathlib import Path
import re
from scipy.stats import linregress

class FantasyDataProcessor:
    def __init__(self, data_dir="../"):
        self.data_dir = Path(data_dir).resolve()
        self.performance_data = {}
        self.adp_data = None
        self.merged_data = None
        self.rookie_data = None
        self.handcuff_data = None
        self.projections_2025 = None
        self.adp_changes = None
    
    def load_performance_data(self):
        """Load 2024 performance data for all positions"""
        position_files = {
            'QB': '2024 FINAL PPR - QB Final .5 PPR (2024).csv',
            'RB': '2024 FINAL PPR - RB Final PPR  (2024).csv', 
            'WR': '2024 FINAL PPR - WR Final PPR  (2024).csv',
            'TE': '2024 FINAL PPR - TE Final PPR  (2024).csv'
        }
        
        for position, filename in position_files.items():
            file_path = self.data_dir / filename
            if file_path.exists():
                df = pd.read_csv(file_path)
                df = self._clean_performance_data(df, position)
                self.performance_data[position] = df
                print(f"Loaded {len(df)} {position} players")
            else:
                print(f"Warning: {filename} not found")
    
    def _clean_performance_data(self, df, position):
        """Clean and standardize performance data"""
        # Extract numeric columns (week scores)
        numeric_cols = []
        for col in df.columns:
            if col.isdigit() or col in ['AVG', 'TTL']:
                numeric_cols.append(col)
        
        # Convert to numeric, handling 'BYE' and '-' values
        for col in numeric_cols:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Calculate additional metrics
        week_cols = [col for col in numeric_cols if col.isdigit()]
        if week_cols:
            df['games_played'] = df[week_cols].notna().sum(axis=1)
            df['total_points'] = df[week_cols].sum(axis=1, skipna=True)
            df['avg_points'] = df['total_points'] / df['games_played']
            df['consistency'] = 1 / (df[week_cols].std(axis=1, skipna=True) + 1)
            df['ceiling'] = df[week_cols].max(axis=1, skipna=True)
            df['floor'] = df[week_cols].min(axis=1, skipna=True)
            
            # Calculate games with 30+ points
            df['games_30_plus'] = (df[week_cols] >= 30).sum(axis=1)
        
        # Add position
        df['position'] = position
        
        return df
    
    def load_adp_data(self):
        """Load 2025 ADP rankings"""
        adp_file = self.data_dir / 'FantasyPros_2025_Overall_ADP_Rankings.csv'
        if adp_file.exists():
            # Handle parsing errors with malformed lines
            try:
                df = pd.read_csv(adp_file)
            except pd.errors.ParserError:
                # Read with error handling for malformed lines
                df = pd.read_csv(adp_file, on_bad_lines='skip')
            
            df = self._clean_adp_data(df)
            self.adp_data = df
            print(f"Loaded ADP data for {len(df)} players")
        else:
            print("Warning: ADP file not found")
    
    def _clean_adp_data(self, df):
        """Clean and standardize ADP data"""
        # Convert rank and ADP to numeric - CRITICAL for proper sorting
        df['Rank'] = pd.to_numeric(df['Rank'], errors='coerce')
        df['AVG'] = pd.to_numeric(df['AVG'], errors='coerce')
        
        # Extract position from POS column (e.g., 'WR1' -> 'WR')
        df['position'] = df['POS'].str.extract(r'([A-Z]+)')[0]
        
        # Filter out kickers and defenses - keep only skill positions
        skill_positions = ['QB', 'RB', 'WR', 'TE']
        df = df[df['position'].isin(skill_positions)]
        
        # Rename columns for consistency
        df = df.rename(columns={
            'Player': 'player_name',
            'Team': 'team',
            'AVG': 'adp',
            'Rank': 'overall_rank'
        })
        
        # Ensure ADP is numeric for proper sorting
        df['adp'] = pd.to_numeric(df['adp'], errors='coerce')
        
        return df
    
    def load_rookie_data(self):
        """Load 2025 rookie rankings"""
        rookie_file = self.data_dir / 'FantasyPros_2025_Rookies_ALL_Rankings.csv'
        if rookie_file.exists():
            df = pd.read_csv(rookie_file)
            df = self._clean_rookie_data(df)
            self.rookie_data = df
            print(f"Loaded rookie data for {len(df)} players")
        else:
            print("Warning: Rookie rankings file not found")
    
    def _clean_rookie_data(self, df):
        """Clean and standardize rookie data"""
        # Rename columns for consistency
        df = df.rename(columns={
            'PLAYER NAME': 'player_name',
            'TEAM': 'team',
            'POS': 'position_detail'
        })
        
        # Extract position from POS column (e.g., 'RB1' -> 'RB')
        df['position'] = df['position_detail'].str.extract(r'([A-Z]+)')[0]
        
        # Clean player names for matching
        df['player_clean'] = df['player_name'].str.strip().str.lower()
        
        return df
    
    def load_handcuff_data(self):
        """Load RB handcuff data"""
        handcuff_file = self.data_dir / 'FantasyPros_Fantasy_Football_RB_Handcuffs.csv'
        if handcuff_file.exists():
            df = pd.read_csv(handcuff_file)
            df = self._clean_handcuff_data(df)
            self.handcuff_data = df
            print(f"Loaded handcuff data for {len(df)} players")
        else:
            print("Warning: Handcuff data file not found")
    
    def _clean_handcuff_data(self, df):
        """Clean and standardize handcuff data"""
        # Rename columns for consistency
        df = df.rename(columns={
            'Handcuff': 'player_name'
        })
        
        # Clean player names for matching
        df['player_clean'] = df['player_name'].str.strip().str.lower()
        
        return df
    
    def load_projections_2025(self):
        """Load 2025 projections from Excel file"""
        projections_file = self.data_dir / 'NFL 2025 Projections.xlsx'
        
        if not projections_file.exists():
            print("Warning: NFL 2025 Projections.xlsx not found")
            return
            
        self.projections_2025 = {}
        
        try:
            for position in ['QB', 'RB', 'WR', 'TE']:
                # Read projections for each position
                df = pd.read_excel(projections_file, sheet_name=position, header=1)
                
                # Remove empty rows and reset index
                df = df.dropna(subset=[df.columns[0]]).reset_index(drop=True)
                
                # Clean and standardize the data
                df = self._clean_projections_data(df, position)
                
                self.projections_2025[position] = df
                print(f"Loaded 2025 projections for {len(df)} {position} players")
                
        except Exception as e:
            print(f"Error loading 2025 projections: {e}")
            self.projections_2025 = None
    
    def _clean_projections_data(self, df, position):
        """Clean and standardize projections data"""
        # Standardize column names
        df = df.rename(columns={
            'Player': 'player_name',
            'FPTS': 'projected_points',
            'FPTS Avg': 'projected_avg_points'
        })
        
        # Extract player name and team from combined string
        if 'player_name' in df.columns:
            # Split player name and team (e.g., "Josh Allen BUF" -> "Josh Allen", "BUF")
            df[['display_name', 'team']] = df['player_name'].str.rsplit(' ', n=1, expand=True)
            df['team'] = df['team'].fillna('')  # Handle cases without team
            
            # Create clean name for matching
            df['player_clean'] = df['display_name'].str.strip().str.lower()
            df['player_clean'] = df['player_clean'].str.replace(r"[^\w\s]", "", regex=True)
            df['player_clean'] = df['player_clean'].str.replace(r"\s+", " ", regex=True)
        
        # Add position column
        df['position'] = position
        
        # Ensure numeric columns are properly typed
        numeric_cols = ['projected_points', 'projected_avg_points']
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        return df
    
    def load_adp_changes(self):
        """Load and compare ADP changes between old and new ADP files"""
        old_adp_file = self.data_dir / 'FantasyPros_2025_Overall_ADP_Rankings.csv'
        new_adp_file = self.data_dir / 'FantasyPros_2025_Overall_ADP_Rankings_8_21_2025.csv'
        
        if not old_adp_file.exists() or not new_adp_file.exists():
            print("Warning: One or both ADP files not found for change tracking")
            return
        
        try:
            # Read both ADP files with error handling
            old_adp = pd.read_csv(old_adp_file, on_bad_lines='skip', low_memory=False)
            new_adp = pd.read_csv(new_adp_file, on_bad_lines='skip', low_memory=False)
            
            # Clean and prepare data
            old_clean = self._clean_adp_for_comparison(old_adp, 'old')
            new_clean = self._clean_adp_for_comparison(new_adp, 'new')
            
            # Merge to find ADP changes
            adp_comparison = pd.merge(
                old_clean,
                new_clean,
                on=['player_clean', 'position'],
                how='outer',
                suffixes=('_old', '_new')
            )
            
            # Calculate changes
            adp_comparison['adp_change'] = adp_comparison['adp_new'] - adp_comparison['adp_old']
            adp_comparison['adp_change_pct'] = (adp_comparison['adp_change'] / adp_comparison['adp_old'] * 100)
            
            # Categorize changes
            adp_comparison['movement_type'] = 'No Change'
            adp_comparison.loc[adp_comparison['adp_change'] > 5, 'movement_type'] = 'Falling'
            adp_comparison.loc[adp_comparison['adp_change'] < -5, 'movement_type'] = 'Rising'
            adp_comparison.loc[adp_comparison['adp_old'].isna(), 'movement_type'] = 'New Player'
            adp_comparison.loc[adp_comparison['adp_new'].isna(), 'movement_type'] = 'Dropped'
            
            # Movement magnitude
            adp_comparison['movement_magnitude'] = 'Minor'
            adp_comparison.loc[abs(adp_comparison['adp_change']) >= 20, 'movement_magnitude'] = 'Moderate'
            adp_comparison.loc[abs(adp_comparison['adp_change']) >= 50, 'movement_magnitude'] = 'Major'
            adp_comparison.loc[abs(adp_comparison['adp_change']) >= 100, 'movement_magnitude'] = 'Massive'
            
            # Add dates for tracking
            adp_comparison['old_date'] = 'Original'
            adp_comparison['new_date'] = '2025-08-21'
            
            self.adp_changes = adp_comparison
            print(f"Loaded ADP changes for {len(adp_comparison)} players")
            
            # Summary stats
            changes_only = adp_comparison[adp_comparison['adp_change'].notna() & (adp_comparison['adp_change'] != 0)]
            print(f"Players with ADP changes: {len(changes_only)}")
            print(f"Average absolute change: {abs(changes_only['adp_change']).mean():.1f}")
            
        except Exception as e:
            print(f"Error loading ADP changes: {e}")
            self.adp_changes = None
    
    def _clean_adp_for_comparison(self, df, suffix):
        """Clean ADP data for comparison"""
        # Select key columns
        clean_df = df[['Player', 'POS', 'AVG']].copy()
        clean_df = clean_df.dropna(subset=['Player', 'AVG'])
        
        # Rename columns
        clean_df = clean_df.rename(columns={
            'Player': f'player_name_{suffix}',
            'POS': f'position_{suffix}',
            'AVG': f'adp_{suffix}'
        })
        
        # Extract position (remove numbers like WR1 -> WR)
        clean_df['position'] = clean_df[f'position_{suffix}'].str.extract(r'([A-Z]+)')[0]
        
        # Create clean player name for matching
        clean_df['player_clean'] = clean_df[f'player_name_{suffix}'].str.strip().str.lower()
        clean_df['player_clean'] = clean_df['player_clean'].str.replace(r"[^\w\s]", "", regex=True)
        clean_df['player_clean'] = clean_df['player_clean'].str.replace(r"\s+", " ", regex=True)
        
        return clean_df
    
    def merge_data(self):
        """Merge performance data with ADP data, and add rookie/handcuff designations"""
        if not self.performance_data or self.adp_data is None:
            print("Error: Load performance and ADP data first")
            return
        
        # Combine all performance data
        all_performance = pd.concat(self.performance_data.values(), ignore_index=True)
        
        # Clean player names for matching
        all_performance['player_clean'] = all_performance['Player'].str.strip().str.lower()
        self.adp_data['player_clean'] = self.adp_data['player_name'].str.strip().str.lower()
        
        # Merge on player name and position
        merged = pd.merge(
            all_performance,
            self.adp_data,
            left_on=['player_clean', 'position'],
            right_on=['player_clean', 'position'],
            how='outer',
            suffixes=('_2024', '_2025')
        )
        
        # For players with both sources, use 2024 team if available, otherwise 2025 team
        # Check what team columns we actually have after merge
        if 'Team_2024' in merged.columns and 'team' in merged.columns:
            merged['Team'] = merged['Team_2024'].fillna(merged['team'])
        elif 'Team' in merged.columns:
            # Team column already exists, keep it
            pass
        elif 'team' in merged.columns:
            merged['Team'] = merged['team']
        else:
            # Create empty Team column if none exist
            merged['Team'] = None
        
        # Add rookie designations
        merged = self._add_rookie_designations(merged)
        
        # Add handcuff designations
        merged = self._add_handcuff_designations(merged)
        
        # Add 2025 projections
        merged = self._add_projections(merged)
        
        self.merged_data = merged
        print(f"Merged data contains {len(merged)} player records")
        return merged
    
    def _add_rookie_designations(self, df):
        """Add (R) designation to rookie players and merge their team info"""
        if self.rookie_data is None:
            return df
        
        # Create a set of rookie player names for fast lookup
        rookie_names = set(self.rookie_data['player_clean'].values)
        
        # Add is_rookie column
        df['is_rookie'] = df['player_clean'].isin(rookie_names)
        
        # Merge rookie team information for players missing team data
        rookie_team_mapping = dict(zip(self.rookie_data['player_clean'], self.rookie_data['team']))
        
        # Update Team column for rookies that don't have team info
        mask = (df['is_rookie'] == True) & (df['Team'].isna())
        df.loc[mask, 'Team'] = df.loc[mask, 'player_clean'].map(rookie_team_mapping)
        
        return df
    
    def _add_handcuff_designations(self, df):
        """Add (H) designation to handcuff RBs"""
        if self.handcuff_data is None:
            return df
        
        # Create a set of handcuff player names for fast lookup
        handcuff_names = set(self.handcuff_data['player_clean'].values)
        
        # Add is_handcuff column
        df['is_handcuff'] = df['player_clean'].isin(handcuff_names)
        
        return df
    
    def _add_projections(self, df):
        """Add 2025 projections to the merged data"""
        if self.projections_2025 is None:
            # Add empty projection columns if no projections loaded
            df['projected_points'] = None
            df['projected_avg_points'] = None
            return df
        
        # Combine all projection data
        all_projections = pd.concat(self.projections_2025.values(), ignore_index=True)
        
        # Merge projections with main data
        merged_with_proj = pd.merge(
            df,
            all_projections[['player_clean', 'position', 'projected_points', 'projected_avg_points', 'team']],
            on=['player_clean', 'position'],
            how='left',
            suffixes=('', '_proj')
        )
        
        # Update team information if projection has team data
        if 'team_proj' in merged_with_proj.columns:
            # Use projection team if main Team is missing
            team_mask = merged_with_proj['Team'].isna() & merged_with_proj['team_proj'].notna()
            merged_with_proj.loc[team_mask, 'Team'] = merged_with_proj.loc[team_mask, 'team_proj']
            
            # Drop the temporary projection team column
            merged_with_proj = merged_with_proj.drop(columns=['team_proj'])
        
        return merged_with_proj
    
    def calculate_value_metrics(self):
        """Calculate value-based drafting metrics"""
        if self.merged_data is None:
            print("Error: Merge data first")
            return
        
        df = self.merged_data.copy()
        
        # Calculate positional rankings based on 2024 performance (only for players with data)
        df['position_rank_2024'] = np.nan
        for pos in ['QB', 'RB', 'WR', 'TE']:
            pos_data = df[(df['position'] == pos) & (df['total_points'].notna())].copy()
            if len(pos_data) > 0:
                pos_data = pos_data.sort_values('total_points', ascending=False)
                pos_data['position_rank_2024'] = range(1, len(pos_data) + 1)
                df.loc[pos_data.index, 'position_rank_2024'] = pos_data['position_rank_2024']
        
        # Calculate value over replacement
        replacement_thresholds = {'QB': 12, 'RB': 24, 'WR': 36, 'TE': 12}
        
        for pos in replacement_thresholds:
            threshold = replacement_thresholds[pos]
            pos_data = df[df['position'] == pos].copy()
            pos_data = pos_data.sort_values('total_points', ascending=False, na_position='last')
            
            if len(pos_data) > threshold:
                replacement_points = pos_data.iloc[threshold]['total_points'] if not pd.isna(pos_data.iloc[threshold]['total_points']) else 0
                df.loc[df['position'] == pos, 'vor'] = df.loc[df['position'] == pos, 'total_points'] - replacement_points
            else:
                df.loc[df['position'] == pos, 'vor'] = df.loc[df['position'] == pos, 'total_points']
        
        # Calculate ADP value
        df['adp_value'] = df['vor'] / (df['adp'] + 1)  # Add 1 to avoid division by zero
        
        # Calculate overall ranking based on 2024 performance only
        # Only rank players with 2024 data (veterans)
        df['overall_rank_2024'] = np.nan
        players_with_data = df[df['total_points'].notna()].copy()
        if len(players_with_data) > 0:
            players_with_data = players_with_data.sort_values('total_points', ascending=False)
            players_with_data['overall_rank_2024'] = range(1, len(players_with_data) + 1)
            df.loc[players_with_data.index, 'overall_rank_2024'] = players_with_data['overall_rank_2024']
        
        # Add display names with designations
        df = self._create_display_names(df)
        
        self.merged_data = df
        return df
    
    def _create_display_names(self, df):
        """Create display names with (R) and (H) designations"""
        df = df.copy()
        
        # Use Player name if available, otherwise use player_name from ADP data
        df['display_name'] = df['Player'].fillna(df['player_name'])
        
        # Add rookie designation
        if 'is_rookie' in df.columns:
            rookie_mask = (df['is_rookie'] == True) & (df['display_name'].notna())
            df.loc[rookie_mask, 'display_name'] = df.loc[rookie_mask, 'display_name'] + ' (R)'
        
        # Add handcuff designation
        if 'is_handcuff' in df.columns:
            handcuff_mask = (df['is_handcuff'] == True) & (df['display_name'].notna())
            df.loc[handcuff_mask, 'display_name'] = df.loc[handcuff_mask, 'display_name'] + ' (H)'
        
        return df
    
    def get_draft_recommendations(self, round_num=1, picks_per_round=12):
        """Get draft recommendations for a specific round"""
        if self.merged_data is None:
            print("Error: Process data first")
            return
        
        # Calculate expected ADP range for this round
        round_start = (round_num - 1) * picks_per_round + 1
        round_end = round_num * picks_per_round
        
        # Filter players likely to be available
        available = self.merged_data[
            (self.merged_data['adp'] >= round_start - 6) &  # Include slight reaches
            (self.merged_data['adp'] <= round_end + 6) &    # Include slight steals
            (self.merged_data['total_points'].notna())
        ].copy()
        
        # Sort by value
        available = available.sort_values('adp_value', ascending=False)
        
        return available[['display_name', 'position', 'total_points', 'adp', 'adp_value', 'vor']].head(20)
    
    def get_position_summary(self):
        """Get summary statistics by position"""
        if self.merged_data is None:
            return {}
        
        summary = {}
        for pos in ['QB', 'RB', 'WR', 'TE']:
            pos_data = self.merged_data[self.merged_data['position'] == pos]
            summary[pos] = {
                'total_players': len(pos_data),
                'with_2024_data': pos_data['total_points'].notna().sum(),
                'with_adp_data': pos_data['adp'].notna().sum(),
                'avg_points': pos_data['total_points'].mean(),
                'avg_adp': pos_data['adp'].mean()
            }
        
        return summary
    
    def get_overall_rankings(self, position=None, top_n=50):
        """Get comprehensive overall rankings with detailed stats - includes all players (veterans, rookies, handcuffs)"""
        if self.merged_data is None:
            return None
        
        data = self.merged_data.copy()
        
        # Filter by position if specified
        if position:
            data = data[data['position'] == position]
        
        # Include players with EITHER 2024 performance data OR 2025 ADP data (includes rookies)
        valid_data = data[
            (data['total_points'].notna()) | 
            (data['adp'].notna())
        ].copy()
        
        if len(valid_data) == 0:
            return pd.DataFrame()
        
        # Select and rename columns for display
        rankings = valid_data[
            ['display_name', 'position', 'Team', 'total_points', 'games_played', 
             'avg_points', 'games_30_plus', 'ceiling', 'floor', 'consistency', 
             'adp', 'vor', 'adp_value', 'position_rank_2024', 'overall_rank_2024', 'is_rookie', 'is_handcuff']
        ].copy()
        
        # Create a balanced ranking score that properly weights veterans vs rookies
        rankings['ranking_score'] = 0.0
        
        # For veterans with performance data: use total_points directly
        has_data_mask = rankings['total_points'].notna()
        rankings.loc[has_data_mask, 'ranking_score'] = rankings.loc[has_data_mask, 'total_points']
        
        # For rookies without 2024 data: use scaled ADP scoring that doesn't overpower veterans
        # Scale rookie scores to fit below solid veteran performance (around 200-250 range)
        no_data_mask = rankings['total_points'].isna()
        if no_data_mask.any():
            # Calculate scaling: best rookie ADP (lowest) gets ~250 points, worst gets ~50
            min_adp = rankings.loc[no_data_mask, 'adp'].min()
            max_adp = rankings.loc[no_data_mask, 'adp'].max()
            
            # Scale rookies: ADP 1-10 get 200-250 range, later ADPs get lower scores  
            rankings.loc[no_data_mask, 'ranking_score'] = 250 - (rankings.loc[no_data_mask, 'adp'] * 2)
        
        # Sort by ranking score (descending)
        rankings = rankings.sort_values('ranking_score', ascending=False)
        
        # Add overall rank
        rankings['overall_rank'] = range(1, len(rankings) + 1)
        
        # Calculate position ranks (QB rank among QBs, RB rank among RBs, etc.)
        rankings['position_rank'] = 0
        for pos in ['QB', 'RB', 'WR', 'TE']:
            pos_mask = rankings['position'] == pos
            pos_data = rankings[pos_mask].copy()
            
            # Sort by total_points for veterans, by ADP for rookies
            pos_veterans = pos_data[pos_data['total_points'].notna()].sort_values('total_points', ascending=False)
            pos_rookies = pos_data[pos_data['total_points'].isna()].sort_values('adp', ascending=True)
            
            # Assign position ranks
            pos_veterans['pos_rank'] = range(1, len(pos_veterans) + 1)
            pos_rookies['pos_rank'] = range(len(pos_veterans) + 1, len(pos_veterans) + len(pos_rookies) + 1)
            
            # Update main dataframe
            rankings.loc[pos_veterans.index, 'position_rank'] = pos_veterans['pos_rank']
            rankings.loc[pos_rookies.index, 'position_rank'] = pos_rookies['pos_rank']
        
        # Calculate flex ranks (RB/WR/TE combined ranking)
        rankings['flex_rank'] = 0
        flex_positions = ['RB', 'WR', 'TE']
        flex_mask = rankings['position'].isin(flex_positions)
        flex_data = rankings[flex_mask].copy()
        
        # Sort flex players by total_points for veterans, by ADP for rookies  
        flex_veterans = flex_data[flex_data['total_points'].notna()].sort_values('total_points', ascending=False)
        flex_rookies = flex_data[flex_data['total_points'].isna()].sort_values('adp', ascending=True)
        
        # Assign flex ranks
        flex_veterans['f_rank'] = range(1, len(flex_veterans) + 1)
        flex_rookies['f_rank'] = range(len(flex_veterans) + 1, len(flex_veterans) + len(flex_rookies) + 1)
        
        # Update main dataframe (only for flex positions)
        rankings.loc[flex_veterans.index, 'flex_rank'] = flex_veterans['f_rank']
        rankings.loc[flex_rookies.index, 'flex_rank'] = flex_rookies['f_rank']
        
        # Set flex_rank to None for QBs
        rankings.loc[rankings['position'] == 'QB', 'flex_rank'] = None
        
        # Reorder columns
        column_order = [
            'overall_rank', 'display_name', 'position', 'Team', 
            'total_points', 'games_played', 'avg_points', 'games_30_plus',
            'ceiling', 'floor', 'adp', 'position_rank', 'flex_rank', 'vor', 'adp_value',
            'position_rank_2024', 'overall_rank_2024'
        ]
        
        rankings = rankings[column_order]
        
        # Round numerical columns for better display (2 decimal places)
        rankings['total_points'] = rankings['total_points'].round(2)
        rankings['avg_points'] = rankings['avg_points'].round(2)
        rankings['ceiling'] = rankings['ceiling'].round(2)
        rankings['floor'] = rankings['floor'].round(2)
        rankings['adp'] = rankings['adp'].round(2)
        rankings['vor'] = rankings['vor'].round(2)
        rankings['adp_value'] = rankings['adp_value'].round(2)
        
        return rankings.head(top_n)
    
    def get_position_zscore_analysis(self, position='QB'):
        """Get Z-Score analysis for a specific position with 5+ games played"""
        if self.merged_data is None:
            return None
        
        # Filter for specified position only
        pos_data = self.merged_data[self.merged_data['position'] == position].copy()
        
        if len(pos_data) == 0:
            return pd.DataFrame()
        
        # Exclude specific players (currently QB-specific, can expand as needed)
        excluded_players = []
        if position == 'QB':
            excluded_players = ['Feleipe Franks', 'Clayton Tune']
        
        if excluded_players:
            pos_data = pos_data[~pos_data['display_name'].isin(excluded_players)].copy()
        
        # Separate veterans (with 2024 data) and rookies (no 2024 data)
        veterans = pos_data[(pos_data['total_points'].notna()) & (pos_data['games_played'] >= 5)].copy()
        rookies = pos_data[pos_data['total_points'].isna()].copy()
        
        results = []
        
        # Create ADP-to-expected points model from veteran data (for both veterans and rookies)
        # Filter to only fantasy-relevant players (ADP 1-72 for 12-team 6-round startup)
        veteran_adp_data = veterans[veterans['adp'].notna()].copy() if len(veterans) > 0 else pd.DataFrame()
        slope, intercept = None, None
        if len(veteran_adp_data) > 0:
            # Filter to fantasy-relevant ADP range to avoid waiver wire players skewing the model
            fantasy_relevant = veteran_adp_data[veteran_adp_data['adp'] <= 72].copy()
            
            if len(fantasy_relevant) >= 5:  # Need minimum data points for regression
                # Simple linear relationship: better ADP = higher expected points
                slope, intercept, r_value, p_value, std_err = linregress(fantasy_relevant['adp'], fantasy_relevant['avg_points'])
            else:
                # Fallback to all data if not enough fantasy-relevant players
                slope, intercept, r_value, p_value, std_err = linregress(veteran_adp_data['adp'], veteran_adp_data['avg_points'])
        
        # Process veterans with Z-Score calculations
        if len(veterans) > 0:
            # Calculate Z-Scores for avg_points (both mean and median-based)
            mean_avg = veterans['avg_points'].mean()
            median_avg = veterans['avg_points'].median()
            std_avg = veterans['avg_points'].std()
            
            for _, player in veterans.iterrows():
                # Mean-based Z-Score calculation (traditional)
                z_score_mean = (player['avg_points'] - mean_avg) / std_avg if std_avg > 0 else 0
                
                # Median-based Z-Score calculation (more robust to outliers)
                z_score_median = (player['avg_points'] - median_avg) / std_avg if std_avg > 0 else 0
                
                # Calculate delta between mean and median Z-Scores
                z_score_delta = z_score_mean - z_score_median
                
                # ADP efficiency: how performance compares to draft position expectation
                # Lower ADP = higher expectation, so negative correlation expected
                adp_value = player.get('adp')
                adp_rank = adp_value if pd.notna(adp_value) else None
                
                if adp_rank is not None:
                    expected_performance_rank = adp_rank  # Simple 1:1 expectation
                    actual_performance_rank = veterans['avg_points'].rank(ascending=False)[player.name]
                    adp_efficiency = expected_performance_rank - actual_performance_rank  # Positive = outperforming
                else:
                    adp_efficiency = None
                    actual_performance_rank = veterans['avg_points'].rank(ascending=False)[player.name]
                
                # Calculate expected points for veterans using the same model as rookies
                expected_points = None
                if adp_rank is not None and slope is not None and intercept is not None:
                    expected_points = slope * adp_rank + intercept
                    expected_points = max(expected_points, 0)  # Don't allow negative
                
                results.append({
                    'display_name': player['display_name'],
                    'team': player.get('Team', 'N/A'),
                    'player_type': 'Veteran',
                    'games_played': int(player['games_played']),
                    'avg_points': round(player['avg_points'], 2),
                    'adp': round(adp_rank, 2) if adp_rank is not None else None,
                    'z_score_mean': round(z_score_mean, 2),
                    'z_score_median': round(z_score_median, 2),
                    'z_score_delta': round(z_score_delta, 2),
                    'adp_efficiency': round(adp_efficiency, 2) if adp_efficiency is not None else None,
                    'total_points': round(player['total_points'], 2),
                    'performance_rank': int(actual_performance_rank),
                    'adp_rank': int(adp_rank) if adp_rank is not None else None,
                    'expected_points': round(expected_points, 2) if expected_points is not None else None
                })
        
        # Process rookies with estimated performance based on ADP
        if len(rookies) > 0 and slope is not None and intercept is not None:
            for _, rookie in rookies.iterrows():
                adp_value = rookie.get('adp')
                if pd.notna(adp_value):
                    # Estimate expected points based on ADP using the same model as veterans
                    expected_points = slope * adp_value + intercept
                    expected_points = max(expected_points, 0)  # Don't allow negative
                    
                    # Try to get team from multiple sources
                    team = rookie.get('Team')
                    if pd.isna(team) or team is None:
                        team = rookie.get('team', 'N/A')
                    
                    results.append({
                        'display_name': rookie['display_name'],
                        'team': team,
                        'player_type': 'Rookie',
                        'games_played': 0,
                        'avg_points': None,
                        'adp': round(adp_value, 2),
                        'z_score_mean': None,
                        'z_score_median': None,
                        'z_score_delta': None,
                        'adp_efficiency': None,
                        'total_points': None,
                        'performance_rank': None,
                        'adp_rank': int(adp_value),
                        'expected_points': round(expected_points, 2)
                    })
        
        # Convert to DataFrame and sort
        if results:
            df = pd.DataFrame(results)
            # Sort veterans by Mean Z-Score (descending), rookies by ADP (ascending)
            veterans_df = df[df['player_type'] == 'Veteran'].sort_values('z_score_mean', ascending=False)
            rookies_df = df[df['player_type'] == 'Rookie'].sort_values('adp', ascending=True)
            df_separated = pd.concat([veterans_df, rookies_df], ignore_index=True)
            
            # Also create a combined version sorted by ADP for the combined rankings table
            df_combined = df.copy()
            # For combined sorting, handle missing ADP values
            df_combined['adp_for_sort'] = df_combined['adp'].fillna(999)  # Put players without ADP at end
            df_combined = df_combined.sort_values('adp_for_sort', ascending=True)
            df_combined = df_combined.drop('adp_for_sort', axis=1)
            
            # Return as a dictionary with both versions
            return {
                'separated': df_separated,
                'combined': df_combined,
                'veterans': veterans_df,
                'rookies': rookies_df
            }
        else:
            return pd.DataFrame()
    
    def get_qb_zscore_analysis(self):
        """Get Z-Score analysis for QBs with 5+ games played"""
        return self.get_position_zscore_analysis('QB')
    
    def get_rb_zscore_analysis(self):
        """Get Z-Score analysis for RBs with 5+ games played"""
        return self.get_position_zscore_analysis('RB')
    
    def get_wr_zscore_analysis(self):
        """Get Z-Score analysis for WRs with 5+ games played"""
        return self.get_position_zscore_analysis('WR')
    
    def get_te_zscore_analysis(self):
        """Get Z-Score analysis for TEs with 5+ games played"""
        return self.get_position_zscore_analysis('TE')
    
    def get_team_analysis_data(self):
        """
        Get data formatted for team analysis.
        
        Returns:
            DataFrame with team-level aggregation capability
        """
        if self.merged_data is None:
            print("Error: No merged data available. Run merge_data() first.")
            return pd.DataFrame()
            
        # Return a copy of merged data for team analysis
        team_data = self.merged_data.copy()
        
        # Ensure we have the necessary columns for team analysis
        required_cols = ['display_name', 'Team', 'position', 'adp', 'expected_points']
        missing_cols = [col for col in required_cols if col not in team_data.columns]
        
        if missing_cols:
            print(f"Warning: Missing columns for team analysis: {missing_cols}")
            
        return team_data

if __name__ == "__main__":
    # Test the data processor
    processor = FantasyDataProcessor()
    processor.load_performance_data()
    processor.load_adp_data()
    processor.load_rookie_data()
    processor.load_handcuff_data()
    processor.merge_data()
    processor.calculate_value_metrics()
    
    print("\nPosition Summary:")
    summary = processor.get_position_summary()
    for pos, stats in summary.items():
        print(f"{pos}: {stats}")
    
    print("\nTop Round 1 Recommendations:")
    recommendations = processor.get_draft_recommendations(round_num=1)
    if recommendations is not None:
        print(recommendations.to_string(index=False))
    
    print("\nOverall Rankings (Top 10):")
    rankings = processor.get_overall_rankings(top_n=10)
    if rankings is not None and len(rankings) > 0:
        print(rankings[['overall_rank', 'display_name', 'position', 'total_points', 'games_played', 'avg_points', 'games_30_plus']].to_string(index=False))