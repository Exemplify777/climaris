# Data Pipeline Documentation

## Table of Contents

1. [Overview](#overview)
2. [Airflow DAGs](#airflow-dags)
3. [Data Validation](#data-validation)
4. [dbt Transformations](#dbt-transformations)
5. [ML Pipeline Orchestration](#ml-pipeline-orchestration)
6. [Monitoring and Alerting](#monitoring-and-alerting)

## Overview

The Climaris data pipeline implements a comprehensive ETL/ELT process following the Medallion Architecture pattern. The pipeline orchestrates data ingestion, validation, transformation, and ML model training through Apache Airflow, with data quality assurance provided by Great Expectations and transformations managed by dbt.

### Pipeline Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        DS1[Satellite APIs]
        DS2[Ground Stations]
        DS3[Climate Models]
        DS4[External APIs]
    end
    
    subgraph "Airflow Orchestration"
        AF[Apache Airflow]
        DAG1[Ingestion DAGs]
        DAG2[Validation DAGs]
        DAG3[Transformation DAGs]
        DAG4[ML Training DAGs]
    end
    
    subgraph "Data Quality"
        GE[Great Expectations]
        V1[Bronze Validation]
        V2[Silver Validation]
        V3[Gold Validation]
    end
    
    subgraph "Data Layers"
        B[Bronze Layer]
        S[Silver Layer]
        G[Gold Layer]
    end
    
    subgraph "Transformations"
        DBT[dbt Models]
        T1[Bronze to Silver]
        T2[Silver to Gold]
        T3[Feature Engineering]
    end
    
    subgraph "ML Pipeline"
        ML[MLflow]
        M1[Model Training]
        M2[Model Evaluation]
        M3[Model Deployment]
    end
    
    DS1 --> AF
    DS2 --> AF
    DS3 --> AF
    DS4 --> AF
    
    AF --> DAG1
    AF --> DAG2
    AF --> DAG3
    AF --> DAG4
    
    DAG1 --> B
    DAG2 --> GE
    DAG3 --> DBT
    DAG4 --> ML
    
    B --> V1
    V1 --> S
    S --> V2
    V2 --> T1
    T1 --> T2
    T2 --> G
    G --> V3
    G --> T3
    T3 --> M1
    M1 --> M2
    M2 --> M3
```

## Airflow DAGs

### DAG Structure

```mermaid
graph LR
    subgraph "Ingestion DAGs"
        I1[Satellite Data Ingestion]
        I2[Ground Station Ingestion]
        I3[Climate Model Ingestion]
        I4[API Data Ingestion]
    end
    
    subgraph "Validation DAGs"
        V1[Bronze Layer Validation]
        V2[Silver Layer Validation]
        V3[Gold Layer Validation]
    end
    
    subgraph "Transformation DAGs"
        T1[Bronze to Silver]
        T2[Silver to Gold]
        T3[Feature Engineering]
    end
    
    subgraph "ML DAGs"
        M1[Model Training]
        M2[Model Evaluation]
        M3[Model Deployment]
    end
    
    I1 --> V1
    I2 --> V1
    I3 --> V1
    I4 --> V1
    
    V1 --> T1
    T1 --> V2
    V2 --> T2
    T2 --> V3
    V3 --> T3
    
    T3 --> M1
    M1 --> M2
    M2 --> M3
```

### Example DAG Configuration

```python
# src/airflow/dags/climate_data_ingestion.py
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

default_args = {
    'owner': 'climaris',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 3,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'climate_data_ingestion',
    default_args=default_args,
    description='Ingest climate data from multiple sources',
    schedule_interval='0 */6 * * *',  # Every 6 hours
    catchup=False,
    tags=['climaris', 'ingestion', 'climate-data'],
)

# Task 1: Ingest satellite data
ingest_satellite = PythonOperator(
    task_id='ingest_satellite_data',
    python_callable=ingest_satellite_data,
    dag=dag,
)

# Task 2: Ingest ground station data
ingest_ground_station = PythonOperator(
    task_id='ingest_ground_station_data',
    python_callable=ingest_ground_station_data,
    dag=dag,
)

# Task 3: Validate ingested data
validate_bronze = PythonOperator(
    task_id='validate_bronze_layer',
    python_callable=validate_bronze_layer,
    dag=dag,
)

# Task 4: Transform to silver layer
transform_to_silver = BashOperator(
    task_id='transform_to_silver',
    bash_command='dbt run --models silver --target prod',
    dag=dag,
)

# Task 5: Validate silver layer
validate_silver = PythonOperator(
    task_id='validate_silver_layer',
    python_callable=validate_silver_layer,
    dag=dag,
)

# Task 6: Transform to gold layer
transform_to_gold = BashOperator(
    task_id='transform_to_gold',
    bash_command='dbt run --models gold --target prod',
    dag=dag,
)

# Task 7: Generate ML features
generate_features = PythonOperator(
    task_id='generate_ml_features',
    python_callable=generate_ml_features,
    dag=dag,
)

# Task dependencies
[ingest_satellite, ingest_ground_station] >> validate_bronze
validate_bronze >> transform_to_silver
transform_to_silver >> validate_silver
validate_silver >> transform_to_gold
transform_to_gold >> generate_features
```

## Data Validation

### Great Expectations Integration

```mermaid
graph TB
    subgraph "Validation Process"
        V1[Data Ingestion]
        V2[Validation Trigger]
        V3[Suite Execution]
        V4[Result Analysis]
        V5[Action Decision]
    end
    
    subgraph "Validation Suites"
        S1[Bronze Suite]
        S2[Silver Suite]
        S3[Gold Suite]
    end
    
    subgraph "Validation Rules"
        R1[Completeness]
        R2[Accuracy]
        R3[Consistency]
        R4[Spatial Integrity]
        R5[Temporal Validity]
    end
    
    subgraph "Actions"
        A1[Pass to Next Layer]
        A2[Data Cleansing]
        A3[Alert Team]
        A4[Rollback]
    end
    
    V1 --> V2
    V2 --> V3
    V3 --> S1
    V3 --> S2
    V3 --> S3
    
    S1 --> R1
    S1 --> R2
    S2 --> R3
    S2 --> R4
    S3 --> R5
    
    R1 --> V4
    R2 --> V4
    R3 --> V4
    R4 --> V4
    R5 --> V4
    
    V4 --> V5
    V5 --> A1
    V5 --> A2
    V5 --> A3
    V5 --> A4
```

### Validation Configuration

```yaml
# src/validation/great_expectations/expectations/bronze/climate_data.yml
meta:
  great_expectations_version: "0.17.0"
  expectation_suite_name: "bronze.climate_data"
  data_asset_type: "Dataset"

expectations:
  - expectation_type: "expect_table_columns_to_match_ordered_list"
    kwargs:
      column_list:
        - "id"
        - "source_system"
        - "ingestion_timestamp"
        - "raw_data"
        - "file_path"
        - "checksum"
        - "metadata"

  - expectation_type: "expect_table_row_count_to_be_between"
    kwargs:
      min_value: 1
      max_value: null

  - expectation_type: "expect_column_values_to_not_be_null"
    kwargs:
      column: "ingestion_timestamp"

  - expectation_type: "expect_column_values_to_be_in_set"
    kwargs:
      column: "source_system"
      value_set:
        - "satellite"
        - "ground_station"
        - "climate_model"
        - "external_api"
```

## dbt Transformations

### Model Structure

```mermaid
graph TB
    subgraph "Bronze Models"
        B1[bronze_satellite_data]
        B2[bronze_ground_station_data]
        B3[bronze_climate_model_data]
    end
    
    subgraph "Silver Models"
        S1[silver_climate_measurements]
        S2[silver_spatial_data]
        S3[silver_metadata]
    end
    
    subgraph "Gold Models"
        G1[gold_climate_risk_indicators]
        G2[gold_climate_statistics]
        G3[gold_ml_features]
    end
    
    B1 --> S1
    B2 --> S1
    B3 --> S1
    
    S1 --> G1
    S1 --> G2
    S1 --> G3
    
    S2 --> G1
    S2 --> G2
    S3 --> G1
```

### Example dbt Model

```sql
-- src/dbt/models/silver/silver_climate_measurements.sql
{{
  config(
    materialized='incremental',
    unique_key='measurement_id',
    indexes=[
      {'columns': ['timestamp'], 'type': 'btree'},
      {'columns': ['latitude', 'longitude'], 'type': 'gist'}
    ]
  )
}}

WITH source_data AS (
    SELECT 
        id,
        source_system,
        ingestion_timestamp,
        raw_data,
        file_path,
        checksum,
        metadata
    FROM {{ ref('bronze_satellite_data') }}
    WHERE ingestion_timestamp >= (SELECT MAX(ingestion_timestamp) FROM {{ this }})
),

parsed_data AS (
    SELECT 
        id as measurement_id,
        source_system,
        raw_data->>'location_id' as location_id,
        raw_data->>'measurement_type' as measurement_type,
        CAST(raw_data->>'value' AS DECIMAL(10,4)) as value,
        raw_data->>'unit' as unit,
        CAST(raw_data->>'timestamp' AS TIMESTAMP) as timestamp,
        CAST(raw_data->>'latitude' AS DECIMAL(10,6)) as latitude,
        CAST(raw_data->>'longitude' AS DECIMAL(10,6)) as longitude,
        CAST(raw_data->>'elevation' AS DECIMAL(8,2)) as elevation,
        ingestion_timestamp,
        metadata
    FROM source_data
    WHERE raw_data->>'value' IS NOT NULL
      AND raw_data->>'timestamp' IS NOT NULL
      AND raw_data->>'latitude' IS NOT NULL
      AND raw_data->>'longitude' IS NOT NULL
),

validated_data AS (
    SELECT 
        measurement_id,
        location_id,
        measurement_type,
        value,
        unit,
        timestamp,
        latitude,
        longitude,
        elevation,
        source_system,
        CASE 
            WHEN value BETWEEN -100 AND 100 THEN 1.0
            ELSE 0.5
        END as quality_score,
        'validated' as validation_status,
        ingestion_timestamp as created_at,
        CURRENT_TIMESTAMP as updated_at
    FROM parsed_data
    WHERE value BETWEEN -100 AND 100  -- Basic range validation
      AND latitude BETWEEN -90 AND 90
      AND longitude BETWEEN -180 AND 180
)

SELECT * FROM validated_data
```

## ML Pipeline Orchestration

### ML Workflow

```mermaid
graph TB
    subgraph "Feature Engineering"
        F1[Extract Features]
        F2[Feature Selection]
        F3[Feature Scaling]
        F4[Feature Store]
    end
    
    subgraph "Model Training"
        M1[Data Split]
        M2[Model Training]
        M3[Hyperparameter Tuning]
        M4[Cross Validation]
    end
    
    subgraph "Model Evaluation"
        E1[Performance Metrics]
        E2[Model Comparison]
        E3[Feature Importance]
        E4[Model Registry]
    end
    
    subgraph "Model Deployment"
        D1[Model Serving]
        D2[A/B Testing]
        D3[Performance Monitoring]
        D4[Model Retraining]
    end
    
    F1 --> F2
    F2 --> F3
    F3 --> F4
    
    F4 --> M1
    M1 --> M2
    M2 --> M3
    M3 --> M4
    
    M4 --> E1
    E1 --> E2
    E2 --> E3
    E3 --> E4
    
    E4 --> D1
    D1 --> D2
    D2 --> D3
    D3 --> D4
    D4 --> F1
```

### ML DAG Example

```python
# src/airflow/dags/ml_training_pipeline.py
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta

default_args = {
    'owner': 'climaris',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': True,
    'retries': 2,
    'retry_delay': timedelta(hours=1),
}

dag = DAG(
    'ml_training_pipeline',
    default_args=default_args,
    description='Train and deploy ML models for climate risk prediction',
    schedule_interval='0 2 * * 0',  # Weekly on Sunday at 2 AM
    catchup=False,
    tags=['climaris', 'ml', 'training'],
)

# Task 1: Extract features from gold layer
extract_features = PythonOperator(
    task_id='extract_features',
    python_callable=extract_ml_features,
    dag=dag,
)

# Task 2: Train Random Forest model
train_rf = PythonOperator(
    task_id='train_random_forest',
    python_callable=train_random_forest_model,
    dag=dag,
)

# Task 3: Train LSTM model
train_lstm = PythonOperator(
    task_id='train_lstm',
    python_callable=train_lstm_model,
    dag=dag,
)

# Task 4: Train GNN model
train_gnn = PythonOperator(
    task_id='train_gnn',
    python_callable=train_gnn_model,
    dag=dag,
)

# Task 5: Evaluate models
evaluate_models = PythonOperator(
    task_id='evaluate_models',
    python_callable=evaluate_all_models,
    dag=dag,
)

# Task 6: Deploy best model
deploy_model = PythonOperator(
    task_id='deploy_best_model',
    python_callable=deploy_best_model,
    dag=dag,
)

# Task dependencies
extract_features >> [train_rf, train_lstm, train_gnn]
[train_rf, train_lstm, train_gnn] >> evaluate_models
evaluate_models >> deploy_model
```

## Monitoring and Alerting

### Pipeline Monitoring

```mermaid
graph TB
    subgraph "Monitoring Metrics"
        M1[DAG Success Rate]
        M2[Data Quality Scores]
        M3[Processing Times]
        M4[Error Rates]
        M5[Model Performance]
    end
    
    subgraph "Alerting Rules"
        A1[DAG Failure]
        A2[Data Quality Below Threshold]
        A3[Processing Time Exceeded]
        A4[High Error Rate]
        A5[Model Drift Detected]
    end
    
    subgraph "Notification Channels"
        N1[Email Alerts]
        N2[Slack Notifications]
        N3[SMS Alerts]
        N4[Dashboard Updates]
    end
    
    M1 --> A1
    M2 --> A2
    M3 --> A3
    M4 --> A4
    M5 --> A5
    
    A1 --> N1
    A1 --> N2
    A2 --> N1
    A2 --> N2
    A3 --> N2
    A4 --> N1
    A4 --> N3
    A5 --> N1
    A5 --> N2
    A5 --> N4
```

### Monitoring Configuration

```yaml
# config/monitoring/pipeline_alerts.yml
alerts:
  dag_failure:
    condition: "dag_success_rate < 0.95"
    severity: "critical"
    channels: ["email", "slack"]
    cooldown: "1h"
    
  data_quality:
    condition: "data_quality_score < 0.90"
    severity: "warning"
    channels: ["slack"]
    cooldown: "30m"
    
  processing_time:
    condition: "avg_processing_time > 3600"  # 1 hour
    severity: "warning"
    channels: ["slack"]
    cooldown: "15m"
    
  model_performance:
    condition: "model_accuracy < 0.85"
    severity: "critical"
    channels: ["email", "slack", "sms"]
    cooldown: "2h"
```

### Dashboard Metrics

```json
{
  "dashboard": {
    "title": "Climaris Pipeline Overview",
    "panels": [
      {
        "title": "DAG Success Rate (24h)",
        "type": "stat",
        "targets": [
          {
            "expr": "avg(airflow_dag_success_rate[24h])",
            "legendFormat": "Success Rate"
          }
        ]
      },
      {
        "title": "Data Quality Scores",
        "type": "graph",
        "targets": [
          {
            "expr": "bronze_data_quality_score",
            "legendFormat": "Bronze Layer"
          },
          {
            "expr": "silver_data_quality_score",
            "legendFormat": "Silver Layer"
          },
          {
            "expr": "gold_data_quality_score",
            "legendFormat": "Gold Layer"
          }
        ]
      },
      {
        "title": "Processing Times",
        "type": "graph",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, rate(pipeline_processing_duration_seconds_bucket[5m]))",
            "legendFormat": "95th Percentile"
          }
        ]
      },
      {
        "title": "Model Performance",
        "type": "graph",
        "targets": [
          {
            "expr": "ml_model_accuracy",
            "legendFormat": "Model Accuracy"
          }
        ]
      }
    ]
  }
}
```
