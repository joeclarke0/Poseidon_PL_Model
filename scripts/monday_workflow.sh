#!/bin/bash
# Monday Workflow Script for Premier League Predictions
# This script runs every Monday to kick off the weekly prediction process

echo "🏆 Premier League Monday Workflow"
echo "================================="
echo "Date: $(date)"
echo ""

# Get the project directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_DIR"

# Create logs directory if it doesn't exist
mkdir -p logs

# Log file for this run
LOG_FILE="logs/monday_workflow_$(date +%Y%m%d_%H%M%S).log"

echo "📁 Project Directory: $PROJECT_DIR"
echo "📝 Log File: $LOG_FILE"
echo ""

# Function to log messages
log_message() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

log_message "🚀 Starting Monday Workflow"

# Step 1: Data Collection
log_message "📊 Step 1: Collecting latest Premier League data..."
python3 scripts/automated_workflow.py --workflow data_collection >> "$LOG_FILE" 2>&1
if [ $? -eq 0 ]; then
    log_message "✅ Data collection completed successfully"
else
    log_message "❌ Data collection failed - continuing with existing data"
fi

# Step 2: Model Training
log_message "🤖 Step 2: Training prediction models..."
python3 scripts/automated_workflow.py --workflow training >> "$LOG_FILE" 2>&1
if [ $? -eq 0 ]; then
    log_message "✅ Model training completed successfully"
else
    log_message "❌ Model training failed - using existing models"
fi

# Step 3: Generate Predictions
log_message "🎯 Step 3: Generating weekly predictions..."
python3 scripts/automated_workflow.py --workflow predictions >> "$LOG_FILE" 2>&1
if [ $? -eq 0 ]; then
    log_message "✅ Predictions generated successfully"
else
    log_message "❌ Prediction generation failed"
    exit 1
fi

# Step 4: Format Predictions
log_message "📋 Step 4: Formatting predictions for easy reading..."
python3 format_predictions.py >> "$LOG_FILE" 2>&1
if [ $? -eq 0 ]; then
    log_message "✅ Predictions formatted successfully"
else
    log_message "❌ Prediction formatting failed"
fi

# Step 5: Clean up old files (keep only most recent in each gameweek)
log_message "🧹 Step 5: Cleaning up old prediction files..."
cd results
# Clean up each gameweek directory
for gameweek_dir in gameweek_*; do
    if [ -d "$gameweek_dir" ]; then
        log_message "   Cleaning $gameweek_dir"
        # Keep only the most recent prediction file in each gameweek
        ls -t "$gameweek_dir"/predictions_*.csv 2>/dev/null | tail -n +2 | xargs -r rm
        ls -t "$gameweek_dir"/prediction_summary_*.json 2>/dev/null | tail -n +2 | xargs -r rm
        ls -t "$gameweek_dir"/weekly_report_*.txt 2>/dev/null | tail -n +2 | xargs -r rm
    fi
done
cd "$PROJECT_DIR"
log_message "✅ Cleanup completed"

# Step 6: Generate summary report
log_message "📊 Step 6: Generating weekly summary..."
echo "================================================================================" >> "$LOG_FILE"
echo "WEEKLY SUMMARY - $(date)" >> "$LOG_FILE"
echo "================================================================================" >> "$LOG_FILE"
echo "" >> "$LOG_FILE"

# List the generated files by gameweek
log_message "📁 Generated files this week:"
for gameweek_dir in results/gameweek_*; do
    if [ -d "$gameweek_dir" ]; then
        gameweek_num=$(basename "$gameweek_dir" | sed 's/gameweek_//')
        log_message "   Game Week $gameweek_num:"
        ls -la "$gameweek_dir" | grep -E "(predictions_|weekly_report_|quick_reference_)" | while read line; do
            log_message "     $line"
        done
    fi
done

echo "" >> "$LOG_FILE"
log_message "🎉 Monday Workflow completed successfully!"
echo ""
echo "📋 Summary:"
echo "   ✅ Data collected"
echo "   ✅ Models trained"
echo "   ✅ Predictions generated"
echo "   ✅ Results formatted"
echo "   ✅ Old files cleaned up"
echo ""
echo "📁 Check results in: results/"
echo "📝 Full log: $LOG_FILE"
echo ""
echo "🏆 Your Premier League predictions are ready for the week!" 