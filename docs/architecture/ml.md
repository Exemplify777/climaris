# Machine Learning Guide

## Table of Contents

1. [Overview](#overview)
2. [Model Architecture](#model-architecture)
3. [Training and Evaluation Workflows](#training-and-evaluation-workflows)
4. [MLflow Integration](#mlflow-integration)
5. [Model Deployment and Serving](#model-deployment-and-serving)
6. [Feature Engineering](#feature-engineering)
7. [Model Monitoring](#model-monitoring)

## Overview

The Climaris ML pipeline implements three distinct machine learning approaches for climate risk prediction: Random Forest for classification and regression tasks, LSTM networks for time series forecasting, and Graph Neural Networks for spatial relationship modeling. The pipeline is fully integrated with MLflow for experiment tracking and model lifecycle management.

### ML Pipeline Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        G[Gold Layer Data]
        F[Feature Store]
        M[Metadata]
    end
    
    subgraph "Feature Engineering"
        FE1[Feature Extraction]
        FE2[Feature Selection]
        FE3[Feature Scaling]
        FE4[Feature Validation]
    end
    
    subgraph "Model Training"
        MT1[Random Forest]
        MT2[LSTM Networks]
        MT3[Graph Neural Networks]
    end
    
    subgraph "Model Evaluation"
        ME1[Performance Metrics]
        ME2[Cross Validation]
        ME3[Model Comparison]
        ME4[Feature Importance]
    end
    
    subgraph "MLflow Integration"
        ML1[Experiment Tracking]
        ML2[Model Registry]
        ML3[Model Versioning]
        ML4[Artifact Storage]
    end
    
    subgraph "Model Deployment"
        MD1[Model Serving]
        MD2[A/B Testing]
        MD3[Performance Monitoring]
        MD4[Model Retraining]
    end
    
    G --> FE1
    F --> FE1
    M --> FE1
    
    FE1 --> FE2
    FE2 --> FE3
    FE3 --> FE4
    
    FE4 --> MT1
    FE4 --> MT2
    FE4 --> MT3
    
    MT1 --> ME1
    MT2 --> ME1
    MT3 --> ME1
    
    ME1 --> ME2
    ME2 --> ME3
    ME3 --> ME4
    
    ME1 --> ML1
    ME2 --> ML1
    ME3 --> ML1
    ME4 --> ML1
    
    ML1 --> ML2
    ML2 --> ML3
    ML3 --> ML4
    
    ML2 --> MD1
    MD1 --> MD2
    MD2 --> MD3
    MD3 --> MD4
    MD4 --> FE1
```

## Model Architecture

### Random Forest Models

```mermaid
graph TB
    subgraph "Random Forest Architecture"
        subgraph "Input Features"
            F1[Temperature Features]
            F2[Precipitation Features]
            F3[Spatial Features]
            F4[Temporal Features]
        end
        
        subgraph "Ensemble Model"
            T1[Tree 1]
            T2[Tree 2]
            T3[Tree 3]
            T4[Tree N]
        end
        
        subgraph "Output"
            O1[Risk Classification]
            O2[Risk Score]
            O3[Confidence Interval]
        end
    end
    
    F1 --> T1
    F2 --> T1
    F3 --> T1
    F4 --> T1
    
    F1 --> T2
    F2 --> T2
    F3 --> T2
    F4 --> T2
    
    F1 --> T3
    F2 --> T3
    F3 --> T3
    F4 --> T3
    
    F1 --> T4
    F2 --> T4
    F3 --> T4
    F4 --> T4
    
    T1 --> O1
    T2 --> O1
    T3 --> O1
    T4 --> O1
    
    T1 --> O2
    T2 --> O2
    T3 --> O2
    T4 --> O2
    
    T1 --> O3
    T2 --> O3
    T3 --> O3
    T4 --> O3
```

**Use Cases:**
- Climate risk classification (low, medium, high, extreme)
- Drought risk prediction
- Flood risk assessment
- Heat wave probability estimation

### LSTM Networks

```mermaid
graph LR
    subgraph "LSTM Architecture"
        subgraph "Input Sequence"
            X1[X(t-3)]
            X2[X(t-2)]
            X3[X(t-1)]
            X4[X(t)]
        end
        
        subgraph "LSTM Layers"
            L1[LSTM Layer 1]
            L2[LSTM Layer 2]
            L3[LSTM Layer 3]
        end
        
        subgraph "Output"
            Y1[Y(t+1)]
            Y2[Y(t+2)]
            Y3[Y(t+3)]
        end
    end
    
    X1 --> L1
    X2 --> L1
    X3 --> L1
    X4 --> L1
    
    L1 --> L2
    L2 --> L3
    L3 --> Y1
    L3 --> Y2
    L3 --> Y3
```

**Use Cases:**
- Temperature forecasting (1-30 days ahead)
- Precipitation prediction
- Seasonal climate pattern analysis
- Extreme event forecasting

### Graph Neural Networks

```mermaid
graph TB
    subgraph "GNN Architecture"
        subgraph "Spatial Graph"
            N1[Location 1]
            N2[Location 2]
            N3[Location 3]
            N4[Location 4]
        end
        
        subgraph "Graph Convolution"
            GC1[Graph Conv Layer 1]
            GC2[Graph Conv Layer 2]
            GC3[Graph Conv Layer 3]
        end
        
        subgraph "Node Features"
            NF1[Temperature]
            NF2[Precipitation]
            NF3[Elevation]
            NF4[Land Cover]
        end
        
        subgraph "Output"
            O1[Spatial Risk Map]
            O2[Regional Patterns]
            O3[Correlation Matrix]
        end
    end
    
    N1 --- N2
    N2 --- N3
    N3 --- N4
    N1 --- N4
    
    NF1 --> GC1
    NF2 --> GC1
    NF3 --> GC1
    NF4 --> GC1
    
    GC1 --> GC2
    GC2 --> GC3
    
    GC3 --> O1
    GC3 --> O2
    GC3 --> O3
```

**Use Cases:**
- Spatial climate pattern recognition
- Regional risk correlation analysis
- Climate zone classification
- Spatial feature importance analysis

## Training and Evaluation Workflows

### Training Pipeline

```mermaid
flowchart TD
    A[Data Preparation] --> B[Feature Engineering]
    B --> C[Data Split]
    C --> D[Model Training]
    D --> E[Hyperparameter Tuning]
    E --> F[Cross Validation]
    F --> G[Model Evaluation]
    G --> H{Performance Acceptable?}
    H -->|Yes| I[Model Registration]
    H -->|No| J[Model Iteration]
    J --> D
    I --> K[Model Deployment]
    K --> L[Performance Monitoring]
    L --> M{Model Drift Detected?}
    M -->|Yes| N[Retrain Model]
    M -->|No| O[Continue Monitoring]
    N --> A
    O --> L
```

### Evaluation Metrics

```mermaid
graph LR
    subgraph "Classification Metrics"
        CM1[Accuracy]
        CM2[Precision]
        CM3[Recall]
        CM4[F1-Score]
        CM5[AUC-ROC]
    end
    
    subgraph "Regression Metrics"
        RM1[MSE]
        RM2[RMSE]
        RM3[MAE]
        RM4[R²]
        RM5[MAE]
    end
    
    subgraph "Time Series Metrics"
        TS1[RMSE]
        TS2[MAE]
        TS3[MAPE]
        TS4[SMAPE]
    end
    
    subgraph "Spatial Metrics"
        SM1[Spatial RMSE]
        SM2[Spatial Correlation]
        SM3[Variogram Analysis]
    end
```

### Model Comparison Framework

```python
# src/ml/evaluation/model_comparison.py
import pandas as pd
import numpy as np
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from sklearn.metrics import mean_squared_error, mean_absolute_error
import mlflow

class ModelComparison:
    def __init__(self):
        self.models = {}
        self.results = {}
    
    def add_model(self, name, model, model_type):
        """Add a model to the comparison framework"""
        self.models[name] = {
            'model': model,
            'type': model_type,
            'predictions': None,
            'metrics': {}
        }
    
    def evaluate_classification(self, X_test, y_test):
        """Evaluate classification models"""
        for name, model_info in self.models.items():
            if model_info['type'] == 'classification':
                y_pred = model_info['model'].predict(X_test)
                model_info['predictions'] = y_pred
                
                # Calculate metrics
                accuracy = accuracy_score(y_test, y_pred)
                precision, recall, f1, _ = precision_recall_fscore_support(y_test, y_pred, average='weighted')
                
                model_info['metrics'] = {
                    'accuracy': accuracy,
                    'precision': precision,
                    'recall': recall,
                    'f1_score': f1
                }
                
                # Log to MLflow
                with mlflow.start_run(nested=True):
                    mlflow.log_metric(f"{name}_accuracy", accuracy)
                    mlflow.log_metric(f"{name}_precision", precision)
                    mlflow.log_metric(f"{name}_recall", recall)
                    mlflow.log_metric(f"{name}_f1_score", f1)
    
    def evaluate_regression(self, X_test, y_test):
        """Evaluate regression models"""
        for name, model_info in self.models.items():
            if model_info['type'] == 'regression':
                y_pred = model_info['model'].predict(X_test)
                model_info['predictions'] = y_pred
                
                # Calculate metrics
                mse = mean_squared_error(y_test, y_pred)
                rmse = np.sqrt(mse)
                mae = mean_absolute_error(y_test, y_pred)
                r2 = model_info['model'].score(X_test, y_test)
                
                model_info['metrics'] = {
                    'mse': mse,
                    'rmse': rmse,
                    'mae': mae,
                    'r2': r2
                }
                
                # Log to MLflow
                with mlflow.start_run(nested=True):
                    mlflow.log_metric(f"{name}_mse", mse)
                    mlflow.log_metric(f"{name}_rmse", rmse)
                    mlflow.log_metric(f"{name}_mae", mae)
                    mlflow.log_metric(f"{name}_r2", r2)
    
    def get_best_model(self, metric='f1_score'):
        """Get the best performing model based on specified metric"""
        best_model = None
        best_score = -1
        
        for name, model_info in self.models.items():
            if metric in model_info['metrics']:
                score = model_info['metrics'][metric]
                if score > best_score:
                    best_score = score
                    best_model = name
        
        return best_model, best_score
```

## MLflow Integration

### Experiment Tracking

```mermaid
graph TB
    subgraph "MLflow Components"
        subgraph "Tracking Server"
            TS[MLflow Tracking]
            ES[Experiment Store]
            MS[Metric Store]
        end
        
        subgraph "Model Registry"
            MR[Model Registry]
            MV[Model Versions]
            MS2[Model Stages]
        end
        
        subgraph "Artifact Store"
            AS[Artifact Store]
            ML[Model Files]
            PL[Plots]
            CF[Config Files]
        end
    end
    
    subgraph "ML Pipeline"
        MP[Model Training]
        ME[Model Evaluation]
        MD[Model Deployment]
    end
    
    MP --> TS
    ME --> TS
    MD --> TS
    
    TS --> ES
    TS --> MS
    
    MP --> MR
    ME --> MR
    MD --> MR
    
    MR --> MV
    MV --> MS2
    
    MP --> AS
    ME --> AS
    MD --> AS
    
    AS --> ML
    AS --> PL
    AS --> CF
```

### MLflow Configuration

```python
# src/ml/mlflow_config.py
import mlflow
import mlflow.sklearn
import mlflow.pytorch
import os

class MLflowConfig:
    def __init__(self):
        self.tracking_uri = os.getenv('MLFLOW_TRACKING_URI', 'http://localhost:5000')
        self.registry_uri = os.getenv('MLFLOW_REGISTRY_URI', 'sqlite:///mlflow.db')
        self.artifact_root = os.getenv('MLFLOW_ARTIFACT_ROOT', './mlruns')
        
        # Configure MLflow
        mlflow.set_tracking_uri(self.tracking_uri)
        mlflow.set_registry_uri(self.registry_uri)
    
    def start_experiment(self, experiment_name):
        """Start or get an MLflow experiment"""
        try:
            experiment = mlflow.get_experiment_by_name(experiment_name)
            if experiment is None:
                experiment_id = mlflow.create_experiment(experiment_name)
            else:
                experiment_id = experiment.experiment_id
        except:
            experiment_id = mlflow.create_experiment(experiment_name)
        
        mlflow.set_experiment(experiment_name)
        return experiment_id
    
    def log_model_params(self, params):
        """Log model parameters"""
        for key, value in params.items():
            mlflow.log_param(key, value)
    
    def log_model_metrics(self, metrics):
        """Log model metrics"""
        for key, value in metrics.items():
            mlflow.log_metric(key, value)
    
    def log_model_artifacts(self, artifacts):
        """Log model artifacts"""
        for artifact_path, local_path in artifacts.items():
            mlflow.log_artifact(local_path, artifact_path)
    
    def register_model(self, model, model_name, model_type="sklearn"):
        """Register a model in the MLflow registry"""
        if model_type == "sklearn":
            mlflow.sklearn.log_model(model, model_name)
        elif model_type == "pytorch":
            mlflow.pytorch.log_model(model, model_name)
        else:
            mlflow.log_model(model, model_name)
```

## Model Deployment and Serving

### Deployment Architecture

```mermaid
graph TB
    subgraph "Model Registry"
        MR[MLflow Model Registry]
        MV[Model Versions]
        MS[Model Stages]
    end
    
    subgraph "Model Serving"
        MS1[Model Server]
        MS2[Load Balancer]
        MS3[API Gateway]
    end
    
    subgraph "Inference Pipeline"
        IP1[Request Handler]
        IP2[Feature Preprocessing]
        IP3[Model Inference]
        IP4[Response Formatter]
    end
    
    subgraph "Monitoring"
        M1[Performance Monitoring]
        M2[Model Drift Detection]
        M3[Request Logging]
        M4[Error Tracking]
    end
    
    MR --> MV
    MV --> MS
    MS --> MS1
    
    MS1 --> MS2
    MS2 --> MS3
    
    MS3 --> IP1
    IP1 --> IP2
    IP2 --> IP3
    IP3 --> IP4
    
    IP1 --> M1
    IP2 --> M2
    IP3 --> M3
    IP4 --> M4
```

### Model Serving API

```python
# src/ml/serving/model_server.py
from flask import Flask, request, jsonify
import mlflow
import pandas as pd
import numpy as np
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

class ModelServer:
    def __init__(self):
        self.models = {}
        self.load_models()
    
    def load_models(self):
        """Load models from MLflow registry"""
        try:
            # Load Random Forest model
            self.models['random_forest'] = mlflow.sklearn.load_model(
                "models:/climaris-rf/Production"
            )
            
            # Load LSTM model
            self.models['lstm'] = mlflow.pytorch.load_model(
                "models:/climaris-lstm/Production"
            )
            
            # Load GNN model
            self.models['gnn'] = mlflow.pytorch.load_model(
                "models:/climaris-gnn/Production"
            )
            
            logging.info("All models loaded successfully")
        except Exception as e:
            logging.error(f"Error loading models: {e}")
    
    def preprocess_features(self, data):
        """Preprocess input features"""
        # Implement feature preprocessing logic
        return data
    
    def predict_risk(self, features):
        """Predict climate risk using ensemble of models"""
        try:
            # Preprocess features
            processed_features = self.preprocess_features(features)
            
            # Get predictions from all models
            rf_pred = self.models['random_forest'].predict(processed_features)
            lstm_pred = self.models['lstm'].predict(processed_features)
            gnn_pred = self.models['gnn'].predict(processed_features)
            
            # Ensemble prediction (weighted average)
            ensemble_pred = 0.4 * rf_pred + 0.3 * lstm_pred + 0.3 * gnn_pred
            
            return {
                'risk_score': float(ensemble_pred),
                'model_predictions': {
                    'random_forest': float(rf_pred),
                    'lstm': float(lstm_pred),
                    'gnn': float(gnn_pred)
                },
                'confidence': 0.85  # Placeholder
            }
        except Exception as e:
            logging.error(f"Prediction error: {e}")
            return {'error': str(e)}

# Initialize model server
model_server = ModelServer()

@app.route('/predict', methods=['POST'])
def predict():
    """Predict climate risk endpoint"""
    try:
        data = request.get_json()
        features = pd.DataFrame(data['features'])
        
        prediction = model_server.predict_risk(features)
        
        return jsonify(prediction)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'models_loaded': len(model_server.models)})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
```

## Feature Engineering

### Feature Pipeline

```mermaid
graph TB
    subgraph "Raw Features"
        RF1[Temperature]
        RF2[Precipitation]
        RF3[Humidity]
        RF4[Wind Speed]
        RF5[Pressure]
    end
    
    subgraph "Derived Features"
        DF1[Temperature Anomaly]
        DF2[Precipitation Anomaly]
        DF3[Heat Index]
        DF4[Drought Index]
        DF5[Wind Chill]
    end
    
    subgraph "Temporal Features"
        TF1[Seasonal Patterns]
        TF2[Trend Analysis]
        TF3[Cyclical Features]
        TF4[Lag Features]
    end
    
    subgraph "Spatial Features"
        SF1[Elevation]
        SF2[Land Cover]
        SF3[Distance to Coast]
        SF4[Spatial Aggregations]
    end
    
    RF1 --> DF1
    RF2 --> DF2
    RF1 --> DF3
    RF2 --> DF4
    RF3 --> DF3
    RF4 --> DF5
    
    RF1 --> TF1
    RF2 --> TF1
    RF1 --> TF2
    RF2 --> TF2
    RF1 --> TF3
    RF2 --> TF3
    RF1 --> TF4
    RF2 --> TF4
    
    RF1 --> SF1
    RF2 --> SF2
    RF3 --> SF3
    RF4 --> SF4
```

### Feature Store Implementation

```python
# src/ml/features/feature_store.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import redis
import json

class FeatureStore:
    def __init__(self):
        self.redis_client = redis.Redis(host='localhost', port=6379, db=0)
        self.feature_cache = {}
    
    def calculate_temperature_anomaly(self, temperature, baseline_period=30):
        """Calculate temperature anomaly from baseline"""
        baseline = temperature.rolling(window=baseline_period).mean()
        anomaly = temperature - baseline
        return anomaly
    
    def calculate_precipitation_anomaly(self, precipitation, baseline_period=30):
        """Calculate precipitation anomaly from baseline"""
        baseline = precipitation.rolling(window=baseline_period).mean()
        anomaly = precipitation - baseline
        return anomaly
    
    def calculate_heat_index(self, temperature, humidity):
        """Calculate heat index using temperature and humidity"""
        # Simplified heat index calculation
        heat_index = temperature + 0.5 * humidity
        return heat_index
    
    def calculate_drought_index(self, precipitation, temperature, days=30):
        """Calculate drought index"""
        # Simplified drought index
        avg_precip = precipitation.rolling(window=days).mean()
        avg_temp = temperature.rolling(window=days).mean()
        drought_index = (avg_temp - avg_precip) / avg_precip
        return drought_index
    
    def create_temporal_features(self, data, date_column='timestamp'):
        """Create temporal features"""
        data[date_column] = pd.to_datetime(data[date_column])
        
        # Seasonal features
        data['month'] = data[date_column].dt.month
        data['day_of_year'] = data[date_column].dt.dayofyear
        data['season'] = data[date_column].dt.month % 12 // 3 + 1
        
        # Cyclical features
        data['month_sin'] = np.sin(2 * np.pi * data['month'] / 12)
        data['month_cos'] = np.cos(2 * np.pi * data['month'] / 12)
        data['day_sin'] = np.sin(2 * np.pi * data['day_of_year'] / 365)
        data['day_cos'] = np.cos(2 * np.pi * data['day_of_year'] / 365)
        
        # Lag features
        for lag in [1, 7, 30]:
            data[f'temperature_lag_{lag}'] = data['temperature'].shift(lag)
            data[f'precipitation_lag_{lag}'] = data['precipitation'].shift(lag)
        
        return data
    
    def create_spatial_features(self, data):
        """Create spatial features"""
        # Elevation-based features
        data['elevation_category'] = pd.cut(
            data['elevation'], 
            bins=[-np.inf, 0, 500, 1000, 2000, np.inf],
            labels=['sea_level', 'low', 'medium', 'high', 'very_high']
        )
        
        # Distance-based features
        data['distance_to_coast_km'] = data['distance_to_coast'] / 1000
        
        # Spatial aggregations
        data['regional_avg_temp'] = data.groupby('region')['temperature'].transform('mean')
        data['regional_avg_precip'] = data.groupby('region')['precipitation'].transform('mean')
        
        return data
    
    def generate_features(self, data):
        """Generate all features for ML models"""
        # Calculate derived features
        data['temperature_anomaly'] = self.calculate_temperature_anomaly(data['temperature'])
        data['precipitation_anomaly'] = self.calculate_precipitation_anomaly(data['precipitation'])
        data['heat_index'] = self.calculate_heat_index(data['temperature'], data['humidity'])
        data['drought_index'] = self.calculate_drought_index(data['precipitation'], data['temperature'])
        
        # Create temporal features
        data = self.create_temporal_features(data)
        
        # Create spatial features
        data = self.create_spatial_features(data)
        
        # Drop NaN values
        data = data.dropna()
        
        return data
    
    def store_features(self, features, key):
        """Store features in Redis cache"""
        try:
            features_json = features.to_json()
            self.redis_client.setex(key, 3600, features_json)  # Cache for 1 hour
            return True
        except Exception as e:
            print(f"Error storing features: {e}")
            return False
    
    def get_features(self, key):
        """Retrieve features from Redis cache"""
        try:
            features_json = self.redis_client.get(key)
            if features_json:
                return pd.read_json(features_json)
            return None
        except Exception as e:
            print(f"Error retrieving features: {e}")
            return None
```

## Model Monitoring

### Monitoring Dashboard

```mermaid
graph TB
    subgraph "Model Metrics"
        MM1[Prediction Accuracy]
        MM2[Model Drift]
        MM3[Feature Drift]
        MM4[Response Time]
        MM5[Throughput]
    end
    
    subgraph "Data Quality"
        DQ1[Input Data Quality]
        DQ2[Feature Completeness]
        DQ3[Data Freshness]
        DQ4[Outlier Detection]
    end
    
    subgraph "System Health"
        SH1[Model Server Status]
        SH2[API Response Time]
        SH3[Error Rates]
        SH4[Resource Usage]
    end
    
    subgraph "Business Metrics"
        BM1[Prediction Volume]
        BM2[User Satisfaction]
        BM3[Business Impact]
        BM4[Cost Analysis]
    end
    
    subgraph "Alerts"
        A1[Model Performance Alert]
        A2[Data Quality Alert]
        A3[System Health Alert]
        A4[Business Impact Alert]
    end
    
    MM1 --> A1
    MM2 --> A1
    MM3 --> A1
    MM4 --> A3
    MM5 --> A3
    
    DQ1 --> A2
    DQ2 --> A2
    DQ3 --> A2
    DQ4 --> A2
    
    SH1 --> A3
    SH2 --> A3
    SH3 --> A3
    SH4 --> A3
    
    BM1 --> A4
    BM2 --> A4
    BM3 --> A4
    BM4 --> A4
```

### Model Drift Detection

```python
# src/ml/monitoring/drift_detection.py
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import ks_2samp
import mlflow

class DriftDetector:
    def __init__(self):
        self.baseline_data = None
        self.drift_threshold = 0.05
    
    def set_baseline(self, baseline_data):
        """Set baseline data for drift detection"""
        self.baseline_data = baseline_data
    
    def detect_feature_drift(self, current_data, feature_name):
        """Detect drift in a specific feature"""
        if self.baseline_data is None:
            raise ValueError("Baseline data not set")
        
        baseline_feature = self.baseline_data[feature_name]
        current_feature = current_data[feature_name]
        
        # Kolmogorov-Smirnov test
        ks_statistic, p_value = ks_2samp(baseline_feature, current_feature)
        
        # Calculate distribution difference
        baseline_mean = baseline_feature.mean()
        current_mean = current_feature.mean()
        baseline_std = baseline_feature.std()
        current_std = current_feature.std()
        
        drift_score = abs(baseline_mean - current_mean) / baseline_std
        
        return {
            'feature': feature_name,
            'ks_statistic': ks_statistic,
            'p_value': p_value,
            'drift_detected': p_value < self.drift_threshold,
            'drift_score': drift_score,
            'baseline_mean': baseline_mean,
            'current_mean': current_mean,
            'baseline_std': baseline_std,
            'current_std': current_std
        }
    
    def detect_prediction_drift(self, baseline_predictions, current_predictions):
        """Detect drift in model predictions"""
        # KS test on predictions
        ks_statistic, p_value = ks_2samp(baseline_predictions, current_predictions)
        
        # Calculate prediction distribution statistics
        baseline_mean = baseline_predictions.mean()
        current_mean = current_predictions.mean()
        baseline_std = baseline_predictions.std()
        current_std = current_predictions.std()
        
        drift_score = abs(baseline_mean - current_mean) / baseline_std
        
        return {
            'ks_statistic': ks_statistic,
            'p_value': p_value,
            'drift_detected': p_value < self.drift_threshold,
            'drift_score': drift_score,
            'baseline_mean': baseline_mean,
            'current_mean': current_mean,
            'baseline_std': baseline_std,
            'current_std': current_std
        }
    
    def log_drift_metrics(self, drift_results):
        """Log drift metrics to MLflow"""
        with mlflow.start_run(nested=True):
            for result in drift_results:
                if isinstance(result, dict):
                    mlflow.log_metric(f"drift_score_{result.get('feature', 'predictions')}", 
                                    result.get('drift_score', 0))
                    mlflow.log_metric(f"p_value_{result.get('feature', 'predictions')}", 
                                    result.get('p_value', 1))
    
    def generate_drift_report(self, current_data, current_predictions):
        """Generate comprehensive drift report"""
        drift_results = []
        
        # Check feature drift for numerical features
        numerical_features = current_data.select_dtypes(include=[np.number]).columns
        for feature in numerical_features:
            drift_result = self.detect_feature_drift(current_data, feature)
            drift_results.append(drift_result)
        
        # Check prediction drift
        if current_predictions is not None and self.baseline_data is not None:
            baseline_predictions = self.baseline_data.get('predictions', [])
            if len(baseline_predictions) > 0:
                pred_drift = self.detect_prediction_drift(baseline_predictions, current_predictions)
                drift_results.append(pred_drift)
        
        # Log metrics
        self.log_drift_metrics(drift_results)
        
        # Generate summary
        drift_detected = any(result.get('drift_detected', False) for result in drift_results)
        
        return {
            'drift_detected': drift_detected,
            'drift_results': drift_results,
            'summary': {
                'total_features_checked': len(numerical_features),
                'features_with_drift': sum(1 for r in drift_results if r.get('drift_detected', False)),
                'average_drift_score': np.mean([r.get('drift_score', 0) for r in drift_results])
            }
        }
```
