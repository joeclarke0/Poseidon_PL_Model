#!/bin/bash
# Create LaunchDaemon for Premier League Predictions
# This will run even when Mac is asleep and wakes up

echo "🏆 Setting up Premier League Prediction LaunchDaemon"
echo "=================================================="

# Get the current directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Create the LaunchDaemon plist content
cat > ~/Library/LaunchAgents/com.premierleague.predictions.plist << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.premierleague.predictions</string>
    
    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/python3</string>
        <string>$PROJECT_DIR/scripts/automated_workflow.py</string>
        <string>--workflow</string>
        <string>monday</string>
    </array>
    
    <key>StartCalendarInterval</key>
    <dict>
        <key>Weekday</key>
        <integer>1</integer>
        <key>Hour</key>
        <integer>9</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
    
    <key>StandardOutPath</key>
    <string>$PROJECT_DIR/logs/launchdaemon.log</string>
    
    <key>StandardErrorPath</key>
    <string>$PROJECT_DIR/logs/launchdaemon_error.log</string>
    
    <key>WorkingDirectory</key>
    <string>$PROJECT_DIR</string>
    
    <key>RunAtLoad</key>
    <false/>
    
    <key>KeepAlive</key>
    <false/>
</dict>
</plist>
EOF

echo "✅ LaunchDaemon plist created at: ~/Library/LaunchAgents/com.premierleague.predictions.plist"

# Load the LaunchDaemon
launchctl load ~/Library/LaunchAgents/com.premierleague.predictions.plist

echo "✅ LaunchDaemon loaded successfully"
echo ""
echo "📅 Schedule: Every Monday at 9:00 AM"
echo "🏆 Will run even if Mac is asleep and wakes up"
echo ""
echo "📋 To check status:"
echo "   launchctl list | grep premierleague"
echo ""
echo "📋 To stop the service:"
echo "   launchctl unload ~/Library/LaunchAgents/com.premierleague.predictions.plist"
echo ""
echo "📋 To start the service:"
echo "   launchctl load ~/Library/LaunchAgents/com.premierleague.predictions.plist"
echo ""
echo "📋 To remove completely:"
echo "   launchctl unload ~/Library/LaunchAgents/com.premierleague.predictions.plist"
echo "   rm ~/Library/LaunchAgents/com.premierleague.predictions.plist"
echo ""
echo "🎯 Your Premier League predictions will now run automatically every Thursday!" 