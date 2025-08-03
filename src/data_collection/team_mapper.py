#!/usr/bin/env python3
"""
Dynamic Team Mapping System for Premier League Predictions
Fetches current team data from FPL API and handles team changes automatically
"""

import requests
import pandas as pd
import json
import os
import logging
from typing import Dict, Optional
from datetime import datetime

class TeamMapper:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.fpl_api_base = "https://fantasy.premierleague.com/api"
        self.teams_endpoint = f"{self.fpl_api_base}/bootstrap-static/"
        self.cache_file = "data/team_mapping.json"
        self.team_mapping = {}
        self.last_update = None
        
    def fetch_current_teams(self) -> Dict[int, str]:
        """Fetch current team data from FPL API with comprehensive error handling"""
        import time
        from requests.exceptions import RequestException, Timeout, ConnectionError
        
        max_retries = 3
        retry_delay = 2
        
        for attempt in range(max_retries):
            try:
                self.logger.info(f"Fetching current team data from FPL API (attempt {attempt + 1}/{max_retries})...")
                
                response = requests.get(
                    self.teams_endpoint, 
                    timeout=10,
                    headers={'User-Agent': 'PremierLeaguePredictor/1.0'}
                )
                response.raise_for_status()
                
                data = response.json()
                teams_data = data.get('teams', [])
                
                if not teams_data:
                    raise ValueError("No teams data received from API")
                
                # Create team mapping
                team_mapping = {}
                for team in teams_data:
                    team_id = team.get('id')
                    team_name = team.get('name')
                    
                    if team_id is None or team_name is None:
                        self.logger.warning(f"Skipping invalid team data: {team}")
                        continue
                    
                    team_mapping[team_id] = team_name
                    self.logger.info(f"Team {team_id}: {team_name}")
                
                if not team_mapping:
                    raise ValueError("No valid teams found in API response")
                
                self.logger.info(f"Successfully fetched {len(team_mapping)} teams")
                return team_mapping
                
            except Timeout:
                self.logger.warning(f"API request timed out (attempt {attempt + 1})")
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    retry_delay *= 2  # Exponential backoff
                    
            except ConnectionError:
                self.logger.warning(f"Connection error (attempt {attempt + 1})")
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    retry_delay *= 2
                    
            except RequestException as e:
                self.logger.error(f"Request error: {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    retry_delay *= 2
                    
            except (ValueError, KeyError, TypeError) as e:
                self.logger.error(f"Data parsing error: {str(e)}")
                break  # Don't retry for data errors
                
            except Exception as e:
                self.logger.error(f"Unexpected error: {str(e)}")
                break
        
        self.logger.error("All API attempts failed, using fallback mapping")
        return self._get_fallback_mapping()
    
    def _get_fallback_mapping(self) -> Dict[int, str]:
        """Fallback team mapping for 2025/26 season"""
        return {
            1: 'Arsenal',
            2: 'Aston Villa', 
            3: 'AFC Bournemouth',
            4: 'Brentford',
            5: 'Brighton & Hove Albion',
            6: 'Burnley',
            7: 'Chelsea',
            8: 'Crystal Palace',
            9: 'Everton',
            10: 'Fulham',
            11: 'Liverpool',
            12: 'Luton Town',
            13: 'Manchester City',
            14: 'Manchester United',
            15: 'Newcastle United',
            16: 'Nottingham Forest',
            17: 'Sheffield United',
            18: 'Tottenham Hotspur',
            19: 'West Ham United',
            20: 'Wolverhampton Wanderers'
        }
    
    def load_cached_mapping(self) -> Dict[int, str]:
        """Load team mapping from cache"""
        try:
            if os.path.exists(self.cache_file):
                with open(self.cache_file, 'r') as f:
                    cached_data = json.load(f)
                    self.last_update = cached_data.get('last_update')
                    return cached_data.get('teams', {})
            return {}
        except Exception as e:
            self.logger.error(f"Error loading cached mapping: {str(e)}")
            return {}
    
    def save_mapping_cache(self, team_mapping: Dict[int, str]):
        """Save team mapping to cache"""
        try:
            os.makedirs("data", exist_ok=True)
            
            cache_data = {
                'teams': team_mapping,
                'last_update': datetime.now().isoformat(),
                'season': '2025/26'
            }
            
            with open(self.cache_file, 'w') as f:
                json.dump(cache_data, f, indent=2)
                
            self.logger.info("Team mapping cache updated")
            
        except Exception as e:
            self.logger.error(f"Error saving mapping cache: {str(e)}")
    
    def get_team_mapping(self, force_refresh: bool = False) -> Dict[int, str]:
        """Get current team mapping, with caching"""
        try:
            # Check if we need to refresh (older than 24 hours or forced)
            if not force_refresh:
                cached_mapping = self.load_cached_mapping()
                if cached_mapping and self.last_update:
                    last_update = datetime.fromisoformat(self.last_update)
                    if (datetime.now() - last_update).days < 1:
                        self.logger.info("Using cached team mapping")
                        return cached_mapping
            
            # Fetch fresh data
            self.logger.info("Fetching fresh team data...")
            team_mapping = self.fetch_current_teams()
            
            if team_mapping:
                self.save_mapping_cache(team_mapping)
                return team_mapping
            else:
                # Use cached if available, otherwise fallback
                cached_mapping = self.load_cached_mapping()
                if cached_mapping:
                    return cached_mapping
                else:
                    return self._get_fallback_mapping()
                    
        except Exception as e:
            self.logger.error(f"Error getting team mapping: {str(e)}")
            return self._get_fallback_mapping()
    
    def get_team_name(self, team_id: int) -> str:
        """Get team name by ID"""
        mapping = self.get_team_mapping()
        return mapping.get(team_id, f"Unknown Team {team_id}")
    
    def get_team_id(self, team_name: str) -> Optional[int]:
        """Get team ID by name"""
        mapping = self.get_team_mapping()
        for team_id, name in mapping.items():
            if name.lower() == team_name.lower():
                return team_id
        return None
    
    def validate_team_names(self, fixtures_df: pd.DataFrame) -> pd.DataFrame:
        """Validate and correct team names in fixtures DataFrame"""
        try:
            mapping = self.get_team_mapping()
            
            # Create reverse mapping for validation
            name_to_id = {name.lower(): team_id for team_id, name in mapping.items()}
            
            # Validate home teams
            for idx, row in fixtures_df.iterrows():
                home_team = row.get('home_team', '')
                away_team = row.get('away_team', '')
                
                # Handle NaN values
                if pd.isna(home_team) or pd.isna(away_team):
                    continue
                
                # Check if team names are valid
                if str(home_team).lower() not in name_to_id:
                    self.logger.warning(f"Unknown home team: {home_team}")
                    
                if str(away_team).lower() not in name_to_id:
                    self.logger.warning(f"Unknown away team: {away_team}")
            
            return fixtures_df
            
        except Exception as e:
            self.logger.error(f"Error validating team names: {str(e)}")
            return fixtures_df

if __name__ == "__main__":
    # Test the team mapper
    mapper = TeamMapper()
    
    # Get current team mapping
    mapping = mapper.get_team_mapping()
    print(f"Current teams: {len(mapping)}")
    
    # Test team name lookup
    team_name = mapper.get_team_name(11)  # Liverpool
    print(f"Team 11: {team_name}")
    
    # Test team ID lookup
    team_id = mapper.get_team_id("Liverpool")
    print(f"Liverpool ID: {team_id}") 