#!/usr/bin/env python3
"""
Dynamic Fixture Updater for Premier League Predictions
Fetches real-time fixture data and handles changes throughout the season
"""

import requests
import pandas as pd
import json
import os
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional

class FixtureUpdater:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Premier League API endpoints
        self.fpl_api_base = "https://fantasy.premierleague.com/api"
        self.fixtures_endpoint = f"{self.fpl_api_base}/fixtures/"
        
        # Alternative: Premier League official data
        self.pl_api_base = "https://www.premierleague.com/api"
        
        # Cache for fixture data with size limits
        self.fixtures_cache = {}
        self.last_update = None
        self.max_cache_size = 1000  # Maximum cache entries
        self.cache_cleanup_threshold = 800  # Cleanup when this many entries
        
    def fetch_current_fixtures(self) -> pd.DataFrame:
        """Fetch current fixtures with robust fallback system"""
        return self._fetch_fixtures_with_fallback()
    
    def _fetch_fixtures_with_fallback(self) -> pd.DataFrame:
        """Fetch fixtures with multiple fallback sources"""
        sources = [
            ('FPL API', self._fetch_from_fpl_api),
            ('Cached Data', self._load_cached_fixtures),
            ('Static Fallback', self._load_static_fixtures)
        ]
        
        for source_name, source_func in sources:
            try:
                self.logger.info(f"Trying {source_name}...")
                fixtures = source_func()
                if not fixtures.empty:
                    self.logger.info(f"Successfully fetched {len(fixtures)} fixtures from {source_name}")
                    return fixtures
            except Exception as e:
                self.logger.warning(f"{source_name} failed: {str(e)}")
                continue
        
        self.logger.error("All fixture sources failed")
        return pd.DataFrame()
    
    def _fetch_from_fpl_api(self) -> pd.DataFrame:
        """Fetch fixtures from FPL API"""
        response = requests.get(self.fixtures_endpoint, timeout=10)
        response.raise_for_status()
        
        fixtures_data = response.json()
        fixtures_df = pd.DataFrame(fixtures_data)
        
        # Filter for current season and upcoming matches
        current_date = pd.Timestamp.now()
        fixtures_df['kickoff_time'] = pd.to_datetime(fixtures_df['kickoff_time'])
        
        # Get upcoming fixtures (next 4 weeks)
        upcoming_fixtures = fixtures_df[
            (fixtures_df['kickoff_time'] >= current_date) &
            (fixtures_df['kickoff_time'] <= current_date + timedelta(weeks=4))
        ].copy()
        
        return upcoming_fixtures
    
    def _load_cached_fixtures(self) -> pd.DataFrame:
        """Load fixtures from cache"""
        cache_file = "data/cached_fixtures.json"
        if os.path.exists(cache_file):
            with open(cache_file, 'r') as f:
                cached_data = json.load(f)
            
            if cached_data:
                fixtures_df = pd.DataFrame(cached_data)
                fixtures_df['kickoff_time'] = pd.to_datetime(fixtures_df['kickoff_time'])
                return fixtures_df
        
        return pd.DataFrame()
    
    def _load_static_fixtures(self) -> pd.DataFrame:
        """Load static fallback fixtures"""
        # Static fixtures for Game Week 2 (2025/26 season) - Complete 10 matches
        static_fixtures = [
            {
                'team_h': 19, 'team_a': 7, 'event': 2,
                'kickoff_time': '2025-08-22T20:00:00Z',
                'finished': False, 'team_h_difficulty': 3, 'team_a_difficulty': 2
            },
            {
                'team_h': 13, 'team_a': 18, 'event': 2,
                'kickoff_time': '2025-08-23T12:30:00Z',
                'finished': False, 'team_h_difficulty': 2, 'team_a_difficulty': 3
            },
            {
                'team_h': 3, 'team_a': 20, 'event': 2,
                'kickoff_time': '2025-08-23T15:00:00Z',
                'finished': False, 'team_h_difficulty': 4, 'team_a_difficulty': 3
            },
            {
                'team_h': 4, 'team_a': 2, 'event': 2,
                'kickoff_time': '2025-08-23T15:00:00Z',
                'finished': False, 'team_h_difficulty': 3, 'team_a_difficulty': 3
            },
            {
                'team_h': 6, 'team_a': 17, 'event': 2,
                'kickoff_time': '2025-08-23T15:00:00Z',
                'finished': False, 'team_h_difficulty': 3, 'team_a_difficulty': 4
            },
            {
                'team_h': 1, 'team_a': 12, 'event': 2,
                'kickoff_time': '2025-08-23T17:30:00Z',
                'finished': False, 'team_h_difficulty': 2, 'team_a_difficulty': 4
            },
            {
                'team_h': 8, 'team_a': 16, 'event': 2,
                'kickoff_time': '2025-08-24T14:00:00Z',
                'finished': False, 'team_h_difficulty': 3, 'team_a_difficulty': 3
            },
            {
                'team_h': 9, 'team_a': 5, 'event': 2,
                'kickoff_time': '2025-08-24T14:00:00Z',
                'finished': False, 'team_h_difficulty': 4, 'team_a_difficulty': 3
            },
            {
                'team_h': 10, 'team_a': 14, 'event': 2,
                'kickoff_time': '2025-08-24T16:30:00Z',
                'finished': False, 'team_h_difficulty': 4, 'team_a_difficulty': 2
            },
            {
                'team_h': 15, 'team_a': 11, 'event': 2,
                'kickoff_time': '2025-08-25T20:00:00Z',
                'finished': False, 'team_h_difficulty': 3, 'team_a_difficulty': 2
            }
        ]
        
        fixtures_df = pd.DataFrame(static_fixtures)
        fixtures_df['kickoff_time'] = pd.to_datetime(fixtures_df['kickoff_time'])
        return fixtures_df
    
    def get_gameweek_fixtures(self, gameweek: int) -> pd.DataFrame:
        """Get fixtures for a specific gameweek"""
        try:
            fixtures_df = self.fetch_current_fixtures()
            
            if fixtures_df.empty:
                return pd.DataFrame()
            
            # Filter by gameweek
            gameweek_fixtures = fixtures_df[fixtures_df['event'] == gameweek].copy()
            
            # Map team IDs to names (you'd need to maintain a team mapping)
            gameweek_fixtures = self._map_team_names(gameweek_fixtures)
            
            return gameweek_fixtures
            
        except Exception as e:
            self.logger.error(f"Error getting gameweek {gameweek} fixtures: {str(e)}")
            return pd.DataFrame()
    
    def _map_team_names(self, fixtures_df: pd.DataFrame) -> pd.DataFrame:
        """Map team IDs to team names using dynamic team mapping"""
        try:
            from .team_mapper import TeamMapper
            team_mapper = TeamMapper()
            team_mapping = team_mapper.get_team_mapping()
            
            # Map team IDs to names
            fixtures_df['home_team'] = fixtures_df['team_h'].map(team_mapping)
            fixtures_df['away_team'] = fixtures_df['team_a'].map(team_mapping)
            
            # Validate team names
            fixtures_df = team_mapper.validate_team_names(fixtures_df)
            
            return fixtures_df
            
        except Exception as e:
            self.logger.error(f"Error mapping team names: {str(e)}")
            # Fallback to static mapping
            fallback_mapping = {
                1: 'Arsenal', 2: 'Aston Villa', 3: 'AFC Bournemouth', 4: 'Brentford',
                5: 'Brighton & Hove Albion', 6: 'Burnley', 7: 'Chelsea', 8: 'Crystal Palace',
                9: 'Everton', 10: 'Fulham', 11: 'Liverpool', 12: 'Luton Town',
                13: 'Manchester City', 14: 'Manchester United', 15: 'Newcastle United',
                16: 'Nottingham Forest', 17: 'Sheffield United', 18: 'Tottenham Hotspur',
                19: 'West Ham United', 20: 'Wolverhampton Wanderers'
            }
            
            fixtures_df['home_team'] = fixtures_df['team_h'].map(fallback_mapping)
            fixtures_df['away_team'] = fixtures_df['team_a'].map(fallback_mapping)
            
            return fixtures_df
    
    def detect_fixture_changes(self) -> Dict:
        """Detect if fixtures have changed since last update"""
        try:
            current_fixtures = self.fetch_current_fixtures()
            
            # Load cached fixtures
            cache_file = "data/cached_fixtures.json"
            if os.path.exists(cache_file):
                with open(cache_file, 'r') as f:
                    cached_fixtures = json.load(f)
                
                # Compare current vs cached
                changes = self._compare_fixtures(current_fixtures, cached_fixtures)
                
                if changes['has_changes']:
                    self.logger.info("Fixture changes detected!")
                    self.logger.info(f"Changes: {changes['changes']}")
                    
                    # Update cache
                    self._update_cache(current_fixtures)
                    
                return changes
            else:
                # First run - create cache
                self._update_cache(current_fixtures)
                return {'has_changes': False, 'changes': []}
                
        except Exception as e:
            self.logger.error(f"Error detecting fixture changes: {str(e)}")
            return {'has_changes': False, 'changes': []}
    
    def _compare_fixtures(self, current: pd.DataFrame, cached: List) -> Dict:
        """Compare current fixtures with cached fixtures"""
        changes = []
        
        # Convert current to comparable format
        current_dict = current.set_index(['team_h', 'team_a', 'event']).to_dict('index')
        
        for fixture in cached:
            key = (fixture['team_h'], fixture['team_a'], fixture['event'])
            if key in current_dict:
                current_fixture = current_dict[key]
                if fixture['kickoff_time'] != current_fixture['kickoff_time']:
                    changes.append({
                        'type': 'time_change',
                        'fixture': f"{fixture['home_team']} vs {fixture['away_team']}",
                        'old_time': fixture['kickoff_time'],
                        'new_time': current_fixture['kickoff_time']
                    })
            else:
                changes.append({
                    'type': 'fixture_removed',
                    'fixture': f"{fixture['home_team']} vs {fixture['away_team']}"
                })
        
        return {
            'has_changes': len(changes) > 0,
            'changes': changes
        }
    
    def _update_cache(self, fixtures_df: pd.DataFrame):
        """Update the fixture cache with size management"""
        cache_file = "data/cached_fixtures.json"
        os.makedirs("data", exist_ok=True)
        
        fixtures_dict = fixtures_df.to_dict('records')
        
        # Check cache size and cleanup if needed
        if len(self.fixtures_cache) > self.cache_cleanup_threshold:
            self._cleanup_cache()
        
        # Update cache with new data
        self.fixtures_cache.update({
            f"{fixture.get('team_h', '')}_{fixture.get('team_a', '')}_{fixture.get('event', '')}": fixture
            for fixture in fixtures_dict
        })
        
        # Limit cache size
        if len(self.fixtures_cache) > self.max_cache_size:
            self._enforce_cache_limit()
        
        # Save to file
        with open(cache_file, 'w') as f:
            json.dump(fixtures_dict, f, indent=2)
        
        self.logger.info(f"Updated fixture cache with {len(fixtures_dict)} fixtures (cache size: {len(self.fixtures_cache)})")
    
    def _cleanup_cache(self):
        """Clean up old cache entries"""
        if len(self.fixtures_cache) > self.cache_cleanup_threshold:
            # Remove oldest entries (simple FIFO approach)
            keys_to_remove = list(self.fixtures_cache.keys())[:len(self.fixtures_cache) - self.cache_cleanup_threshold]
            for key in keys_to_remove:
                del self.fixtures_cache[key]
            
            self.logger.info(f"Cleaned up {len(keys_to_remove)} old cache entries")
    
    def _enforce_cache_limit(self):
        """Enforce maximum cache size"""
        if len(self.fixtures_cache) > self.max_cache_size:
            # Remove excess entries
            excess_count = len(self.fixtures_cache) - self.max_cache_size
            keys_to_remove = list(self.fixtures_cache.keys())[:excess_count]
            
            for key in keys_to_remove:
                del self.fixtures_cache[key]
            
            self.logger.warning(f"Cache limit exceeded, removed {excess_count} entries")
    
    def get_next_gameweek(self) -> int:
        """Get the next gameweek number"""
        try:
            fixtures_df = self.fetch_current_fixtures()
            
            if fixtures_df.empty:
                return 1
            
            # Get the next gameweek
            current_date = pd.Timestamp.now()
            upcoming_fixtures = fixtures_df[fixtures_df['kickoff_time'] >= current_date]
            
            if not upcoming_fixtures.empty:
                next_gameweek = upcoming_fixtures['event'].min()
                return int(next_gameweek)
            
            return 1
            
        except Exception as e:
            self.logger.error(f"Error getting next gameweek: {str(e)}")
            return 1
    
    def update_prediction_system(self):
        """Update the prediction system with latest fixtures"""
        try:
            self.logger.info("Updating prediction system with latest fixtures...")
            
            # Check for changes
            changes = self.detect_fixture_changes()
            
            if changes['has_changes']:
                self.logger.info("Fixture changes detected - updating predictions...")
                
                # Get next gameweek
                next_gameweek = self.get_next_gameweek()
                
                # Generate new predictions
                self._generate_updated_predictions(next_gameweek)
                
                self.logger.info(f"Updated predictions for Game Week {next_gameweek}")
            else:
                self.logger.info("No fixture changes detected")
                
        except Exception as e:
            self.logger.error(f"Error updating prediction system: {str(e)}")
    
    def _generate_updated_predictions(self, gameweek: int):
        """Generate updated predictions for the given gameweek"""
        # This would integrate with your existing prediction engine
        # For now, just log the action
        self.logger.info(f"Would generate predictions for Game Week {gameweek}")
        
        # In a full implementation, this would:
        # 1. Get fixtures for the gameweek
        # 2. Generate predictions
        # 3. Save to the appropriate gameweek folder
        # 4. Update any existing files

if __name__ == "__main__":
    # Test the fixture updater
    updater = FixtureUpdater()
    
    # Check for changes
    changes = updater.detect_fixture_changes()
    print(f"Fixture changes detected: {changes['has_changes']}")
    
    # Get next gameweek
    next_gw = updater.get_next_gameweek()
    print(f"Next gameweek: {next_gw}") 