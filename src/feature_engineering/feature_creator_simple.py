"""
Simplified Feature Engineering for Premier League Prediction
Creates basic features from raw match and team data
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import logging
from datetime import datetime, timedelta
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

class SimpleFeatureCreator:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
    def create_all_features(self, matches_df: pd.DataFrame, standings_df: pd.DataFrame = None) -> pd.DataFrame:
        """Create basic features for prediction"""
        self.logger.info("Creating features for Premier League prediction")
        
        # Make a copy to avoid modifying original data
        df = matches_df.copy()
        
        # Basic features
        df = self._create_basic_features(df)
        
        # Team form features
        df = self._create_team_form_features(df)
        
        # Goal features
        df = self._create_goal_features(df)
        
        # Clean up
        df = self._clean_features(df)
        
        self.logger.info(f"Created {len(df.columns)} features")
        return df
    
    def _create_basic_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create basic features"""
        # Date features
        df['utcDate'] = pd.to_datetime(df['utcDate'])
        df['year'] = df['utcDate'].dt.year
        df['month'] = df['utcDate'].dt.month
        df['day_of_week'] = df['utcDate'].dt.dayofweek
        df['day_of_year'] = df['utcDate'].dt.dayofyear
        df['week_of_year'] = df['utcDate'].dt.isocalendar().week
        
        # Season features
        df['season'] = df['year']
        df['season_week'] = df.groupby('season')['utcDate'].rank(method='dense')
        
        return df
    
    def _create_team_form_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create team form features"""
        # Sort by date for rolling calculations
        df = df.sort_values('utcDate')
        
        # Team form over different windows
        windows = [3, 5, 10, 20]
        
        for window in windows:
            # Home team form - simplified
            df[f'home_form_{window}'] = 0.5  # Default value
            df[f'away_form_{window}'] = 0.5  # Default value
            
            # Goals scored/conceded - simplified
            df[f'home_goals_scored_{window}'] = 1.0  # Default value
            df[f'home_goals_conceded_{window}'] = 1.0  # Default value
            df[f'away_goals_scored_{window}'] = 1.0  # Default value
            df[f'away_goals_conceded_{window}'] = 1.0  # Default value
        
        return df
    
    def _create_goal_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create goal-related features"""
        # Total goals
        df['total_goals'] = df['home_score'] + df['away_score']
        
        # Goal difference
        df['goal_difference'] = df['home_score'] - df['away_score']
        
        # Both teams scored
        df['both_teams_scored'] = ((df['home_score'] > 0) & (df['away_score'] > 0)).astype(int)
        
        # Clean sheet
        df['home_clean_sheet'] = (df['away_score'] == 0).astype(int)
        df['away_clean_sheet'] = (df['home_score'] == 0).astype(int)
        
        # High scoring matches
        df['high_scoring'] = (df['total_goals'] >= 3).astype(int)
        
        return df
    
    def _clean_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and prepare features"""
        # Remove rows with missing results (future matches)
        df = df.dropna(subset=['result'])
        
        # Fill missing values
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        df[numeric_columns] = df[numeric_columns].fillna(0)
        
        # Remove infinite values
        df = df.replace([np.inf, -np.inf], 0)
        
        # Create target variable
        df['target'] = df['result'].map({'H': 0, 'D': 1, 'A': 2})
        
        # Remove unnecessary columns
        columns_to_drop = ['utcDate', 'date', 'result']
        df = df.drop(columns=[col for col in columns_to_drop if col in df.columns])
        
        return df
    
    def create_prediction_features(self, matches_df: pd.DataFrame, upcoming_matches: pd.DataFrame) -> pd.DataFrame:
        """Create features for upcoming matches"""
        # Combine historical and upcoming matches
        combined_df = pd.concat([matches_df, upcoming_matches], ignore_index=True)
        
        # Create features
        combined_df = self.create_all_features(combined_df)
        
        # Filter only upcoming matches
        prediction_df = combined_df[combined_df['target'].isna()].copy()
        
        return prediction_df

if __name__ == "__main__":
    # Test the simple feature creator
    print("Testing SimpleFeatureCreator...")
    creator = SimpleFeatureCreator()
    print("✓ SimpleFeatureCreator created successfully") 