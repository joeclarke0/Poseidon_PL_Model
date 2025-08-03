#!/usr/bin/env python3
"""
Notification System for Premier League Predictions
Alerts users when fixtures change or predictions are updated
"""

import logging
import os
import json
from datetime import datetime
from typing import Dict, List, Optional
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

class NotificationSystem:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.config_file = "config/notification_config.json"
        self.notifications_enabled = self._load_config()
        
    def _load_config(self) -> bool:
        """Load notification configuration"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    return config.get('enabled', False)
            return False
        except Exception as e:
            self.logger.error(f"Error loading notification config: {str(e)}")
            return False
    
    def notify_fixture_changes(self, changes: Dict):
        """Notify about fixture changes"""
        if not self.notifications_enabled:
            self.logger.info("Notifications disabled")
            return
        
        try:
            if changes.get('has_changes', False):
                message = self._create_fixture_change_message(changes)
                self._send_notification("Fixture Changes Detected", message)
                self.logger.info("Fixture change notification sent")
            else:
                self.logger.info("No fixture changes to notify about")
                
        except Exception as e:
            self.logger.error(f"Error sending fixture change notification: {str(e)}")
    
    def notify_prediction_update(self, gameweek: int, predictions_count: int):
        """Notify about prediction updates"""
        if not self.notifications_enabled:
            return
        
        try:
            message = self._create_prediction_update_message(gameweek, predictions_count)
            self._send_notification("Predictions Updated", message)
            self.logger.info("Prediction update notification sent")
            
        except Exception as e:
            self.logger.error(f"Error sending prediction notification: {str(e)}")
    
    def notify_system_status(self, status: str, details: str = ""):
        """Notify about system status"""
        if not self.notifications_enabled:
            return
        
        try:
            message = self._create_status_message(status, details)
            self._send_notification("System Status Update", message)
            self.logger.info("Status notification sent")
            
        except Exception as e:
            self.logger.error(f"Error sending status notification: {str(e)}")
    
    def _create_fixture_change_message(self, changes: Dict) -> str:
        """Create fixture change notification message"""
        message = "🔔 Premier League Fixture Changes Detected\n\n"
        message += f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        if changes.get('changes'):
            message += "📋 Changes:\n"
            for change in changes['changes']:
                if change['type'] == 'time_change':
                    message += f"• {change['fixture']}: Time changed from {change['old_time']} to {change['new_time']}\n"
                elif change['type'] == 'fixture_removed':
                    message += f"• {change['fixture']}: Fixture removed\n"
                elif change['type'] == 'fixture_added':
                    message += f"• {change['fixture']}: New fixture added\n"
        else:
            message += "No specific changes detected\n"
        
        message += "\n🏆 Your prediction system will automatically update with the new fixtures."
        return message
    
    def _create_prediction_update_message(self, gameweek: int, predictions_count: int) -> str:
        """Create prediction update notification message"""
        message = "🎯 Premier League Predictions Updated\n\n"
        message += f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        message += f"📊 Game Week: {gameweek}\n"
        message += f"⚽ Predictions Generated: {predictions_count}\n\n"
        
        message += "📁 Files saved in: results/gameweek_{gameweek}/\n"
        message += "📋 Formatted reports ready for competition use\n\n"
        
        message += "🏆 Your predictions are ready for the week!"
        return message
    
    def _create_status_message(self, status: str, details: str = "") -> str:
        """Create system status notification message"""
        message = "🖥️ Premier League Prediction System Status\n\n"
        message += f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        message += f"📊 Status: {status}\n\n"
        
        if details:
            message += f"📋 Details: {details}\n\n"
        
        message += "🔧 System is running automatically every Monday at 9:00 AM"
        return message
    
    def _send_notification(self, subject: str, message: str):
        """Send notification (placeholder for email/Slack integration)"""
        try:
            # For now, just log the notification
            self.logger.info(f"NOTIFICATION - {subject}")
            self.logger.info(message)
            
            # TODO: Implement actual notification methods
            # self._send_email(subject, message)
            # self._send_slack(subject, message)
            
        except Exception as e:
            self.logger.error(f"Error sending notification: {str(e)}")
    
    def _send_email(self, subject: str, message: str):
        """Send email notification (placeholder)"""
        # This would be implemented with actual email configuration
        pass
    
    def _send_slack(self, subject: str, message: str):
        """Send Slack notification (placeholder)"""
        # This would be implemented with actual Slack webhook
        pass
    
    def log_fixture_changes(self, changes: Dict):
        """Log fixture changes to file"""
        try:
            log_file = "logs/fixture_changes.log"
            os.makedirs("logs", exist_ok=True)
            
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'changes': changes,
                'has_changes': changes.get('has_changes', False)
            }
            
            with open(log_file, 'a') as f:
                f.write(json.dumps(log_entry) + '\n')
                
            self.logger.info("Fixture changes logged to file")
            
        except Exception as e:
            self.logger.error(f"Error logging fixture changes: {str(e)}")

if __name__ == "__main__":
    # Test the notification system
    notifier = NotificationSystem()
    
    # Test fixture change notification
    test_changes = {
        'has_changes': True,
        'changes': [
            {
                'type': 'time_change',
                'fixture': 'Liverpool vs AFC Bournemouth',
                'old_time': '2025-08-15T20:00:00Z',
                'new_time': '2025-08-15T19:45:00Z'
            }
        ]
    }
    
    notifier.notify_fixture_changes(test_changes)
    notifier.log_fixture_changes(test_changes) 