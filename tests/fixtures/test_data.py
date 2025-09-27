#!/usr/bin/env python3
"""
Test data fixtures for Climaris platform tests.

This module provides reusable test data that can be used across
unit, integration, and end-to-end tests.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any
import pytest


@pytest.fixture
def sample_climate_data():
    """Sample climate data for testing"""
    np.random.seed(42)
    n_samples = 100
    
    data = {
        'location_id': [f'loc{i%10}' for i in range(n_samples)],
        'temperature': np.random.normal(25, 5, n_samples),
        'humidity': np.random.uniform(20, 80, n_samples),
        'pressure': np.random.uniform(950, 1050, n_samples),
        'latitude': np.random.uniform(30, 50, n_samples),
        'longitude': np.random.uniform(-120, -80, n_samples),
        'elevation': np.random.uniform(0, 1000, n_samples),
        'timestamp': pd.date_range('2023-01-01', periods=n_samples, freq='h'),
        'wind_speed': np.random.uniform(0, 20, n_samples),
        'wind_direction': np.random.uniform(0, 360, n_samples),
        'precipitation': np.random.exponential(2, n_samples),
        'solar_radiation': np.random.uniform(0, 1000, n_samples)
    }
    
    return pd.DataFrame(data)


@pytest.fixture
def sample_bronze_data():
    """Sample Bronze layer data (raw)"""
    np.random.seed(42)
    n_samples = 50
    
    data = {
        'raw_temperature': np.random.normal(25, 10, n_samples),
        'raw_humidity': np.random.uniform(0, 100, n_samples),
        'raw_pressure': np.random.uniform(900, 1100, n_samples),
        'raw_wind_speed': np.random.uniform(0, 25, n_samples),
        'raw_wind_direction': np.random.uniform(0, 360, n_samples),
        'raw_precipitation': np.random.exponential(3, n_samples),
        'raw_solar_radiation': np.random.uniform(0, 1200, n_samples),
        'timestamp': pd.date_range('2023-01-01', periods=n_samples, freq='h'),
        'source': ['satellite'] * 25 + ['ground_station'] * 25,
        'quality_flag': np.random.choice([0, 1], n_samples, p=[0.1, 0.9])
    }
    
    return pd.DataFrame(data)


@pytest.fixture
def sample_silver_data():
    """Sample Silver layer data (cleaned)"""
    np.random.seed(42)
    n_samples = 50
    
    data = {
        'temperature': np.random.normal(25, 5, n_samples),
        'humidity': np.random.uniform(20, 80, n_samples),
        'pressure': np.random.uniform(950, 1050, n_samples),
        'wind_speed': np.random.uniform(0, 20, n_samples),
        'wind_direction': np.random.uniform(0, 360, n_samples),
        'precipitation': np.random.exponential(2, n_samples),
        'solar_radiation': np.random.uniform(0, 1000, n_samples),
        'timestamp': pd.date_range('2023-01-01', periods=n_samples, freq='h'),
        'quality_score': np.random.uniform(0.8, 1.0, n_samples),
        'validation_status': ['passed'] * 45 + ['warning'] * 5,
        'cleaning_notes': [''] * 45 + ['Outlier removed'] * 5
    }
    
    return pd.DataFrame(data)


@pytest.fixture
def sample_gold_data():
    """Sample Gold layer data (analytics-ready)"""
    np.random.seed(42)
    n_samples = 50
    
    data = {
        'location_id': [f'loc{i%10}' for i in range(n_samples)],
        'temperature': np.random.normal(25, 5, n_samples),
        'humidity': np.random.uniform(20, 80, n_samples),
        'pressure': np.random.uniform(950, 1050, n_samples),
        'latitude': np.random.uniform(30, 50, n_samples),
        'longitude': np.random.uniform(-120, -80, n_samples),
        'elevation': np.random.uniform(0, 1000, n_samples),
        'timestamp': pd.date_range('2023-01-01', periods=n_samples, freq='h'),
        'risk_score': np.random.uniform(0, 100, n_samples),
        'risk_category': np.random.choice(['low', 'medium', 'high', 'extreme'], n_samples),
        'anomaly_score': np.random.normal(0, 1, n_samples),
        'trend_direction': np.random.choice(['increasing', 'decreasing', 'stable'], n_samples),
        'confidence_level': np.random.uniform(0.7, 1.0, n_samples)
    }
    
    return pd.DataFrame(data)


@pytest.fixture
def sample_training_data():
    """Sample data for ML model training"""
    np.random.seed(42)
    n_samples = 200
    
    data = {
        'location_id': [f'loc{i%20}' for i in range(n_samples)],
        'temperature': np.random.normal(25, 5, n_samples),
        'humidity': np.random.uniform(20, 80, n_samples),
        'pressure': np.random.uniform(950, 1050, n_samples),
        'latitude': np.random.uniform(30, 50, n_samples),
        'longitude': np.random.uniform(-120, -80, n_samples),
        'elevation': np.random.uniform(0, 1000, n_samples),
        'timestamp': pd.date_range('2023-01-01', periods=n_samples, freq='h'),
        'wind_speed': np.random.uniform(0, 20, n_samples),
        'wind_direction': np.random.uniform(0, 360, n_samples),
        'precipitation': np.random.exponential(2, n_samples),
        'solar_radiation': np.random.uniform(0, 1000, n_samples)
    }
    
    # Create target variables
    df = pd.DataFrame(data)
    
    # Risk score (regression target)
    df['risk_score'] = (
        (df['temperature'] - 25) ** 2 / 25 +  # Temperature deviation
        (df['humidity'] - 50) ** 2 / 900 +    # Humidity deviation
        df['precipitation'] / 10 +             # Precipitation impact
        (df['elevation'] - 500) ** 2 / 250000 # Elevation impact
    )
    df['risk_score'] = np.clip(df['risk_score'] * 20, 0, 100)
    
    # Risk category (classification target)
    df['risk_category'] = pd.cut(
        df['risk_score'],
        bins=[0, 25, 50, 75, 100],
        labels=['low', 'medium', 'high', 'extreme']
    )
    
    return df


@pytest.fixture
def sample_prediction_data():
    """Sample data for ML model predictions"""
    np.random.seed(42)
    n_samples = 50
    
    data = {
        'location_id': [f'loc{i%10}' for i in range(n_samples)],
        'temperature': np.random.normal(25, 5, n_samples),
        'humidity': np.random.uniform(20, 80, n_samples),
        'pressure': np.random.uniform(950, 1050, n_samples),
        'latitude': np.random.uniform(30, 50, n_samples),
        'longitude': np.random.uniform(-120, -80, n_samples),
        'elevation': np.random.uniform(0, 1000, n_samples),
        'timestamp': pd.date_range('2023-01-01', periods=n_samples, freq='h'),
        'wind_speed': np.random.uniform(0, 20, n_samples),
        'wind_direction': np.random.uniform(0, 360, n_samples),
        'precipitation': np.random.exponential(2, n_samples),
        'solar_radiation': np.random.uniform(0, 1000, n_samples)
    }
    
    return pd.DataFrame(data)


@pytest.fixture
def sample_time_series_data():
    """Sample time series data for LSTM models"""
    np.random.seed(42)
    n_samples = 1000
    
    # Create time series with trend and seasonality
    time_index = pd.date_range('2020-01-01', periods=n_samples, freq='h')
    
    # Base trend
    trend = np.linspace(20, 30, n_samples)
    
    # Seasonal component (daily and yearly)
    daily_seasonal = 5 * np.sin(2 * np.pi * np.arange(n_samples) / 24)
    yearly_seasonal = 3 * np.sin(2 * np.pi * np.arange(n_samples) / (24 * 365))
    
    # Random noise
    noise = np.random.normal(0, 1, n_samples)
    
    # Combine components
    temperature = trend + daily_seasonal + yearly_seasonal + noise
    
    data = {
        'timestamp': time_index,
        'temperature': temperature,
        'humidity': np.random.uniform(20, 80, n_samples),
        'pressure': np.random.uniform(950, 1050, n_samples),
        'location_id': ['loc1'] * n_samples
    }
    
    return pd.DataFrame(data)


@pytest.fixture
def sample_spatial_data():
    """Sample spatial data for GNN models"""
    np.random.seed(42)
    n_locations = 100
    
    # Create spatial grid
    latitudes = np.linspace(30, 50, int(np.sqrt(n_locations)))
    longitudes = np.linspace(-120, -80, int(np.sqrt(n_locations)))
    
    # Generate all combinations
    lat_grid, lon_grid = np.meshgrid(latitudes, longitudes)
    locations = list(zip(lat_grid.flatten(), lon_grid.flatten()))
    
    data = {
        'location_id': [f'loc_{i}' for i in range(len(locations))],
        'latitude': [lat for lat, lon in locations],
        'longitude': [lon for lat, lon in locations],
        'elevation': np.random.uniform(0, 2000, len(locations)),
        'temperature': np.random.normal(25, 5, len(locations)),
        'humidity': np.random.uniform(20, 80, len(locations)),
        'pressure': np.random.uniform(950, 1050, len(locations)),
        'timestamp': pd.date_range('2023-01-01', periods=len(locations), freq='h')
    }
    
    return pd.DataFrame(data)


@pytest.fixture
def sample_anomaly_data():
    """Sample data with anomalies for testing"""
    np.random.seed(42)
    n_samples = 200
    
    # Normal data
    normal_data = pd.DataFrame({
        'location_id': ['loc1'] * 180,
        'temperature': np.random.normal(25, 2, 180),
        'humidity': np.random.uniform(20, 80, 180),
        'timestamp': pd.date_range('2023-01-01', periods=180, freq='h')
    })
    
    # Anomalous data
    anomaly_data = pd.DataFrame({
        'location_id': ['loc1'] * 20,
        'temperature': np.random.normal(35, 2, 20),  # High temperature anomalies
        'humidity': np.random.uniform(90, 100, 20),  # High humidity anomalies
        'timestamp': pd.date_range('2023-01-01', periods=20, freq='h')
    })
    
    # Combine data
    all_data = pd.concat([normal_data, anomaly_data], ignore_index=True)
    
    # Add anomaly labels
    all_data['is_anomaly'] = [0] * 180 + [1] * 20
    
    return all_data


@pytest.fixture
def sample_validation_data():
    """Sample data for validation testing"""
    np.random.seed(42)
    n_samples = 100
    
    data = {
        'location_id': [f'loc{i%10}' for i in range(n_samples)],
        'temperature': np.random.normal(25, 5, n_samples),
        'humidity': np.random.uniform(20, 80, n_samples),
        'pressure': np.random.uniform(950, 1050, n_samples),
        'latitude': np.random.uniform(30, 50, n_samples),
        'longitude': np.random.uniform(-120, -80, n_samples),
        'elevation': np.random.uniform(0, 1000, n_samples),
        'timestamp': pd.date_range('2023-01-01', periods=n_samples, freq='h'),
        'quality_score': np.random.uniform(0.8, 1.0, n_samples),
        'validation_status': np.random.choice(['passed', 'warning', 'failed'], n_samples, p=[0.8, 0.15, 0.05])
    }
    
    return pd.DataFrame(data)


@pytest.fixture
def mock_database_response():
    """Mock database response for testing"""
    return {
        'success': True,
        'data': pd.DataFrame({
            'id': [1, 2, 3],
            'name': ['test1', 'test2', 'test3'],
            'value': [10.5, 20.3, 15.7]
        }),
        'row_count': 3,
        'execution_time': 0.001
    }


@pytest.fixture
def mock_validation_result():
    """Mock validation result for testing"""
    return {
        'success': True,
        'expectations_passed': 15,
        'expectations_failed': 0,
        'total_expectations': 15,
        'validation_time': 0.5,
        'details': {
            'column_completeness': {'success': True, 'details': 'All columns present'},
            'value_ranges': {'success': True, 'details': 'Values within expected ranges'},
            'data_types': {'success': True, 'details': 'Correct data types'}
        }
    }


@pytest.fixture
def mock_training_result():
    """Mock model training result for testing"""
    return {
        'success': True,
        'model_id': 'test_model_123',
        'model_type': 'random_forest',
        'training_time': 45.2,
        'metrics': {
            'train_r2': 0.85,
            'test_r2': 0.82,
            'train_mae': 2.1,
            'test_mae': 2.3
        },
        'feature_importance': {
            'temperature': 0.35,
            'humidity': 0.25,
            'pressure': 0.20,
            'elevation': 0.20
        }
    }


@pytest.fixture
def mock_prediction_result():
    """Mock prediction result for testing"""
    return {
        'success': True,
        'predictions': np.random.normal(50, 15, 100),
        'probabilities': np.random.dirichlet(np.ones(4), 100),
        'confidence_scores': np.random.uniform(0.7, 1.0, 100),
        'prediction_time': 0.05
    }


# Utility functions for creating test data
def create_test_dataframe(rows: int = 100, columns: List[str] = None) -> pd.DataFrame:
    """Create a test DataFrame with specified dimensions"""
    if columns is None:
        columns = ['col1', 'col2', 'col3', 'col4', 'col5']
    
    np.random.seed(42)
    data = {}
    
    for col in columns:
        if 'id' in col.lower():
            data[col] = [f'id_{i}' for i in range(rows)]
        elif 'timestamp' in col.lower():
            data[col] = pd.date_range('2023-01-01', periods=rows, freq='h')
        elif 'category' in col.lower():
            data[col] = np.random.choice(['A', 'B', 'C'], rows)
        elif 'bool' in col.lower():
            data[col] = np.random.choice([True, False], rows)
        else:
            data[col] = np.random.normal(0, 1, rows)
    
    return pd.DataFrame(data)


def create_mock_mlflow_run():
    """Create a mock MLflow run for testing"""
    mock_run = MagicMock()
    mock_run.info.run_id = "test_run_id_123"
    mock_run.info.experiment_id = "test_experiment_456"
    mock_run.info.status = "FINISHED"
    return mock_run


def create_mock_model_artifacts():
    """Create mock model artifacts for testing"""
    return {
        'model_path': '/tmp/test_model.pkl',
        'feature_names': ['feature1', 'feature2', 'feature3'],
        'model_params': {'n_estimators': 100, 'max_depth': 10},
        'training_metrics': {'accuracy': 0.85, 'precision': 0.83, 'recall': 0.87}
    }
