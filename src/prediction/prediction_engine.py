"""
Prediction Engine for Premier League Matches
Makes predictions for upcoming matches with confidence scores
"""

import pandas as pd
import numpy as np
import os
import logging
import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import yaml

# Import our modules
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_collection.premier_league_scraper import PremierLeagueScraper
from feature_engineering.feature_creator import FeatureCreator
from models.ensemble_model import PremierLeagueEnsemble

class PredictionEngine:
    def __init__(self, config_path: str = "config/settings.yaml"):
        self.logger = logging.getLogger(__name__)
        self.config = self._load_config(config_path)
        
        # Initialize components
        self.scraper = PremierLeagueScraper()
        self.feature_creator = FeatureCreator()
        self.ensemble = PremierLeagueEnsemble()
        
        # Load trained models
        self._load_models()
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    def _load_config(self, config_path: str) -> Dict:
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r') as file:
                config = yaml.safe_load(file)
            return config
        except Exception as e:
            self.logger.error(f"Error loading config: {str(e)}")
            return {}
    
    def _load_models(self):
        """Load trained models"""
        models_dir = self.config.get('paths', {}).get('models', 'data/models')
        
        if os.path.exists(models_dir):
            self.ensemble.load_models(models_dir)
            self.logger.info("Models loaded successfully")
        else:
            self.logger.warning("No trained models found. Please run training first.")
    
    def get_upcoming_matches(self, days_ahead: int = 7) -> pd.DataFrame:
        """Get upcoming matches for prediction"""
        self.logger.info(f"Getting upcoming matches for next {days_ahead} days")
        
        # Get current season data
        current_data = self.scraper.get_current_season_data()
        matches_df = current_data['matches']
        
        if matches_df.empty:
            self.logger.warning("No match data available")
            return pd.DataFrame()
        
        # Filter for upcoming matches
        current_date = datetime.now()
        future_date = current_date + timedelta(days=days_ahead)
        
        # Convert date column
        matches_df['utcDate'] = pd.to_datetime(matches_df['utcDate'])
        
        # Filter matches without results (future matches)
        upcoming_matches = matches_df[
            (matches_df['home_score'].isna()) & 
            (matches_df['away_score'].isna()) &
            (matches_df['utcDate'] >= current_date) &
            (matches_df['utcDate'] <= future_date)
        ].copy()
        
        self.logger.info(f"Found {len(upcoming_matches)} upcoming matches")
        return upcoming_matches
    
    def prepare_prediction_features(self, upcoming_matches: pd.DataFrame) -> pd.DataFrame:
        """Prepare features for prediction"""
        self.logger.info("Preparing features for prediction")
        
        # Load historical data for feature creation
        data_dir = self.config.get('paths', {}).get('data_raw', 'data/raw')
        
        historical_matches_path = os.path.join(data_dir, 'historical_matches.csv')
        current_matches_path = os.path.join(data_dir, 'current_matches.csv')
        
        historical_matches = pd.DataFrame()
        current_matches = pd.DataFrame()
        
        if os.path.exists(historical_matches_path):
            historical_matches = pd.read_csv(historical_matches_path)
        
        if os.path.exists(current_matches_path):
            current_matches = pd.read_csv(current_matches_path)
        
        # Combine historical and current matches
        all_matches = []
        if not historical_matches.empty:
            all_matches.append(historical_matches)
        if not current_matches.empty:
            all_matches.append(current_matches)
        
        if not all_matches:
            raise ValueError("No historical match data available")
        
        historical_data = pd.concat(all_matches, ignore_index=True)
        
        # Create features for upcoming matches
        prediction_features = self.feature_creator.create_prediction_features(
            historical_data, upcoming_matches
        )
        
        return prediction_features
    
    def make_predictions(self, prediction_features: pd.DataFrame) -> pd.DataFrame:
        """Make predictions for upcoming matches"""
        self.logger.info("Making predictions")
        
        if prediction_features.empty:
            self.logger.warning("No features available for prediction")
            return pd.DataFrame()
        
        # Get feature columns
        feature_columns = prediction_features.select_dtypes(include=[np.number]).columns
        feature_columns = [col for col in feature_columns if col != 'target']
        
        if not feature_columns:
            self.logger.error("No feature columns found")
            return pd.DataFrame()
        
        # Prepare features
        X = prediction_features[feature_columns].fillna(0)
        
        # Make predictions
        predictions, confidence = self.ensemble.predict(X)
        
        # Create results DataFrame
        results = prediction_features[['home_team', 'away_team', 'utcDate']].copy()
        results['predicted_result'] = predictions
        results['confidence'] = confidence
        
        # Map predictions to readable results
        result_mapping = {0: 'Home Win', 1: 'Draw', 2: 'Away Win'}
        results['predicted_outcome'] = results['predicted_result'].map(result_mapping)
        
        # Add individual model predictions
        for name, model in self.ensemble.models.items():
            if name == 'logistic_regression':
                X_scaled = self.ensemble.scalers[name].transform(X)
                model_pred = model.predict(X_scaled)
                model_probs = model.predict_proba(X_scaled)
            else:
                model_pred = model.predict(X)
                model_probs = model.predict_proba(X)
            
            results[f'{name}_prediction'] = model_pred
            results[f'{name}_confidence'] = np.max(model_probs, axis=1)
        
        return results
    
    def get_prediction_summary(self, predictions: pd.DataFrame) -> Dict:
        """Get summary of predictions"""
        if predictions.empty:
            return {}
        
        summary = {
            'total_matches': len(predictions),
            'home_wins': len(predictions[predictions['predicted_result'] == 0]),
            'draws': len(predictions[predictions['predicted_result'] == 1]),
            'away_wins': len(predictions[predictions['predicted_result'] == 2]),
            'avg_confidence': predictions['confidence'].mean(),
            'high_confidence_matches': len(predictions[predictions['confidence'] > 0.7])
        }
        
        # Add team-specific predictions
        team_predictions = {}
        for _, row in predictions.iterrows():
            home_team = row['home_team']
            away_team = row['away_team']
            outcome = row['predicted_outcome']
            
            if home_team not in team_predictions:
                team_predictions[home_team] = {'home': 0, 'away': 0, 'draws': 0}
            if away_team not in team_predictions:
                team_predictions[away_team] = {'home': 0, 'away': 0, 'draws': 0}
            
            if outcome == 'Home Win':
                team_predictions[home_team]['home'] += 1
            elif outcome == 'Away Win':
                team_predictions[away_team]['away'] += 1
            else:  # Draw
                team_predictions[home_team]['draws'] += 1
                team_predictions[away_team]['draws'] += 1
        
        summary['team_predictions'] = team_predictions
        
        return summary
    
    def save_predictions(self, predictions: pd.DataFrame, output_dir: str = "results"):
        """Save predictions to file organized by game week"""
        os.makedirs(output_dir, exist_ok=True)
        
        # Determine game week based on match dates
        if not predictions.empty and 'utcDate' in predictions.columns:
            # Get the earliest match date to determine game week
            earliest_date = pd.to_datetime(predictions['utcDate'].min())
            
            # Calculate game week (simplified - you might want to adjust this logic)
            # Assuming Premier League starts around August and runs for ~38 weeks
            season_start = datetime(2025, 8, 1)  # Approximate start
            days_since_start = (earliest_date - season_start).days
            game_week = max(1, min(38, (days_since_start // 7) + 1))
        else:
            # Fallback to current week if no date info
            current_week = datetime.now().isocalendar()[1]
            game_week = max(1, min(38, current_week - 30))  # Approximate mapping
        
        # Create game week directory
        gameweek_dir = os.path.join(output_dir, f"gameweek_{game_week}")
        os.makedirs(gameweek_dir, exist_ok=True)
        
        # Save detailed predictions
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        predictions_path = os.path.join(gameweek_dir, f"predictions_{timestamp}.csv")
        predictions.to_csv(predictions_path, index=False)
        
        # Save summary
        summary = self.get_prediction_summary(predictions)
        summary_path = os.path.join(gameweek_dir, f"prediction_summary_{timestamp}.json")
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)
        
        self.logger.info(f"Predictions saved to {predictions_path}")
        self.logger.info(f"Summary saved to {summary_path}")
        self.logger.info(f"Game Week: {game_week}")
        
        return predictions_path, summary_path
    
    def predict_week(self, days_ahead: int = 7) -> Dict:
        """Make predictions for the upcoming week"""
        self.logger.info(f"Making predictions for next {days_ahead} days")
        
        try:
            # Get upcoming matches
            upcoming_matches = self.get_upcoming_matches(days_ahead)
            
            if upcoming_matches.empty:
                self.logger.warning("No upcoming matches found")
                return {'predictions': pd.DataFrame(), 'summary': {}}
            
            # Prepare features
            prediction_features = self.prepare_prediction_features(upcoming_matches)
            
            # Make predictions
            predictions = self.make_predictions(prediction_features)
            
            # Get summary
            summary = self.get_prediction_summary(predictions)
            
            # Save predictions
            predictions_path, summary_path = self.save_predictions(predictions)
            
            self.logger.info("Weekly predictions completed")
            
            return {
                'predictions': predictions,
                'summary': summary,
                'predictions_path': predictions_path,
                'summary_path': summary_path
            }
            
        except Exception as e:
            self.logger.error(f"Error making predictions: {str(e)}")
            raise
    
    def get_model_performance(self) -> Dict:
        """Get current model performance"""
        if hasattr(self.ensemble, 'model_performance'):
            return self.ensemble.model_performance
        else:
            return {}
    
    def validate_predictions(self, predictions: pd.DataFrame, actual_results: pd.DataFrame) -> Dict:
        """Validate predictions against actual results"""
        self.logger.info("Validating predictions")
        
        # Merge predictions with actual results
        validation_data = predictions.merge(
            actual_results[['home_team', 'away_team', 'utcDate', 'result']],
            on=['home_team', 'away_team', 'utcDate'],
            how='inner'
        )
        
        if validation_data.empty:
            self.logger.warning("No validation data available")
            return {}
        
        # Calculate accuracy
        correct_predictions = (validation_data['predicted_result'] == 
                             validation_data['result'].map({'H': 0, 'D': 1, 'A': 2}))
        
        accuracy = correct_predictions.mean()
        
        # Calculate confidence correlation
        confidence_correlation = validation_data['confidence'].corr(correct_predictions.astype(float))
        
        # Per-outcome accuracy
        home_accuracy = validation_data[validation_data['result'] == 'H']['predicted_result'].eq(0).mean()
        draw_accuracy = validation_data[validation_data['result'] == 'D']['predicted_result'].eq(1).mean()
        away_accuracy = validation_data[validation_data['result'] == 'A']['predicted_result'].eq(2).mean()
        
        validation_results = {
            'overall_accuracy': accuracy,
            'confidence_correlation': confidence_correlation,
            'home_win_accuracy': home_accuracy,
            'draw_accuracy': draw_accuracy,
            'away_win_accuracy': away_accuracy,
            'total_matches_validated': len(validation_data)
        }
        
        self.logger.info(f"Validation accuracy: {accuracy:.4f}")
        
        return validation_results

if __name__ == "__main__":
    # Example usage
    engine = PredictionEngine()
    
    # Make weekly predictions
    results = engine.predict_week(days_ahead=7)
    
    print("Weekly Predictions:")
    if not results['predictions'].empty:
        print(results['predictions'][['home_team', 'away_team', 'predicted_outcome', 'confidence']])
        print(f"\nSummary: {results['summary']}")
    else:
        print("No predictions made") 