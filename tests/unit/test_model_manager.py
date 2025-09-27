"""
Unit tests for Model Manager
"""

import sys
import os
from pathlib import Path

# Add src to Python path for imports
src_path = str(Path(__file__).parent.parent.parent / "src")
sys.path.insert(0, src_path)

import pytest
import pandas as pd
import numpy as np
from unittest.mock import Mock, patch, MagicMock

from ml.model_manager import ModelManager


class TestModelManager:
    """Test cases for ModelManager class"""
    
    def setup_method(self):
        """Set up test fixtures"""
        # Sample training data
        self.sample_data = pd.DataFrame({
            'timestamp': pd.date_range(start='2024-01-01', periods=100, freq='h'),
            'latitude': np.random.uniform(-90, 90, 100),
            'longitude': np.random.uniform(-180, 180, 100),
            'temperature': np.random.normal(20, 10, 100),
            'humidity': np.random.uniform(0, 100, 100),
            'pressure': np.random.normal(1013, 50, 100),
            'wind_speed': np.random.uniform(0, 50, 100),
            'precipitation': np.random.uniform(0, 100, 100),
            'solar_radiation': np.random.uniform(0, 1000, 100),
            'co2_level': np.random.normal(400, 50, 100),
            'risk_score': np.random.uniform(0, 1, 100),
            'created_at': pd.date_range(start='2024-01-01', periods=100, freq='h')
        })
        
        # Initialize ModelManager for testing with mock mode
        self.model_manager = ModelManager(experiment_name="test_experiment", mock_mode=True)
    
    def test_init(self):
        """Test ModelManager initialization"""
        assert self.model_manager.experiment_name == "test_experiment"
        assert len(self.model_manager.models) == 3
        assert 'random_forest' in self.model_manager.models
        assert 'lstm' in self.model_manager.models
        assert 'gnn' in self.model_manager.models
        assert len(self.model_manager.model_instances) == 0
    
    @patch('src.ml.model_manager.DatabaseManager')
    def test_prepare_training_data_random_forest(self, mock_db_manager):
        """Test preparing training data for Random Forest"""
        # Mock database response
        mock_db_manager.return_value.execute_query.return_value = self.sample_data
        
        # Mock the database manager in the model manager instance
        self.model_manager.db_manager = mock_db_manager.return_value
        
        X_train, y_train, X_test, y_test = self.model_manager.prepare_training_data('random_forest')
        
        assert len(X_train) > 0
        assert len(y_train) > 0
        assert len(X_test) > 0
        assert len(y_test) > 0
        assert 'temperature' in X_train.columns
    
    def test_prepare_training_data_unknown_model(self):
        """Test preparing training data for unknown model type"""
        with pytest.raises(ValueError, match="Unknown model type"):
            self.model_manager.prepare_training_data('unknown_model')
    
    @patch('src.ml.model_manager.mlflow')
    def test_train_model_random_forest(self, mock_mlflow):
        """Test training Random Forest model"""
        # Mock MLflow
        mock_run = Mock()
        mock_run.info.run_id = "test_run_id"
        mock_mlflow.start_run.return_value.__enter__.return_value = mock_run
        mock_mlflow.active_run.return_value = mock_run
        
        # Create a real ModelManager instance
        model_manager = ModelManager(experiment_name="test_experiment", mock_mode=True)
        
        # Mock the RandomForest model class within the models dictionary
        mock_model = Mock()
        mock_model.params = {'n_estimators': 100}
        mock_model.fit.return_value = None
        mock_model.predict.return_value = np.random.rand(20)
        mock_model.log_to_mlflow.return_value = None
        
        # Replace the RandomForest class in the models dictionary
        original_rf = model_manager.models['random_forest']
        model_manager.models['random_forest'] = lambda: mock_model
        
        result = model_manager.train_model('random_forest')
        
        assert result['model_type'] == 'random_forest'
        assert 'mse' in result
        assert 'mae' in result
        assert 'r2' in result
        assert 'run_id' in result
        # In mock mode, run_id can be None, so only check if it's not None
        if result['run_id'] is not None:
            assert len(result['run_id']) > 0
    
    def test_train_model_unknown_type(self):
        """Test training unknown model type"""
        with pytest.raises(ValueError, match="Unknown model type"):
            self.model_manager.train_model('unknown_model')
    
    @patch('src.ml.model_manager.DatabaseManager')
    def test_evaluate_model_not_trained(self, mock_db_manager):
        """Test evaluating model that hasn't been trained"""
        with pytest.raises(ValueError, match="Model random_forest not trained yet"):
            self.model_manager.evaluate_model('random_forest')
    
    @patch('src.ml.model_manager.DatabaseManager')
    def test_evaluate_model_random_forest(self, mock_db_manager):
        """Test evaluating Random Forest model"""
        # Mock database response
        mock_db_manager.return_value.execute_query.return_value = self.sample_data
        
        # Mock the mock data generation methods
        mock_db_manager.return_value._get_mock_gold_data.return_value = self.sample_data
        
        # Mock the database manager in the model manager instance
        self.model_manager.db_manager = mock_db_manager.return_value
        
        # Mock trained model
        mock_model = Mock()
        mock_model.predict.return_value = np.random.rand(20)
        mock_model.prepare_features.return_value = self.sample_data
        mock_model.target_name = 'risk_score'
        mock_model.feature_names = ['value', 'latitude', 'longitude', 'elevation']
        self.model_manager.model_instances['random_forest'] = mock_model
        
        result = self.model_manager.evaluate_model('random_forest')
        
        assert result['model_type'] == 'random_forest'
        assert 'mse' in result
        assert 'mae' in result
        assert 'r2' in result
        assert 'test_samples' in result
    
    def test_get_best_model_no_models(self):
        """Test getting best model when no models are trained"""
        best_model = self.model_manager.get_best_model('r2')
        assert best_model is None
    
    def test_get_model_summary_no_models(self):
        """Test getting model summary when no models are trained"""
        summary = self.model_manager.get_model_summary()
        
        assert summary['total_models'] == 3
        assert summary['trained_models'] == []
        assert summary['available_models'] == ['random_forest', 'lstm', 'gnn']
