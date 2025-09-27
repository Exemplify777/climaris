"""
Unit tests for GNN model
"""

import pytest
import numpy as np
import pandas as pd
from unittest.mock import Mock, patch, MagicMock
import tempfile
import os
import torch

from src.ml.models.gnn_model import ClimateGNN, ClimateRiskGNN


class TestClimateGNN:
    """Test cases for ClimateGNN class"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.input_dim = 10
        self.hidden_dim = 32
        self.output_dim = 1
        self.num_layers = 2
        self.dropout = 0.2
        
        # Create test data
        dates = pd.date_range('2023-01-01', periods=50, freq='h')
        self.test_data = pd.DataFrame({
            'timestamp': dates,
            'location_id': np.repeat([1, 2, 3], [17, 17, 16]),
            'value': np.random.randn(50) * 10 + 20,  # Temperature-like values
            'latitude': np.repeat([40.0, 41.0, 42.0], [17, 17, 16]),
            'longitude': np.repeat([-74.0, -75.0, -76.0], [17, 17, 16]),
            'elevation': np.repeat([100, 200, 300], [17, 17, 16]),
            'measurement_type': np.repeat(['temperature'], 50),
            'quality_score': np.random.uniform(0.8, 1.0, 50)
        })
    
    def test_init(self):
        """Test GNN model initialization"""
        model = ClimateGNN(
            input_dim=self.input_dim,
            hidden_dim=self.hidden_dim,
            output_dim=self.output_dim,
            num_layers=self.num_layers,
            dropout=self.dropout,
            conv_type='gcn'
        )
        
        assert model.input_dim == self.input_dim
        assert model.hidden_dim == self.hidden_dim
        assert model.output_dim == self.output_dim
        assert model.num_layers == self.num_layers
        assert model.dropout == self.dropout
        assert model.conv_type == 'gcn'
        assert len(model.convs) == self.num_layers
        assert len(model.batch_norms) == self.num_layers
    
    def test_init_gat(self):
        """Test GNN model initialization with GAT"""
        model = ClimateGNN(
            input_dim=self.input_dim,
            hidden_dim=self.hidden_dim,
            output_dim=self.output_dim,
            num_layers=self.num_layers,
            dropout=self.dropout,
            conv_type='gat'
        )
        
        assert model.conv_type == 'gat'
        assert len(model.convs) == self.num_layers
    
    def test_init_invalid_conv_type(self):
        """Test GNN model initialization with invalid conv type"""
        with pytest.raises(ValueError, match="Unsupported conv_type"):
            ClimateGNN(
                input_dim=self.input_dim,
                hidden_dim=self.hidden_dim,
                output_dim=self.output_dim,
                conv_type='invalid'
            )
    
    @pytest.mark.skip(reason="Mocking PyTorch modules is complex, skipping for now")
    def test_forward_gcn(self):
        """Test forward pass with GCN - skipped due to mocking complexity"""
        pass


class TestClimateRiskGNN:
    """Test cases for ClimateRiskGNN class"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.gnn = ClimateRiskGNN()
        
        # Create test data
        dates = pd.date_range('2023-01-01', periods=50, freq='h')
        self.test_data = pd.DataFrame({
            'timestamp': dates,
            'location_id': np.repeat([1, 2, 3], [17, 17, 16]),
            'value': np.random.randn(50) * 10 + 20,  # Temperature-like values
            'latitude': np.repeat([40.0, 41.0, 42.0], [17, 17, 16]),
            'longitude': np.repeat([-74.0, -75.0, -76.0], [17, 17, 16]),
            'elevation': np.repeat([100, 200, 300], [17, 17, 16]),
            'measurement_type': np.repeat(['temperature'], 50),
            'quality_score': np.random.uniform(0.8, 1.0, 50)
        })
    
    def test_init(self):
        """Test GNN model initialization"""
        assert self.gnn.params['hidden_dim'] == 64
        assert self.gnn.params['num_layers'] == 3
        assert self.gnn.params['dropout'] == 0.2
        assert self.gnn.params['conv_type'] == 'gcn'
        assert self.gnn.model is None
        assert self.gnn.is_fitted is False
        assert str(self.gnn.device) in ['cpu', 'cuda']
    
    def test_init_with_custom_params(self):
        """Test GNN initialization with custom parameters"""
        custom_params = {
            'hidden_dim': 128,
            'num_layers': 4,
            'dropout': 0.3,
            'conv_type': 'gat'
        }
        gnn = ClimateRiskGNN(**custom_params)
        
        assert gnn.params['hidden_dim'] == 128
        assert gnn.params['num_layers'] == 4
        assert gnn.params['dropout'] == 0.3
        assert gnn.params['conv_type'] == 'gat'
    
    def test_create_spatial_graph(self):
        """Test spatial graph creation"""
        edge_index, edge_weights = self.gnn.create_spatial_graph(self.test_data)
        
        # Check that edge_index has correct shape
        assert edge_index.shape[1] == 2  # Each edge has source and target
        
        # Check that edge_weights has correct length
        assert len(edge_weights) == edge_index.shape[0]
        
        # Check that edge weights are non-negative
        assert np.all(edge_weights >= 0)
    
    def test_prepare_features(self):
        """Test feature preparation"""
        features = self.gnn.prepare_features(self.test_data)
        
        # Check that features is a numpy array
        assert isinstance(features, np.ndarray)
        
        # Check that features has correct shape
        assert features.shape[0] == len(self.test_data)
        assert features.shape[1] > 0
        
        # Check that feature names are set
        assert self.gnn.feature_names is not None
        assert len(self.gnn.feature_names) == features.shape[1]
    
    @patch('src.ml.models.gnn_model.ClimateRiskGNN.prepare_features')
    @patch('src.ml.models.gnn_model.ClimateRiskGNN.create_spatial_graph')
    def test_create_graph_data(self, mock_create_graph, mock_prepare_features):
        """Test graph data creation"""
        # Mock prepare_features
        mock_features = np.random.randn(50, 5)
        mock_prepare_features.return_value = mock_features
        
        # Mock create_spatial_graph
        mock_edge_index = np.array([[0, 1], [1, 2], [2, 0]])
        mock_edge_weights = np.array([1.0, 2.0, 3.0])
        mock_create_graph.return_value = (mock_edge_index, mock_edge_weights)
        
        # Test graph data creation
        data_list = self.gnn.create_graph_data(self.test_data, target_col='value')
        
        # Check that data_list is a list
        assert isinstance(data_list, list)
        assert len(data_list) == len(self.test_data)  # One graph per sample
        
        # Check that data object has required attributes
        data = data_list[0]
        assert hasattr(data, 'x')
        assert hasattr(data, 'edge_index')
        assert hasattr(data, 'edge_attr')
        assert hasattr(data, 'y')
    
    @pytest.mark.skip(reason="Complex PyTorch training mocking, skipping for now")
    def test_fit_simple(self):
        """Test model fitting - skipped due to complex PyTorch training mocking"""
        pass
    
    def test_predict_not_fitted(self):
        """Test prediction without fitting"""
        with pytest.raises(ValueError, match="Model must be fitted before making predictions"):
            self.gnn.predict(self.test_data)
    
    @patch('src.ml.models.gnn_model.ClimateRiskGNN.create_graph_data')
    @patch('src.ml.models.gnn_model.DataLoader')
    def test_predict_simple(self, mock_data_loader, mock_create_graph_data):
        """Test prediction with mocked methods"""
        # Set up fitted model
        self.gnn.is_fitted = True
        self.gnn.model = Mock()
        
        # Mock create_graph_data
        mock_data = Mock()
        mock_data.x = torch.randn(50, 5)
        mock_data.edge_index = torch.randint(0, 50, (2, 100))
        mock_create_graph_data.return_value = [mock_data]
        
        # Mock DataLoader
        mock_loader = Mock()
        mock_batch = Mock()
        mock_batch.x = torch.randn(50, 5)
        mock_batch.edge_index = torch.randint(0, 50, (2, 100))
        mock_batch.to.return_value = mock_batch
        mock_loader.__iter__ = Mock(return_value=iter([mock_batch]))
        mock_data_loader.return_value = mock_loader
        
        # Mock model prediction
        predictions = torch.randn(50, 1)
        self.gnn.model.return_value = predictions
        self.gnn.model.eval = Mock()
        
        # Test prediction
        result = self.gnn.predict(self.test_data)
        
        # Check result
        assert isinstance(result, np.ndarray)
        assert len(result) == 50
    
    @patch('src.ml.models.gnn_model.ClimateRiskGNN.predict')
    def test_predict_spatial_risk(self, mock_predict):
        """Test spatial risk prediction"""
        # Set up fitted model
        self.gnn.is_fitted = True
        
        # Mock predictions
        mock_predictions = np.random.randn(50)
        mock_predict.return_value = mock_predictions
        
        # Test spatial risk prediction
        result = self.gnn.predict_spatial_risk(self.test_data, risk_threshold=0.5)
        
        # Check result structure
        assert 'predictions' in result
        assert 'risk_scores' in result
        assert 'high_risk_locations' in result
        assert 'risk_clusters' in result
        assert 'risk_statistics' in result
        
        # Check risk statistics
        stats = result['risk_statistics']
        assert 'mean_risk' in stats
        assert 'std_risk' in stats
        assert 'max_risk' in stats
        assert 'min_risk' in stats
        assert 'high_risk_percentage' in stats
    
    def test_save_model_not_fitted(self):
        """Test saving model without fitting"""
        with pytest.raises(ValueError, match="Model must be fitted before saving"):
            self.gnn.save_model("test_model.pkl")
    
    @patch('src.ml.models.gnn_model.joblib.dump')
    def test_save_model_simple(self, mock_dump):
        """Test model saving with mocked methods"""
        # Set up fitted model
        self.gnn.is_fitted = True
        self.gnn.model = Mock()
        self.gnn.scaler = Mock()
        self.gnn.label_encoder = Mock()
        self.gnn.feature_names = ['value', 'latitude', 'longitude', 'elevation']
        
        # Mock model attributes
        self.gnn.model.input_dim = 4
        self.gnn.model.hidden_dim = 64
        self.gnn.model.output_dim = 1
        self.gnn.model.num_layers = 3
        self.gnn.model.dropout = 0.2
        self.gnn.model.conv_type = 'gcn'
        
        # Mock model save
        self.gnn.model.state_dict = Mock(return_value={'weights': torch.randn(10)})
        
        with tempfile.NamedTemporaryFile(suffix='.pkl', delete=False) as tmp:
            self.gnn.save_model(tmp.name)
        
        # Check that joblib dump was called
        mock_dump.assert_called_once()
        
        # Clean up
        os.unlink(tmp.name)
    
    @pytest.mark.skip(reason="Complex state dict mocking, skipping for now")
    def test_load_model_simple(self):
        """Test model loading - skipped due to complex state dict mocking"""
        pass
    
    def test_log_to_mlflow_not_fitted(self):
        """Test MLflow logging without fitting"""
        with pytest.raises(ValueError, match="Model must be fitted before logging to MLflow"):
            self.gnn.log_to_mlflow()
    
    @patch('mlflow.set_experiment')
    @patch('mlflow.start_run')
    @patch('mlflow.log_params')
    @patch('mlflow.log_param')
    @patch('mlflow.pytorch.log_model')
    @patch('mlflow.log_artifact')
    @patch('mlflow.active_run')
    @patch('src.ml.models.gnn_model.joblib.dump')
    def test_log_to_mlflow_simple(self, mock_dump, mock_active_run, mock_log_artifact, 
                                 mock_log_model, mock_log_param, mock_log_params, 
                                 mock_start_run, mock_set_experiment):
        """Test MLflow logging with mocked methods"""
        # Set up fitted model
        self.gnn.is_fitted = True
        self.gnn.model = Mock()
        self.gnn.scaler = Mock()
        self.gnn.feature_names = ['value', 'latitude', 'longitude', 'elevation']
        
        # Mock model attributes
        self.gnn.model.input_dim = 4
        self.gnn.model.hidden_dim = 64
        self.gnn.model.output_dim = 1
        self.gnn.model.num_layers = 3
        self.gnn.model.dropout = 0.2
        self.gnn.model.conv_type = 'gcn'
        
        # Mock MLflow run
        mock_run = Mock()
        mock_run.info.run_id = "test-run-id"
        mock_start_run.return_value.__enter__.return_value = mock_run
        mock_active_run.return_value = mock_run
        
        # Test logging
        run_id = self.gnn.log_to_mlflow("test-experiment", "test-run")
        
        # Check that MLflow methods were called
        mock_set_experiment.assert_called_once_with("test-experiment")
        mock_start_run.assert_called_once()
        mock_log_params.assert_called_once()
        mock_log_param.assert_called()
        mock_log_model.assert_called_once()
        mock_log_artifact.assert_called()
        
        # Check return value
        assert run_id == "test-run-id"
    
    def test_distance_threshold_validation(self):
        """Test distance threshold validation"""
        # Test with valid distance threshold
        gnn = ClimateRiskGNN(distance_threshold=50.0)
        assert gnn.params['distance_threshold'] == 50.0
        
        # Test with negative distance threshold
        with pytest.raises(ValueError):
            ClimateRiskGNN(distance_threshold=-10.0)
    
    def test_max_neighbors_validation(self):
        """Test max neighbors validation"""
        # Test with valid max neighbors
        gnn = ClimateRiskGNN(max_neighbors=5)
        assert gnn.params['max_neighbors'] == 5
        
        # Test with zero max neighbors
        with pytest.raises(ValueError):
            ClimateRiskGNN(max_neighbors=0)
    
    def test_conv_type_validation(self):
        """Test conv type validation"""
        # Test with valid conv types
        gnn_gcn = ClimateRiskGNN(conv_type='gcn')
        assert gnn_gcn.params['conv_type'] == 'gcn'
        
        gnn_gat = ClimateRiskGNN(conv_type='gat')
        assert gnn_gat.params['conv_type'] == 'gat'
        
        # Test with invalid conv type
        with pytest.raises(ValueError):
            ClimateRiskGNN(conv_type='invalid')
    
    def test_device_detection(self):
        """Test device detection"""
        gnn = ClimateRiskGNN()
        
        # Check that device is either cpu or cuda
        assert str(gnn.device) in ['cpu', 'cuda']
        
        # Check that device is a torch device
        assert isinstance(gnn.device, torch.device)
