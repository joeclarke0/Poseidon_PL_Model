#!/usr/bin/env python3
"""
Configuration Validator for Premier League Prediction Model
Validates all configuration files and ensures they meet requirements
"""

import os
import yaml
import json
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path

class ConfigValidator:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.validation_errors: List[str] = []
        self.validation_warnings: List[str] = []
        
    def validate_all_configs(self) -> bool:
        """Validate all configuration files"""
        self.logger.info("Starting configuration validation...")
        
        # Clear previous validation results
        self.validation_errors.clear()
        self.validation_warnings.clear()
        
        # Validate each config file
        validators = [
            self._validate_team_strengths,
            self._validate_notification_config,
            self._validate_settings_yaml
        ]
        
        all_valid = True
        for validator in validators:
            try:
                if not validator():
                    all_valid = False
            except Exception as e:
                self.logger.error(f"Error in config validation: {str(e)}")
                self.validation_errors.append(f"Validation error: {str(e)}")
                all_valid = False
        
        # Report results
        if self.validation_errors:
            self.logger.error(f"Configuration validation failed with {len(self.validation_errors)} errors:")
            for error in self.validation_errors:
                self.logger.error(f"  - {error}")
        
        if self.validation_warnings:
            self.logger.warning(f"Configuration validation completed with {len(self.validation_warnings)} warnings:")
            for warning in self.validation_warnings:
                self.logger.warning(f"  - {warning}")
        
        if all_valid and not self.validation_errors:
            self.logger.info("✅ All configuration files validated successfully")
        
        return all_valid
    
    def _validate_team_strengths(self) -> bool:
        """Validate team strengths configuration"""
        config_file = "config/team_strengths.yaml"
        
        if not os.path.exists(config_file):
            self.validation_errors.append(f"Team strengths config not found: {config_file}")
            return False
        
        try:
            with open(config_file, 'r') as f:
                config = yaml.safe_load(f)
            
            # Check required sections
            required_sections = ['team_strengths', 'default_strength', 'home_advantage']
            for section in required_sections:
                if section not in config:
                    self.validation_errors.append(f"Missing required section: {section}")
                    return False
            
            # Validate team strengths
            team_strengths = config['team_strengths']
            if not isinstance(team_strengths, dict):
                self.validation_errors.append("team_strengths must be a dictionary")
                return False
            
            # Check strength values are valid
            for team_id, strength in team_strengths.items():
                if not isinstance(strength, (int, float)):
                    self.validation_errors.append(f"Invalid strength value for team {team_id}: {strength}")
                    return False
                
                if not 0.0 <= strength <= 1.0:
                    self.validation_errors.append(f"Strength value out of range for team {team_id}: {strength}")
                    return False
            
            # Validate default strength
            default_strength = config['default_strength']
            if not isinstance(default_strength, (int, float)) or not 0.0 <= default_strength <= 1.0:
                self.validation_errors.append(f"Invalid default_strength: {default_strength}")
                return False
            
            # Validate home advantage
            home_advantage = config['home_advantage']
            if not isinstance(home_advantage, (int, float)) or not 0.0 <= home_advantage <= 0.5:
                self.validation_errors.append(f"Invalid home_advantage: {home_advantage}")
                return False
            
            self.logger.info(f"✅ Team strengths config validated ({len(team_strengths)} teams)")
            return True
            
        except yaml.YAMLError as e:
            self.validation_errors.append(f"Invalid YAML in team strengths config: {str(e)}")
            return False
        except Exception as e:
            self.validation_errors.append(f"Error validating team strengths: {str(e)}")
            return False
    
    def _validate_notification_config(self) -> bool:
        """Validate notification configuration"""
        config_file = "config/notification_config.json"
        
        if not os.path.exists(config_file):
            self.validation_warnings.append(f"Notification config not found: {config_file}")
            return True  # Not critical, just a warning
        
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
            
            # Check required sections
            required_sections = ['enabled', 'notifications']
            for section in required_sections:
                if section not in config:
                    self.validation_errors.append(f"Missing required section in notification config: {section}")
                    return False
            
            # Validate enabled flag
            if not isinstance(config['enabled'], bool):
                self.validation_errors.append("enabled must be a boolean")
                return False
            
            # Validate notifications section
            notifications = config['notifications']
            if not isinstance(notifications, dict):
                self.validation_errors.append("notifications must be a dictionary")
                return False
            
            # Check notification types
            notification_types = ['fixture_changes', 'prediction_updates', 'system_status']
            for notification_type in notification_types:
                if notification_type not in notifications:
                    self.validation_warnings.append(f"Missing notification type: {notification_type}")
                elif not isinstance(notifications[notification_type], bool):
                    self.validation_errors.append(f"Invalid value for {notification_type}")
                    return False
            
            self.logger.info("✅ Notification config validated")
            return True
            
        except json.JSONDecodeError as e:
            self.validation_errors.append(f"Invalid JSON in notification config: {str(e)}")
            return False
        except Exception as e:
            self.validation_errors.append(f"Error validating notification config: {str(e)}")
            return False
    
    def _validate_settings_yaml(self) -> bool:
        """Validate main settings configuration"""
        config_file = "config/settings.yaml"
        
        if not os.path.exists(config_file):
            self.validation_warnings.append(f"Settings config not found: {config_file}")
            return True  # Not critical
        
        try:
            with open(config_file, 'r') as f:
                config = yaml.safe_load(f)
            
            # Basic structure validation
            if not isinstance(config, dict):
                self.validation_errors.append("Settings config must be a dictionary")
                return False
            
            # Check for common settings sections
            common_sections = ['api', 'logging', 'prediction', 'automation']
            for section in common_sections:
                if section in config and not isinstance(config[section], dict):
                    self.validation_errors.append(f"Invalid {section} section in settings")
                    return False
            
            self.logger.info("✅ Settings config validated")
            return True
            
        except yaml.YAMLError as e:
            self.validation_errors.append(f"Invalid YAML in settings config: {str(e)}")
            return False
        except Exception as e:
            self.validation_errors.append(f"Error validating settings config: {str(e)}")
            return False
    
    def get_validation_report(self) -> Dict[str, Any]:
        """Get a comprehensive validation report"""
        return {
            'valid': len(self.validation_errors) == 0,
            'errors': self.validation_errors,
            'warnings': self.validation_warnings,
            'error_count': len(self.validation_errors),
            'warning_count': len(self.validation_warnings)
        }

if __name__ == "__main__":
    # Test the config validator
    validator = ConfigValidator()
    is_valid = validator.validate_all_configs()
    
    report = validator.get_validation_report()
    print(f"Configuration validation: {'✅ PASSED' if report['valid'] else '❌ FAILED'}")
    print(f"Errors: {report['error_count']}, Warnings: {report['warning_count']}") 