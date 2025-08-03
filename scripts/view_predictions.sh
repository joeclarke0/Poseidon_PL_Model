#!/bin/bash

# Premier League Prediction System - Prediction Viewer
# This script helps you view and manage prediction results

echo "Premier League Prediction System - Prediction Viewer"
echo "=================================================="

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Change to project directory
cd "$PROJECT_DIR"

# Create results directory if it doesn't exist
mkdir -p results

echo "📁 Prediction Results Location: $PROJECT_DIR/results/"
echo ""

# Check for prediction files
PREDICTION_FILES=$(ls results/predictions_*.csv 2>/dev/null | sort -r)
SUMMARY_FILES=$(ls results/prediction_summary_*.json 2>/dev/null | sort -r)
REPORT_FILES=$(ls results/weekly_report_*.txt 2>/dev/null | sort -r)

if [ -z "$PREDICTION_FILES" ] && [ -z "$SUMMARY_FILES" ] && [ -z "$REPORT_FILES" ]; then
    echo "❌ No prediction files found yet."
    echo ""
    echo "📋 Prediction files will be saved to:"
    echo "   • Detailed predictions: results/predictions_YYYYMMDD_HHMMSS.csv"
    echo "   • Summary reports: results/prediction_summary_YYYYMMDD_HHMMSS.json"
    echo "   • Weekly reports: results/weekly_report_YYYYMMDD_HHMMSS.txt"
    echo ""
    echo "🚀 To generate predictions:"
    echo "   • Manual: python scripts/run_predictions.py"
    echo "   • Automated: ./scripts/start_automated_service.sh"
    echo ""
    exit 0
fi

echo "📊 Available Prediction Files:"
echo ""

# Show recent prediction files
if [ ! -z "$PREDICTION_FILES" ]; then
    echo "🎯 Detailed Predictions (CSV):"
    for file in $PREDICTION_FILES; do
        filename=$(basename "$file")
        date=$(echo "$filename" | sed 's/predictions_\(.*\)\.csv/\1/')
        echo "   📄 $filename ($date)"
    done
    echo ""
fi

# Show recent summary files
if [ ! -z "$SUMMARY_FILES" ]; then
    echo "📈 Prediction Summaries (JSON):"
    for file in $SUMMARY_FILES; do
        filename=$(basename "$file")
        date=$(echo "$filename" | sed 's/prediction_summary_\(.*\)\.json/\1/')
        echo "   📊 $filename ($date)"
    done
    echo ""
fi

# Show recent report files
if [ ! -z "$REPORT_FILES" ]; then
    echo "📋 Weekly Reports (TXT):"
    for file in $REPORT_FILES; do
        filename=$(basename "$file")
        date=$(echo "$filename" | sed 's/weekly_report_\(.*\)\.txt/\1/')
        echo "   📝 $filename ($date)"
    done
    echo ""
fi

# Show the most recent prediction
LATEST_PREDICTION=$(ls results/predictions_*.csv 2>/dev/null | sort -r | head -1)
if [ ! -z "$LATEST_PREDICTION" ]; then
    echo "🔍 Latest Prediction Preview:"
    echo "File: $(basename "$LATEST_PREDICTION")"
    echo ""
    
    # Show preview of the latest prediction
    if command -v python3 &> /dev/null; then
        python3 -c "
import pandas as pd
import sys
try:
    df = pd.read_csv('$LATEST_PREDICTION')
    print('Columns:', list(df.columns))
    print('\\nFirst 5 predictions:')
    if 'home_team' in df.columns and 'away_team' in df.columns and 'predicted_outcome' in df.columns:
        preview = df[['home_team', 'away_team', 'predicted_outcome', 'confidence']].head()
        print(preview.to_string(index=False))
    else:
        print(df.head().to_string(index=False))
except Exception as e:
    print(f'Error reading file: {e}')
"
    else
        echo "   (Install Python to view CSV preview)"
    fi
    echo ""
fi

# Show the most recent summary
LATEST_SUMMARY=$(ls results/prediction_summary_*.json 2>/dev/null | sort -r | head -1)
if [ ! -z "$LATEST_SUMMARY" ]; then
    echo "📊 Latest Summary Preview:"
    echo "File: $(basename "$LATEST_SUMMARY")"
    echo ""
    
    if command -v python3 &> /dev/null; then
        python3 -c "
import json
import sys
try:
    with open('$LATEST_SUMMARY', 'r') as f:
        data = json.load(f)
    print('Summary:')
    for key, value in data.items():
        if key != 'team_predictions':
            print(f'  {key}: {value}')
    if 'team_predictions' in data:
        print('  Team predictions: Available')
except Exception as e:
    print(f'Error reading file: {e}')
"
    else
        echo "   (Install Python to view JSON preview)"
    fi
    echo ""
fi

echo "🔧 View Commands:"
echo "   • View latest predictions: cat $LATEST_PREDICTION"
echo "   • View latest summary: cat $LATEST_SUMMARY"
echo "   • Open in spreadsheet: open $LATEST_PREDICTION"
echo "   • View all files: ls -la results/"
echo ""
echo "📁 File Locations:"
echo "   • Predictions: $PROJECT_DIR/results/predictions_*.csv"
echo "   • Summaries: $PROJECT_DIR/results/prediction_summary_*.json"
echo "   • Reports: $PROJECT_DIR/results/weekly_report_*.txt"
echo "   • Logs: $PROJECT_DIR/logs/" 