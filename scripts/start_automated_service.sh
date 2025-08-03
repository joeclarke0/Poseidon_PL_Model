#!/bin/bash

# Premier League Prediction System - Automated Service Starter
# This script starts the automated workflow scheduler

echo "Starting Premier League Prediction Automated Service..."
echo "=================================================="

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Change to project directory
cd "$PROJECT_DIR"

# Create logs directory if it doesn't exist
mkdir -p logs

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "Error: Python3 is not installed or not in PATH"
    exit 1
fi

# Check if virtual environment exists, create if not
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install requirements if not already installed
echo "Installing/updating requirements..."
pip install -r requirements.txt

# Create a PID file to track the process
PID_FILE="logs/automated_service.pid"

# Check if service is already running
if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if ps -p $PID > /dev/null 2>&1; then
        echo "Service is already running with PID $PID"
        echo "To stop the service, run: ./scripts/stop_automated_service.sh"
        exit 0
    else
        echo "Removing stale PID file..."
        rm -f "$PID_FILE"
    fi
fi

# Start the automated workflow
echo "Starting automated workflow scheduler..."
echo "Service will run continuously and execute tasks based on schedule:"
echo "  - Monday 9:00 AM: Data collection"
echo "  - Wednesday 10:00 AM: Model training"
echo "  - Thursday 11:00 AM: Predictions"
echo "  - Friday 2:00 PM: Full weekly workflow"
echo ""
echo "Logs will be written to: logs/workflow_*.log"
echo "Press Ctrl+C to stop the service"
echo ""

# Start the scheduler in the background
nohup python scripts/automated_workflow.py --workflow schedule > logs/automated_service.log 2>&1 &

# Save the PID
echo $! > "$PID_FILE"
echo "Automated service started with PID $(cat $PID_FILE)"
echo "Service is now running in the background"
echo ""
echo "To check status: ./scripts/check_service_status.sh"
echo "To stop service: ./scripts/stop_automated_service.sh"
echo "To view logs: tail -f logs/automated_service.log" 