#!/bin/bash
# Setup Cron-based automation for Premier League Predictions
# Note: Cron jobs may not run if Mac is asleep, but this is an alternative option

echo "🏆 Setting up Premier League Prediction Cron Job"
echo "================================================"

# Get the current directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Create the cron job entry
CRON_JOB="0 11 * * 4 cd $PROJECT_DIR && /usr/bin/python3 scripts/automated_workflow.py --workflow weekly >> logs/cron.log 2>&1"

echo "📅 Adding cron job for every Thursday at 11:00 AM"
echo ""

# Check if cron job already exists
if crontab -l 2>/dev/null | grep -q "automated_workflow.py"; then
    echo "⚠️  Cron job already exists. Removing old entry..."
    crontab -l 2>/dev/null | grep -v "automated_workflow.py" | crontab -
fi

# Add the new cron job
(crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -

echo "✅ Cron job added successfully"
echo ""
echo "📅 Schedule: Every Thursday at 11:00 AM"
echo "⚠️  Note: Cron jobs may not run if Mac is asleep"
echo ""
echo "📋 To check cron jobs:"
echo "   crontab -l"
echo ""
echo "📋 To remove cron job:"
echo "   crontab -l | grep -v 'automated_workflow.py' | crontab -"
echo ""
echo "📋 To edit cron jobs:"
echo "   crontab -e"
echo ""
echo "🎯 Alternative: Use LaunchDaemon for better sleep handling"
echo "   ./scripts/create_launchdaemon.sh" 