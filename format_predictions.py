#!/usr/bin/env python3
"""
Prediction Formatting Module for Premier League Predictions
Creates formatted text files for each game week with professional styling
"""

import pandas as pd
import os
from datetime import datetime
from typing import Optional

def format_predictions_for_competition(csv_path: str) -> str:
    """Format predictions into competition-ready text file"""
    try:
        # Read the CSV file
        df = pd.read_csv(csv_path)
        
        # Extract gameweek from filename or data
        gameweek = df['gameweek'].iloc[0] if 'gameweek' in df.columns else 1
        
        # Create formatted output
        output_file = f"results/gameweek_{gameweek}/WEEKLY_REPORT_GAMEWEEK{gameweek}.txt"
        
        # Ensure directory exists
        os.makedirs(f"results/gameweek_{gameweek}", exist_ok=True)
        
        with open(output_file, 'w') as f:
            f.write("="*80 + "\n")
            f.write(f"🏆 PREMIER LEAGUE 2025/2026 - GAME WEEK {gameweek} REPORT\n")
            f.write("="*80 + "\n\n")
            
            f.write(f"📅 Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"📊 Game Week: {gameweek}\n")
            f.write(f"⚽ Total Matches: {len(df)}\n\n")
            
            # Process each match
            for idx, row in df.iterrows():
                match_date = pd.to_datetime(row['utcDate']).strftime('%A, %B %d, %Y at %H:%M')
                tv_channel = row.get('tv_channel', 'TBD')
                
                f.write(f"📅 {match_date}\n")
                f.write(f"📺 {tv_channel}\n")
                f.write(f"🏟️  {row['home_team']} vs {row['away_team']}\n")
                f.write(f"🎯 Prediction: {row['predicted_outcome']}\n")
                f.write(f"⚽ Score: {row['predicted_home_score']}-{row['predicted_away_score']}\n")
                f.write(f"📊 Confidence: {row['confidence']:.1%}\n")
                f.write("\n")
            
            # Summary statistics
            home_wins = len(df[df['predicted_outcome'] == 'Home Win'])
            away_wins = len(df[df['predicted_outcome'] == 'Away Win'])
            draws = len(df[df['predicted_outcome'] == 'Draw'])
            avg_confidence = df['confidence'].mean()
            
            f.write("="*80 + "\n")
            f.write("📊 SUMMARY STATISTICS\n")
            f.write("="*80 + "\n")
            f.write(f"🏠 Home Wins: {home_wins} ({home_wins/len(df):.1%})\n")
            f.write(f"✈️  Away Wins: {away_wins} ({away_wins/len(df):.1%})\n")
            f.write(f"🤝 Draws: {draws} ({draws/len(df):.1%})\n")
            f.write(f"📈 Average Confidence: {avg_confidence:.1%}\n")
            f.write("="*80 + "\n")
            f.write("🏆 Competition Ready Predictions\n")
            f.write("="*80 + "\n")
        
        return output_file
        
    except Exception as e:
        print(f"Error formatting predictions: {str(e)}")
        return None

def create_quick_reference_sheet(csv_path: str) -> str:
    """Create a quick reference sheet for easy reading"""
    try:
        df = pd.read_csv(csv_path)
        gameweek = df['gameweek'].iloc[0] if 'gameweek' in df.columns else 1
        
        output_file = f"results/gameweek_{gameweek}/QUICK_REFERENCE_GAMEWEEK{gameweek}.txt"
        
        os.makedirs(f"results/gameweek_{gameweek}", exist_ok=True)
        
        with open(output_file, 'w') as f:
            f.write(f"⚽ GAME WEEK {gameweek} - QUICK REFERENCE\n")
            f.write("="*50 + "\n\n")
            
            for idx, row in df.iterrows():
                match_date = pd.to_datetime(row['utcDate']).strftime('%a %d/%m %H:%M')
                f.write(f"{match_date} | {row['home_team']} vs {row['away_team']}\n")
                f.write(f"  {row['predicted_outcome']} ({row['predicted_home_score']}-{row['predicted_away_score']}) | {row['confidence']:.1%}\n\n")
        
        return output_file
        
    except Exception as e:
        print(f"Error creating quick reference: {str(e)}")
        return None

def create_weekly_report(csv_path: str) -> str:
    """Create a comprehensive weekly report"""
    try:
        df = pd.read_csv(csv_path)
        gameweek = df['gameweek'].iloc[0] if 'gameweek' in df.columns else 1
        
        output_file = f"results/gameweek_{gameweek}/COMPREHENSIVE_REPORT_GAMEWEEK{gameweek}.txt"
        
        os.makedirs(f"results/gameweek_{gameweek}", exist_ok=True)
        
        with open(output_file, 'w') as f:
            f.write("="*80 + "\n")
            f.write(f"🏆 PREMIER LEAGUE 2025/2026 - GAME WEEK {gameweek} COMPREHENSIVE REPORT\n")
            f.write("="*80 + "\n\n")
            
            f.write(f"📅 Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"📊 Game Week: {gameweek}\n")
            f.write(f"⚽ Total Matches: {len(df)}\n\n")
            
            # Match-by-match analysis
            f.write("🎯 MATCH-BY-MATCH ANALYSIS\n")
            f.write("-" * 50 + "\n\n")
            
            for idx, row in df.iterrows():
                match_date = pd.to_datetime(row['utcDate']).strftime('%A, %B %d, %Y at %H:%M')
                tv_channel = row.get('tv_channel', 'TBD')
                
                f.write(f"Match {idx + 1}:\n")
                f.write(f"📅 {match_date}\n")
                f.write(f"📺 {tv_channel}\n")
                f.write(f"🏟️  {row['home_team']} vs {row['away_team']}\n")
                f.write(f"🎯 Prediction: {row['predicted_outcome']}\n")
                f.write(f"⚽ Expected Score: {row['predicted_home_score']}-{row['predicted_away_score']}\n")
                f.write(f"📊 Confidence: {row['confidence']:.1%}\n")
                
                # Add probability breakdown if available
                if 'home_win_probability' in row and 'away_win_probability' in row and 'draw_probability' in row:
                    f.write(f"📈 Probabilities: H:{row['home_win_probability']:.1%} | D:{row['draw_probability']:.1%} | A:{row['away_win_probability']:.1%}\n")
                
                f.write("\n")
            
            # Statistical summary
            f.write("📊 STATISTICAL SUMMARY\n")
            f.write("-" * 50 + "\n")
            
            home_wins = len(df[df['predicted_outcome'] == 'Home Win'])
            away_wins = len(df[df['predicted_outcome'] == 'Away Win'])
            draws = len(df[df['predicted_outcome'] == 'Draw'])
            avg_confidence = df['confidence'].mean()
            
            f.write(f"🏠 Home Wins: {home_wins} ({home_wins/len(df):.1%})\n")
            f.write(f"✈️  Away Wins: {away_wins} ({away_wins/len(df):.1%})\n")
            f.write(f"🤝 Draws: {draws} ({draws/len(df):.1%})\n")
            f.write(f"📈 Average Confidence: {avg_confidence:.1%}\n")
            f.write(f"🎯 Highest Confidence: {df['confidence'].max():.1%}\n")
            f.write(f"📉 Lowest Confidence: {df['confidence'].min():.1%}\n\n")
            
            # Key highlights
            f.write("🎯 KEY HIGHLIGHTS\n")
            f.write("-" * 50 + "\n")
            
            # Find highest confidence match
            highest_conf_idx = df['confidence'].idxmax()
            highest_conf_match = df.loc[highest_conf_idx]
            f.write(f"🔥 Highest Confidence: {highest_conf_match['home_team']} vs {highest_conf_match['away_team']} ({highest_conf_match['confidence']:.1%})\n")
            
            # Find most goals predicted
            total_goals = df['predicted_home_score'] + df['predicted_away_score']
            most_goals_idx = total_goals.idxmax()
            most_goals_match = df.loc[most_goals_idx]
            f.write(f"⚽ Most Goals Expected: {most_goals_match['home_team']} vs {most_goals_match['away_team']} ({most_goals_match['predicted_home_score'] + most_goals_match['predicted_away_score']} goals)\n")
            
            f.write("\n" + "="*80 + "\n")
            f.write("🏆 COMPETITION READY - PROFESSIONAL FORMATTING\n")
            f.write("="*80 + "\n")
        
        return output_file
        
    except Exception as e:
        print(f"Error creating weekly report: {str(e)}")
        return None
