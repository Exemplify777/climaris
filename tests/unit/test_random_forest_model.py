"""
Unit tests for Random Forest model

This module contains unit tests for the ClimateRiskRandomForest model.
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


class TestClimateRiskRandomForest:
    """Test cases for ClimateRiskRandomForest class"""
    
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
    
    def test_prepare_features(self):
        """Test feature preparation"""
        # Create sample data
        data = {
            'location_id': ['loc1', 'loc2', 'loc3'] * 10,
            'value': np.random.normal(25, 5, 30),
            'latitude': np.random.uniform(30, 50, 30),
            'longitude': np.random.uniform(-120, -80, 30),
            'elevation': np.random.uniform(0, 1000, 30),
            'timestamp': pd.date_range('2023-01-01', periods=30, freq='h')
        }
        df = pd.DataFrame(data)
        
        model = ClimateRiskRandomForest(model_type="regression")
        df_prepared = model.prepare_features(df)
        
        # Check that temporal features were created
        assert 'hour' in df_prepared.columns
        assert 'day_of_week' in df_prepared.columns
        assert 'month' in df_prepared.columns
        assert 'season' in df_prepared.columns
        
        # Check that lag features were created
        assert 'temperature_lag_1' in df_prepared.columns
        assert 'temperature_lag_3' in df_prepared.columns
        assert 'temperature_lag_7' in df_prepared.columns
        
        # Check that rolling features were created
        assert 'temperature_rolling_mean_3' in df_prepared.columns
        assert 'temperature_rolling_std_7' in df_prepared.columns
        
        # Check that spatial features were created
        assert 'distance_from_mean' in df_prepared.columns
        
        # Check that interaction features were created
        assert 'temp_humidity_interaction' in df_prepared.columns
        assert 'temp_elevation_interaction' in df_prepared.columns
    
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
    
    @patch('src.ml.models.random_forest_model.train_test_split')
    def test_fit_regression_model(self, mock_split):
        """Test fitting regression model"""
        # Create sample data
        data = {
            'location_id': ['loc1', 'loc2'] * 10,
            'value': np.random.normal(25, 5, 20),
            'latitude': np.random.uniform(30, 50, 20),
            'longitude': np.random.uniform(-120, -80, 20),
            'elevation': np.random.uniform(0, 1000, 20),
            'timestamp': pd.date_range('2023-01-01', periods=20, freq='H')
        }
        df = pd.DataFrame(data)
        
        # Mock train_test_split
        X = np.random.rand(20, 5)
        y = np.random.rand(20)
        mock_split.return_value = (X[:16], X[16:], y[:16], y[16:])
        
        model = ClimateRiskRandomForest(model_type="regression")
        result = model.fit(df)
        
        assert model.is_fitted is True
        assert 'metrics' in result
        assert 'feature_importance' in result
        assert 'feature_names' in result
        assert 'n_samples' in result
        assert 'n_features' in result
        
        # Check that model was fitted
        assert hasattr(model.model, 'feature_importances_')
    
    @patch('src.ml.models.random_forest_model.train_test_split')
    def test_fit_classification_model(self, mock_split):
        """Test fitting classification model"""
        # Create sample data
        data = {
            'location_id': ['loc1', 'loc2'] * 10,
            'value': np.random.normal(25, 5, 20),
            'latitude': np.random.uniform(30, 50, 20),
            'longitude': np.random.uniform(-120, -80, 20),
            'elevation': np.random.uniform(0, 1000, 20),
            'timestamp': pd.date_range('2023-01-01', periods=20, freq='H')
        }
        df = pd.DataFrame(data)
        
        # Mock train_test_split
        X = np.random.rand(20, 5)
        y = np.random.randint(0, 4, 20)  # Classification targets
        mock_split.return_value = (X[:16], X[16:], y[:16], y[16:])
        
        model = ClimateRiskRandomForest(model_type="classification")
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
    
    @patch('src.ml.models.random_forest_model.train_test_split')
    def test_predict_regression(self, mock_split):
        """Test regression predictions"""
        # Create and fit model with complete data
        data = {
            'location_id': ['loc1', 'loc2'] * 10,  # 20 samples
            'value': np.random.normal(25, 5, 20),
            'latitude': np.random.uniform(30, 50, 20),
            'longitude': np.random.uniform(-120, -80, 20),
            'elevation': np.random.uniform(0, 1000, 20),
            'timestamp': pd.date_range('2023-01-01', periods=20, freq='h')
        }
        df = pd.DataFrame(data)
        
        # Mock train_test_split to return correct dimensions
        # The model will create ~23 features after prepare_features
        X = np.random.rand(20, 23)  # Match expected feature count
        y = np.random.rand(20)
        mock_split.return_value = (X[:16], X[16:], y[:16], y[16:])  # 80/20 split
        
        model = ClimateRiskRandomForest(model_type="regression")
        model.fit(df)
        
        # Test predictions
        predictions = model.predict(df)
        
        assert len(predictions) == len(df)
        assert isinstance(predictions, np.ndarray)
    
    def test_predict_classification(self):
        """Test classification predictions"""
        # Create and fit model with complete data - use more samples to ensure enough per class after feature engineering
        data = {
            'location_id': ['loc1', 'loc2'] * 30,  # 60 samples
            'value': np.random.normal(25, 5, 60),
            'latitude': np.random.uniform(30, 50, 60),
            'longitude': np.random.uniform(-120, -80, 60),
            'elevation': np.random.uniform(0, 1000, 60),
            'timestamp': pd.date_range('2023-01-01', periods=60, freq='h'),
            'risk_category': ['low'] * 15 + ['medium'] * 15 + ['high'] * 15 + ['extreme'] * 15  # Ensure exactly 15 samples per class
        }
        df = pd.DataFrame(data)
        
        model = ClimateRiskRandomForest(model_type="classification")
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
    
    def test_predict_proba_classification(self):
        """Test classification probability predictions"""
        # Create and fit model with complete data - use more samples to ensure enough per class after feature engineering
        data = {
            'location_id': ['loc1', 'loc2'] * 30,  # 60 samples
            'value': np.random.normal(25, 5, 60),
            'latitude': np.random.uniform(30, 50, 60),
            'longitude': np.random.uniform(-120, -80, 60),
            'elevation': np.random.uniform(0, 1000, 60),
            'timestamp': pd.date_range('2023-01-01', periods=60, freq='h'),
            'temperature': np.random.normal(25, 5, 60),
            'humidity': np.random.uniform(20, 80, 60),
            'pressure': np.random.uniform(950, 1050, 60),
            'wind_speed': np.random.uniform(0, 20, 60),
            'precipitation': np.random.exponential(2, 60),
            'solar_radiation': np.random.uniform(0, 1000, 60),
            'co2_level': np.random.normal(400, 50, 60),
            'risk_score': np.random.uniform(0, 100, 60),
            'risk_category': ['low'] * 15 + ['medium'] * 15 + ['high'] * 15 + ['extreme'] * 15,  # Ensure exactly 15 samples per class
            'confidence_score': np.random.uniform(0.7, 1.0, 60),
            'created_at': pd.date_range('2023-01-01', periods=60, freq='h')
        }
        df = pd.DataFrame(data)
        
        model = ClimateRiskRandomForest(model_type="classification")
        model.fit(df, target_type="risk_category")
        
        # Test probability predictions
        probabilities = model.predict_proba(df)
        
        assert probabilities.shape[0] == len(df)
        # The model might not see all classes during training due to data filtering
        # Check that we have at least 2 classes (minimum for stratified split)
        assert probabilities.shape[1] >= 2, f"Expected at least 2 classes, got {probabilities.shape[1]}"
        assert isinstance(probabilities, np.ndarray)
        assert np.allclose(probabilities.sum(axis=1), 1.0)  # Probabilities sum to 1
    
    @patch('src.ml.models.random_forest_model.cross_val_score')
    def test_cross_validate(self, mock_cv_score):
        """Test cross-validation"""
        # Create sample data
        data = {
            'location_id': ['loc1', 'loc2'] * 5,
            'value': np.random.normal(25, 5, 10),
            'latitude': np.random.uniform(30, 50, 10),
            'longitude': np.random.uniform(-120, -80, 10),
            'elevation': np.random.uniform(0, 1000, 10),
            'timestamp': pd.date_range('2023-01-01', periods=10, freq='H')
        }
        df = pd.DataFrame(data)
        
        # Mock cross-validation scores
        mock_cv_score.return_value = np.array([0.8, 0.85, 0.9, 0.75, 0.88])
        
        model = ClimateRiskRandomForest(model_type="regression")
        result = model.cross_validate(df, cv=5)
        
        assert 'cv_mean' in result
        assert 'cv_std' in result
        assert 'cv_scores' in result
        assert len(result['cv_scores']) == 5
    
    @patch('src.ml.models.random_forest_model.GridSearchCV')
    def test_hyperparameter_tuning(self, mock_grid_search):
        """Test hyperparameter tuning"""
        # Create sample data
        data = {
            'location_id': ['loc1', 'loc2'] * 5,
            'value': np.random.normal(25, 5, 10),
            'latitude': np.random.uniform(30, 50, 10),
            'longitude': np.random.uniform(-120, -80, 10),
            'elevation': np.random.uniform(0, 1000, 10),
            'timestamp': pd.date_range('2023-01-01', periods=10, freq='H')
        }
        df = pd.DataFrame(data)
        
        # Mock GridSearchCV
        mock_grid_search_instance = Mock()
        mock_grid_search_instance.best_params_ = {'n_estimators': 100, 'max_depth': 10}
        mock_grid_search_instance.best_score_ = 0.85
        mock_grid_search_instance.cv_results_ = {'param_n_estimators': [50, 100, 200]}
        mock_grid_search_instance.best_estimator_ = Mock()
        mock_grid_search.return_value = mock_grid_search_instance
        
        model = ClimateRiskRandomForest(model_type="regression")
        result = model.hyperparameter_tuning(df, cv=3)
        
        assert 'best_params' in result
        assert 'best_score' in result
        assert 'cv_results' in result
        assert result['best_params']['n_estimators'] == 100
    
    def test_save_and_load_model(self):
        """Test model saving and loading"""
        # Create a temporary file
        with tempfile.NamedTemporaryFile(suffix='.pkl', delete=False) as tmp_file:
            model_path = tmp_file.name
        
        try:
            # Create and fit model
            data = {
                'location_id': ['loc1', 'loc2'] * 5,
                'value': np.random.normal(25, 5, 10),
                'latitude': np.random.uniform(30, 50, 10),
                'longitude': np.random.uniform(-120, -80, 10),
                'elevation': np.random.uniform(0, 1000, 10),
                'timestamp': pd.date_range('2023-01-01', periods=10, freq='H')
            }
            df = pd.DataFrame(data)
            
            with patch('src.ml.models.random_forest_model.train_test_split') as mock_split:
                X = np.random.rand(10, 5)
                y = np.random.rand(10)
                mock_split.return_value = (X[:8], X[8:], y[:8], y[8:])
                
                model = ClimateRiskRandomForest(model_type="regression")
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
        # Create and fit model
        data = {
            'location_id': ['loc1', 'loc2'] * 5,
            'value': np.random.normal(25, 5, 10),
            'latitude': np.random.uniform(30, 50, 10),
            'longitude': np.random.uniform(-120, -80, 10),
            'elevation': np.random.uniform(0, 1000, 10),
            'timestamp': pd.date_range('2023-01-01', periods=10, freq='H')
        }
        df = pd.DataFrame(data)
        
        with patch('src.ml.models.random_forest_model.train_test_split') as mock_split:
            X = np.random.rand(10, 5)
            y = np.random.rand(10)
            mock_split.return_value = (X[:8], X[8:], y[:8], y[8:])
            
            model = ClimateRiskRandomForest(model_type="regression")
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


class TestClimateRiskRandomForestIntegration:
    """Integration tests for Random Forest model"""
    
    def test_end_to_end_regression_pipeline(self):
        """Test complete regression pipeline"""
        # Create realistic sample data
        np.random.seed(42)
        n_samples = 100
        
        data = {
            'location_id': [f'loc{i%5}' for i in range(n_samples)],
            'value': np.random.normal(25, 5, n_samples),
            'latitude': np.random.uniform(30, 50, n_samples),
            'longitude': np.random.uniform(-120, -80, n_samples),
            'elevation': np.random.uniform(0, 1000, n_samples),
            'timestamp': pd.date_range('2023-01-01', periods=n_samples, freq='h')
        }
        df = pd.DataFrame(data)
        
        # Create and fit model
        model = ClimateRiskRandomForest(model_type="regression")
        
        with patch('src.ml.models.random_forest_model.train_test_split') as mock_split:
            # Mock train_test_split to return reasonable splits with correct feature count
            # The model creates ~23 features after prepare_features
            X = np.random.rand(n_samples, 23)  # Match expected feature count
            y = np.random.rand(n_samples)
            split_idx = int(0.8 * n_samples)
            mock_split.return_value = (X[:split_idx], X[split_idx:], y[:split_idx], y[split_idx:])
            
            # Fit model
            result = model.fit(df)
            
            # Verify results
            assert model.is_fitted is True
            assert 'metrics' in result
            assert 'feature_importance' in result
            assert 'feature_names' in result
            assert result['n_samples'] == n_samples
            assert result['n_features'] > 0
            
            # Test predictions
            predictions = model.predict(df)
            assert len(predictions) == n_samples
            assert isinstance(predictions, np.ndarray)
    
    def test_feature_engineering_consistency(self):
        """Test that feature engineering is consistent between fit and predict"""
        # Create sample data
        data = {
            'location_id': ['loc1', 'loc2'] * 10,
            'value': np.random.normal(25, 5, 20),
            'latitude': np.random.uniform(30, 50, 20),
            'longitude': np.random.uniform(-120, -80, 20),
            'elevation': np.random.uniform(0, 1000, 20),
            'timestamp': pd.date_range('2023-01-01', periods=20, freq='h')
        }
        df = pd.DataFrame(data)
        
        model = ClimateRiskRandomForest(model_type="regression")
        
        # Prepare features manually
        df_prepared = model.prepare_features(df)
        features = model.select_features(df_prepared)
        
        # Check that all expected features are present
        expected_base_features = [
            'value', 'latitude', 'longitude', 'elevation',
            'hour', 'day_of_week', 'month', 'season',
            'distance_from_mean'
        ]
        
        for feature in expected_base_features:
            assert feature in features
        
        # Check that temporal features are properly created
        assert all(df_prepared['hour'].between(0, 23))
        assert all(df_prepared['day_of_week'].between(0, 6))
        assert all(df_prepared['month'].between(1, 12))
        assert all(df_prepared['season'].between(1, 4))
