"""
Model Manager for Climaris ML Models

This module provides a centralized manager for training, evaluating,
and managing all ML models in the Climaris platform.
"""

import logging
import mlflow
import mlflow.sklearn
import mlflow.pytorch
import os
from typing import Dict, Any, Optional, List
from datetime import datetime
import pandas as pd
import numpy as np

from .models.random_forest_model import ClimateRiskRandomForest
from .models.lstm_model import ClimateRiskLSTM
from .models.gnn_model import ClimateRiskGNN
from ..data.database import DatabaseManager

logger = logging.getLogger(__name__)


class ModelManager:
    """Manager for ML model training, evaluation, and deployment"""
    
    def __init__(self, experiment_name: str = "climaris_models", mock_mode: bool = False):
        """
        Initialize Model Manager
        
        Args:
            experiment_name: MLflow experiment name
            mock_mode: If True, use mock database manager
        """
        self.experiment_name = experiment_name
        self.db_manager = DatabaseManager(mock_mode=mock_mode)
        self.mock_mode = mock_mode
        
        # Set up MLflow (only if not in mock mode)
        if not mock_mode:
            mlflow.set_experiment(experiment_name)
        else:
            # In mock mode, set up local file-based tracking
            mlflow.set_tracking_uri("file:///tmp/mlflow")
            try:
                mlflow.set_experiment(experiment_name)
            except Exception:
                # If experiment creation fails, continue without MLflow
                pass
        
        # Model registry
        self.models = {
            'random_forest': ClimateRiskRandomForest,
            'lstm': ClimateRiskLSTM,
            'gnn': ClimateRiskGNN
        }
        
        # Model instances
        self.model_instances = {}
        
        logger.info(f"ModelManager initialized with experiment: {experiment_name}")
    
    def prepare_training_data(self, model_type: str) -> tuple:
        """
        Prepare training data for a specific model type
        
        Args:
            model_type: Type of model ('random_forest', 'lstm', 'gnn')
            
        Returns:
            Tuple of (X_train, y_train, X_test, y_test)
        """
        logger.info(f"Preparing training data for {model_type}")
        
        # Check model type first
        if model_type not in self.models:
            raise ValueError(f"Unknown model type: {model_type}")
        
        try:
            # Get data from Gold layer
            query = """
                SELECT * FROM gold_climate_risk_indicators 
                WHERE created_at >= NOW() - INTERVAL '30 days'
                ORDER BY created_at
            """
            
            df = self.db_manager.execute_query(query, fetch=True)
            
            if df.empty:
                raise ValueError("No training data available")
            
            # Feature engineering based on model type
            if model_type == 'random_forest':
                return self._prepare_rf_data(df)
            elif model_type == 'lstm':
                return self._prepare_lstm_data(df)
            elif model_type == 'gnn':
                return self._prepare_gnn_data(df)
            else:
                raise ValueError(f"Unknown model type: {model_type}")
                
        except Exception as e:
            logger.error(f"Error preparing training data: {e}")
            raise
    
    def _prepare_rf_data(self, df: pd.DataFrame) -> tuple:
        """Prepare data for Random Forest model"""
        # Select features and target
        feature_columns = [
            'temperature', 'humidity', 'pressure', 'wind_speed',
            'precipitation', 'solar_radiation', 'co2_level'
        ]
        
        target_column = 'risk_score'
        
        # Ensure all columns exist
        available_columns = [col for col in feature_columns if col in df.columns]
        if len(available_columns) < 3:
            raise ValueError("Insufficient features available for Random Forest")
        
        X = df[available_columns].fillna(0)
        y = df[target_column].fillna(0)
        
        # Split data
        split_idx = int(len(df) * 0.8)
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]
        
        return X_train, y_train, X_test, y_test
    
    def _prepare_lstm_data(self, df: pd.DataFrame) -> tuple:
        """Prepare data for LSTM model"""
        # Select features for time series
        feature_columns = [
            'temperature', 'humidity', 'pressure', 'wind_speed'
        ]
        
        target_column = 'risk_score'
        
        # Ensure all columns exist
        available_columns = [col for col in feature_columns if col in df.columns]
        if len(available_columns) < 2:
            raise ValueError("Insufficient features available for LSTM")
        
        X = df[available_columns].fillna(method='ffill').fillna(0)
        y = df[target_column].fillna(method='ffill').fillna(0)
        
        # Split data
        split_idx = int(len(df) * 0.8)
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]
        
        return X_train, y_train, X_test, y_test
    
    def _prepare_gnn_data(self, df: pd.DataFrame) -> tuple:
        """Prepare data for GNN model"""
        # For GNN, we need spatial data with coordinates
        required_columns = ['latitude', 'longitude', 'risk_score']
        
        if not all(col in df.columns for col in required_columns):
            raise ValueError("Spatial coordinates required for GNN model")
        
        # Select features
        feature_columns = [
            'temperature', 'humidity', 'pressure', 'wind_speed'
        ]
        
        available_columns = [col for col in feature_columns if col in df.columns]
        if len(available_columns) < 2:
            raise ValueError("Insufficient features available for GNN")
        
        # Prepare spatial features
        X = df[available_columns + ['latitude', 'longitude']].fillna(0)
        y = df['risk_score'].fillna(0)
        
        # Split data
        split_idx = int(len(df) * 0.8)
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]
        
        return X_train, y_train, X_test, y_test
    
    def train_model(self, model_type: str, **kwargs) -> Dict[str, Any]:
        """
        Train a specific model type
        
        Args:
            model_type: Type of model to train
            **kwargs: Additional training parameters
            
        Returns:
            Dictionary with training results
        """
        logger.info(f"Starting training for {model_type} model")
        
        try:
            # Prepare data
            X_train, y_train, X_test, y_test = self.prepare_training_data(model_type)
            
            # Initialize model
            if model_type not in self.models:
                raise ValueError(f"Unknown model type: {model_type}")
            
            model_class = self.models[model_type]
            model = model_class(**kwargs)
            
            # Train model
            logger.info(f"Training {model_type} model...")
            # Pass the full DataFrame for feature preparation
            df = self.db_manager.execute_query(
                "SELECT * FROM gold_climate_risk_indicators WHERE created_at >= NOW() - INTERVAL '30 days' ORDER BY created_at",
                fetch=True
            )
            model.fit(df, target_col='risk_score')
            
            # Get test set predictions - use the same split as the data preparation
            split_idx = int(len(df) * 0.8)
            test_predictions = model.predict(df.iloc[split_idx:])
            
            # Calculate metrics
            from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
            
            mse = mean_squared_error(y_test, test_predictions)
            mae = mean_absolute_error(y_test, test_predictions)
            r2 = r2_score(y_test, test_predictions)
            
            # Store model instance
            self.model_instances[model_type] = model
            
            # MLflow operations (only if not in mock mode)
            run_id = None
            if not self.mock_mode:
                try:
                    with mlflow.start_run(run_name=f"{model_type}_training_{datetime.now().strftime('%Y%m%d_%H%M%S')}"):
                        # Log parameters
                        mlflow.log_params(model.params)
                        
                        # Log metrics
                        mlflow.log_metric("mse", mse)
                        mlflow.log_metric("mae", mae)
                        mlflow.log_metric("r2", r2)
                        
                        # Log model
                        if model_type == 'random_forest':
                            mlflow.sklearn.log_model(model.model, f"{model_type}_model")
                        elif model_type in ['lstm', 'gnn']:
                            mlflow.pytorch.log_model(model.model, f"{model_type}_model")
                        
                        # Log to MLflow
                        model.log_to_mlflow()
                        
                        run_id = mlflow.active_run().info.run_id
                except Exception as e:
                    logger.warning(f"MLflow logging failed: {e}")
            
            results = {
                'model_type': model_type,
                'mse': mse,
                'mae': mae,
                'r2': r2,
                'run_id': run_id
            }
            
            logger.info(f"{model_type} training completed. R²: {r2:.4f}")
            return results
                
        except Exception as e:
            logger.error(f"Error training {model_type} model: {e}")
            raise
    
    def evaluate_model(self, model_type: str) -> Dict[str, Any]:
        """
        Evaluate a trained model
        
        Args:
            model_type: Type of model to evaluate
            
        Returns:
            Dictionary with evaluation results
        """
        if model_type not in self.model_instances:
            raise ValueError(f"Model {model_type} not trained yet")
        
        model = self.model_instances[model_type]
        
        # Get the original training data to recreate the test set properly
        try:
            # Get data from database for evaluation
            if hasattr(self, 'db_manager') and self.db_manager:
                # Use the mock data generation methods since we're in mock mode
                if model_type == 'random_forest':
                    data = self.db_manager._get_mock_gold_data()
                elif model_type == 'lstm':
                    # LSTM needs time series data with location_id
                    data = self.db_manager._get_mock_gold_data()  # Gold layer has location_id
                elif model_type == 'gnn':
                    data = self.db_manager._get_mock_gold_data()
                else:
                    data = self.db_manager._get_mock_bronze_data()
                
                if data is not None and not data.empty:
                    # Split the data for evaluation
                    from sklearn.model_selection import train_test_split
                    
                    # Prepare features and target
                    if hasattr(model, 'prepare_features'):
                        data_prepared = model.prepare_features(data)
                    else:
                        data_prepared = data
                    
                    # Get target column
                    target_col = getattr(model, 'target_name', 'risk_score')
                    
                    # Handle both DataFrame and numpy array cases
                    if hasattr(data_prepared, 'columns'):
                        # DataFrame case
                        if target_col not in data_prepared.columns:
                            # Try to create target if it doesn't exist
                            if hasattr(model, 'create_target_variable'):
                                target = model.create_target_variable(data_prepared, 'risk_score')
                            else:
                                target = data_prepared.get('value', np.random.rand(len(data_prepared)))
                        else:
                            target = data_prepared[target_col]
                    else:
                        # Numpy array case - use the last column as target or create one
                        if hasattr(model, 'create_target_variable'):
                            target = model.create_target_variable(data_prepared, 'risk_score')
                        else:
                            # Use the last column as target or create a random one
                            target = data_prepared[:, -1] if data_prepared.shape[1] > 0 else np.random.rand(len(data_prepared))
                    
                    # Get feature columns - handle models that need full DataFrame
                    if hasattr(model, 'prepare_features'):
                        # For models that need full DataFrame (like LSTM), keep all columns
                        if hasattr(data_prepared, 'columns'):
                            feature_cols = [col for col in data_prepared.columns if col != target_col]
                            X = data_prepared[feature_cols].fillna(0)
                        else:
                            # Numpy array case - use all columns except the last one (target)
                            X = data_prepared[:, :-1] if data_prepared.shape[1] > 1 else data_prepared
                    else:
                        # For traditional ML models, exclude timestamp and other non-feature columns
                        if hasattr(data_prepared, 'columns'):
                            if hasattr(model, 'feature_names'):
                                feature_cols = [col for col in model.feature_names if col in data_prepared.columns]
                            else:
                                feature_cols = [col for col in data_prepared.columns if col != target_col and col != 'timestamp']
                            X = data_prepared[feature_cols].fillna(0)
                        else:
                            # Numpy array case - use all columns except the last one (target)
                            X = data_prepared[:, :-1] if data_prepared.shape[1] > 1 else data_prepared
                    
                    y = target
                    
                    # Split data
                    X_train, X_test, y_train, y_test = train_test_split(
                        X, y, test_size=0.2, random_state=42
                    )
                    
                    # Make predictions using the appropriate format
                    if hasattr(model, 'prepare_features') or hasattr(model, 'prepare_time_series_data'):
                        # Create a DataFrame with the test data (keeping all columns)
                        if hasattr(data_prepared, 'index'):
                            # DataFrame case
                            test_indices = data_prepared.index[-len(X_test):]
                            test_df = data_prepared.loc[test_indices]
                        else:
                            # Numpy array case - create a simple test subset
                            test_df = data_prepared[-len(X_test):]
                        predictions = model.predict(test_df)
                    else:
                        # For traditional ML models, use the feature matrix
                        predictions = model.predict(X_test)
                    
                    # Calculate metrics
                    from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
                    
                    # Handle case where model returns fewer predictions than expected
                    # This can happen with LSTM models due to sequence constraints
                    if len(predictions) < len(y_test):
                        # Truncate test targets to match predictions
                        y_test_adjusted = y_test[:len(predictions)]
                        logger.warning(f"Model returned {len(predictions)} predictions, adjusting test targets from {len(y_test)} to {len(predictions)}")
                    else:
                        y_test_adjusted = y_test
                    
                    # Handle multi-output predictions (e.g., LSTM with prediction_horizon > 1)
                    if predictions.ndim > 1 and predictions.shape[1] > 1:
                        # Take only the first prediction from each sequence
                        predictions_adjusted = predictions[:, 0]
                        logger.info(f"Model returned multi-output predictions with shape {predictions.shape}, using first output for evaluation")
                    else:
                        predictions_adjusted = predictions
                    
                    mse = mean_squared_error(y_test_adjusted, predictions_adjusted)
                    mae = mean_absolute_error(y_test_adjusted, predictions_adjusted)
                    r2 = r2_score(y_test_adjusted, predictions_adjusted)
                    
                    results = {
                        'model_type': model_type,
                        'mse': mse,
                        'mae': mae,
                        'r2': r2,
                        'test_samples': len(X_test)
                    }
                    
                    logger.info(f"{model_type} evaluation completed. R²: {r2:.4f}")
                    return results
                else:
                    raise ValueError("No data available for evaluation")
            else:
                raise ValueError("Database manager not available for evaluation")
                
        except Exception as e:
            logger.error(f"Error evaluating {model_type} model: {e}")
            raise
    
    def train_all_models(self, **kwargs) -> Dict[str, Any]:
        """
        Train all available models
        
        Args:
            **kwargs: Additional training parameters
            
        Returns:
            Dictionary with results for all models
        """
        logger.info("Starting training for all models")
        
        results = {}
        
        for model_type in self.models.keys():
            try:
                result = self.train_model(model_type, **kwargs)
                results[model_type] = result
            except Exception as e:
                logger.error(f"Failed to train {model_type}: {e}")
                results[model_type] = {'error': str(e)}
        
        return results
    
    def evaluate_all_models(self) -> Dict[str, Any]:
        """
        Evaluate all trained models
        
        Returns:
            Dictionary with evaluation results for all models
        """
        logger.info("Starting evaluation for all models")
        
        results = {}
        
        for model_type in self.model_instances.keys():
            try:
                result = self.evaluate_model(model_type)
                results[model_type] = result
            except Exception as e:
                logger.error(f"Failed to evaluate {model_type}: {e}")
                results[model_type] = {'error': str(e)}
        
        return results
    
    def get_best_model(self, metric: str = 'r2') -> Optional[str]:
        """
        Get the best performing model based on a metric
        
        Args:
            metric: Metric to compare ('r2', 'mse', 'mae')
            
        Returns:
            Name of the best model or None
        """
        if not self.model_instances:
            return None
        
        best_model = None
        best_score = float('-inf') if metric == 'r2' else float('inf')
        
        for model_type, model in self.model_instances.items():
            try:
                metrics = self.evaluate_model(model_type)
                score = metrics.get(metric)
                
                if score is not None:
                    if metric == 'r2':
                        if score > best_score:
                            best_score = score
                            best_model = model_type
                    else:  # mse, mae (lower is better)
                        if score < best_score:
                            best_score = score
                            best_model = model_type
                            
            except Exception as e:
                logger.warning(f"Could not evaluate {model_type}: {e}")
        
        return best_model
    
    def save_model(self, model_type: str, path: str) -> bool:
        """
        Save a trained model to disk
        
        Args:
            model_type: Type of model to save
            path: Path to save the model
            
        Returns:
            True if successful
        """
        try:
            if model_type not in self.model_instances:
                raise ValueError(f"Model {model_type} not trained yet")
            
            model = self.model_instances[model_type]
            model.save_model(path)
            
            logger.info(f"Model {model_type} saved to {path}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving model {model_type}: {e}")
            return False
    
    def load_model(self, model_type: str, path: str) -> bool:
        """
        Load a model from disk
        
        Args:
            model_type: Type of model to load
            path: Path to the saved model
            
        Returns:
            True if successful
        """
        try:
            if model_type not in self.models:
                raise ValueError(f"Unknown model type: {model_type}")
            
            model_class = self.models[model_type]
            model = model_class()
            model.load_model(path)
            
            self.model_instances[model_type] = model
            
            logger.info(f"Model {model_type} loaded from {path}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading model {model_type}: {e}")
            return False
    
    def get_model_summary(self) -> Dict[str, Any]:
        """
        Get a summary of all models
        
        Returns:
            Dictionary with model summary information
        """
        summary = {
            'total_models': len(self.models),
            'trained_models': list(self.model_instances.keys()),
            'available_models': list(self.models.keys())
        }
        
        # Add performance metrics for trained models
        if self.model_instances:
            summary['performance'] = {}
            for model_type in self.model_instances.keys():
                try:
                    metrics = self.evaluate_model(model_type)
                    summary['performance'][model_type] = {
                        'r2': metrics.get('r2'),
                        'mse': metrics.get('mse'),
                        'mae': metrics.get('mae')
                    }
                except Exception as e:
                    summary['performance'][model_type] = {'error': str(e)}
        
        return summary

