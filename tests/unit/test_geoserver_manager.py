"""
Unit tests for GeoServer manager
"""

import pytest
import requests
from unittest.mock import Mock, patch, MagicMock
import json

from src.geospatial.geoserver_manager import GeoServerManager


class TestGeoServerManager:
    """Test cases for GeoServerManager class"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.base_url = "http://localhost:8080/geoserver"
        self.username = "admin"
        self.password = "geoserver"
    
    def create_manager(self):
        """Helper method to create a GeoServerManager without connection test"""
        return GeoServerManager(self.base_url, self.username, self.password, test_connection=False)
    
    @patch('src.geospatial.geoserver_manager.requests.Session')
    def test_init_success(self, mock_session):
        """Test successful initialization"""
        # Mock session setup
        mock_session_instance = Mock()
        mock_session.return_value = mock_session_instance
        
        manager = GeoServerManager(self.base_url, self.username, self.password, test_connection=False)
        
        # Check that session was configured correctly
        mock_session_instance.auth = (self.username, self.password)
        mock_session_instance.headers.update.assert_called()
    
    def test_init_connection_failure(self):
        """Test initialization with connection failure"""
        # This test would require a real GeoServer instance to fail
        # For unit testing, we'll test the _test_connection method directly
        manager = self.create_manager()
        
        # Mock the session to simulate connection failure
        with patch.object(manager.session, 'get') as mock_get:
            mock_get.side_effect = requests.exceptions.RequestException("Connection failed")
            
            with pytest.raises(ConnectionError, match="Cannot connect to GeoServer"):
                manager._test_connection()
    
    @patch('src.geospatial.geoserver_manager.requests.Session')
    def test_create_workspace_success(self, mock_session):
        """Test successful workspace creation"""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 201
        mock_session.return_value.post.return_value = mock_response
        
        manager = self.create_manager()
        
        result = manager.create_workspace("test_workspace")
        
        assert result is True
        mock_session.return_value.post.assert_called_once()
    
    @patch('src.geospatial.geoserver_manager.requests.Session')
    def test_create_workspace_already_exists(self, mock_session):
        """Test workspace creation when it already exists"""
        # Mock conflict response
        mock_response = Mock()
        mock_response.status_code = 409
        mock_session.return_value.post.return_value = mock_response
        
        manager = self.create_manager()
        
        result = manager.create_workspace("test_workspace")
        
        assert result is True  # Should return True for existing workspace
    
    @patch('src.geospatial.geoserver_manager.requests.Session')
    def test_create_workspace_failure(self, mock_session):
        """Test workspace creation failure"""
        # Mock failure response
        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.text = "Internal server error"
        mock_session.return_value.post.return_value = mock_response
        
        manager = self.create_manager()
        
        result = manager.create_workspace("test_workspace")
        
        assert result is False
    
    @patch('src.geospatial.geoserver_manager.requests.Session')
    def test_create_datastore_success(self, mock_session):
        """Test successful datastore creation"""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 201
        mock_session.return_value.post.return_value = mock_response
        
        manager = self.create_manager()
        
        result = manager.create_datastore(
            "test_workspace", "test_datastore",
            "localhost", 5432, "testdb", "user", "password"
        )
        
        assert result is True
        mock_session.return_value.post.assert_called_once()
        
        # Check that the request data contains correct parameters
        call_args = mock_session.return_value.post.call_args
        request_data = json.loads(call_args[1]['data'])
        assert request_data['dataStore']['name'] == 'test_datastore'
        assert request_data['dataStore']['type'] == 'PostGIS'
    
    @patch('src.geospatial.geoserver_manager.requests.Session')
    def test_publish_featuretype_success(self, mock_session):
        """Test successful feature type publishing"""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 201
        mock_session.return_value.post.return_value = mock_response
        
        manager = self.create_manager()
        
        result = manager.publish_featuretype(
            "test_workspace", "test_datastore", "test_table"
        )
        
        assert result is True
        mock_session.return_value.post.assert_called_once()
        
        # Check that the request data contains correct parameters
        call_args = mock_session.return_value.post.call_args
        request_data = json.loads(call_args[1]['data'])
        assert request_data['featureType']['name'] == 'test_table'
        assert request_data['featureType']['nativeName'] == 'test_table'
        assert request_data['featureType']['srs'] == 'EPSG:4326'
    
    @patch('src.geospatial.geoserver_manager.requests.Session')
    def test_publish_featuretype_custom_name(self, mock_session):
        """Test feature type publishing with custom name"""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 201
        mock_session.return_value.post.return_value = mock_response
        
        manager = self.create_manager()
        
        result = manager.publish_featuretype(
            "test_workspace", "test_datastore", "test_table", "custom_name"
        )
        
        assert result is True
        
        # Check that the request data contains custom name
        call_args = mock_session.return_value.post.call_args
        request_data = json.loads(call_args[1]['data'])
        assert request_data['featureType']['name'] == 'custom_name'
        assert request_data['featureType']['nativeName'] == 'test_table'
    
    @patch('src.geospatial.geoserver_manager.requests.Session')
    def test_get_layer_info_success(self, mock_session):
        """Test successful layer info retrieval"""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "layer": {
                "name": "test_layer",
                "type": "VECTOR"
            }
        }
        mock_session.return_value.get.return_value = mock_response
        
        manager = self.create_manager()
        
        result = manager.get_layer_info("test_workspace", "test_layer")
        
        assert result is not None
        assert result["layer"]["name"] == "test_layer"
        assert result["layer"]["type"] == "VECTOR"
    
    @patch('src.geospatial.geoserver_manager.requests.Session')
    def test_get_layer_info_not_found(self, mock_session):
        """Test layer info retrieval for non-existent layer"""
        # Mock not found response
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.text = "Layer not found"
        mock_session.return_value.get.return_value = mock_response
        
        manager = self.create_manager()
        
        result = manager.get_layer_info("test_workspace", "non_existent_layer")
        
        assert result is None
    
    @patch('requests.get')
    def test_get_wms_capabilities_success(self, mock_get):
        """Test successful WMS capabilities retrieval"""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = "<WMS_Capabilities>...</WMS_Capabilities>"
        mock_get.return_value = mock_response
        
        manager = self.create_manager()
        
        result = manager.get_wms_capabilities()
        
        assert result is not None
        assert "<WMS_Capabilities>" in result
        mock_get.assert_called_once()
    
    @patch('requests.get')
    def test_get_wms_capabilities_with_workspace(self, mock_get):
        """Test WMS capabilities retrieval with workspace"""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = "<WMS_Capabilities>...</WMS_Capabilities>"
        mock_get.return_value = mock_response
        
        manager = self.create_manager()
        
        result = manager.get_wms_capabilities("test_workspace")
        
        assert result is not None
        mock_get.assert_called_once()
        
        # Check that workspace was included in URL
        call_args = mock_get.call_args
        assert "/test_workspace" in call_args[0][0]
    
    @patch('src.geospatial.geoserver_manager.requests.Session')
    def test_get_workspace_list_success(self, mock_session):
        """Test successful workspace list retrieval"""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "workspaces": {
                "workspace": [
                    {"name": "workspace1"},
                    {"name": "workspace2"}
                ]
            }
        }
        mock_session.return_value.get.return_value = mock_response
        
        manager = self.create_manager()
        
        result = manager.get_workspace_list()
        
        assert result == ["workspace1", "workspace2"]
    
    @patch('src.geospatial.geoserver_manager.requests.Session')
    def test_get_workspace_list_empty(self, mock_session):
        """Test workspace list retrieval with no workspaces"""
        # Mock successful response with empty list
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "workspaces": {
                "workspace": []
            }
        }
        mock_session.return_value.get.return_value = mock_response
        
        manager = self.create_manager()
        
        result = manager.get_workspace_list()
        
        assert result == []
    
    @patch('src.geospatial.geoserver_manager.GeoServerManager.create_style')
    @patch('src.geospatial.geoserver_manager.GeoServerManager.create_workspace')
    @patch('src.geospatial.geoserver_manager.GeoServerManager.create_datastore')
    @patch('src.geospatial.geoserver_manager.GeoServerManager.publish_featuretype')
    def test_setup_climaris_workspace_success(self, mock_publish, mock_datastore, mock_workspace, mock_style):
        """Test successful Climaris workspace setup"""
        # Mock all operations to succeed
        mock_workspace.return_value = True
        mock_datastore.return_value = True
        mock_publish.return_value = True
        mock_style.return_value = True
        
        manager = self.create_manager()
        
        result = manager.setup_climaris_workspace(
            "localhost", 5432, "climaris", "user", "password"
        )
        
        assert result is True
        
        # Check that all operations were called
        mock_workspace.assert_called_once_with("climaris")
        mock_datastore.assert_called_once_with(
            "climaris", "climaris_postgis",
            "localhost", 5432, "climaris", "user", "password"
        )
        
        # Check that style was created
        mock_style.assert_called_once()
        
        # Check that all layers were published
        assert mock_publish.call_count == 3
        expected_layers = [
            "bronze_climate_data",
            "silver_climate_measurements",
            "gold_climate_risk_indicators"
        ]
        for layer in expected_layers:
            mock_publish.assert_any_call("climaris", "climaris_postgis", layer)
    
    @patch('src.geospatial.geoserver_manager.GeoServerManager.create_workspace')
    def test_setup_climaris_workspace_workspace_failure(self, mock_workspace):
        """Test Climaris workspace setup with workspace creation failure"""
        # Mock workspace creation to fail
        mock_workspace.return_value = False
        
        manager = self.create_manager()
        
        result = manager.setup_climaris_workspace(
            "localhost", 5432, "climaris", "user", "password"
        )
        
        assert result is False
        mock_workspace.assert_called_once_with("climaris")
    
    @patch('src.geospatial.geoserver_manager.GeoServerManager.create_workspace')
    @patch('src.geospatial.geoserver_manager.GeoServerManager.create_datastore')
    def test_setup_climaris_workspace_datastore_failure(self, mock_datastore, mock_workspace):
        """Test Climaris workspace setup with datastore creation failure"""
        # Mock workspace creation to succeed, datastore to fail
        mock_workspace.return_value = True
        mock_datastore.return_value = False
        
        manager = self.create_manager()
        
        result = manager.setup_climaris_workspace(
            "localhost", 5432, "climaris", "user", "password"
        )
        
        assert result is False
        mock_workspace.assert_called_once_with("climaris")
        mock_datastore.assert_called_once()
    
    @patch('src.geospatial.geoserver_manager.requests.Session')
    def test_request_exception_handling(self, mock_session):
        """Test handling of request exceptions"""
        # Mock request exception
        mock_session.return_value.post.side_effect = requests.exceptions.RequestException("Network error")
        
        manager = self.create_manager()
        
        result = manager.create_workspace("test_workspace")
        
        assert result is False
    
    def test_url_normalization(self):
        """Test that URLs are properly normalized"""
        with patch('src.geospatial.geoserver_manager.requests.Session') as mock_session:
            # Mock successful connection test
            mock_response = Mock()
            mock_response.raise_for_status.return_value = None
            mock_session.return_value.get.return_value = mock_response
            
            # Test with trailing slash
            manager = GeoServerManager("http://localhost:8080/geoserver/", self.username, self.password, test_connection=False)
            assert manager.base_url == "http://localhost:8080/geoserver"
            
            # Test without trailing slash
            manager = GeoServerManager("http://localhost:8080/geoserver", self.username, self.password, test_connection=False)
            assert manager.base_url == "http://localhost:8080/geoserver"
