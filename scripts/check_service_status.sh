#!/bin/bash

# Premier League Prediction System - Service Status Checker
# This script checks the status of the automated workflow scheduler

echo "Premier League Prediction System - Service Status"
echo "================================================"

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Change to project directory
cd "$PROJECT_DIR"

# PID file location
PID_FILE="logs/automated_service.pid"

echo "Checking service status..."
echo ""

# Check if PID file exists
if [ ! -f "$PID_FILE" ]; then
    echo "❌ Service Status: NOT RUNNING"
    echo "   No PID file found."
    echo ""
    echo "To start the service: ./scripts/start_automated_service.sh"
    exit 1
fi

# Read PID from file
PID=$(cat "$PID_FILE")

# Check if process is running
if ps -p $PID > /dev/null 2>&1; then
    echo "✅ Service Status: RUNNING"
    echo "   PID: $PID"
    
    # Get process details
    PROCESS_INFO=$(ps -p $PID -o pid,ppid,cmd,etime --no-headers 2>/dev/null)
    if [ ! -z "$PROCESS_INFO" ]; then
        echo "   Process Info: $PROCESS_INFO"
    fi
    
    # Check log files
    echo ""
    echo "📋 Recent Log Activity:"
    if [ -f "logs/automated_service.log" ]; then
        echo "   Main log file: logs/automated_service.log"
        echo "   Last 5 lines:"
        tail -5 logs/automated_service.log | sed 's/^/   /'
    else
        echo "   No main log file found."
    fi
    
    # Check workflow logs
    WORKFLOW_LOGS=$(ls logs/workflow_*.log 2>/dev/null | tail -3)
    if [ ! -z "$WORKFLOW_LOGS" ]; then
        echo ""
        echo "📊 Recent Workflow Logs:"
        for log in $WORKFLOW_LOGS; do
            echo "   $(basename $log): $(tail -1 $log 2>/dev/null | cut -c1-50)..."
        done
    fi
    
    echo ""
    echo "🕐 Schedule:"
    echo "   Monday 9:00 AM: Data collection"
    echo "   Wednesday 10:00 AM: Model training"
    echo "   Thursday 11:00 AM: Predictions"
    echo "   Friday 2:00 PM: Full weekly workflow"
    
else
    echo "❌ Service Status: NOT RUNNING"
    echo "   PID $PID is not active."
    echo "   Removing stale PID file..."
    rm -f "$PID_FILE"
    echo ""
    echo "To start the service: ./scripts/start_automated_service.sh"
    exit 1
fi

echo ""
echo "Commands:"
echo "   Stop service: ./scripts/stop_automated_service.sh"
echo "   View logs: tail -f logs/automated_service.log"
echo "   Restart service: ./scripts/stop_automated_service.sh && ./scripts/start_automated_service.sh" 