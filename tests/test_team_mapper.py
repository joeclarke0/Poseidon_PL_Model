#!/usr/bin/env python3
"""
Unit tests for TeamMapper class
"""

import pytest
import tempfile
import json
import os
from unittest.mock import Mock, patch
import sys

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from data_collection.team_mapper import TeamMapper

class TestTeamMapper:
    """Test cases for TeamMapper class"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.team_mapper = TeamMapper()
        self.team_mapper.cache_file = tempfile.mktemp()
    
    def teardown_method(self):
        """Clean up test fixtures"""
        if os.path.exists(self.team_mapper.cache_file):
            os.remove(self.team_mapper.cache_file)
    
    def test_fallback_mapping(self):
        """Test fallback team mapping"""
        mapping = self.team_mapper._get_fallback_mapping()
        
        assert isinstance(mapping, dict)
        assert len(mapping) == 20  # 20 Premier League teams
        assert 11 in mapping  # Liverpool
        assert mapping[11] == 'Liverpool'
        assert 13 in mapping  # Manchester City
        assert mapping[13] == 'Manchester City'
    
    def test_get_team_name_valid_id(self):
        """Test getting team name with valid ID"""
        team_name = self.team_mapper.get_team_name(11)
        assert team_name == 'Liverpool'
    
    def test_get_team_name_invalid_id(self):
        """Test getting team name with invalid ID"""
        team_name = self.team_mapper.get_team_name(999)
        assert team_name == 'Unknown Team 999'
    
    def test_get_team_id_valid_name(self):
        """Test getting team ID with valid name"""
        team_id = self.team_mapper.get_team_id("Liverpool")
        assert team_id == 11
    
    def test_get_team_id_invalid_name(self):
        """Test getting team ID with invalid name"""
        team_id = self.team_mapper.get_team_id("Invalid Team")
        assert team_id is None
    
    def test_get_team_id_case_insensitive(self):
        """Test getting team ID is case insensitive"""
        team_id = self.team_mapper.get_team_id("liverpool")
        assert team_id == 11
    
    @patch('requests.get')
    def test_fetch_current_teams_success(self, mock_get):
        """Test successful API fetch"""
        # Mock successful response
        mock_response = Mock()
        mock_response.json.return_value = {
            'teams': [
                {'id': 11, 'name': 'Liverpool'},
                {'id': 13, 'name': 'Manchester City'}
            ]
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        result = self.team_mapper.fetch_current_teams()
        
        assert isinstance(result, dict)
        assert len(result) == 2
        assert result[11] == 'Liverpool'
        assert result[13] == 'Manchester City'
    
    @patch('requests.get')
    def test_fetch_current_teams_timeout(self, mock_get):
        """Test API timeout handling"""
        from requests.exceptions import Timeout
        
        mock_get.side_effect = Timeout("Request timed out")
        
        result = self.team_mapper.fetch_current_teams()
        
        # Should return fallback mapping
        assert isinstance(result, dict)
        assert len(result) == 20
    
    @patch('requests.get')
    def test_fetch_current_teams_connection_error(self, mock_get):
        """Test connection error handling"""
        from requests.exceptions import ConnectionError
        
        mock_get.side_effect = ConnectionError("Connection failed")
        
        result = self.team_mapper.fetch_current_teams()
        
        # Should return fallback mapping
        assert isinstance(result, dict)
        assert len(result) == 20
    
    def test_save_and_load_cache(self):
        """Test cache save and load functionality"""
        test_mapping = {11: 'Liverpool', 13: 'Manchester City'}
        
        # Save cache
        self.team_mapper.save_mapping_cache(test_mapping)
        
        # Load cache
        loaded_mapping = self.team_mapper.load_cached_mapping()
        
        assert loaded_mapping == test_mapping
    
    def test_validate_team_names_valid(self):
        """Test team name validation with valid data"""
        import pandas as pd
        
        test_df = pd.DataFrame({
            'home_team': ['Liverpool', 'Manchester City'],
            'away_team': ['Arsenal', 'Chelsea']
        })
        
        result = self.team_mapper.validate_team_names(test_df)
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 2
    
    def test_validate_team_names_invalid(self):
        """Test team name validation with invalid data"""
        import pandas as pd
        
        test_df = pd.DataFrame({
            'home_team': ['Invalid Team', 'Liverpool'],
            'away_team': ['Another Invalid', 'Manchester City']
        })
        
        result = self.team_mapper.validate_team_names(test_df)
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 2
    
    def test_get_team_mapping_with_cache(self):
        """Test getting team mapping uses cache when available"""
        test_mapping = {11: 'Liverpool', 13: 'Manchester City'}
        self.team_mapper.save_mapping_cache(test_mapping)
        
        # Mock the fetch method to ensure it's not called
        with patch.object(self.team_mapper, 'fetch_current_teams') as mock_fetch:
            result = self.team_mapper.get_team_mapping()
            
            # Should not call fetch_current_teams
            mock_fetch.assert_not_called()
            assert result == test_mapping
    
    def test_get_team_mapping_force_refresh(self):
        """Test force refresh of team mapping"""
        test_mapping = {11: 'Liverpool', 13: 'Manchester City'}
        self.team_mapper.save_mapping_cache(test_mapping)
        
        with patch.object(self.team_mapper, 'fetch_current_teams') as mock_fetch:
            mock_fetch.return_value = {14: 'Manchester United'}
            
            result = self.team_mapper.get_team_mapping(force_refresh=True)
            
            # Should call fetch_current_teams
            mock_fetch.assert_called_once()
            assert result == {14: 'Manchester United'}

if __name__ == "__main__":
    pytest.main([__file__]) 