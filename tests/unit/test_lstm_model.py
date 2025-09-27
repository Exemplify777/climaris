"""
Unit tests for LSTM model
"""

import pytest
import numpy as np
import pandas as pd
from unittest.mock import Mock, patch, MagicMock
import tempfile
import os
import tensorflow as tf
from datetime import datetime, timedelta

from src.ml.models.lstm_model import ClimateRiskLSTM


class TestClimateRiskLSTM:
    """Test cases for ClimateRiskLSTM class"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.lstm = ClimateRiskLSTM(sequence_length=10, prediction_horizon=3)
        
        # Create test data
        dates = pd.date_range('2023-01-01', periods=100, freq='h')
        self.test_data = pd.DataFrame({
            'timestamp': dates,
            'location_id': np.repeat([1, 2], 50),
            'value': np.random.randn(100) * 10 + 20,  # Temperature-like values
            'latitude': np.repeat([40.0, 41.0], 50),
            'longitude': np.repeat([-74.0, -75.0], 50),
            'elevation': np.repeat([100, 200], 50),
            'measurement_type': np.repeat(['temperature'], 100),
            'quality_score': np.random.uniform(0.8, 1.0, 100)
        })
    
    def test_init(self):
        """Test LSTM model initialization"""
        assert self.lstm.sequence_length == 10
        assert self.lstm.prediction_horizon == 3
        assert self.lstm.model is None
        assert self.lstm.is_fitted is False
        assert 'units' in self.lstm.params
        assert 'dropout' in self.lstm.params
    
    def test_init_with_custom_params(self):
        """Test LSTM initialization with custom parameters"""
        custom_params = {
            'units': 100,
            'dropout': 0.3,
            'learning_rate': 0.01
        }
        lstm = ClimateRiskLSTM(sequence_length=20, prediction_horizon=5, **custom_params)
        
        assert lstm.params['units'] == 100
        assert lstm.params['dropout'] == 0.3
        assert lstm.params['learning_rate'] == 0.01
    
    def test_prepare_time_series_data(self):
        """Test time series data preparation"""
        result = self.lstm.prepare_time_series_data(self.test_data)
        
        # Check that temporal features are created
        assert 'hour' in result.columns
        assert 'day_of_week' in result.columns
        assert 'month' in result.columns
        assert 'day_of_year' in result.columns
        assert 'season' in result.columns
        
        # Check that lag features are created
        assert 'value_lag_1' in result.columns
        assert 'value_lag_3' in result.columns
        assert 'value_lag_7' in result.columns
        assert 'value_lag_14' in result.columns
        
        # Check that rolling features are created
        assert 'value_rolling_mean_3' in result.columns
        assert 'value_rolling_std_7' in result.columns
        assert 'value_rolling_min_14' in result.columns
        assert 'value_rolling_max_30' in result.columns
        
        # Check that seasonal features are created
        assert 'sin_hour' in result.columns
        assert 'cos_hour' in result.columns
        assert 'sin_day' in result.columns
        assert 'cos_day' in result.columns
        assert 'sin_month' in result.columns
        assert 'cos_month' in result.columns
        
        # Check that spatial features are created
        assert 'distance_from_mean' in result.columns
        
        # Check that interaction features are created
        assert 'temp_elevation_interaction' in result.columns
        assert 'temp_spatial_interaction' in result.columns
    
    def test_select_features(self):
        """Test feature selection"""
        prepared_data = self.lstm.prepare_time_series_data(self.test_data)
        features = self.lstm.select_features(prepared_data)
        
        # Check that base features are included
        assert 'value' in features
        assert 'latitude' in features
        assert 'longitude' in features
        assert 'elevation' in features
        
        # Check that temporal features are included
        assert 'hour' in features
        assert 'day_of_week' in features
        assert 'month' in features
        
        # Check that lag features are included
        assert 'value_lag_1' in features
        assert 'value_lag_3' in features
        
        # Check that rolling features are included
        assert 'value_rolling_mean_3' in features
        assert 'value_rolling_std_7' in features
        
        # Check that seasonal features are included
        assert 'sin_hour' in features
        assert 'cos_hour' in features
        
        # Check that spatial features are included
        assert 'distance_from_mean' in features
        
        # Check that interaction features are included
        assert 'temp_elevation_interaction' in features
        assert 'temp_spatial_interaction' in features
    
    def test_create_sequences(self):
        """Test sequence creation"""
        data = np.random.randn(50, 5)
        target = np.random.randn(50)
        
        X, y = self.lstm.create_sequences(data, target)
        
        # Check shapes
        expected_sequences = 50 - self.lstm.sequence_length - self.lstm.prediction_horizon + 1
        assert X.shape[0] == expected_sequences
        assert X.shape[1] == self.lstm.sequence_length
        assert X.shape[2] == 5
        assert y.shape[0] == expected_sequences
        assert y.shape[1] == self.lstm.prediction_horizon
    
    def test_build_model(self):
        """Test model building"""
        input_shape = (10, 20)
        model = self.lstm.build_model(input_shape)
        
        # Check that model is a Sequential model
        assert isinstance(model, tf.keras.Sequential)
        
        # Check input shape
        assert model.input_shape == (None, 10, 20)
        
        # Check output shape
        assert model.output_shape == (None, self.lstm.prediction_horizon)
        
        # Check that model is compiled
        assert model.optimizer is not None
        assert model.loss is not None
    
    @patch('src.ml.models.lstm_model.ClimateRiskLSTM.prepare_time_series_data')
    @patch('src.ml.models.lstm_model.ClimateRiskLSTM.select_features')
    @patch('src.ml.models.lstm_model.ClimateRiskLSTM.create_sequences')
    @patch('src.ml.models.lstm_model.ClimateRiskLSTM.build_model')
    def test_fit_simple(self, mock_build_model, mock_create_sequences, mock_select_features, mock_prepare_data):
        """Test model fitting with mocked methods"""
        # Mock prepare_time_series_data
        mock_prepare_data.return_value = self.test_data
        
        # Mock select_features
        mock_select_features.return_value = ['value', 'latitude', 'longitude', 'elevation']
        self.lstm.feature_names = ['value', 'latitude', 'longitude', 'elevation']
        
        # Mock create_sequences
        X = np.random.randn(80, 10, 4)  # 80 sequences, 10 time steps, 4 features
        y = np.random.randn(80, 3)      # 80 sequences, 3 prediction horizon
        mock_create_sequences.return_value = (X, y)
        
        # Mock model
        mock_model = Mock()
        mock_model.fit.return_value.history = {'loss': [0.5, 0.4, 0.3], 'val_loss': [0.6, 0.5, 0.4]}
        mock_model.predict.side_effect = [np.random.randn(64, 3), np.random.randn(16, 3)]  # train, test predictions
        mock_build_model.return_value = mock_model
        
        # Test fitting
        result = self.lstm.fit(self.test_data)
        
        # Check that methods were called
        mock_prepare_data.assert_called_once_with(self.test_data)
        mock_select_features.assert_called_once()
        mock_create_sequences.assert_called_once()
        mock_build_model.assert_called_once_with((10, 4))
        
        # Check that model is fitted
        assert self.lstm.is_fitted is True
        assert self.lstm.model is mock_model
        
        # Check result structure
        assert 'metrics' in result
        assert 'history' in result
        assert 'feature_names' in result
        assert 'n_samples' in result
        assert 'n_features' in result
    
    def test_fit_insufficient_data(self):
        """Test fitting with insufficient data"""
        # Create small dataset
        small_data = self.test_data.head(5)
        
        with pytest.raises(ValueError, match="Not enough data to create sequences"):
            self.lstm.fit(small_data)
    
    def test_predict_not_fitted(self):
        """Test prediction without fitting"""
        with pytest.raises(ValueError, match="Model must be fitted before making predictions"):
            self.lstm.predict(self.test_data)
    
    @patch('src.ml.models.lstm_model.ClimateRiskLSTM.prepare_time_series_data')
    @patch('src.ml.models.lstm_model.ClimateRiskLSTM.create_sequences')
    def test_predict_simple(self, mock_create_sequences, mock_prepare_data):
        """Test prediction with mocked methods"""
        # Set up fitted model
        self.lstm.is_fitted = True
        self.lstm.feature_names = ['value', 'latitude', 'longitude', 'elevation']
        self.lstm.model = Mock()
        
        # Mock scaler
        self.lstm.scaler = Mock()
        self.lstm.scaler.transform.return_value = np.random.randn(100, 4)
        
        # Mock prepare_time_series_data
        mock_prepare_data.return_value = self.test_data
        
        # Mock create_sequences
        X = np.random.randn(20, 10, 4)
        mock_create_sequences.return_value = (X, np.zeros(20))
        
        # Mock model prediction
        predictions = np.random.randn(20, 3)
        self.lstm.model.predict.return_value = predictions
        
        # Test prediction
        result = self.lstm.predict(self.test_data)
        
        # Check result
        assert result.shape == (20, 3)
        np.testing.assert_array_equal(result, predictions)
    
    def test_predict_future_not_fitted(self):
        """Test future prediction without fitting"""
        with pytest.raises(ValueError, match="Model must be fitted before making predictions"):
            self.lstm.predict_future(self.test_data, 5)
    
    @patch('src.ml.models.lstm_model.ClimateRiskLSTM.prepare_time_series_data')
    def test_predict_future_simple(self, mock_prepare_data):
        """Test future prediction with mocked methods"""
        # Set up fitted model
        self.lstm.is_fitted = True
        self.lstm.feature_names = ['value', 'latitude', 'longitude', 'elevation']
        self.lstm.model = Mock()
        
        # Mock scaler
        self.lstm.scaler = Mock()
        self.lstm.scaler.transform.return_value = np.random.randn(100, 4)
        
        # Mock prepare_time_series_data
        mock_prepare_data.return_value = self.test_data
        
        # Mock model prediction
        predictions = np.random.randn(1, 3)
        self.lstm.model.predict.return_value = predictions
        
        # Test future prediction
        result = self.lstm.predict_future(self.test_data, 5)
        
        # Check result
        assert result.shape == (5, 3)
        assert self.lstm.model.predict.call_count == 5
    
    def test_calculate_metrics(self):
        """Test metrics calculation"""
        y_train = np.array([[1, 2, 3], [4, 5, 6]])
        y_pred_train = np.array([[1.1, 2.1, 3.1], [4.1, 5.1, 6.1]])
        y_test = np.array([[7, 8, 9]])
        y_pred_test = np.array([[7.1, 8.1, 9.1]])
        
        metrics = self.lstm._calculate_metrics(y_train, y_pred_train, y_test, y_pred_test)
        
        # Check that all metrics are present
        assert 'train_mse' in metrics
        assert 'test_mse' in metrics
        assert 'train_mae' in metrics
        assert 'test_mae' in metrics
        assert 'train_r2' in metrics
        assert 'test_r2' in metrics
        
        # Check that metrics are floats
        for metric in metrics.values():
            assert isinstance(metric, float)
    
    def test_save_model_not_fitted(self):
        """Test saving model without fitting"""
        with pytest.raises(ValueError, match="Model must be fitted before saving"):
            self.lstm.save_model("test_model.pkl")
    
    @patch('src.ml.models.lstm_model.joblib.dump')
    def test_save_model_simple(self, mock_dump):
        """Test model saving with mocked methods"""
        # Set up fitted model
        self.lstm.is_fitted = True
        self.lstm.model = Mock()
        self.lstm.scaler = Mock()
        self.lstm.feature_names = ['value', 'latitude', 'longitude', 'elevation']
        
        # Mock model save
        self.lstm.model.save = Mock()
        
        with tempfile.NamedTemporaryFile(suffix='.pkl', delete=False) as tmp:
            self.lstm.save_model(tmp.name)
        
        # Check that model save was called
        self.lstm.model.save.assert_called_once()
        
        # Check that joblib dump was called
        mock_dump.assert_called_once()
        
        # Clean up
        os.unlink(tmp.name)
    
    @patch('src.ml.models.lstm_model.joblib.load')
    @patch('tensorflow.keras.models.load_model')
    def test_load_model_simple(self, mock_load_keras, mock_load_joblib):
        """Test model loading with mocked methods"""
        # Mock joblib load
        mock_data = {
            'scaler': Mock(),
            'feature_names': ['value', 'latitude', 'longitude', 'elevation'],
            'sequence_length': 10,
            'prediction_horizon': 3,
            'params': {'units': 50, 'dropout': 0.2},
            'is_fitted': True
        }
        mock_load_joblib.return_value = mock_data
        
        # Mock keras load
        mock_model = Mock()
        mock_load_keras.return_value = mock_model
        
        with tempfile.NamedTemporaryFile(suffix='.pkl', delete=False) as tmp:
            # Test loading
            loaded_lstm = ClimateRiskLSTM.load_model(tmp.name)
        
        # Check that model was loaded correctly
        assert loaded_lstm.sequence_length == 10
        assert loaded_lstm.prediction_horizon == 3
        assert loaded_lstm.model is mock_model
        assert loaded_lstm.is_fitted is True
        assert loaded_lstm.feature_names == ['value', 'latitude', 'longitude', 'elevation']
        
        # Clean up
        os.unlink(tmp.name)
    
    def test_log_to_mlflow_not_fitted(self):
        """Test MLflow logging without fitting"""
        with pytest.raises(ValueError, match="Model must be fitted before logging to MLflow"):
            self.lstm.log_to_mlflow()
    
    @patch('mlflow.set_experiment')
    @patch('mlflow.start_run')
    @patch('mlflow.log_params')
    @patch('mlflow.log_param')
    @patch('mlflow.keras.log_model')
    @patch('mlflow.log_artifact')
    @patch('mlflow.active_run')
    @patch('src.ml.models.lstm_model.joblib.dump')
    def test_log_to_mlflow_simple(self, mock_dump, mock_active_run, mock_log_artifact, mock_log_model, 
                                 mock_log_param, mock_log_params, mock_start_run, mock_set_experiment):
        """Test MLflow logging with mocked methods"""
        # Set up fitted model
        self.lstm.is_fitted = True
        self.lstm.model = Mock()
        self.lstm.scaler = Mock()
        self.lstm.feature_names = ['value', 'latitude', 'longitude', 'elevation']
        
        # Mock MLflow run
        mock_run = Mock()
        mock_run.info.run_id = "test-run-id"
        mock_start_run.return_value.__enter__.return_value = mock_run
        mock_active_run.return_value = mock_run
        
        # Mock model summary
        self.lstm.model.summary = Mock()
        
        # Test logging
        run_id = self.lstm.log_to_mlflow("test-experiment", "test-run")
        
        # Check that MLflow methods were called
        mock_set_experiment.assert_called_once_with("test-experiment")
        mock_start_run.assert_called_once()
        mock_log_params.assert_called_once()
        mock_log_param.assert_called()
        mock_log_model.assert_called_once()
        mock_log_artifact.assert_called()
        
        # Check return value
        assert run_id == "test-run-id"
    
    def test_sequence_length_validation(self):
        """Test sequence length validation"""
        # Test with zero sequence length
        with pytest.raises(ValueError):
            ClimateRiskLSTM(sequence_length=0, prediction_horizon=3)
        
        # Test with negative sequence length
        with pytest.raises(ValueError):
            ClimateRiskLSTM(sequence_length=-1, prediction_horizon=3)
    
    def test_prediction_horizon_validation(self):
        """Test prediction horizon validation"""
        # Test with zero prediction horizon
        with pytest.raises(ValueError):
            ClimateRiskLSTM(sequence_length=10, prediction_horizon=0)
        
        # Test with negative prediction horizon
        with pytest.raises(ValueError):
            ClimateRiskLSTM(sequence_length=10, prediction_horizon=-1)
    
    def test_model_architecture_validation(self):
        """Test model architecture validation"""
        # Test with valid parameters
        lstm = ClimateRiskLSTM(units=50, dropout=0.2)
        assert lstm.params['units'] == 50
        assert lstm.params['dropout'] == 0.2
        
        # Test with invalid dropout
        with pytest.raises(ValueError):
            ClimateRiskLSTM(dropout=1.5)  # Should be between 0 and 1
        
        # Test with invalid learning rate
        with pytest.raises(ValueError):
            ClimateRiskLSTM(learning_rate=-0.001)  # Should be positive
