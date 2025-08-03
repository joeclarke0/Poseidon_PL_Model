#!/usr/bin/env python3
"""
Script to run weekly predictions
"""

import sys
import os
import argparse
import logging
import pandas as pd
from datetime import datetime

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from prediction.prediction_engine import PredictionEngine

def main():
    parser = argparse.ArgumentParser(description='Run Premier League Predictions')
    parser.add_argument('--days-ahead', type=int, default=7,
                       help='Number of days ahead to predict')
    parser.add_argument('--config', default='config/settings.yaml',
                       help='Path to configuration file')
    parser.add_argument('--output-dir', default='results',
                       help='Output directory for predictions')
    
    args = parser.parse_args()
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(f'logs/predictions_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
            logging.StreamHandler()
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info("Starting Premier League Predictions")
    
    try:
        # Initialize prediction engine
        engine = PredictionEngine(args.config)
        
        # Make predictions
        results = engine.predict_week(days_ahead=args.days_ahead)
        
        if not results['predictions'].empty:
            logger.info("Predictions completed successfully")
            logger.info(f"Total matches predicted: {len(results['predictions'])}")
            logger.info(f"Average confidence: {results['summary'].get('avg_confidence', 0):.3f}")
            
            # Print predictions
            print("\n" + "="*50)
            print("PREMIER LEAGUE PREDICTIONS")
            print("="*50)
            
            for _, row in results['predictions'].iterrows():
                match_date = pd.to_datetime(row['utcDate']).strftime('%Y-%m-%d %H:%M')
                print(f"{match_date} | {row['home_team']} vs {row['away_team']}")
                print(f"  Prediction: {row['predicted_outcome']} (Confidence: {row['confidence']:.3f})")
                print()
            
            print("="*50)
            print(f"Summary: {results['summary'].get('home_wins', 0)} Home Wins, "
                  f"{results['summary'].get('draws', 0)} Draws, "
                  f"{results['summary'].get('away_wins', 0)} Away Wins")
            print("="*50)
            
        else:
            logger.warning("No predictions made - no upcoming matches found")
            print("No upcoming matches found for prediction")
        
    except Exception as e:
        logger.error(f"Prediction failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main() 