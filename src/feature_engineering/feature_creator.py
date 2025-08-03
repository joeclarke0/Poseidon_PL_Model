"""
Feature Engineering for Premier League Prediction
Creates advanced features from raw match and team data
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import logging
from datetime import datetime, timedelta
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

class FeatureCreator:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.team_stats_cache = {}
        
    def create_all_features(self, matches_df: pd.DataFrame, standings_df: pd.DataFrame = None) -> pd.DataFrame:
        """Create all features for prediction"""
        self.logger.info("Creating features for Premier League prediction")
        
        # Make a copy to avoid modifying original data
        df = matches_df.copy()
        
        # Basic features
        df = self._create_basic_features(df)
        
        # Team form features
        df = self._create_team_form_features(df)
        
        # Head-to-head features
        df = self._create_head_to_head_features(df)
        
        # Home/Away performance features
        df = self._create_home_away_features(df)
        
        # Goal scoring features
        df = self._create_goal_features(df)
        
        # Seasonal performance features
        if standings_df is not None:
            df = self._create_seasonal_features(df, standings_df)
        
        # Advanced features
        df = self._create_advanced_features(df)
        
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
            # Home team form
            df[f'home_form_{window}'] = df.groupby('home_team').apply(
                lambda x: x['result'].rolling(window, min_periods=1).apply(
                    lambda y: (y == 'H').sum() / len(y) if len(y) > 0 else 0.5
                )
            ).reset_index(level=0, drop=True)
            
            # Away team form
            df[f'away_form_{window}'] = df.groupby('away_team').apply(
                lambda x: x['result'].rolling(window, min_periods=1).apply(
                    lambda y: (y == 'A').sum() / len(y) if len(y) > 0 else 0.5
                )
            ).reset_index(level=0, drop=True)
            
            # Goals scored/conceded
            df[f'home_goals_scored_{window}'] = df.groupby('home_team')['home_score'].rolling(
                window, min_periods=1).mean().reset_index(level=0, drop=True)
            df[f'home_goals_conceded_{window}'] = df.groupby('home_team')['away_score'].rolling(
                window, min_periods=1).mean().reset_index(level=0, drop=True)
            df[f'away_goals_scored_{window}'] = df.groupby('away_team')['away_score'].rolling(
                window, min_periods=1).mean().reset_index(level=0, drop=True)
            df[f'away_goals_conceded_{window}'] = df.groupby('away_team')['home_score'].rolling(
                window, min_periods=1).mean().reset_index(level=0, drop=True)
        
        return df
    
    def _create_head_to_head_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create head-to-head features"""
        # Create team pair identifier
        df['team_pair'] = df.apply(
            lambda x: tuple(sorted([x['home_team'], x['away_team']]), axis=1
        )
        
        # Head-to-head form
        df['h2h_home_wins'] = df.groupby('team_pair').apply(
            lambda x: x['result'].rolling(10, min_periods=1).apply(
                lambda y: (y == 'H').sum() / len(y) if len(y) > 0 else 0.5
            )
        ).reset_index(level=0, drop=True)
        
        df['h2h_away_wins'] = df.groupby('team_pair').apply(
            lambda x: x['result'].rolling(10, min_periods=1).apply(
                lambda y: (y == 'A').sum() / len(y) if len(y) > 0 else 0.5
            )
        ).reset_index(level=0, drop=True)
        
        # Head-to-head goals
        df['h2h_avg_goals'] = df.groupby('team_pair').apply(
            lambda x: (x['home_score'] + x['away_score']).rolling(10, min_periods=1).mean()
        ).reset_index(level=0, drop=True)
        
        return df
    
    def _create_home_away_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create home/away specific features"""
        # Home team home performance
        df['home_team_home_form'] = df.groupby('home_team').apply(
            lambda x: x['result'].rolling(10, min_periods=1).apply(
                lambda y: (y == 'H').sum() / len(y) if len(y) > 0 else 0.5
            )
        ).reset_index(level=0, drop=True)
        
        # Away team away performance
        df['away_team_away_form'] = df.groupby('away_team').apply(
            lambda x: x['result'].rolling(10, min_periods=1).apply(
                lambda y: (y == 'A').sum() / len(y) if len(y) > 0 else 0.5
            )
        ).reset_index(level=0, drop=True)
        
        # Home advantage
        df['home_advantage'] = df['home_team_home_form'] - df['away_team_away_form']
        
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
    
    def _create_seasonal_features(self, df: pd.DataFrame, standings_df: pd.DataFrame) -> pd.DataFrame:
        """Create features based on seasonal standings"""
        # Merge standings data
        standings_wide = standings_df.pivot(index='season', columns='team_name', values='position')
        
        # Add position features for each match
        for idx, row in df.iterrows():
            season = row['season']
            home_team = row['home_team']
            away_team = row['away_team']
            
            # Get positions (lower is better)
            home_pos = standings_wide.loc[season, home_team] if home_team in standings_wide.columns else 10
            away_pos = standings_wide.loc[season, away_team] if away_team in standings_wide.columns else 10
            
            df.loc[idx, 'home_position'] = home_pos
            df.loc[idx, 'away_position'] = away_pos
            df.loc[idx, 'position_difference'] = home_pos - away_pos
        
        return df
    
    def _create_advanced_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create advanced features"""
        # Momentum features
        df['home_momentum'] = df.groupby('home_team')['result'].rolling(3).apply(
            lambda x: 1 if x.iloc[-1] == 'H' else (-1 if x.iloc[-1] == 'A' else 0)
        ).reset_index(level=0, drop=True)
        
        df['away_momentum'] = df.groupby('away_team')['result'].rolling(3).apply(
            lambda x: 1 if x.iloc[-1] == 'A' else (-1 if x.iloc[-1] == 'H' else 0)
        ).reset_index(level=0, drop=True)
        
        # Fatigue factor (matches in short time)
        df['home_days_since_last'] = df.groupby('home_team')['utcDate'].diff().dt.days
        df['away_days_since_last'] = df.groupby('away_team')['utcDate'].diff().dt.days
        
        # Fatigue score (lower days = higher fatigue)
        df['home_fatigue'] = 1 / (df['home_days_since_last'] + 1)
        df['away_fatigue'] = 1 / (df['away_days_since_last'] + 1)
        
        # Season progress
        df['season_progress'] = df.groupby('season')['utcDate'].rank(pct=True)
        
        # Weekend vs weekday
        df['is_weekend'] = df['day_of_week'].isin([5, 6]).astype(int)
        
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
        columns_to_drop = ['utcDate', 'date', 'result', 'team_pair']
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
    
    def get_feature_importance_ranking(self, df: pd.DataFrame) -> pd.DataFrame:
        """Get feature importance ranking"""
        # Get numeric features
        numeric_features = df.select_dtypes(include=[np.number]).columns
        numeric_features = [col for col in numeric_features if col != 'target']
        
        # Calculate correlation with target
        correlations = []
        for feature in numeric_features:
            corr = df[feature].corr(df['target'])
            correlations.append({
                'feature': feature,
                'correlation': abs(corr),
                'correlation_raw': corr
            })
        
        # Sort by absolute correlation
        feature_importance = pd.DataFrame(correlations)
        feature_importance = feature_importance.sort_values('correlation', ascending=False)
        
        return feature_importance

if __name__ == "__main__":
    # Example usage
    feature_creator = FeatureCreator()
    
    # Load data
    matches_df = pd.read_csv("data/raw/historical_matches.csv")
    standings_df = pd.read_csv("data/raw/historical_standings.csv")
    
    # Create features
    features_df = feature_creator.create_all_features(matches_df, standings_df)
    
    # Save features
    features_df.to_csv("data/processed/features.csv", index=False)
    
    # Get feature importance
    importance_df = feature_creator.get_feature_importance_ranking(features_df)
    print("Top 10 most important features:")
    print(importance_df.head(10)) 