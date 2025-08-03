#!/usr/bin/env python3
"""
Script to run the complete training pipeline
"""

import sys
import os
import argparse
import logging
from datetime import datetime

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from training.train_model import TrainingPipeline

def main():
    parser = argparse.ArgumentParser(description='Run Premier League Model Training')
    parser.add_argument('--force-update', action='store_true', 
                       help='Force update of historical data')
    parser.add_argument('--config', default='config/settings.yaml',
                       help='Path to configuration file')
    parser.add_argument('--weekly', action='store_true',
                       help='Run weekly retraining instead of full pipeline')
    
    args = parser.parse_args()
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(f'logs/training_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
            logging.StreamHandler()
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info("Starting Premier League Model Training")
    
    try:
        # Initialize pipeline
        pipeline = TrainingPipeline(args.config)
        
        if args.weekly:
            logger.info("Running weekly retraining")
            results = pipeline.retrain_weekly()
        else:
            logger.info("Running full training pipeline")
            results = pipeline.run_full_pipeline(force_data_update=args.force_update)
        
        logger.info("Training completed successfully")
        logger.info(f"Features created: {results.get('feature_count', 0)}")
        logger.info(f"Samples processed: {results.get('sample_count', 0)}")
        
        if 'evaluation_results' in results:
            logger.info("Model Performance:")
            logger.info(results['evaluation_results']['performance_summary'])
        
    except Exception as e:
        logger.error(f"Training failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main() 