"""
Climaris Complete Data Pipeline DAG

This DAG orchestrates the complete Climaris data pipeline including:
1. Data ingestion into Bronze layer
2. Data validation with Great Expectations
3. Data transformation with dbt
4. ML model training and evaluation
5. Spatial data publishing with GeoServer
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.operators.dummy import DummyOperator
from airflow.utils.dates import days_ago
from airflow.models import Variable
import logging

# Default arguments for the DAG
default_args = {
    'owner': 'climaris',
    'depends_on_past': False,
    'start_date': days_ago(1),
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 3,
    'retry_delay': timedelta(minutes=5),
    'catchup': False,
}

# DAG definition
dag = DAG(
    'climaris_complete_pipeline',
    default_args=default_args,
    description='Complete Climaris data pipeline with Medallion Architecture',
    schedule_interval='0 2 * * *',  # Daily at 2 AM
    tags=['climaris', 'complete-pipeline', 'medallion'],
    max_active_runs=1,
)

# Task definitions
def ingest_climate_data(**context):
    """Ingest climate data from multiple sources into Bronze layer"""
    import logging
    from datetime import datetime
    import sys
    import os
    
    # Add src to path for imports
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
    
    from src.data.ingestion import ClimateDataIngestion
    
    logger = logging.getLogger(__name__)
    logger.info("Starting climate data ingestion")
    
    try:
        # Initialize ingestion manager
        ingestion = ClimateDataIngestion()
        
        # Ingest from multiple sources
        sources = ['satellite', 'ground_station', 'climate_model']
        for source in sources:
            logger.info(f"Ingesting data from {source}")
            ingestion.ingest_from_source(source)
        
        logger.info("Climate data ingestion completed successfully")
        return "climate_data_ingested"
        
    except Exception as e:
        logger.error(f"Error during data ingestion: {e}")
        raise

def validate_bronze_layer(**context):
    """Validate data in Bronze layer using Great Expectations"""
    import logging
    import sys
    import os
    
    # Add src to path for imports
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
    
    from src.validation.great_expectations_manager import GreatExpectationsManager
    
    logger = logging.getLogger(__name__)
    logger.info("Starting Bronze layer validation")
    
    try:
        # Initialize validation manager
        ge_manager = GreatExpectationsManager()
        
        # Run validation suite for Bronze layer
        results = ge_manager.run_validation_suite('bronze_layer')
        
        if results.success:
            logger.info("Bronze layer validation passed")
            return "bronze_validation_passed"
        else:
            logger.error("Bronze layer validation failed")
            raise Exception("Bronze layer validation failed")
            
    except Exception as e:
        logger.error(f"Error during Bronze validation: {e}")
        raise

def transform_to_silver(**context):
    """Transform data from Bronze to Silver layer using dbt"""
    import logging
    import subprocess
    import os
    
    logger = logging.getLogger(__name__)
    logger.info("Starting Bronze to Silver transformation")
    
    try:
        # Change to dbt project directory
        dbt_project_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'dbt', 'climaris')
        
        # Run dbt models for Silver layer
        cmd = f"cd {dbt_project_dir} && dbt run --models silver_*"
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        if result.returncode == 0:
            logger.info("Silver layer transformation completed")
            return "silver_transformation_completed"
        else:
            logger.error(f"dbt transformation failed: {result.stderr}")
            raise Exception("dbt transformation failed")
            
    except Exception as e:
        logger.error(f"Error during Silver transformation: {e}")
        raise

def validate_silver_layer(**context):
    """Validate data in Silver layer using Great Expectations"""
    import logging
    import sys
    import os
    
    # Add src to path for imports
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
    
    from src.validation.great_expectations_manager import GreatExpectationsManager
    
    logger = logging.getLogger(__name__)
    logger.info("Starting Silver layer validation")
    
    try:
        # Initialize validation manager
        ge_manager = GreatExpectationsManager()
        
        # Run validation suite for Silver layer
        results = ge_manager.run_validation_suite('silver_layer')
        
        if results.success:
            logger.info("Silver layer validation passed")
            return "silver_validation_passed"
        else:
            logger.error("Silver layer validation failed")
            raise Exception("Silver layer validation failed")
            
    except Exception as e:
        logger.error(f"Error during Silver validation: {e}")
        raise

def transform_to_gold(**context):
    """Transform data from Silver to Gold layer using dbt"""
    import logging
    import subprocess
    import os
    
    logger = logging.getLogger(__name__)
    logger.info("Starting Silver to Gold transformation")
    
    try:
        # Change to dbt project directory
        dbt_project_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'dbt', 'climaris')
        
        # Run dbt models for Gold layer
        cmd = f"cd {dbt_project_dir} && dbt run --models gold_*"
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        if result.returncode == 0:
            logger.info("Gold layer transformation completed")
            return "gold_transformation_completed"
        else:
            logger.error(f"dbt transformation failed: {result.stderr}")
            raise Exception("dbt transformation failed")
            
    except Exception as e:
        logger.error(f"Error during Gold transformation: {e}")
        raise

def validate_gold_layer(**context):
    """Validate data in Gold layer using Great Expectations"""
    import logging
    import sys
    import os
    
    # Add src to path for imports
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
    
    from src.validation.great_expectations_manager import GreatExpectationsManager
    
    logger = logging.getLogger(__name__)
    logger.info("Starting Gold layer validation")
    
    try:
        # Initialize validation manager
        ge_manager = GreatExpectationsManager()
        
        # Run validation suite for Gold layer
        results = ge_manager.run_validation_suite('gold_layer')
        
        if results.success:
            logger.info("Gold layer validation passed")
            return "gold_validation_passed"
        else:
            logger.error("Gold layer validation failed")
            raise Exception("Gold layer validation failed")
            
    except Exception as e:
        logger.error(f"Error during Gold validation: {e}")
        raise

def train_ml_models(**context):
    """Train and evaluate ML models"""
    import logging
    import sys
    import os
    
    # Add src to path for imports
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
    
    from src.ml.model_manager import ModelManager
    
    logger = logging.getLogger(__name__)
    logger.info("Starting ML model training")
    
    try:
        # Initialize model manager
        model_manager = ModelManager()
        
        # Train all models
        models = ['random_forest', 'lstm', 'gnn']
        for model_type in models:
            logger.info(f"Training {model_type} model")
            model_manager.train_model(model_type)
        
        logger.info("ML model training completed")
        return "ml_models_trained"
        
    except Exception as e:
        logger.error(f"Error during ML model training: {e}")
        raise

def evaluate_ml_models(**context):
    """Evaluate ML model performance"""
    import logging
    import sys
    import os
    
    # Add src to path for imports
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
    
    from src.ml.model_manager import ModelManager
    
    logger = logging.getLogger(__name__)
    logger.info("Starting ML model evaluation")
    
    try:
        # Initialize model manager
        model_manager = ModelManager()
        
        # Evaluate all models
        models = ['random_forest', 'lstm', 'gnn']
        for model_type in models:
            logger.info(f"Evaluating {model_type} model")
            metrics = model_manager.evaluate_model(model_type)
            logger.info(f"{model_type} metrics: {metrics}")
        
        logger.info("ML model evaluation completed")
        return "ml_models_evaluated"
        
    except Exception as e:
        logger.error(f"Error during ML model evaluation: {e}")
        raise

def publish_spatial_data(**context):
    """Publish spatial data to GeoServer"""
    import logging
    import sys
    import os
    
    # Add src to path for imports
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
    
    from src.geospatial.geoserver_manager import GeoServerManager
    
    logger = logging.getLogger(__name__)
    logger.info("Starting spatial data publishing")
    
    try:
        # Initialize GeoServer manager
        geoserver_url = Variable.get("geoserver_url", default_var="http://localhost:8080/geoserver")
        geoserver_user = Variable.get("geoserver_user", default_var="admin")
        geoserver_password = Variable.get("geoserver_password", default_var="geoserver")
        
        gs_manager = GeoServerManager(
            base_url=geoserver_url,
            username=geoserver_user,
            password=geoserver_password,
            test_connection=False  # Skip connection test in Airflow
        )
        
        # Publish layers from Gold layer
        layers = [
            "gold_climate_risk_indicators",
            "gold_climate_trends",
            "gold_spatial_analysis"
        ]
        
        for layer in layers:
            logger.info(f"Publishing layer: {layer}")
            success = gs_manager.publish_featuretype(
                workspace_name="climaris",
                datastore_name="climaris_postgis",
                table_name=layer
            )
            if success:
                logger.info(f"Successfully published {layer}")
            else:
                logger.warning(f"Failed to publish {layer}")
        
        logger.info("Spatial data publishing completed")
        return "spatial_data_published"
        
    except Exception as e:
        logger.error(f"Error during spatial data publishing: {e}")
        raise

def run_dbt_tests(**context):
    """Run dbt tests to ensure data quality"""
    import logging
    import subprocess
    import os
    
    logger = logging.getLogger(__name__)
    logger.info("Starting dbt tests")
    
    try:
        # Change to dbt project directory
        dbt_project_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'dbt', 'climaris')
        
        # Run dbt tests
        cmd = f"cd {dbt_project_dir} && dbt test"
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        if result.returncode == 0:
            logger.info("dbt tests passed")
            return "dbt_tests_passed"
        else:
            logger.error(f"dbt tests failed: {result.stderr}")
            raise Exception("dbt tests failed")
            
    except Exception as e:
        logger.error(f"Error during dbt tests: {e}")
        raise

def log_pipeline_metrics(**context):
    """Log pipeline metrics and metadata"""
    import logging
    from datetime import datetime
    
    logger = logging.getLogger(__name__)
    
    # Get task instance information
    ti = context['ti']
    execution_date = context['execution_date']
    
    # Log pipeline completion
    logger.info(f"Climaris complete pipeline finished for execution date: {execution_date}")
    logger.info("Pipeline metrics logged successfully")
    
    return "pipeline_metrics_logged"

# Task instances
start_task = DummyOperator(
    task_id='start_pipeline',
    dag=dag,
)

# Bronze layer tasks
ingest_data = PythonOperator(
    task_id='ingest_climate_data',
    python_callable=ingest_climate_data,
    dag=dag,
)

validate_bronze = PythonOperator(
    task_id='validate_bronze_layer',
    python_callable=validate_bronze_layer,
    dag=dag,
)

# Silver layer tasks
transform_silver = PythonOperator(
    task_id='transform_to_silver',
    python_callable=transform_to_silver,
    dag=dag,
)

validate_silver = PythonOperator(
    task_id='validate_silver_layer',
    python_callable=validate_silver_layer,
    dag=dag,
)

# Gold layer tasks
transform_gold = PythonOperator(
    task_id='transform_to_gold',
    python_callable=transform_to_gold,
    dag=dag,
)

validate_gold = PythonOperator(
    task_id='validate_gold_layer',
    python_callable=validate_gold_layer,
    dag=dag,
)

# ML tasks
train_models = PythonOperator(
    task_id='train_ml_models',
    python_callable=train_ml_models,
    dag=dag,
)

evaluate_models = PythonOperator(
    task_id='evaluate_ml_models',
    python_callable=evaluate_ml_models,
    dag=dag,
)

# Publishing tasks
publish_spatial = PythonOperator(
    task_id='publish_spatial_data',
    python_callable=publish_spatial_data,
    dag=dag,
)

# Quality assurance tasks
run_tests = PythonOperator(
    task_id='run_dbt_tests',
    python_callable=run_dbt_tests,
    dag=dag,
)

log_metrics = PythonOperator(
    task_id='log_pipeline_metrics',
    python_callable=log_pipeline_metrics,
    dag=dag,
)

end_task = DummyOperator(
    task_id='end_pipeline',
    dag=dag,
)

# Task dependencies - Medallion Architecture flow
start_task >> ingest_data

ingest_data >> validate_bronze

validate_bronze >> transform_silver

transform_silver >> validate_silver

validate_silver >> transform_gold

transform_gold >> validate_gold

# Parallel ML training and dbt tests after Gold validation
validate_gold >> [train_models, run_tests]

# Model evaluation after training
train_models >> evaluate_models

# Spatial publishing after both ML evaluation and dbt tests
[evaluate_models, run_tests] >> publish_spatial

# Final metrics logging
publish_spatial >> log_metrics

log_metrics >> end_task

