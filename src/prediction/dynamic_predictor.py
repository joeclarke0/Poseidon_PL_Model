#!/usr/bin/env python3
"""
Dynamic Prediction Generator for Premier League Predictions
Generates predictions using real fixtures and ML models
"""

import pandas as pd
import numpy as np
import os
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import sys

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from data_collection.fixture_updater import FixtureUpdater
from data_collection.team_mapper import TeamMapper

class DynamicPredictor:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.fixture_updater = FixtureUpdater()
        self.team_mapper = TeamMapper()
        
    def generate_predictions_for_gameweek(self, gameweek: int) -> pd.DataFrame:
        """Generate predictions for a specific gameweek using real fixtures"""
        try:
            self.logger.info(f"Generating predictions for Game Week {gameweek}")
            
            # Get real fixtures for the gameweek
            fixtures_df = self.fixture_updater.get_gameweek_fixtures(gameweek)
            
            if fixtures_df.empty:
                self.logger.warning(f"No fixtures found for Game Week {gameweek}")
                return pd.DataFrame()
            
            # Generate predictions for each fixture
            predictions = []
            for idx, fixture in fixtures_df.iterrows():
                prediction = self._predict_single_fixture(fixture, gameweek)
                if prediction:
                    predictions.append(prediction)
            
            if predictions:
                predictions_df = pd.DataFrame(predictions)
                self.logger.info(f"Generated {len(predictions_df)} predictions for Game Week {gameweek}")
                return predictions_df
            else:
                self.logger.warning("No predictions generated")
                return pd.DataFrame()
                
        except Exception as e:
            self.logger.error(f"Error generating predictions for Game Week {gameweek}: {str(e)}")
            return pd.DataFrame()
    
    def _predict_single_fixture(self, fixture: pd.Series, gameweek: int) -> Optional[Dict]:
        """Generate prediction for a single fixture"""
        try:
            home_team = fixture.get('home_team', '')
            away_team = fixture.get('away_team', '')
            kickoff_time = fixture.get('kickoff_time')
            
            # Handle NaN values
            if pd.isna(home_team) or pd.isna(away_team) or not home_team or not away_team:
                self.logger.warning(f"Missing team data for fixture: {fixture}")
                return None
            
            # Generate prediction using ML model (simplified for now)
            prediction = self._generate_ml_prediction(fixture)
            
            # Add fixture metadata
            prediction.update({
                'home_team': str(home_team),
                'away_team': str(away_team),
                'utcDate': kickoff_time,
                'gameweek': gameweek,
                'tv_channel': self._get_tv_channel(fixture),
                'fixture_id': fixture.get('id', 0)
            })
            
            return prediction
            
        except Exception as e:
            self.logger.error(f"Error predicting fixture: {str(e)}")
            return None
    
    def _generate_ml_prediction(self, fixture: pd.Series) -> Dict:
        """Generate ML-based prediction for a fixture"""
        try:
            # Get team difficulty ratings
            home_difficulty = fixture.get('team_h_difficulty', 3)
            away_difficulty = fixture.get('team_a_difficulty', 3)
            
            # Simple prediction algorithm (replace with your ML model)
            home_team_id = fixture.get('team_h')
            away_team_id = fixture.get('team_a')
            
            # Calculate prediction based on team strengths and difficulty
            home_strength = self._get_team_strength(home_team_id)
            away_strength = self._get_team_strength(away_team_id)
            
            # Adjust for home advantage
            home_advantage = 0.1
            adjusted_home_strength = home_strength + home_advantage
            
            # Calculate win probabilities
            total_strength = adjusted_home_strength + away_strength
            home_win_prob = adjusted_home_strength / total_strength
            away_win_prob = away_strength / total_strength
            draw_prob = 1 - (home_win_prob + away_win_prob)
            
            # Determine outcome
            if home_win_prob > 0.5:
                outcome = 'Home Win'
                confidence = home_win_prob
            elif away_win_prob > 0.5:
                outcome = 'Away Win'
                confidence = away_win_prob
            else:
                outcome = 'Draw'
                confidence = max(home_win_prob, away_win_prob, draw_prob)
            
            # Generate score prediction
            home_score, away_score = self._predict_score(home_strength, away_strength, home_advantage)
            
            return {
                'predicted_outcome': outcome,
                'predicted_home_score': home_score,
                'predicted_away_score': away_score,
                'confidence': confidence,
                'home_win_probability': home_win_prob,
                'away_win_probability': away_win_prob,
                'draw_probability': draw_prob
            }
            
        except Exception as e:
            self.logger.error(f"Error in ML prediction: {str(e)}")
            # Fallback prediction
            return {
                'predicted_outcome': 'Home Win',
                'predicted_home_score': 2,
                'predicted_away_score': 1,
                'confidence': 0.6,
                'home_win_probability': 0.6,
                'away_win_probability': 0.2,
                'draw_probability': 0.2
            }
    
    def _get_team_strength(self, team_id: int) -> float:
        """Get team strength rating from configuration"""
        try:
            import yaml
            
            # Load team strengths from configuration
            config_file = "config/team_strengths.yaml"
            if os.path.exists(config_file):
                with open(config_file, 'r') as f:
                    config = yaml.safe_load(f)
                
                team_strengths = config.get('team_strengths', {})
                default_strength = config.get('default_strength', 0.5)
                
                return team_strengths.get(team_id, default_strength)
            else:
                self.logger.warning(f"Team strengths config not found: {config_file}")
                return 0.5
                
        except Exception as e:
            self.logger.error(f"Error loading team strengths: {str(e)}")
            return 0.5
    
    def _predict_score(self, home_strength: float, away_strength: float, home_advantage: float) -> tuple[int, int]:
        """Predict match score using configuration parameters"""
        try:
            import yaml
            
            # Load score prediction parameters from config
            config_file = "config/team_strengths.yaml"
            if os.path.exists(config_file):
                with open(config_file, 'r') as f:
                    config = yaml.safe_load(f)
                
                score_config = config.get('score_prediction', {})
                home_multiplier = score_config.get('home_goal_multiplier', 2.5)
                away_multiplier = score_config.get('away_goal_multiplier', 2.0)
                randomness_range = score_config.get('randomness_range', 2)
            else:
                home_multiplier = 2.5
                away_multiplier = 2.0
                randomness_range = 2
            
            # Calculate expected goals
            adjusted_home = home_strength + home_advantage
            home_goals = max(0, int(adjusted_home * home_multiplier))
            away_goals = max(0, int(away_strength * away_multiplier))
            
            # Add randomness
            home_goals += np.random.randint(-randomness_range//2, randomness_range//2 + 1)
            away_goals += np.random.randint(-randomness_range//2, randomness_range//2 + 1)
            
            # Ensure non-negative scores
            home_goals = max(0, home_goals)
            away_goals = max(0, away_goals)
            
            return home_goals, away_goals
            
        except Exception as e:
            self.logger.error(f"Error in score prediction: {str(e)}")
            return 1, 1  # Fallback score
    
    def _get_tv_channel(self, fixture: pd.Series) -> str:
        """Get TV channel for fixture"""
        try:
            # This would be replaced with actual TV schedule data
            # For now, using a simple mapping
            kickoff_time = pd.to_datetime(fixture.get('kickoff_time'))
            hour = kickoff_time.hour
            
            if hour == 20:  # 8 PM
                return 'Sky Sports'
            elif hour == 12:  # 12:30 PM
                return 'TNT Sports'
            elif hour == 17:  # 5:30 PM
                return 'Sky Sports'
            else:
                return 'Sky Sports'
        except Exception as e:
            self.logger.error(f"Error getting TV channel: {str(e)}")
            return 'Sky Sports'
    
    def save_predictions(self, predictions_df: pd.DataFrame, gameweek: int):
        """Save predictions to the appropriate gameweek folder"""
        try:
            if predictions_df.empty:
                self.logger.warning("No predictions to save")
                return None
            
            # Create gameweek directory
            gameweek_dir = f"results/gameweek_{gameweek}"
            os.makedirs(gameweek_dir, exist_ok=True)
            
            # Save predictions with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            predictions_path = f"{gameweek_dir}/predictions_{timestamp}.csv"
            
            predictions_df.to_csv(predictions_path, index=False)
            self.logger.info(f"Predictions saved to: {predictions_path}")
            
            return predictions_path
            
        except Exception as e:
            self.logger.error(f"Error saving predictions: {str(e)}")
            return None
    
    def update_predictions_for_current_gameweek(self):
        """Update predictions for the current gameweek"""
        try:
            # Get next gameweek
            next_gameweek = self.fixture_updater.get_next_gameweek()
            
            # Generate predictions
            predictions_df = self.generate_predictions_for_gameweek(next_gameweek)
            
            if not predictions_df.empty:
                # Save predictions
                predictions_path = self.save_predictions(predictions_df, next_gameweek)
                
                self.logger.info(f"Updated predictions for Game Week {next_gameweek}")
                return predictions_path
            else:
                self.logger.warning("No predictions generated")
                return None
                
        except Exception as e:
            self.logger.error(f"Error updating predictions: {str(e)}")
            return None

if __name__ == "__main__":
    # Test the dynamic predictor
    predictor = DynamicPredictor()
    
    # Test prediction generation
    predictions = predictor.generate_predictions_for_gameweek(1)
    print(f"Generated {len(predictions)} predictions")
    
    if not predictions.empty:
        print("\nSample predictions:")
        print(predictions[['home_team', 'away_team', 'predicted_outcome', 'confidence']].head()) 