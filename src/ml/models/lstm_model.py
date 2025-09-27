"""
LSTM Model for Climate Time Series Forecasting

This module implements an LSTM model for predicting climate risk
indicators based on time series data.
"""

import logging
import numpy as np
import pandas as pd
from typing import Dict, Any, Optional, Tuple, List
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import joblib
import mlflow
import mlflow.keras
from datetime import datetime
import os

logger = logging.getLogger(__name__)


class ClimateRiskLSTM:
    """LSTM model for climate time series forecasting"""
    
    def __init__(self, sequence_length: int = 30, prediction_horizon: int = 7, **kwargs):
        """
        Initialize the LSTM model
        
        Args:
            sequence_length: Number of time steps to use for prediction
            prediction_horizon: Number of time steps to predict ahead
            **kwargs: Additional parameters for LSTM
        """
        # Validate parameters
        if sequence_length <= 0:
            raise ValueError("sequence_length must be positive")
        if prediction_horizon <= 0:
            raise ValueError("prediction_horizon must be positive")
        
        self.sequence_length = sequence_length
        self.prediction_horizon = prediction_horizon
        self.model = None
        self.scaler = MinMaxScaler(feature_range=(0, 1))
        self.feature_names = None
        self.is_fitted = False
        
        # Default parameters
        default_params = {
            'units': 50,
            'dropout': 0.2,
            'recurrent_dropout': 0.2,
            'learning_rate': 0.001,
            'batch_size': 32,
            'epochs': 100,
            'validation_split': 0.2
        }
        
        # Update with provided parameters
        default_params.update(kwargs)
        
        # Validate parameter ranges
        if not (0 <= default_params['dropout'] <= 1):
            raise ValueError("dropout must be between 0 and 1")
        if not (0 <= default_params['recurrent_dropout'] <= 1):
            raise ValueError("recurrent_dropout must be between 0 and 1")
        if default_params['learning_rate'] <= 0:
            raise ValueError("learning_rate must be positive")
        
        self.params = default_params
    
    def prepare_time_series_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Prepare time series data for LSTM
        
        Args:
            df: Input DataFrame with climate measurements
            
        Returns:
            DataFrame with prepared time series features
        """
        df = df.copy()
        
        # Ensure data is sorted by timestamp
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values(['location_id', 'timestamp']).reset_index(drop=True)
        
        # Create temporal features
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        df['month'] = df['timestamp'].dt.month
        df['day_of_year'] = df['timestamp'].dt.dayofyear
        df['season'] = df['timestamp'].dt.month % 12 // 3 + 1
        
        # Create lag features
        for lag in [1, 3, 7, 14]:
            df[f'value_lag_{lag}'] = df.groupby('location_id')['value'].shift(lag)
        
        # Create rolling statistics
        for window in [3, 7, 14, 30]:
            df[f'value_rolling_mean_{window}'] = df.groupby('location_id')['value'].rolling(window).mean().reset_index(0, drop=True)
            df[f'value_rolling_std_{window}'] = df.groupby('location_id')['value'].rolling(window).std().reset_index(0, drop=True)
            df[f'value_rolling_min_{window}'] = df.groupby('location_id')['value'].rolling(window).min().reset_index(0, drop=True)
            df[f'value_rolling_max_{window}'] = df.groupby('location_id')['value'].rolling(window).max().reset_index(0, drop=True)
        
        # Create seasonal features
        df['sin_hour'] = np.sin(2 * np.pi * df['hour'] / 24)
        df['cos_hour'] = np.cos(2 * np.pi * df['hour'] / 24)
        df['sin_day'] = np.sin(2 * np.pi * df['day_of_year'] / 365)
        df['cos_day'] = np.cos(2 * np.pi * df['day_of_year'] / 365)
        df['sin_month'] = np.sin(2 * np.pi * df['month'] / 12)
        df['cos_month'] = np.cos(2 * np.pi * df['month'] / 12)
        
        # Create spatial features
        df['distance_from_mean'] = np.sqrt(
            (df['latitude'] - df['latitude'].mean())**2 + 
            (df['longitude'] - df['longitude'].mean())**2
        )
        
        # Create interaction features
        df['temp_elevation_interaction'] = df['value'] * df['elevation']
        df['temp_spatial_interaction'] = df['value'] * df['distance_from_mean']
        
        return df
    
    def select_features(self, df: pd.DataFrame) -> List[str]:
        """
        Select features for the LSTM model
        
        Args:
            df: Input DataFrame
            
        Returns:
            List of feature column names
        """
        # Base features
        base_features = [
            'value', 'latitude', 'longitude', 'elevation',
            'hour', 'day_of_week', 'month', 'day_of_year', 'season',
            'distance_from_mean'
        ]
        
        # Lag features
        lag_features = [col for col in df.columns if 'lag_' in col]
        
        # Rolling features
        rolling_features = [col for col in df.columns if 'rolling_' in col]
        
        # Seasonal features
        seasonal_features = [col for col in df.columns if 'sin_' in col or 'cos_' in col]
        
        # Interaction features
        interaction_features = [col for col in df.columns if 'interaction' in col]
        
        # Combine all features
        all_features = base_features + lag_features + rolling_features + seasonal_features + interaction_features
        
        # Filter features that exist in the DataFrame
        available_features = [f for f in all_features if f in df.columns]
        
        return available_features
    
    def create_sequences(self, data: np.ndarray, target: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Create sequences for LSTM training
        
        Args:
            data: Feature data
            target: Target values
            
        Returns:
            Tuple of (X, y) sequences
        """
        X, y = [], []
        
        for i in range(self.sequence_length, len(data) - self.prediction_horizon + 1):
            X.append(data[i - self.sequence_length:i])
            y.append(target[i:i + self.prediction_horizon])
        
        return np.array(X), np.array(y)
    
    def build_model(self, input_shape: Tuple[int, int]) -> Sequential:
        """
        Build LSTM model architecture
        
        Args:
            input_shape: Shape of input data (sequence_length, n_features)
            
        Returns:
            Compiled Keras model
        """
        model = Sequential([
            # First LSTM layer
            LSTM(
                units=self.params['units'],
                return_sequences=True,
                input_shape=input_shape,
                dropout=self.params['dropout'],
                recurrent_dropout=self.params['recurrent_dropout']
            ),
            BatchNormalization(),
            
            # Second LSTM layer
            LSTM(
                units=self.params['units'] // 2,
                return_sequences=True,
                dropout=self.params['dropout'],
                recurrent_dropout=self.params['recurrent_dropout']
            ),
            BatchNormalization(),
            
            # Third LSTM layer
            LSTM(
                units=self.params['units'] // 4,
                return_sequences=False,
                dropout=self.params['dropout'],
                recurrent_dropout=self.params['recurrent_dropout']
            ),
            BatchNormalization(),
            
            # Dense layers
            Dense(self.params['units'] // 8, activation='relu'),
            Dropout(self.params['dropout']),
            Dense(self.params['units'] // 16, activation='relu'),
            Dropout(self.params['dropout']),
            Dense(self.prediction_horizon, activation='linear')
        ])
        
        # Compile model
        optimizer = Adam(learning_rate=self.params['learning_rate'])
        model.compile(optimizer=optimizer, loss='mse', metrics=['mae'])
        
        return model
    
    def fit(self, df: pd.DataFrame, target_col: str = None) -> Dict[str, Any]:
        """
        Fit the LSTM model
        
        Args:
            df: Training DataFrame
            target_col: Target column name (if None, will use 'value')
            
        Returns:
            Dictionary with training results
        """
        logger.info(f"Starting LSTM training with sequence_length={self.sequence_length}, prediction_horizon={self.prediction_horizon}")
        
        # Prepare features
        df_prepared = self.prepare_time_series_data(df)
        
        # Select features
        feature_names = self.select_features(df_prepared)
        self.feature_names = feature_names
        
        # Prepare target
        target_col = target_col or 'value'
        target = df_prepared[target_col].values
        
        # Prepare features
        features = df_prepared[feature_names].ffill().fillna(0).values
        
        # Scale features
        features_scaled = self.scaler.fit_transform(features)
        
        # Create sequences
        X, y = self.create_sequences(features_scaled, target)
        
        if len(X) == 0:
            raise ValueError("Not enough data to create sequences. Increase sequence_length or add more data.")
        
        logger.info(f"Created {len(X)} sequences with shape {X.shape}")
        
        # Split data
        split_idx = int(0.8 * len(X))
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]
        
        # Build model
        self.model = self.build_model((X.shape[1], X.shape[2]))
        
        # Callbacks
        callbacks = [
            EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True),
            ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=5, min_lr=1e-6)
        ]
        
        # Train model
        logger.info(f"Training model with {len(X_train)} training samples")
        history = self.model.fit(
            X_train, y_train,
            validation_data=(X_test, y_test),
            batch_size=self.params['batch_size'],
            epochs=self.params['epochs'],
            callbacks=callbacks,
            verbose=1
        )
        
        # Make predictions
        y_pred_train = self.model.predict(X_train)
        y_pred_test = self.model.predict(X_test)
        
        # Calculate metrics
        metrics = self._calculate_metrics(y_train, y_pred_train, y_test, y_pred_test)
        
        self.is_fitted = True
        
        logger.info(f"Training completed. Test MSE: {metrics['test_mse']:.4f}, Test MAE: {metrics['test_mae']:.4f}")
        
        return {
            'metrics': metrics,
            'history': history.history,
            'feature_names': feature_names,
            'n_samples': len(X),
            'n_features': len(feature_names),
            'sequence_length': self.sequence_length,
            'prediction_horizon': self.prediction_horizon
        }
    
    def predict(self, df: pd.DataFrame) -> np.ndarray:
        """
        Make predictions
        
        Args:
            df: Input DataFrame
            
        Returns:
            Predictions array
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before making predictions")
        
        # Prepare features
        df_prepared = self.prepare_time_series_data(df)
        
        # Select features
        features = df_prepared[self.feature_names].ffill().fillna(0).values
        
        # Scale features
        features_scaled = self.scaler.transform(features)
        
        # Create sequences
        X, _ = self.create_sequences(features_scaled, np.zeros(len(features_scaled)))
        
        if len(X) == 0:
            raise ValueError("Not enough data to create sequences for prediction")
        
        # Make predictions
        predictions = self.model.predict(X)
        
        return predictions
    
    def predict_future(self, df: pd.DataFrame, steps: int) -> np.ndarray:
        """
        Predict future values using recursive prediction
        
        Args:
            df: Input DataFrame
            steps: Number of steps to predict into the future
            
        Returns:
            Future predictions array
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before making predictions")
        
        # Prepare features
        df_prepared = self.prepare_time_series_data(df)
        
        # Select features
        features = df_prepared[self.feature_names].ffill().fillna(0).values
        
        # Scale features
        features_scaled = self.scaler.transform(features)
        
        # Get the last sequence
        last_sequence = features_scaled[-self.sequence_length:]
        
        future_predictions = []
        current_sequence = last_sequence.copy()
        
        for _ in range(steps):
            # Reshape for prediction
            X_pred = current_sequence.reshape(1, self.sequence_length, len(self.feature_names))
            
            # Make prediction
            pred = self.model.predict(X_pred, verbose=0)
            future_predictions.append(pred[0])
            
            # Update sequence for next prediction
            # Create new row with predicted values
            new_row = current_sequence[-1].copy()
            new_row[0] = pred[0][0]  # Update the target value
            
            # Update temporal features
            # This is a simplified approach - in practice, you'd update all temporal features
            current_sequence = np.vstack([current_sequence[1:], new_row])
        
        return np.array(future_predictions)
    
    def _calculate_metrics(self, y_train: np.ndarray, y_pred_train: np.ndarray, 
                          y_test: np.ndarray, y_pred_test: np.ndarray) -> Dict[str, float]:
        """
        Calculate model metrics
        
        Args:
            y_train: Training targets
            y_pred_train: Training predictions
            y_test: Test targets
            y_pred_test: Test predictions
            
        Returns:
            Dictionary with metrics
        """
        # Flatten arrays for metric calculation
        y_train_flat = y_train.flatten()
        y_pred_train_flat = y_pred_train.flatten()
        y_test_flat = y_test.flatten()
        y_pred_test_flat = y_pred_test.flatten()
        
        metrics = {
            'train_mse': mean_squared_error(y_train_flat, y_pred_train_flat),
            'test_mse': mean_squared_error(y_test_flat, y_pred_test_flat),
            'train_mae': mean_absolute_error(y_train_flat, y_pred_train_flat),
            'test_mae': mean_absolute_error(y_test_flat, y_pred_test_flat),
            'train_r2': r2_score(y_train_flat, y_pred_train_flat),
            'test_r2': r2_score(y_test_flat, y_pred_test_flat)
        }
        
        return metrics
    
    def save_model(self, filepath: str) -> None:
        """
        Save the model to disk
        
        Args:
            filepath: Path to save the model
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before saving")
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        # Save Keras model
        model_path = filepath.replace('.pkl', '_model.h5')
        self.model.save(model_path)
        
        # Save other components
        model_data = {
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'sequence_length': self.sequence_length,
            'prediction_horizon': self.prediction_horizon,
            'params': self.params,
            'is_fitted': self.is_fitted
        }
        
        joblib.dump(model_data, filepath)
        logger.info(f"Model saved to {filepath} and {model_path}")
    
    @classmethod
    def load_model(cls, filepath: str) -> 'ClimateRiskLSTM':
        """
        Load a model from disk
        
        Args:
            filepath: Path to the saved model
            
        Returns:
            Loaded model instance
        """
        # Load other components
        model_data = joblib.load(filepath)
        
        # Create instance
        instance = cls(
            sequence_length=model_data['sequence_length'],
            prediction_horizon=model_data['prediction_horizon'],
            **model_data['params']
        )
        
        # Load Keras model
        model_path = filepath.replace('.pkl', '_model.h5')
        instance.model = tf.keras.models.load_model(model_path)
        
        # Set other attributes
        instance.scaler = model_data['scaler']
        instance.feature_names = model_data['feature_names']
        instance.is_fitted = model_data['is_fitted']
        
        logger.info(f"Model loaded from {filepath} and {model_path}")
        return instance
    
    def log_to_mlflow(self, experiment_name: str = "climaris-lstm", run_name: str = None) -> str:
        """
        Log model and metrics to MLflow
        
        Args:
            experiment_name: MLflow experiment name
            run_name: MLflow run name
            
        Returns:
            Run ID
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before logging to MLflow")
        
        # Set experiment
        mlflow.set_experiment(experiment_name)
        
        # Start run
        with mlflow.start_run(run_name=run_name or f"lstm-{datetime.now().strftime('%Y%m%d-%H%M%S')}"):
            # Log model parameters
            mlflow.log_params(self.params)
            mlflow.log_param("sequence_length", self.sequence_length)
            mlflow.log_param("prediction_horizon", self.prediction_horizon)
            mlflow.log_param("feature_names", str(self.feature_names))
            mlflow.log_param("n_features", len(self.feature_names))
            
            # Log model
            mlflow.keras.log_model(self.model, "model")
            
            # Log scaler
            scaler_path = "scaler.pkl"
            joblib.dump(self.scaler, scaler_path)
            mlflow.log_artifact(scaler_path)
            
            # Log model summary
            model_summary = []
            self.model.summary(print_fn=lambda x: model_summary.append(x))
            with open("model_summary.txt", "w") as f:
                f.write("\n".join(model_summary))
            mlflow.log_artifact("model_summary.txt")
            
            # Get run ID
            active_run = mlflow.active_run()
            if active_run is not None:
                run_id = active_run.info.run_id
            else:
                run_id = "unknown"
            
            logger.info(f"Model logged to MLflow with run ID: {run_id}")
            
            return run_id
