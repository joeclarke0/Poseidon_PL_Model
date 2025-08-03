#!/bin/bash

# Premier League Prediction System - Automated Service Stopper
# This script stops the automated workflow scheduler

echo "Stopping Premier League Prediction Automated Service..."
echo "==================================================="

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Change to project directory
cd "$PROJECT_DIR"

# PID file location
PID_FILE="logs/automated_service.pid"

# Check if PID file exists
if [ ! -f "$PID_FILE" ]; then
    echo "No PID file found. Service may not be running."
    exit 0
fi

# Read PID from file
PID=$(cat "$PID_FILE")

# Check if process is running
if ps -p $PID > /dev/null 2>&1; then
    echo "Stopping service with PID $PID..."
    
    # Try graceful shutdown first
    kill $PID
    
    # Wait a bit for graceful shutdown
    sleep 3
    
    # Check if process is still running
    if ps -p $PID > /dev/null 2>&1; then
        echo "Process still running, forcing shutdown..."
        kill -9 $PID
        sleep 1
    fi
    
    # Final check
    if ps -p $PID > /dev/null 2>&1; then
        echo "Warning: Process may still be running. PID: $PID"
    else
        echo "Service stopped successfully."
    fi
else
    echo "Process with PID $PID is not running."
fi

# Remove PID file
rm -f "$PID_FILE"
echo "PID file removed."

echo ""
echo "Service has been stopped."
echo "To restart, run: ./scripts/start_automated_service.sh" 