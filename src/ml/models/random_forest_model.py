"""
Random Forest Model for Climate Risk Prediction

This module implements a Random Forest model for predicting climate risk
indicators based on environmental measurements.
"""

import logging
import numpy as np
import pandas as pd
from typing import Dict, Any, Optional, Tuple, List
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score, classification_report
from sklearn.preprocessing import StandardScaler, LabelEncoder
import joblib
import mlflow
import mlflow.sklearn
from datetime import datetime

logger = logging.getLogger(__name__)


class ClimateRiskRandomForest:
    """Random Forest model for climate risk prediction"""
    
    def __init__(self, model_type: str = "regression", **kwargs):
        """
        Initialize the Random Forest model
        
        Args:
            model_type: Type of model ('regression' or 'classification')
            **kwargs: Additional parameters for Random Forest
        """
        self.model_type = model_type
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.feature_names = None
        self.target_name = None
        self.is_fitted = False
        
        # Default parameters
        default_params = {
            'n_estimators': 100,
            'max_depth': 10,
            'min_samples_split': 2,
            'min_samples_leaf': 1,
            'random_state': 42
        }
        
        # Update with provided parameters
        default_params.update(kwargs)
        
        # Store parameters for MLflow logging
        self.params = default_params
        
        # Initialize model based on type
        if model_type == "regression":
            self.model = RandomForestRegressor(**default_params)
        elif model_type == "classification":
            self.model = RandomForestClassifier(**default_params)
        else:
            raise ValueError("model_type must be 'regression' or 'classification'")
    
    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Prepare features for the model
        
        Args:
            df: Input DataFrame with climate measurements
            
        Returns:
            DataFrame with prepared features
        """
        # Create temporal features
        df = df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        df['month'] = df['timestamp'].dt.month
        df['season'] = df['timestamp'].dt.month % 12 // 3 + 1
        
        # Create lag features for time series
        for lag in [1, 3, 7]:
            df[f'temperature_lag_{lag}'] = df.groupby('location_id')['value'].shift(lag)
            df[f'humidity_lag_{lag}'] = df.groupby('location_id')['value'].shift(lag)
        
        # Create rolling statistics
        for window in [3, 7, 14]:
            df[f'temperature_rolling_mean_{window}'] = df.groupby('location_id')['value'].rolling(window).mean().reset_index(0, drop=True)
            df[f'temperature_rolling_std_{window}'] = df.groupby('location_id')['value'].rolling(window).std().reset_index(0, drop=True)
        
        # Create spatial features (distance from mean location)
        df['distance_from_mean'] = np.sqrt(
            (df['latitude'] - df['latitude'].mean())**2 + 
            (df['longitude'] - df['longitude'].mean())**2
        )
        
        # Create interaction features
        df['temp_humidity_interaction'] = df['value'] * df['humidity_lag_1']
        df['temp_elevation_interaction'] = df['value'] * df['elevation']
        
        return df
    
    def create_target_variable(self, df: pd.DataFrame, target_type: str = "risk_score") -> pd.Series:
        """
        Create target variable for training
        
        Args:
            df: Input DataFrame
            target_type: Type of target variable
            
        Returns:
            Target variable series
        """
        if target_type == "risk_score":
            # Calculate risk score based on temperature anomalies
            temp_mean = df.groupby('location_id')['value'].transform('mean')
            temp_std = df.groupby('location_id')['value'].transform('std')
            anomaly_score = (df['value'] - temp_mean) / temp_std
            
            # Convert to risk score (0-100)
            risk_score = np.clip(50 + (anomaly_score * 20), 0, 100)
            return risk_score
        
        elif target_type == "risk_category":
            # Create risk categories based on temperature thresholds
            risk_categories = pd.cut(
                df['value'],
                bins=[-np.inf, 10, 20, 30, np.inf],
                labels=['low', 'medium', 'high', 'extreme']
            )
            return risk_categories
        
        else:
            raise ValueError("target_type must be 'risk_score' or 'risk_category'")
    
    def select_features(self, df: pd.DataFrame) -> List[str]:
        """
        Select features for the model
        
        Args:
            df: Input DataFrame
            
        Returns:
            List of feature column names
        """
        # Base features
        base_features = [
            'value', 'latitude', 'longitude', 'elevation',
            'hour', 'day_of_week', 'month', 'season',
            'distance_from_mean'
        ]
        
        # Lag features
        lag_features = [col for col in df.columns if 'lag_' in col]
        
        # Rolling features
        rolling_features = [col for col in df.columns if 'rolling_' in col]
        
        # Interaction features
        interaction_features = [col for col in df.columns if 'interaction' in col]
        
        # Combine all features
        all_features = base_features + lag_features + rolling_features + interaction_features
        
        # Filter features that exist in the DataFrame
        available_features = [f for f in all_features if f in df.columns]
        
        return available_features
    
    def fit(self, df: pd.DataFrame, target_col: str = None, target_type: str = "risk_score") -> Dict[str, Any]:
        """
        Fit the Random Forest model
        
        Args:
            df: Training DataFrame
            target_col: Target column name (if None, will be created)
            target_type: Type of target variable
            
        Returns:
            Dictionary with training results
        """
        logger.info(f"Starting Random Forest training with {self.model_type} model")
        
        # Prepare features
        df_prepared = self.prepare_features(df)
        
        # Create target variable if not provided
        if target_col is None:
            target = self.create_target_variable(df_prepared, target_type)
            target_col = f"{target_type}_target"
            df_prepared[target_col] = target
        else:
            target = df_prepared[target_col]
        
        # Select features
        feature_names = self.select_features(df_prepared)
        self.feature_names = feature_names
        self.target_name = target_col
        
        # Prepare X and y
        X = df_prepared[feature_names].fillna(0)
        y = target
        
        # Handle classification target encoding
        if self.model_type == "classification":
            y = self.label_encoder.fit_transform(y)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y if self.model_type == "classification" else None
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Fit model
        logger.info(f"Training model with {len(feature_names)} features")
        self.model.fit(X_train_scaled, y_train)
        
        # Make predictions
        y_pred_train = self.model.predict(X_train_scaled)
        y_pred_test = self.model.predict(X_test_scaled)
        
        # Calculate metrics
        metrics = self._calculate_metrics(y_train, y_pred_train, y_test, y_pred_test, X_train_scaled, X_test_scaled)
        
        # Feature importance
        feature_importance = dict(zip(feature_names, self.model.feature_importances_))
        
        self.is_fitted = True
        
        logger.info(f"Training completed. Test {self.model_type} score: {metrics[f'test_{self.model_type}_score']:.4f}")
        
        return {
            'metrics': metrics,
            'feature_importance': feature_importance,
            'feature_names': feature_names,
            'n_samples': len(X),
            'n_features': len(feature_names)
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
        df_prepared = self.prepare_features(df)
        
        # Select features
        X = df_prepared[self.feature_names].fillna(0)
        
        # Scale features
        X_scaled = self.scaler.transform(X)
        
        # Make predictions
        predictions = self.model.predict(X_scaled)
        
        # Decode classification predictions
        if self.model_type == "classification":
            predictions = self.label_encoder.inverse_transform(predictions)
        
        return predictions
    
    def predict_proba(self, df: pd.DataFrame) -> np.ndarray:
        """
        Get prediction probabilities (for classification)
        
        Args:
            df: Input DataFrame
            
        Returns:
            Prediction probabilities array
        """
        if self.model_type != "classification":
            raise ValueError("predict_proba is only available for classification models")
        
        if not self.is_fitted:
            raise ValueError("Model must be fitted before making predictions")
        
        # Prepare features
        df_prepared = self.prepare_features(df)
        
        # Select features
        X = df_prepared[self.feature_names].fillna(0)
        
        # Scale features
        X_scaled = self.scaler.transform(X)
        
        # Get probabilities
        probabilities = self.model.predict_proba(X_scaled)
        
        return probabilities
    
    def _calculate_metrics(self, y_train: np.ndarray, y_pred_train: np.ndarray, 
                          y_test: np.ndarray, y_pred_test: np.ndarray,
                          X_train_scaled: np.ndarray = None, X_test_scaled: np.ndarray = None) -> Dict[str, float]:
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
        metrics = {}
        
        if self.model_type == "regression":
            # Regression metrics
            metrics['train_mse'] = mean_squared_error(y_train, y_pred_train)
            metrics['test_mse'] = mean_squared_error(y_test, y_pred_test)
            metrics['train_mae'] = mean_absolute_error(y_train, y_pred_train)
            metrics['test_mae'] = mean_absolute_error(y_test, y_pred_test)
            metrics['train_r2'] = r2_score(y_train, y_pred_train)
            metrics['test_r2'] = r2_score(y_test, y_pred_test)
            metrics['train_regression_score'] = metrics['train_r2']
            metrics['test_regression_score'] = metrics['test_r2']
        
        else:
            # Classification metrics
            if X_train_scaled is not None and X_test_scaled is not None:
                metrics['train_classification_score'] = self.model.score(X_train_scaled, y_train)
                metrics['test_classification_score'] = self.model.score(X_test_scaled, y_test)
            else:
                # Fallback to using predictions for scoring
                metrics['train_classification_score'] = np.mean(y_train == y_pred_train)
                metrics['test_classification_score'] = np.mean(y_test == y_pred_test)
            
            # Additional classification metrics
            report = classification_report(y_test, y_pred_test, output_dict=True)
            metrics['precision'] = report['weighted avg']['precision']
            metrics['recall'] = report['weighted avg']['recall']
            metrics['f1_score'] = report['weighted avg']['f1-score']
        
        return metrics
    
    def cross_validate(self, df: pd.DataFrame, cv: int = 5) -> Dict[str, float]:
        """
        Perform cross-validation
        
        Args:
            df: Input DataFrame
            cv: Number of cross-validation folds
            
        Returns:
            Dictionary with CV results
        """
        # Prepare features
        df_prepared = self.prepare_features(df)
        
        # Create target variable
        target = self.create_target_variable(df_prepared)
        df_prepared['target'] = target
        
        # Select features
        feature_names = self.select_features(df_prepared)
        X = df_prepared[feature_names].fillna(0)
        y = target
        
        # Handle classification target encoding
        if self.model_type == "classification":
            y = self.label_encoder.fit_transform(y)
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Perform cross-validation
        cv_scores = cross_val_score(self.model, X_scaled, y, cv=cv, scoring='r2' if self.model_type == "regression" else 'accuracy')
        
        return {
            'cv_mean': cv_scores.mean(),
            'cv_std': cv_scores.std(),
            'cv_scores': cv_scores.tolist()
        }
    
    def hyperparameter_tuning(self, df: pd.DataFrame, cv: int = 3) -> Dict[str, Any]:
        """
        Perform hyperparameter tuning using GridSearchCV
        
        Args:
            df: Input DataFrame
            cv: Number of cross-validation folds
            
        Returns:
            Dictionary with tuning results
        """
        # Prepare features
        df_prepared = self.prepare_features(df)
        
        # Create target variable
        target = self.create_target_variable(df_prepared)
        df_prepared['target'] = target
        
        # Select features
        feature_names = self.select_features(df_prepared)
        X = df_prepared[feature_names].fillna(0)
        y = target
        
        # Handle classification target encoding
        if self.model_type == "classification":
            y = self.label_encoder.fit_transform(y)
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Define parameter grid
        param_grid = {
            'n_estimators': [50, 100, 200],
            'max_depth': [5, 10, 15, None],
            'min_samples_split': [2, 5, 10],
            'min_samples_leaf': [1, 2, 4]
        }
        
        # Perform grid search
        scoring = 'r2' if self.model_type == "regression" else 'accuracy'
        grid_search = GridSearchCV(
            self.model, param_grid, cv=cv, scoring=scoring, n_jobs=-1, verbose=1
        )
        grid_search.fit(X_scaled, y)
        
        # Update model with best parameters
        self.model = grid_search.best_estimator_
        
        return {
            'best_params': grid_search.best_params_,
            'best_score': grid_search.best_score_,
            'cv_results': grid_search.cv_results_
        }
    
    def save_model(self, filepath: str) -> None:
        """
        Save the model to disk
        
        Args:
            filepath: Path to save the model
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before saving")
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'label_encoder': self.label_encoder,
            'feature_names': self.feature_names,
            'target_name': self.target_name,
            'model_type': self.model_type,
            'is_fitted': self.is_fitted
        }
        
        joblib.dump(model_data, filepath)
        logger.info(f"Model saved to {filepath}")
    
    @classmethod
    def load_model(cls, filepath: str) -> 'ClimateRiskRandomForest':
        """
        Load a model from disk
        
        Args:
            filepath: Path to the saved model
            
        Returns:
            Loaded model instance
        """
        model_data = joblib.load(filepath)
        
        instance = cls(model_type=model_data['model_type'])
        instance.model = model_data['model']
        instance.scaler = model_data['scaler']
        instance.label_encoder = model_data['label_encoder']
        instance.feature_names = model_data['feature_names']
        instance.target_name = model_data['target_name']
        instance.is_fitted = model_data['is_fitted']
        
        logger.info(f"Model loaded from {filepath}")
        return instance
    
    def log_to_mlflow(self, experiment_name: str = "climaris-rf", run_name: str = None) -> str:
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
        with mlflow.start_run(run_name=run_name or f"rf-{self.model_type}-{datetime.now().strftime('%Y%m%d-%H%M%S')}", nested=True):
            # Log model parameters
            mlflow.log_params(self.model.get_params())
            
            # Log model
            mlflow.sklearn.log_model(self.model, "model")
            
            # Log scaler
            mlflow.sklearn.log_model(self.scaler, "scaler")
            
            # Log feature names
            mlflow.log_param("feature_names", str(self.feature_names))
            mlflow.log_param("n_features", len(self.feature_names))
            
            # Log model type
            mlflow.log_param("model_type", self.model_type)
            
            # Log feature importance as artifact
            if hasattr(self.model, 'feature_importances_') and self.feature_names is not None:
                # Ensure feature_names and feature_importances_ have the same length
                n_features = len(self.feature_names)
                n_importances = len(self.model.feature_importances_)
                
                if n_features == n_importances:
                    importance_df = pd.DataFrame({
                        'feature': self.feature_names,
                        'importance': self.model.feature_importances_
                    }).sort_values('importance', ascending=False)
                    
                    importance_df.to_csv("feature_importance.csv", index=False)
                    mlflow.log_artifact("feature_importance.csv")
                else:
                    logger.warning(f"Feature names ({n_features}) and importances ({n_importances}) have different lengths")
            
            run_id = mlflow.active_run().info.run_id
            logger.info(f"Model logged to MLflow with run ID: {run_id}")
            
            return run_id
