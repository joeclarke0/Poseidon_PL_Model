"""
Premier League Data Scraper
Collects historical match data, team statistics, and player information
"""

import requests
import pandas as pd
import time
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging
from tqdm import tqdm

class PremierLeagueScraper:
    def __init__(self, api_key: str = None, base_url: str = "https://api.football-data.org/v2"):
        self.api_key = api_key
        self.base_url = base_url
        self.headers = {'X-Auth-Token': api_key} if api_key else {}
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
    def get_season_matches(self, season: int) -> pd.DataFrame:
        """Get all matches for a specific season"""
        try:
            url = f"{self.base_url}/competitions/PL/matches"
            params = {'season': season}
            
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            matches = data.get('matches', [])
            
            # Convert to DataFrame
            df = pd.DataFrame(matches)
            
            # Clean and process data
            if not df.empty:
                df['season'] = season
                df['utcDate'] = pd.to_datetime(df['utcDate'])
                df['date'] = df['utcDate'].dt.date
                
                # Extract team information
                df['home_team'] = df['homeTeam'].apply(lambda x: x.get('name', ''))
                df['away_team'] = df['awayTeam'].apply(lambda x: x.get('name', ''))
                df['home_team_id'] = df['homeTeam'].apply(lambda x: x.get('id', ''))
                df['away_team_id'] = df['awayTeam'].apply(lambda x: x.get('id', ''))
                
                # Extract scores
                df['home_score'] = df['score'].apply(lambda x: x.get('fullTime', {}).get('home', None))
                df['away_score'] = df['score'].apply(lambda x: x.get('fullTime', {}).get('away', None))
                
                # Determine match result
                df['result'] = df.apply(self._determine_result, axis=1)
                
                # Drop unnecessary columns
                columns_to_drop = ['homeTeam', 'awayTeam', 'score', 'referees']
                df = df.drop(columns=[col for col in columns_to_drop if col in df.columns])
                
            return df
            
        except Exception as e:
            self.logger.error(f"Error fetching season {season} matches: {str(e)}")
            return pd.DataFrame()
    
    def _determine_result(self, row):
        """Determine match result (H, A, D)"""
        home_score = row['home_score']
        away_score = row['away_score']
        
        if pd.isna(home_score) or pd.isna(away_score):
            return None
        
        if home_score > away_score:
            return 'H'  # Home win
        elif away_score > home_score:
            return 'A'  # Away win
        else:
            return 'D'  # Draw
    
    def get_team_stats(self, season: int) -> pd.DataFrame:
        """Get team statistics for a season"""
        try:
            url = f"{self.base_url}/competitions/PL/standings"
            params = {'season': season}
            
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            standings = data.get('standings', [])
            
            if standings:
                # Get the overall standings (not home/away specific)
                overall_standings = [s for s in standings if s['type'] == 'TOTAL'][0]
                teams = overall_standings.get('table', [])
                
                df = pd.DataFrame(teams)
                
                if not df.empty:
                    df['season'] = season
                    # Extract team information
                    df['team_name'] = df['team'].apply(lambda x: x.get('name', ''))
                    df['team_id'] = df['team'].apply(lambda x: x.get('id', ''))
                    
                    # Drop the team object column
                    df = df.drop(columns=['team'])
                    
                return df
            
            return pd.DataFrame()
            
        except Exception as e:
            self.logger.error(f"Error fetching team stats for season {season}: {str(e)}")
            return pd.DataFrame()
    
    def get_player_stats(self, season: int) -> pd.DataFrame:
        """Get player statistics for a season"""
        # This would require additional API endpoints or web scraping
        # For now, return empty DataFrame
        self.logger.info("Player stats collection not implemented yet")
        return pd.DataFrame()
    
    def get_head_to_head(self, team1_id: int, team2_id: int, limit: int = 10) -> pd.DataFrame:
        """Get head-to-head matches between two teams"""
        try:
            url = f"{self.base_url}/teams/{team1_id}/matches"
            params = {
                'limit': limit,
                'dateFrom': '2018-01-01',  # Get recent matches
                'dateTo': datetime.now().strftime('%Y-%m-%d')
            }
            
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            matches = data.get('matches', [])
            
            # Filter matches against team2
            h2h_matches = []
            for match in matches:
                home_team_id = match.get('homeTeam', {}).get('id')
                away_team_id = match.get('awayTeam', {}).get('id')
                
                if (home_team_id == team2_id or away_team_id == team2_id):
                    h2h_matches.append(match)
            
            if h2h_matches:
                df = pd.DataFrame(h2h_matches)
                df['utcDate'] = pd.to_datetime(df['utcDate'])
                df['home_team'] = df['homeTeam'].apply(lambda x: x.get('name', ''))
                df['away_team'] = df['awayTeam'].apply(lambda x: x.get('name', ''))
                df['home_score'] = df['score'].apply(lambda x: x.get('fullTime', {}).get('home', None))
                df['away_score'] = df['score'].apply(lambda x: x.get('fullTime', {}).get('away', None))
                df['result'] = df.apply(self._determine_result, axis=1)
                
                return df
            
            return pd.DataFrame()
            
        except Exception as e:
            self.logger.error(f"Error fetching head-to-head data: {str(e)}")
            return pd.DataFrame()
    
    def collect_historical_data(self, seasons: List[int], output_dir: str = "data/raw"):
        """Collect historical data for multiple seasons"""
        os.makedirs(output_dir, exist_ok=True)
        
        all_matches = []
        all_standings = []
        
        for season in tqdm(seasons, desc="Collecting historical data"):
            self.logger.info(f"Collecting data for season {season}")
            
            # Get matches
            matches_df = self.get_season_matches(season)
            if not matches_df.empty:
                all_matches.append(matches_df)
            
            # Get standings
            standings_df = self.get_team_stats(season)
            if not standings_df.empty:
                all_standings.append(standings_df)
            
            # Rate limiting
            time.sleep(1)
        
        # Combine all data
        if all_matches:
            combined_matches = pd.concat(all_matches, ignore_index=True)
            combined_matches.to_csv(f"{output_dir}/historical_matches.csv", index=False)
            self.logger.info(f"Saved {len(combined_matches)} matches to {output_dir}/historical_matches.csv")
        
        if all_standings:
            combined_standings = pd.concat(all_standings, ignore_index=True)
            combined_standings.to_csv(f"{output_dir}/historical_standings.csv", index=False)
            self.logger.info(f"Saved {len(combined_standings)} standings records to {output_dir}/historical_standings.csv")
    
    def get_current_season_data(self, season: int = None) -> Dict[str, pd.DataFrame]:
        """Get current season data (matches and standings)"""
        if season is None:
            season = datetime.now().year
        
        matches_df = self.get_season_matches(season)
        standings_df = self.get_team_stats(season)
        
        return {
            'matches': matches_df,
            'standings': standings_df
        }
    
    def update_weekly_data(self, output_dir: str = "data/raw"):
        """Update data with latest matches and standings"""
        current_season = datetime.now().year
        
        # Get current data
        current_data = self.get_current_season_data(current_season)
        
        # Save updated data
        os.makedirs(output_dir, exist_ok=True)
        
        if not current_data['matches'].empty:
            current_data['matches'].to_csv(f"{output_dir}/current_matches.csv", index=False)
            self.logger.info("Updated current matches data")
        
        if not current_data['standings'].empty:
            current_data['standings'].to_csv(f"{output_dir}/current_standings.csv", index=False)
            self.logger.info("Updated current standings data")

if __name__ == "__main__":
    # Example usage
    scraper = PremierLeagueScraper()
    
    # Collect historical data
    seasons = [2020, 2021, 2022, 2023, 2024]
    scraper.collect_historical_data(seasons)
    
    # Update current data
    scraper.update_weekly_data() 