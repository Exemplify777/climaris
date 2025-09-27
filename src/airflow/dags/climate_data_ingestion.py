"""
Climate Data Ingestion DAG

This DAG orchestrates the ingestion of climate data from multiple sources
into the Bronze layer of the Medallion Architecture.
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.operators.dummy import DummyOperator
from airflow.utils.dates import days_ago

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
    'climate_data_ingestion',
    default_args=default_args,
    description='Ingest climate data from multiple sources into Bronze layer',
    schedule_interval='0 */6 * * *',  # Every 6 hours
    tags=['climaris', 'ingestion', 'bronze'],
    max_active_runs=1,
)

# Task definitions
def ingest_satellite_data(**context):
    """Ingest satellite climate data"""
    import logging
    from datetime import datetime
    import sys
    from pathlib import Path
    
    # Add src to path for imports
    src_path = str(Path(__file__).parent.parent.parent / "src")
    sys.path.insert(0, src_path)
    
    from data.ingestion import ClimateDataIngestion
    from data.database import DatabaseManager
    
    logger = logging.getLogger(__name__)
    logger.info("Starting satellite data ingestion")
    
    try:
        # Initialize components
        ingestion = ClimateDataIngestion()
        db_manager = DatabaseManager()
        
        # Ingest satellite data
        success = ingestion.ingest_from_source('satellite')
        
        if success:
            logger.info("Satellite data ingestion completed successfully")
            return "satellite_data_ingested"
        else:
            logger.warning("Satellite data ingestion completed with issues")
            return "satellite_data_ingested_with_warnings"
            
    except Exception as e:
        logger.error(f"Satellite data ingestion failed: {e}")
        raise

def ingest_ground_station_data(**context):
    """Ingest ground station climate data"""
    import logging
    from datetime import datetime
    import sys
    from pathlib import Path
    
    # Add src to path for imports
    src_path = str(Path(__file__).parent.parent.parent / "src")
    sys.path.insert(0, src_path)
    
    from data.ingestion import ClimateDataIngestion
    from data.database import DatabaseManager
    
    logger = logging.getLogger(__name__)
    logger.info("Starting ground station data ingestion")
    
    try:
        # Initialize components
        ingestion = ClimateDataIngestion()
        db_manager = DatabaseManager()
        
        # Ingest ground station data
        success = ingestion.ingest_from_source('ground_station')
        
        if success:
            logger.info("Ground station data ingestion completed successfully")
            return "ground_station_data_ingested"
        else:
            logger.warning("Ground station data ingestion completed with issues")
            return "ground_station_data_ingested_with_warnings"
            
    except Exception as e:
        logger.error(f"Ground station data ingestion failed: {e}")
        raise

def ingest_climate_model_data(**context):
    """Ingest climate model data"""
    import logging
    from datetime import datetime
    import sys
    from pathlib import Path
    
    # Add src to path for imports
    src_path = str(Path(__file__).parent.parent.parent / "src")
    sys.path.insert(0, src_path)
    
    from data.ingestion import ClimateDataIngestion
    from data.database import DatabaseManager
    
    logger = logging.getLogger(__name__)
    logger.info("Starting climate model data ingestion")
    
    try:
        # Initialize components
        ingestion = ClimateDataIngestion()
        db_manager = DatabaseManager()
        
        # Ingest climate model data
        success = ingestion.ingest_from_source('climate_model')
        
        if success:
            logger.info("Climate model data ingestion completed successfully")
            return "climate_model_data_ingested"
        else:
            logger.warning("Climate model data ingestion completed with issues")
            return "climate_model_data_ingested_with_warnings"
            
    except Exception as e:
        logger.error(f"Climate model data ingestion failed: {e}")
        raise

def validate_bronze_data(**context):
    """Validate ingested data in Bronze layer"""
    import logging
    import sys
    from pathlib import Path
    
    # Add src to path for imports
    src_path = str(Path(__file__).parent.parent.parent / "src")
    sys.path.insert(0, src_path)
    
    from validation.great_expectations_manager import GreatExpectationsManager
    from data.database import DatabaseManager
    
    logger = logging.getLogger(__name__)
    logger.info("Starting Bronze layer data validation")
    
    try:
        # Initialize components
        ge_manager = GreatExpectationsManager()
        db_manager = DatabaseManager()
        
        # Get data from Bronze layer for validation
        bronze_data = db_manager.execute_query(
            "SELECT * FROM bronze_climate_data WHERE created_at >= NOW() - INTERVAL '1 day'", 
            fetch=True
        )
        
        if not bronze_data.empty:
            # Run Great Expectations validation
            validation_result = ge_manager.validate_layer('bronze', bronze_data)
            
            if validation_result['success']:
                logger.info("Bronze layer data validation passed successfully")
                logger.info(f"Expectations passed: {validation_result.get('expectations_passed', 0)}")
                return "bronze_data_validated"
            else:
                logger.warning("Bronze layer data validation completed with issues")
                logger.warning(f"Validation details: {validation_result.get('details', 'N/A')}")
                return "bronze_data_validated_with_warnings"
        else:
            logger.info("No Bronze layer data found for validation")
            return "bronze_data_validated_no_data"
            
    except Exception as e:
        logger.error(f"Bronze layer data validation failed: {e}")
        raise

def log_ingestion_metrics(**context):
    """Log ingestion metrics and metadata"""
    import logging
    from datetime import datetime
    
    logger = logging.getLogger(__name__)
    
    # Get task instance information
    ti = context['ti']
    execution_date = context['execution_date']
    
    # Log metrics
    logger.info(f"Ingestion completed for execution date: {execution_date}")
    logger.info("Ingestion metrics logged successfully")
    
    return "metrics_logged"

# Task instances
start_task = DummyOperator(
    task_id='start_ingestion',
    dag=dag,
)

ingest_satellite = PythonOperator(
    task_id='ingest_satellite_data',
    python_callable=ingest_satellite_data,
    dag=dag,
)

ingest_ground_station = PythonOperator(
    task_id='ingest_ground_station_data',
    python_callable=ingest_ground_station_data,
    dag=dag,
)

ingest_climate_model = PythonOperator(
    task_id='ingest_climate_model_data',
    python_callable=ingest_climate_model_data,
    dag=dag,
)

validate_bronze = PythonOperator(
    task_id='validate_bronze_data',
    python_callable=validate_bronze_data,
    dag=dag,
)

log_metrics = PythonOperator(
    task_id='log_ingestion_metrics',
    python_callable=log_ingestion_metrics,
    dag=dag,
)

end_task = DummyOperator(
    task_id='end_ingestion',
    dag=dag,
)

# Task dependencies
start_task >> [ingest_satellite, ingest_ground_station, ingest_climate_model]

[ingest_satellite, ingest_ground_station, ingest_climate_model] >> validate_bronze

validate_bronze >> log_metrics

log_metrics >> end_task
