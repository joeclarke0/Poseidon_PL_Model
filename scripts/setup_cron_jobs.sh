#!/bin/bash

# Premier League Prediction System - Cron Job Setup
# This script sets up cron jobs for automated execution

echo "Setting up Premier League Prediction System Cron Jobs..."
echo "====================================================="

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Change to project directory
cd "$PROJECT_DIR"

# Get absolute path to project directory
PROJECT_PATH=$(pwd)

echo "Project directory: $PROJECT_PATH"
echo ""

# Create the cron job entries
CRON_JOBS="# Premier League Prediction System Cron Jobs
# Data collection - Monday 9:00 AM
0 9 * * 1 cd $PROJECT_PATH && ./scripts/automated_workflow.py --workflow data >> logs/cron_data.log 2>&1

# Model training - Wednesday 10:00 AM  
0 10 * * 3 cd $PROJECT_PATH && ./scripts/automated_workflow.py --workflow training >> logs/cron_training.log 2>&1

# Predictions - Thursday 11:00 AM
0 11 * * 4 cd $PROJECT_PATH && ./scripts/automated_workflow.py --workflow predictions >> logs/cron_predictions.log 2>&1

# Full weekly workflow - Friday 2:00 PM
0 14 * * 5 cd $PROJECT_PATH && ./scripts/automated_workflow.py --workflow full >> logs/cron_full_workflow.log 2>&1

# Daily status check - Every day at 8:00 AM
0 8 * * * cd $PROJECT_PATH && ./scripts/check_service_status.sh >> logs/cron_status.log 2>&1"

echo "Setting up cron jobs..."
echo ""

# Check if user wants to proceed
read -p "This will add cron jobs to your system. Continue? (y/n): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Cron job setup cancelled."
    exit 0
fi

# Create logs directory
mkdir -p logs

# Check if cron jobs already exist
EXISTING_CRON=$(crontab -l 2>/dev/null | grep "Premier League Prediction System" || echo "")

if [ ! -z "$EXISTING_CRON" ]; then
    echo "⚠️  Warning: Premier League Prediction System cron jobs already exist!"
    echo "Current cron jobs:"
    crontab -l | grep "Premier League Prediction System" || echo "None found"
    echo ""
    read -p "Remove existing cron jobs and add new ones? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        # Remove existing cron jobs
        crontab -l 2>/dev/null | grep -v "Premier League Prediction System" | crontab -
        echo "Removed existing cron jobs."
    else
        echo "Cron job setup cancelled."
        exit 0
    fi
fi

# Add new cron jobs
(crontab -l 2>/dev/null; echo "$CRON_JOBS") | crontab -

echo "✅ Cron jobs have been set up successfully!"
echo ""
echo "📅 Scheduled Tasks:"
echo "   Monday 9:00 AM: Data collection"
echo "   Wednesday 10:00 AM: Model training"
echo "   Thursday 11:00 AM: Predictions"
echo "   Friday 2:00 PM: Full weekly workflow"
echo "   Daily 8:00 AM: Status check"
echo ""
echo "📋 Log Files:"
echo "   logs/cron_data.log - Data collection logs"
echo "   logs/cron_training.log - Training logs"
echo "   logs/cron_predictions.log - Prediction logs"
echo "   logs/cron_full_workflow.log - Full workflow logs"
echo "   logs/cron_status.log - Status check logs"
echo ""
echo "🔧 Management Commands:"
echo "   View cron jobs: crontab -l"
echo "   Edit cron jobs: crontab -e"
echo "   Remove all cron jobs: crontab -r"
echo "   Check service status: ./scripts/check_service_status.sh"
echo ""
echo "💡 Note: Cron jobs will run even when you're not logged in."
echo "   Make sure your computer is running at the scheduled times." 