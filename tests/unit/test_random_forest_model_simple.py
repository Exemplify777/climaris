"""
Simplified unit tests for Random Forest model

This module contains simplified unit tests for the ClimateRiskRandomForest model
that avoid complex feature engineering issues.
"""

import pytest
import pandas as pd
import numpy as np
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta
import tempfile
import os

# Import the module to test
from src.ml.models.random_forest_model import ClimateRiskRandomForest


class TestClimateRiskRandomForestSimple:
    """Simplified test cases for ClimateRiskRandomForest class"""
    
    def test_init_regression_model(self):
        """Test initialization of regression model"""
        model = ClimateRiskRandomForest(model_type="regression")
        
        assert model.model_type == "regression"
        assert model.model is not None
        assert model.scaler is not None
        assert model.label_encoder is not None
        assert model.is_fitted is False
    
    def test_init_classification_model(self):
        """Test initialization of classification model"""
        model = ClimateRiskRandomForest(model_type="classification")
        
        assert model.model_type == "classification"
        assert model.model is not None
        assert model.scaler is not None
        assert model.label_encoder is not None
        assert model.is_fitted is False
    
    def test_init_invalid_model_type(self):
        """Test initialization with invalid model type"""
        with pytest.raises(ValueError, match="model_type must be 'regression' or 'classification'"):
            ClimateRiskRandomForest(model_type="invalid")
    
    def test_init_with_custom_params(self):
        """Test initialization with custom parameters"""
        custom_params = {
            'n_estimators': 200,
            'max_depth': 15,
            'min_samples_split': 5
        }
        
        model = ClimateRiskRandomForest(model_type="regression", **custom_params)
        
        assert model.model.n_estimators == 200
        assert model.model.max_depth == 15
        assert model.model.min_samples_split == 5
    
    def test_create_target_variable_risk_score(self):
        """Test risk score target variable creation"""
        # Create sample data
        data = {
            'location_id': ['loc1', 'loc2'] * 5,
            'value': [20, 25, 30, 35, 40, 15, 20, 25, 30, 35]
        }
        df = pd.DataFrame(data)
        
        model = ClimateRiskRandomForest(model_type="regression")
        target = model.create_target_variable(df, "risk_score")
        
        assert len(target) == len(df)
        assert all(0 <= score <= 100 for score in target)
        assert isinstance(target, pd.Series)
    
    def test_create_target_variable_risk_category(self):
        """Test risk category target variable creation"""
        # Create sample data
        data = {
            'location_id': ['loc1', 'loc2'] * 5,
            'value': [5, 15, 25, 35, 45, 10, 20, 30, 40, 50]
        }
        df = pd.DataFrame(data)
        
        model = ClimateRiskRandomForest(model_type="classification")
        target = model.create_target_variable(df, "risk_category")
        
        assert len(target) == len(df)
        assert all(category in ['low', 'medium', 'high', 'extreme'] for category in target)
        assert isinstance(target, pd.Series)
    
    def test_create_target_variable_invalid_type(self):
        """Test invalid target variable type"""
        df = pd.DataFrame({'value': [1, 2, 3]})
        model = ClimateRiskRandomForest(model_type="regression")
        
        with pytest.raises(ValueError, match="target_type must be 'risk_score' or 'risk_category'"):
            model.create_target_variable(df, "invalid_type")
    
    def test_select_features(self):
        """Test feature selection"""
        # Create sample data with various feature types
        data = {
            'value': [1, 2, 3],
            'latitude': [40, 41, 42],
            'longitude': [-120, -119, -118],
            'elevation': [100, 200, 300],
            'temperature_lag_1': [0.5, 1.5, 2.5],
            'temperature_rolling_mean_3': [1.0, 2.0, 3.0],
            'temp_humidity_interaction': [0.1, 0.2, 0.3],
            'unrelated_column': ['a', 'b', 'c']
        }
        df = pd.DataFrame(data)
        
        model = ClimateRiskRandomForest(model_type="regression")
        features = model.select_features(df)
        
        # Check that relevant features were selected
        expected_features = [
            'value', 'latitude', 'longitude', 'elevation',
            'temperature_lag_1', 'temperature_rolling_mean_3', 'temp_humidity_interaction'
        ]
        
        for feature in expected_features:
            assert feature in features
        
        # Check that unrelated column was not selected
        assert 'unrelated_column' not in features
    
    def test_fit_regression_model_simple(self):
        """Test fitting regression model with simple data"""
        # Create simple sample data
        data = {
            'location_id': ['loc1', 'loc2'] * 5,
            'value': [20, 25, 30, 35, 40, 15, 20, 25, 30, 35],
            'latitude': [40, 41, 42, 43, 44, 45, 46, 47, 48, 49],
            'longitude': [-120, -119, -118, -117, -116, -115, -114, -113, -112, -111],
            'elevation': [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000],
            'timestamp': pd.date_range('2023-01-01', periods=10, freq='h')
        }
        df = pd.DataFrame(data)
        
        model = ClimateRiskRandomForest(model_type="regression")
        
        # Mock the internal methods to avoid complex feature engineering
        with patch.object(model, 'prepare_features', return_value=df):
            with patch.object(model, 'select_features', return_value=['value', 'latitude', 'longitude', 'elevation']):
                with patch('src.ml.models.random_forest_model.train_test_split') as mock_split:
                    # Mock train_test_split
                    X = np.random.rand(10, 4)
                    y = np.random.rand(10)
                    mock_split.return_value = (X[:8], X[8:], y[:8], y[8:])
                    
                    result = model.fit(df)
                    
                    assert model.is_fitted is True
                    assert 'metrics' in result
                    assert 'feature_importance' in result
                    assert 'feature_names' in result
                    assert 'n_samples' in result
                    assert 'n_features' in result
    
    def test_fit_classification_model_simple(self):
        """Test fitting classification model with simple data"""
        # Create simple sample data
        data = {
            'location_id': ['loc1', 'loc2'] * 5,
            'value': [20, 25, 30, 35, 40, 15, 20, 25, 30, 35],
            'latitude': [40, 41, 42, 43, 44, 45, 46, 47, 48, 49],
            'longitude': [-120, -119, -118, -117, -116, -115, -114, -113, -112, -111],
            'elevation': [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000],
            'timestamp': pd.date_range('2023-01-01', periods=10, freq='h')
        }
        df = pd.DataFrame(data)
        
        model = ClimateRiskRandomForest(model_type="classification")
        
        # Mock the internal methods to avoid complex feature engineering
        with patch.object(model, 'prepare_features', return_value=df):
            with patch.object(model, 'select_features', return_value=['value', 'latitude', 'longitude', 'elevation']):
                with patch('src.ml.models.random_forest_model.train_test_split') as mock_split:
                    # Mock train_test_split
                    X = np.random.rand(10, 4)
                    y = np.random.randint(0, 4, 10)
                    mock_split.return_value = (X[:8], X[8:], y[:8], y[8:])
                    
                    result = model.fit(df, target_type="risk_category")
                    
                    assert model.is_fitted is True
                    assert 'metrics' in result
                    assert 'feature_importance' in result
                    assert 'feature_names' in result
    
    def test_predict_without_fitting(self):
        """Test prediction without fitting the model"""
        df = pd.DataFrame({'value': [1, 2, 3]})
        model = ClimateRiskRandomForest(model_type="regression")
        
        with pytest.raises(ValueError, match="Model must be fitted before making predictions"):
            model.predict(df)
    
    def test_predict_regression_simple(self):
        """Test regression predictions with simple data"""
        # Create simple data
        data = {
            'location_id': ['loc1', 'loc2'] * 5,
            'value': [20, 25, 30, 35, 40, 15, 20, 25, 30, 35],
            'latitude': [40, 41, 42, 43, 44, 45, 46, 47, 48, 49],
            'longitude': [-120, -119, -118, -117, -116, -115, -114, -113, -112, -111],
            'elevation': [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000],
            'timestamp': pd.date_range('2023-01-01', periods=10, freq='h')
        }
        df = pd.DataFrame(data)
        
        model = ClimateRiskRandomForest(model_type="regression")
        
        # Mock the internal methods to avoid complex feature engineering
        with patch.object(model, 'prepare_features', return_value=df):
            with patch.object(model, 'select_features', return_value=['value', 'latitude', 'longitude', 'elevation']):
                with patch('src.ml.models.random_forest_model.train_test_split') as mock_split:
                    # Mock train_test_split
                    X = np.random.rand(10, 4)
                    y = np.random.rand(10)
                    mock_split.return_value = (X[:8], X[8:], y[:8], y[8:])
                    
                    model.fit(df)
                    
                    # Test predictions
                    predictions = model.predict(df)
                    
                    assert len(predictions) == len(df)
                    assert isinstance(predictions, np.ndarray)
    
    def test_predict_classification_simple(self):
        """Test classification predictions with simple data"""
        # Create simple data
        data = {
            'location_id': ['loc1', 'loc2'] * 5,
            'value': [20, 25, 30, 35, 40, 15, 20, 25, 30, 35],
            'latitude': [40, 41, 42, 43, 44, 45, 46, 47, 48, 49],
            'longitude': [-120, -119, -118, -117, -116, -115, -114, -113, -112, -111],
            'elevation': [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000],
            'timestamp': pd.date_range('2023-01-01', periods=10, freq='h')
        }
        df = pd.DataFrame(data)
        
        model = ClimateRiskRandomForest(model_type="classification")
        
        # Mock the internal methods to avoid complex feature engineering
        with patch.object(model, 'prepare_features', return_value=df):
            with patch.object(model, 'select_features', return_value=['value', 'latitude', 'longitude', 'elevation']):
                with patch('src.ml.models.random_forest_model.train_test_split') as mock_split:
                    # Mock train_test_split with consistent labels
                    X = np.random.rand(10, 4)
                    y = np.array([0, 1, 2, 0, 1, 2, 0, 1, 2, 0])  # Only use labels 0, 1, 2
                    mock_split.return_value = (X[:8], X[8:], y[:8], y[8:])
                    
                    model.fit(df, target_type="risk_category")
                    
                    # Test predictions
                    predictions = model.predict(df)
                    
                    assert len(predictions) == len(df)
                    assert isinstance(predictions, np.ndarray)
                    assert all(pred in ['low', 'medium', 'high', 'extreme'] for pred in predictions)
    
    def test_predict_proba_regression_model(self):
        """Test predict_proba with regression model"""
        df = pd.DataFrame({'value': [1, 2, 3]})
        model = ClimateRiskRandomForest(model_type="regression")
        
        with pytest.raises(ValueError, match="predict_proba is only available for classification models"):
            model.predict_proba(df)
    
    def test_predict_proba_classification_simple(self):
        """Test classification probability predictions with simple data"""
        # Create simple data
        data = {
            'location_id': ['loc1', 'loc2'] * 5,
            'value': [20, 25, 30, 35, 40, 15, 20, 25, 30, 35],
            'latitude': [40, 41, 42, 43, 44, 45, 46, 47, 48, 49],
            'longitude': [-120, -119, -118, -117, -116, -115, -114, -113, -112, -111],
            'elevation': [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000],
            'timestamp': pd.date_range('2023-01-01', periods=10, freq='h')
        }
        df = pd.DataFrame(data)
        
        model = ClimateRiskRandomForest(model_type="classification")
        
        # Mock the internal methods to avoid complex feature engineering
        with patch.object(model, 'prepare_features', return_value=df):
            with patch.object(model, 'select_features', return_value=['value', 'latitude', 'longitude', 'elevation']):
                with patch('src.ml.models.random_forest_model.train_test_split') as mock_split:
                    # Mock train_test_split
                    X = np.random.rand(10, 4)
                    y = np.random.randint(0, 4, 10)
                    mock_split.return_value = (X[:8], X[8:], y[:8], y[8:])
                    
                    model.fit(df, target_type="risk_category")
                    
                    # Test probability predictions
                    probabilities = model.predict_proba(df)
                    
                    assert probabilities.shape[0] == len(df)
                    assert probabilities.shape[1] == 4  # 4 risk categories
                    assert isinstance(probabilities, np.ndarray)
                    assert np.allclose(probabilities.sum(axis=1), 1.0)  # Probabilities sum to 1
    
    def test_save_and_load_model(self):
        """Test model saving and loading"""
        # Create a temporary file
        with tempfile.NamedTemporaryFile(suffix='.pkl', delete=False) as tmp_file:
            model_path = tmp_file.name
        
        try:
            # Create simple data
            data = {
                'location_id': ['loc1', 'loc2'] * 5,
                'value': [20, 25, 30, 35, 40, 15, 20, 25, 30, 35],
                'latitude': [40, 41, 42, 43, 44, 45, 46, 47, 48, 49],
                'longitude': [-120, -119, -118, -117, -116, -115, -114, -113, -112, -111],
                'elevation': [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000],
                'timestamp': pd.date_range('2023-01-01', periods=10, freq='h')
            }
            df = pd.DataFrame(data)
            
            model = ClimateRiskRandomForest(model_type="regression")
            
            # Mock the internal methods
            with patch.object(model, 'prepare_features', return_value=df):
                with patch.object(model, 'select_features', return_value=['value', 'latitude', 'longitude', 'elevation']):
                    with patch('src.ml.models.random_forest_model.train_test_split') as mock_split:
                        X = np.random.rand(10, 4)
                        y = np.random.rand(10)
                        mock_split.return_value = (X[:8], X[8:], y[:8], y[8:])
                        
                        model.fit(df)
                        
                        # Save model
                        model.save_model(model_path)
                        
                        # Load model
                        loaded_model = ClimateRiskRandomForest.load_model(model_path)
                        
                        # Check that loaded model has same attributes
                        assert loaded_model.model_type == model.model_type
                        assert loaded_model.is_fitted == model.is_fitted
                        assert loaded_model.feature_names == model.feature_names
                        assert loaded_model.target_name == model.target_name
        
        finally:
            # Clean up
            if os.path.exists(model_path):
                os.unlink(model_path)
    
    def test_save_model_without_fitting(self):
        """Test saving model without fitting"""
        model = ClimateRiskRandomForest(model_type="regression")
        
        with pytest.raises(ValueError, match="Model must be fitted before saving"):
            model.save_model("test.pkl")
    
    @patch('src.ml.models.random_forest_model.mlflow')
    def test_log_to_mlflow(self, mock_mlflow):
        """Test MLflow logging"""
        # Create simple data
        data = {
            'location_id': ['loc1', 'loc2'] * 5,
            'value': [20, 25, 30, 35, 40, 15, 20, 25, 30, 35],
            'latitude': [40, 41, 42, 43, 44, 45, 46, 47, 48, 49],
            'longitude': [-120, -119, -118, -117, -116, -115, -114, -113, -112, -111],
            'elevation': [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000],
            'timestamp': pd.date_range('2023-01-01', periods=10, freq='h')
        }
        df = pd.DataFrame(data)
        
        model = ClimateRiskRandomForest(model_type="regression")
        
        # Mock the internal methods
        with patch.object(model, 'prepare_features', return_value=df):
            with patch.object(model, 'select_features', return_value=['value', 'latitude', 'longitude', 'elevation']):
                with patch('src.ml.models.random_forest_model.train_test_split') as mock_split:
                    X = np.random.rand(10, 4)
                    y = np.random.rand(10)
                    mock_split.return_value = (X[:8], X[8:], y[:8], y[8:])
                    
                    model.fit(df)
                    
                    # Mock MLflow run
                    mock_run = Mock()
                    mock_run.info.run_id = "test_run_id"
                    mock_mlflow.active_run.return_value = mock_run
                    
                    # Test MLflow logging
                    run_id = model.log_to_mlflow(experiment_name="test-exp", run_name="test-run")
                    
                    assert run_id == "test_run_id"
                    mock_mlflow.set_experiment.assert_called_once_with("test-exp")
                    mock_mlflow.start_run.assert_called_once()
                    mock_mlflow.log_params.assert_called()
                    mock_mlflow.sklearn.log_model.assert_called()
    
    def test_log_to_mlflow_without_fitting(self):
        """Test MLflow logging without fitting"""
        model = ClimateRiskRandomForest(model_type="regression")
        
        with pytest.raises(ValueError, match="Model must be fitted before logging to MLflow"):
            model.log_to_mlflow()
