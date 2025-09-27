"""
Climate Data Ingestion DAG
This DAG handles the ingestion of climate data from various sources
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.sensors.filesystem import FileSensor
from airflow.models import Variable
import json
import logging

# Default arguments
default_args = {
    'owner': 'climaris-team',
    'depends_on_past': False,
    'start_date': datetime(2025, 9, 6),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# DAG definition
dag = DAG(
    'climate_data_ingestion',
    default_args=default_args,
    description='Ingest climate data from various sources',
    schedule_interval=timedelta(hours=6),
    catchup=False,
    tags=['climate', 'ingestion', 'data-pipeline']
)

def validate_climate_data(**context):
    """Validate incoming climate data"""
    logging.info("Validating climate data...")
    
    # Simulate data validation
    data_file = context['params'].get('data_file', '/data/samples/sample_climate_data.json')
    
    try:
        with open(data_file, 'r') as f:
            data = json.load(f)
        
        # Basic validation checks
        required_fields = ['metadata', 'climate_stations', 'satellite_data']
        for field in required_fields:
            if field not in data:
                raise ValueError(f"Missing required field: {field}")
        
        logging.info(f"Data validation successful. Found {len(data['climate_stations'])} stations")
        return True
        
    except Exception as e:
        logging.error(f"Data validation failed: {e}")
        raise

def ingest_station_data(**context):
    """Ingest ground station climate data"""
    logging.info("Ingesting ground station data...")
    
    data_file = context['params'].get('data_file', '/data/samples/sample_climate_data.json')
    
    try:
        with open(data_file, 'r') as f:
            data = json.load(f)
        
        # Simulate data ingestion to bronze layer
        for station in data['climate_stations']:
            station_id = station['station_id']
            logging.info(f"Processing station: {station_id}")
            
            for measurement in station['measurements']:
                # In a real implementation, this would insert into the database
                logging.info(f"  - {measurement['timestamp']}: {measurement['temperature']}°C")
        
        logging.info("Ground station data ingestion completed")
        return True
        
    except Exception as e:
        logging.error(f"Station data ingestion failed: {e}")
        raise

def ingest_satellite_data(**context):
    """Ingest satellite climate data"""
    logging.info("Ingesting satellite data...")
    
    data_file = context['params'].get('data_file', '/data/samples/sample_climate_data.json')
    
    try:
        with open(data_file, 'r') as f:
            data = json.load(f)
        
        # Simulate satellite data ingestion
        for satellite in data['satellite_data']:
            satellite_name = satellite['satellite']
            logging.info(f"Processing satellite: {satellite_name}")
            
            # In a real implementation, this would process satellite imagery
            logging.info(f"  - {satellite['acquisition_time']}: {satellite['data_type']}")
        
        logging.info("Satellite data ingestion completed")
        return True
        
    except Exception as e:
        logging.error(f"Satellite data ingestion failed: {e}")
        raise

def calculate_climate_indicators(**context):
    """Calculate climate risk indicators"""
    logging.info("Calculating climate indicators...")
    
    data_file = context['params'].get('data_file', '/data/samples/sample_climate_data.json')
    
    try:
        with open(data_file, 'r') as f:
            data = json.load(f)
        
        # Simulate indicator calculations
        for indicator in data['climate_indicators']:
            indicator_type = indicator['indicator_type']
            value = indicator['value']
            category = indicator['category']
            
            logging.info(f"  - {indicator_type}: {value} ({category})")
        
        logging.info("Climate indicators calculation completed")
        return True
        
    except Exception as e:
        logging.error(f"Climate indicators calculation failed: {e}")
        raise

def send_notification(**context):
    """Send notification about data ingestion completion"""
    logging.info("Sending notification...")
    
    # Simulate notification sending
    logging.info("Data ingestion pipeline completed successfully!")
    logging.info("Notification sent to monitoring team")
    
    return True

# Task definitions
validate_data_task = PythonOperator(
    task_id='validate_climate_data',
    python_callable=validate_climate_data,
    params={'data_file': '/data/samples/sample_climate_data.json'},
    dag=dag
)

ingest_stations_task = PythonOperator(
    task_id='ingest_station_data',
    python_callable=ingest_station_data,
    params={'data_file': '/data/samples/sample_climate_data.json'},
    dag=dag
)

ingest_satellites_task = PythonOperator(
    task_id='ingest_satellite_data',
    python_callable=ingest_satellite_data,
    params={'data_file': '/data/samples/sample_climate_data.json'},
    dag=dag
)

calculate_indicators_task = PythonOperator(
    task_id='calculate_climate_indicators',
    python_callable=calculate_climate_indicators,
    params={'data_file': '/data/samples/sample_climate_data.json'},
    dag=dag
)

send_notification_task = PythonOperator(
    task_id='send_notification',
    python_callable=send_notification,
    dag=dag
)

# Task dependencies
validate_data_task >> [ingest_stations_task, ingest_satellites_task]
[ingest_stations_task, ingest_satellites_task] >> calculate_indicators_task
calculate_indicators_task >> send_notification_task
