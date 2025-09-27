"""
Climate Prediction Models for Climaris

This module implements machine learning models for climate prediction,
risk assessment, and anomaly detection.
"""

import logging
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, Any, List, Tuple, Optional
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import joblib
import json
from pathlib import Path

logger = logging.getLogger(__name__)

class ClimatePredictionModel:
    """Base class for climate prediction models"""
    
    def __init__(self, model_name: str, model_type: str = "regression"):
        """
        Initialize climate prediction model
        
        Args:
            model_name: Name of the model
            model_type: Type of model (regression, classification, time_series)
        """
        self.model_name = model_name
        self.model_type = model_type
        self.model = None
        self.scaler = StandardScaler()
        self.feature_columns = []
        self.target_column = ""
        self.is_trained = False
        self.performance_metrics = {}
        self.training_data_period = ""
        
        logger.info(f"Initialized {model_name} model")
    
    def prepare_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Prepare features for model training/prediction
        
        Args:
            data: Input data
            
        Returns:
            Processed features
        """
        # Create time-based features
        if 'timestamp' in data.columns:
            data['timestamp'] = pd.to_datetime(data['timestamp'])
            data['hour'] = data['timestamp'].dt.hour
            data['day_of_year'] = data['timestamp'].dt.dayofyear
            data['month'] = data['timestamp'].dt.month
            data['year'] = data['timestamp'].dt.year
        
        # Create lag features for time series
        if 'value' in data.columns:
            for lag in [1, 2, 3, 6, 12, 24]:  # Hours
                data[f'value_lag_{lag}'] = data['value'].shift(lag)
        
        # Create rolling statistics
        if 'value' in data.columns:
            for window in [3, 6, 12, 24]:  # Hours
                data[f'value_rolling_mean_{window}'] = data['value'].rolling(window=window).mean()
                data[f'value_rolling_std_{window}'] = data['value'].rolling(window=window).std()
        
        # Create interaction features
        if 'temperature' in data.columns and 'humidity' in data.columns:
            data['temp_humidity_interaction'] = data['temperature'] * data['humidity']
        
        if 'temperature' in data.columns and 'pressure' in data.columns:
            data['temp_pressure_interaction'] = data['temperature'] * data['pressure']
        
        # Create seasonal features
        if 'day_of_year' in data.columns:
            data['sin_day_of_year'] = np.sin(2 * np.pi * data['day_of_year'] / 365)
            data['cos_day_of_year'] = np.cos(2 * np.pi * data['day_of_year'] / 365)
        
        if 'hour' in data.columns:
            data['sin_hour'] = np.sin(2 * np.pi * data['hour'] / 24)
            data['cos_hour'] = np.cos(2 * np.pi * data['hour'] / 24)
        
        return data
    
    def train(self, X: pd.DataFrame, y: pd.Series) -> Dict[str, Any]:
        """
        Train the model
        
        Args:
            X: Feature matrix
            y: Target values
            
        Returns:
            Training results
        """
        try:
            # Prepare features
            X_processed = self.prepare_features(X.copy())
            
            # Select feature columns
            if not self.feature_columns:
                # Auto-select numeric columns
                self.feature_columns = X_processed.select_dtypes(include=[np.number]).columns.tolist()
                # Remove target column if present
                if self.target_column in self.feature_columns:
                    self.feature_columns.remove(self.target_column)
            
            X_features = X_processed[self.feature_columns].fillna(0)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X_features, y, test_size=0.2, random_state=42
            )
            
            # Scale features
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Train model
            self.model.fit(X_train_scaled, y_train)
            
            # Make predictions
            y_pred_train = self.model.predict(X_train_scaled)
            y_pred_test = self.model.predict(X_test_scaled)
            
            # Calculate metrics
            train_metrics = self._calculate_metrics(y_train, y_pred_train)
            test_metrics = self._calculate_metrics(y_test, y_pred_test)
            
            self.performance_metrics = {
                'train': train_metrics,
                'test': test_metrics,
                'feature_importance': self._get_feature_importance(X_features.columns)
            }
            
            self.is_trained = True
            
            logger.info(f"Model {self.model_name} trained successfully")
            logger.info(f"Test R²: {test_metrics['r2_score']:.4f}")
            logger.info(f"Test RMSE: {test_metrics['rmse']:.4f}")
            
            return {
                'success': True,
                'performance_metrics': self.performance_metrics,
                'feature_columns': self.feature_columns
            }
            
        except Exception as e:
            logger.error(f"Error training model {self.model_name}: {e}")
            return {'success': False, 'error': str(e)}
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """
        Make predictions
        
        Args:
            X: Feature matrix
            
        Returns:
            Predictions
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        # Prepare features
        X_processed = self.prepare_features(X.copy())
        X_features = X_processed[self.feature_columns].fillna(0)
        
        # Scale features
        X_scaled = self.scaler.transform(X_features)
        
        # Make predictions
        predictions = self.model.predict(X_scaled)
        
        return predictions
    
    def _calculate_metrics(self, y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
        """Calculate performance metrics"""
        return {
            'mse': mean_squared_error(y_true, y_pred),
            'rmse': np.sqrt(mean_squared_error(y_true, y_pred)),
            'mae': mean_absolute_error(y_true, y_pred),
            'r2_score': r2_score(y_true, y_pred)
        }
    
    def _get_feature_importance(self, feature_names: List[str]) -> Dict[str, float]:
        """Get feature importance if available"""
        if hasattr(self.model, 'feature_importances_'):
            return dict(zip(feature_names, self.model.feature_importances_))
        return {}
    
    def save_model(self, filepath: str) -> bool:
        """Save model to file"""
        try:
            model_data = {
                'model_name': self.model_name,
                'model_type': self.model_type,
                'feature_columns': self.feature_columns,
                'target_column': self.target_column,
                'performance_metrics': self.performance_metrics,
                'training_data_period': self.training_data_period,
                'is_trained': self.is_trained
            }
            
            # Save model and scaler
            joblib.dump({
                'model': self.model,
                'scaler': self.scaler,
                'metadata': model_data
            }, filepath)
            
            logger.info(f"Model saved to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving model: {e}")
            return False
    
    def load_model(self, filepath: str) -> bool:
        """Load model from file"""
        try:
            model_data = joblib.load(filepath)
            
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            metadata = model_data['metadata']
            
            self.model_name = metadata['model_name']
            self.model_type = metadata['model_type']
            self.feature_columns = metadata['feature_columns']
            self.target_column = metadata['target_column']
            self.performance_metrics = metadata['performance_metrics']
            self.training_data_period = metadata['training_data_period']
            self.is_trained = metadata['is_trained']
            
            logger.info(f"Model loaded from {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False

class TemperaturePredictionModel(ClimatePredictionModel):
    """Temperature prediction model"""
    
    def __init__(self):
        super().__init__("temperature_prediction", "regression")
        self.model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        self.target_column = "temperature"

class HumidityPredictionModel(ClimatePredictionModel):
    """Humidity prediction model"""
    
    def __init__(self):
        super().__init__("humidity_prediction", "regression")
        self.model = GradientBoostingRegressor(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            random_state=42
        )
        self.target_column = "humidity"

class PressurePredictionModel(ClimatePredictionModel):
    """Atmospheric pressure prediction model"""
    
    def __init__(self):
        super().__init__("pressure_prediction", "regression")
        self.model = Ridge(alpha=1.0)
        self.target_column = "pressure"

class ClimateRiskAssessmentModel(ClimatePredictionModel):
    """Climate risk assessment model"""
    
    def __init__(self):
        super().__init__("climate_risk_assessment", "regression")
        self.model = RandomForestRegressor(
            n_estimators=200,
            max_depth=15,
            random_state=42,
            n_jobs=-1
        )
        self.target_column = "risk_score"
    
    def calculate_risk_score(self, temperature: float, humidity: float, 
                           pressure: float, wind_speed: float = 0) -> float:
        """
        Calculate climate risk score based on current conditions
        
        Args:
            temperature: Temperature in Celsius
            humidity: Humidity percentage
            pressure: Atmospheric pressure in hPa
            wind_speed: Wind speed in m/s
            
        Returns:
            Risk score between 0 and 1
        """
        # Heat stress risk
        heat_risk = 0
        if temperature > 35:
            heat_risk = min(1.0, (temperature - 35) / 15)  # Max risk at 50°C
        elif temperature > 30:
            heat_risk = (temperature - 30) / 10 * 0.5  # Partial risk
        
        # Humidity risk
        humidity_risk = 0
        if humidity > 80 and temperature > 25:
            humidity_risk = min(1.0, (humidity - 80) / 20)  # High humidity risk
        
        # Pressure risk (extreme weather)
        pressure_risk = 0
        if pressure < 980 or pressure > 1040:
            pressure_risk = min(1.0, abs(pressure - 1013) / 50)
        
        # Wind risk
        wind_risk = 0
        if wind_speed > 20:
            wind_risk = min(1.0, (wind_speed - 20) / 30)  # High wind risk
        
        # Combined risk score
        risk_score = max(heat_risk, humidity_risk, pressure_risk, wind_risk)
        
        return min(1.0, risk_score)

class ClimateAnomalyDetector(ClimatePredictionModel):
    """Climate anomaly detection model"""
    
    def __init__(self):
        super().__init__("climate_anomaly_detector", "classification")
        self.model = RandomForestRegressor(
            n_estimators=100,
            max_depth=8,
            random_state=42,
            n_jobs=-1
        )
        self.target_column = "anomaly_score"
        self.threshold = 0.7  # Anomaly threshold
    
    def detect_anomalies(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Detect anomalies in climate data
        
        Args:
            data: Climate data
            
        Returns:
            Data with anomaly scores and flags
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before detecting anomalies")
        
        # Prepare features
        X_processed = self.prepare_features(data.copy())
        X_features = X_processed[self.feature_columns].fillna(0)
        
        # Scale features
        X_scaled = self.scaler.transform(X_features)
        
        # Get anomaly scores
        anomaly_scores = self.model.predict(X_scaled)
        
        # Add anomaly information to data
        data['anomaly_score'] = anomaly_scores
        data['is_anomaly'] = anomaly_scores > self.threshold
        data['anomaly_severity'] = pd.cut(
            anomaly_scores, 
            bins=[0, 0.3, 0.6, 0.8, 1.0], 
            labels=['low', 'medium', 'high', 'critical']
        )
        
        return data

class ModelManager:
    """Manager for climate prediction models"""
    
    def __init__(self, models_dir: str = "./models"):
        """
        Initialize model manager
        
        Args:
            models_dir: Directory to store models
        """
        self.models_dir = Path(models_dir)
        self.models_dir.mkdir(exist_ok=True)
        
        self.models = {
            'temperature': TemperaturePredictionModel(),
            'humidity': HumidityPredictionModel(),
            'pressure': PressurePredictionModel(),
            'risk_assessment': ClimateRiskAssessmentModel(),
            'anomaly_detector': ClimateAnomalyDetector()
        }
        
        logger.info("ModelManager initialized")
    
    def train_all_models(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        Train all models with provided data
        
        Args:
            data: Training data
            
        Returns:
            Training results for all models
        """
        results = {}
        
        for model_name, model in self.models.items():
            logger.info(f"Training {model_name} model...")
            
            # Prepare target data
            if model.target_column in data.columns:
                y = data[model.target_column]
                X = data.drop(columns=[model.target_column])
                
                # Train model
                result = model.train(X, y)
                results[model_name] = result
                
                # Save model
                model_path = self.models_dir / f"{model_name}_model.pkl"
                model.save_model(str(model_path))
            else:
                logger.warning(f"Target column {model.target_column} not found in data")
                results[model_name] = {'success': False, 'error': 'Target column not found'}
        
        return results
    
    def load_all_models(self) -> Dict[str, bool]:
        """Load all saved models"""
        results = {}
        
        for model_name, model in self.models.items():
            model_path = self.models_dir / f"{model_name}_model.pkl"
            
            if model_path.exists():
                success = model.load_model(str(model_path))
                results[model_name] = success
            else:
                logger.warning(f"Model file not found: {model_path}")
                results[model_name] = False
        
        return results
    
    def predict_temperature(self, data: pd.DataFrame) -> np.ndarray:
        """Predict temperature"""
        return self.models['temperature'].predict(data)
    
    def predict_humidity(self, data: pd.DataFrame) -> np.ndarray:
        """Predict humidity"""
        return self.models['humidity'].predict(data)
    
    def predict_pressure(self, data: pd.DataFrame) -> np.ndarray:
        """Predict atmospheric pressure"""
        return self.models['pressure'].predict(data)
    
    def assess_risk(self, temperature: float, humidity: float, 
                   pressure: float, wind_speed: float = 0) -> float:
        """Assess climate risk"""
        return self.models['risk_assessment'].calculate_risk_score(
            temperature, humidity, pressure, wind_speed
        )
    
    def detect_anomalies(self, data: pd.DataFrame) -> pd.DataFrame:
        """Detect climate anomalies"""
        return self.models['anomaly_detector'].detect_anomalies(data)
    
    def get_model_performance(self) -> Dict[str, Any]:
        """Get performance metrics for all models"""
        performance = {}
        
        for model_name, model in self.models.items():
            if model.is_trained:
                performance[model_name] = model.performance_metrics
            else:
                performance[model_name] = {'status': 'not_trained'}
        
        return performance
