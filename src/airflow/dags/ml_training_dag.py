"""
Machine Learning Training DAG
This DAG handles the training and evaluation of climate risk prediction models
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
import logging
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import joblib
import os

# Default arguments
default_args = {
    'owner': 'climaris-team',
    'depends_on_past': False,
    'start_date':datetime(2025, 9, 6),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# DAG definition
dag = DAG(
    'ml_training',
    default_args=default_args,
    description='Train and evaluate climate risk prediction models',
    schedule_interval=timedelta(days=1),
    catchup=False,
    tags=['machine-learning', 'climate-risk', 'model-training']
)

def prepare_training_data(**context):
    """Prepare training data for ML models"""
    logging.info("Preparing training data...")
    
    # Simulate data preparation
    np.random.seed(42)
    n_samples = 1000
    
    # Generate synthetic climate data
    data = {
        'temperature': np.random.normal(25, 10, n_samples),
        'humidity': np.random.normal(60, 20, n_samples),
        'pressure': np.random.normal(1013, 20, n_samples),
        'precipitation': np.random.exponential(5, n_samples),
        'wind_speed': np.random.exponential(8, n_samples),
        'latitude': np.random.uniform(-90, 90, n_samples),
        'longitude': np.random.uniform(-180, 180, n_samples)
    }
    
    # Create target variable (climate risk score)
    risk_score = (
        data['temperature'] * 0.3 +
        data['humidity'] * 0.2 +
        data['precipitation'] * 0.2 +
        data['wind_speed'] * 0.1 +
        np.random.normal(0, 5, n_samples)
    )
    
    data['risk_score'] = risk_score
    
    df = pd.DataFrame(data)
    
    # Save prepared data
    os.makedirs('/tmp/ml_data', exist_ok=True)
    df.to_csv('/tmp/ml_data/training_data.csv', index=False)
    
    logging.info(f"Prepared {len(df)} samples for training")
    logging.info(f"Features: {list(df.columns[:-1])}")
    logging.info(f"Target: {df.columns[-1]}")
    
    return True

def train_climate_risk_model(**context):
    """Train climate risk prediction model"""
    logging.info("Training climate risk model...")
    
    # Load prepared data
    df = pd.read_csv('/tmp/ml_data/training_data.csv')
    
    # Prepare features and target
    X = df.drop('risk_score', axis=1)
    y = df['risk_score']
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Train model
    model = RandomForestRegressor(
        n_estimators=100,
        random_state=42,
        n_jobs=-1
    )
    
    logging.info("Fitting Random Forest model...")
    model.fit(X_train, y_train)
    
    # Make predictions
    y_pred = model.predict(X_test)
    
    # Calculate metrics
    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    logging.info(f"Model training completed!")
    logging.info(f"MSE: {mse:.4f}")
    logging.info(f"R²: {r2:.4f}")
    
    # Save model
    os.makedirs('/tmp/ml_models', exist_ok=True)
    model_path = '/tmp/ml_models/climate_risk_model.pkl'
    joblib.dump(model, model_path)
    
    logging.info(f"Model saved to: {model_path}")
    
    # Store metrics in XCom for downstream tasks
    context['task_instance'].xcom_push(key='mse', value=mse)
    context['task_instance'].xcom_push(key='r2', value=r2)
    context['task_instance'].xcom_push(key='model_path', value=model_path)
    
    return True

def evaluate_model_performance(**context):
    """Evaluate model performance and generate report"""
    logging.info("Evaluating model performance...")
    
    # Get metrics from previous task
    mse = context['task_instance'].xcom_pull(key='mse', task_ids='train_climate_risk_model')
    r2 = context['task_instance'].xcom_pull(key='r2', task_ids='train_climate_risk_model')
    model_path = context['task_instance'].xcom_pull(key='model_path', task_ids='train_climate_risk_model')
    
    # Generate evaluation report
    evaluation_report = {
        'model_path': model_path,
        'evaluation_timestamp': datetime.now().isoformat(),
        'metrics': {
            'mean_squared_error': mse,
            'r2_score': r2,
            'performance_grade': 'A' if r2 > 0.8 else 'B' if r2 > 0.6 else 'C'
        },
        'recommendations': []
    }
    
    # Add recommendations based on performance
    if r2 > 0.8:
        evaluation_report['recommendations'].append("Model performance is excellent")
    elif r2 > 0.6:
        evaluation_report['recommendations'].append("Model performance is good, consider feature engineering")
    else:
        evaluation_report['recommendations'].append("Model performance needs improvement, consider more data or different algorithms")
    
    # Save evaluation report
    import json
    report_path = '/tmp/ml_models/evaluation_report.json'
    with open(report_path, 'w') as f:
        json.dump(evaluation_report, f, indent=2)
    
    logging.info("Model evaluation completed")
    logging.info(f"Performance Grade: {evaluation_report['metrics']['performance_grade']}")
    logging.info(f"Report saved to: {report_path}")
    
    return True

def register_model_mlflow(**context):
    """Register model with MLflow"""
    logging.info("Registering model with MLflow...")
    
    # Get model info from previous tasks
    model_path = context['task_instance'].xcom_pull(key='model_path', task_ids='train_climate_risk_model')
    mse = context['task_instance'].xcom_pull(key='mse', task_ids='train_climate_risk_model')
    r2 = context['task_instance'].xcom_pull(key='r2', task_ids='train_climate_risk_model')
    
    # Simulate MLflow registration
    model_info = {
        'model_name': 'climate_risk_predictor',
        'model_version': '1.0.0',
        'model_path': model_path,
        'metrics': {
            'mse': mse,
            'r2_score': r2
        },
        'registered_at': datetime.now().isoformat()
    }
    
    logging.info("Model registered with MLflow:")
    logging.info(f"  - Name: {model_info['model_name']}")
    logging.info(f"  - Version: {model_info['model_version']}")
    logging.info(f"  - R² Score: {r2:.4f}")
    
    return True

def deploy_model(**context):
    """Deploy model for inference"""
    logging.info("Deploying model for inference...")
    
    # Simulate model deployment
    deployment_steps = [
        "Validating model artifacts",
        "Creating inference endpoint",
        "Setting up monitoring",
        "Updating API documentation",
        "Running smoke tests"
    ]
    
    for step in deployment_steps:
        logging.info(f"  - {step}")
        # Simulate processing time
        import time
        time.sleep(0.5)
    
    logging.info("Model deployment completed successfully!")
    logging.info("Model is now available for climate risk predictions")
    
    return True

# Task definitions
prepare_data_task = PythonOperator(
    task_id='prepare_training_data',
    python_callable=prepare_training_data,
    dag=dag
)

train_model_task = PythonOperator(
    task_id='train_climate_risk_model',
    python_callable=train_climate_risk_model,
    dag=dag
)

evaluate_model_task = PythonOperator(
    task_id='evaluate_model_performance',
    python_callable=evaluate_model_performance,
    dag=dag
)

register_model_task = PythonOperator(
    task_id='register_model_mlflow',
    python_callable=register_model_mlflow,
    dag=dag
)

deploy_model_task = PythonOperator(
    task_id='deploy_model',
    python_callable=deploy_model,
    dag=dag
)

# Task dependencies
prepare_data_task >> train_model_task
train_model_task >> [evaluate_model_task, register_model_task]
evaluate_model_task >> deploy_model_task
register_model_task >> deploy_model_task
