#!/bin/bash

# Premier League Prediction System - LaunchDaemon Setup for macOS
# This script creates a LaunchDaemon to run the automated service

echo "Setting up Premier League Prediction System LaunchDaemon..."
echo "========================================================"

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Change to project directory
cd "$PROJECT_DIR"

# Get absolute path to project directory
PROJECT_PATH=$(pwd)

echo "Project directory: $PROJECT_PATH"
echo ""

# Create logs directory
mkdir -p logs

# Create the LaunchDaemon plist file
LAUNCHD_PLIST="/Library/LaunchDaemons/com.premierleague.predictor.plist"

# Check if LaunchDaemon already exists
if [ -f "$LAUNCHD_PLIST" ]; then
    echo "⚠️  Warning: LaunchDaemon already exists!"
    echo "Current LaunchDaemon: $LAUNCHD_PLIST"
    echo ""
    read -p "Remove existing LaunchDaemon and create new one? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        # Unload and remove existing LaunchDaemon
        sudo launchctl unload "$LAUNCHD_PLIST" 2>/dev/null
        sudo rm -f "$LAUNCHD_PLIST"
        echo "Removed existing LaunchDaemon."
    else
        echo "LaunchDaemon setup cancelled."
        exit 0
    fi
fi

# Create the plist content
PLIST_CONTENT="<?xml version=\"1.0\" encoding=\"UTF-8\"?>
<!DOCTYPE plist PUBLIC \"-//Apple//DTD PLIST 1.0//EN\" \"http://www.apple.com/DTDs/PropertyList-1.0.dtd\">
<plist version=\"1.0\">
<dict>
    <key>Label</key>
    <string>com.premierleague.predictor</string>
    <key>ProgramArguments</key>
    <array>
        <string>/bin/bash</string>
        <string>$PROJECT_PATH/scripts/start_automated_service.sh</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>$PROJECT_PATH/logs/launchd.log</string>
    <key>StandardErrorPath</key>
    <string>$PROJECT_PATH/logs/launchd_error.log</string>
    <key>WorkingDirectory</key>
    <string>$PROJECT_PATH</string>
    <key>UserName</key>
    <string>$(whoami)</string>
</dict>
</plist>"

echo "Creating LaunchDaemon plist file..."
echo "$PLIST_CONTENT" | sudo tee "$LAUNCHD_PLIST" > /dev/null

# Set proper permissions
sudo chown root:wheel "$LAUNCHD_PLIST"
sudo chmod 644 "$LAUNCHD_PLIST"

echo "Loading LaunchDaemon..."
sudo launchctl load "$LAUNCHD_PLIST"

echo "✅ LaunchDaemon has been set up successfully!"
echo ""
echo "📋 Service Details:"
echo "   LaunchDaemon: $LAUNCHD_PLIST"
echo "   Working Directory: $PROJECT_PATH"
echo "   Log Files: logs/launchd.log, logs/launchd_error.log"
echo ""
echo "🔧 Management Commands:"
echo "   Start service: sudo launchctl load $LAUNCHD_PLIST"
echo "   Stop service: sudo launchctl unload $LAUNCHD_PLIST"
echo "   Check status: launchctl list | grep premierleague"
echo "   View logs: tail -f logs/launchd.log"
echo "   Remove service: sudo rm $LAUNCHD_PLIST"
echo ""
echo "💡 Note: The service will start automatically when you boot your computer."
echo "   It will keep running in the background and restart if it crashes." 