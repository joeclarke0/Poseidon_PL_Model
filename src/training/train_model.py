"""
Training Pipeline for Premier League Prediction Model
Handles the complete training workflow from data to trained models
"""

import pandas as pd
import numpy as np
import os
import logging
import json
from datetime import datetime
from typing import Dict, List, Tuple
import yaml

# Import our modules
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_collection.premier_league_scraper import PremierLeagueScraper
from feature_engineering.feature_creator import FeatureCreator
from models.ensemble_model import PremierLeagueEnsemble

class TrainingPipeline:
    def __init__(self, config_path: str = "config/settings.yaml"):
        self.logger = logging.getLogger(__name__)
        self.config = self._load_config(config_path)
        
        # Initialize components
        self.scraper = PremierLeagueScraper()
        self.feature_creator = FeatureCreator()
        self.ensemble = PremierLeagueEnsemble(self.config.get('models', {}))
        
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
    
    def collect_data(self, force_update: bool = False) -> Dict[str, pd.DataFrame]:
        """Collect or update data"""
        self.logger.info("Starting data collection")
        
        data_dir = self.config.get('paths', {}).get('data_raw', 'data/raw')
        os.makedirs(data_dir, exist_ok=True)
        
        # Check if we need to collect historical data
        historical_matches_path = os.path.join(data_dir, 'historical_matches.csv')
        historical_standings_path = os.path.join(data_dir, 'historical_standings.csv')
        
        if force_update or not os.path.exists(historical_matches_path):
            self.logger.info("Collecting historical data")
            seasons = self.config.get('data_collection', {}).get('seasons_to_collect', [2020, 2021, 2022, 2023, 2024])
            self.scraper.collect_historical_data(seasons, data_dir)
        
        # Update current season data
        self.logger.info("Updating current season data")
        self.scraper.update_weekly_data(data_dir)
        
        # Load data
        data = {}
        if os.path.exists(historical_matches_path):
            data['historical_matches'] = pd.read_csv(historical_matches_path)
            self.logger.info(f"Loaded {len(data['historical_matches'])} historical matches")
        
        if os.path.exists(historical_standings_path):
            data['historical_standings'] = pd.read_csv(historical_standings_path)
            self.logger.info(f"Loaded {len(data['historical_standings'])} historical standings")
        
        current_matches_path = os.path.join(data_dir, 'current_matches.csv')
        current_standings_path = os.path.join(data_dir, 'current_standings.csv')
        
        if os.path.exists(current_matches_path):
            data['current_matches'] = pd.read_csv(current_matches_path)
            self.logger.info(f"Loaded {len(data['current_matches'])} current matches")
        
        if os.path.exists(current_standings_path):
            data['current_standings'] = pd.read_csv(current_standings_path)
            self.logger.info(f"Loaded {len(data['current_standings'])} current standings")
        
        return data
    
    def create_features(self, data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """Create features from raw data"""
        self.logger.info("Creating features")
        
        # Combine historical and current data
        all_matches = []
        all_standings = []
        
        if 'historical_matches' in data:
            all_matches.append(data['historical_matches'])
        if 'current_matches' in data:
            all_matches.append(data['current_matches'])
        
        if 'historical_standings' in data:
            all_standings.append(data['historical_standings'])
        if 'current_standings' in data:
            all_standings.append(data['current_standings'])
        
        if not all_matches:
            raise ValueError("No match data available")
        
        matches_df = pd.concat(all_matches, ignore_index=True)
        standings_df = pd.concat(all_standings, ignore_index=True) if all_standings else None
        
        # Create features
        features_df = self.feature_creator.create_all_features(matches_df, standings_df)
        
        # Save features
        processed_dir = self.config.get('paths', {}).get('data_processed', 'data/processed')
        os.makedirs(processed_dir, exist_ok=True)
        
        features_path = os.path.join(processed_dir, 'features.csv')
        features_df.to_csv(features_path, index=False)
        self.logger.info(f"Saved features to {features_path}")
        
        return features_df
    
    def train_models(self, features_df: pd.DataFrame) -> Dict:
        """Train the ensemble models"""
        self.logger.info("Training ensemble models")
        
        # Get training parameters from config
        training_config = self.config.get('training', {})
        test_size = training_config.get('test_size', 0.2)
        random_state = training_config.get('random_state', 42)
        
        # Train models
        self.ensemble.train_models(features_df, test_size=test_size, random_state=random_state)
        
        # Get performance summary
        performance_summary = self.ensemble.get_performance_summary()
        self.logger.info("Training completed")
        self.logger.info(f"Performance summary:\n{performance_summary}")
        
        return {
            'performance_summary': performance_summary,
            'model_performance': self.ensemble.model_performance
        }
    
    def save_models(self):
        """Save trained models"""
        self.logger.info("Saving models")
        
        models_dir = self.config.get('paths', {}).get('models', 'data/models')
        self.ensemble.save_models(models_dir)
        
        # Save training metadata
        metadata = {
            'training_date': datetime.now().isoformat(),
            'config': self.config,
            'feature_count': len(self.ensemble.models.get('xgboost', {}).feature_importances_) if 'xgboost' in self.ensemble.models else 0
        }
        
        metadata_path = os.path.join(models_dir, 'training_metadata.json')
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        self.logger.info(f"Saved training metadata to {metadata_path}")
    
    def evaluate_models(self, features_df: pd.DataFrame) -> Dict:
        """Evaluate model performance"""
        self.logger.info("Evaluating models")
        
        # Get feature importance
        feature_columns = features_df.select_dtypes(include=[np.number]).columns
        feature_columns = [col for col in feature_columns if col != 'target']
        
        feature_importance = self.ensemble.get_feature_importance(feature_columns)
        
        # Save evaluation results
        results_dir = self.config.get('paths', {}).get('results', 'results')
        os.makedirs(results_dir, exist_ok=True)
        
        # Save feature importance
        importance_path = os.path.join(results_dir, 'feature_importance.csv')
        feature_importance.to_csv(importance_path, index=False)
        
        # Save performance summary
        performance_summary = self.ensemble.get_performance_summary()
        performance_path = os.path.join(results_dir, 'model_performance.csv')
        performance_summary.to_csv(performance_path, index=False)
        
        self.logger.info(f"Evaluation results saved to {results_dir}")
        
        return {
            'feature_importance': feature_importance,
            'performance_summary': performance_summary
        }
    
    def run_full_pipeline(self, force_data_update: bool = False) -> Dict:
        """Run the complete training pipeline"""
        self.logger.info("Starting full training pipeline")
        
        try:
            # Step 1: Collect data
            data = self.collect_data(force_update=force_data_update)
            
            # Step 2: Create features
            features_df = self.create_features(data)
            
            # Step 3: Train models
            training_results = self.train_models(features_df)
            
            # Step 4: Save models
            self.save_models()
            
            # Step 5: Evaluate models
            evaluation_results = self.evaluate_models(features_df)
            
            self.logger.info("Training pipeline completed successfully")
            
            return {
                'training_results': training_results,
                'evaluation_results': evaluation_results,
                'feature_count': len(features_df.columns),
                'sample_count': len(features_df)
            }
            
        except Exception as e:
            self.logger.error(f"Error in training pipeline: {str(e)}")
            raise
    
    def retrain_weekly(self):
        """Retrain models with new weekly data"""
        self.logger.info("Starting weekly retraining")
        
        # Collect latest data
        data = self.collect_data(force_update=False)
        
        # Create features with new data
        features_df = self.create_features(data)
        
        # Retrain models
        training_results = self.train_models(features_df)
        
        # Save updated models
        self.save_models()
        
        # Evaluate
        evaluation_results = self.evaluate_models(features_df)
        
        self.logger.info("Weekly retraining completed")
        
        return {
            'training_results': training_results,
            'evaluation_results': evaluation_results
        }

if __name__ == "__main__":
    # Example usage
    pipeline = TrainingPipeline()
    
    # Run full pipeline
    results = pipeline.run_full_pipeline(force_data_update=True)
    
    print("Training Pipeline Results:")
    print(f"Features created: {results['feature_count']}")
    print(f"Samples processed: {results['sample_count']}")
    print("\nModel Performance:")
    print(results['evaluation_results']['performance_summary']) 