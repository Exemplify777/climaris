"""
Climate Data Ingestion Module

This module handles the ingestion of climate data from multiple sources
into the Bronze layer of the Medallion Architecture.
"""

import logging
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
import os

from .database import DatabaseManager

logger = logging.getLogger(__name__)


class ClimateDataIngestion:
    """Manager for climate data ingestion from multiple sources"""
    
    def __init__(self, mock_mode: bool = False):
        """Initialize the data ingestion manager"""
        self.db_manager = DatabaseManager(mock_mode=mock_mode)
        
        # Data source configurations
        self.sources = {
            'satellite': ['temperature', 'humidity', 'pressure'],
            'ground_station': ['temp', 'humidity', 'pressure', 'wind_speed'],
            'climate_model': ['temperature', 'precipitation', 'solar_radiation']
        }
        
        logger.info("ClimateDataIngestion initialized")
    
    def ingest_from_source(self, source_name: str) -> bool:
        """
        Ingest data from a specific source
        
        Args:
            source_name: Name of the data source
            
        Returns:
            True if ingestion successful
        """
        logger.info(f"Starting data ingestion from {source_name}")
        
        try:
            if source_name not in self.sources:
                raise ValueError(f"Unknown data source: {source_name}")
            
            # Generate sample data for the source
            data = self._generate_sample_data(source_name)
            
            # Transform data to standard format
            transformed_data = self._transform_data(data, source_name)
            
            # Store in Bronze layer
            success = self._store_in_bronze(transformed_data, source_name)
            
            if success:
                logger.info(f"Successfully ingested data from {source_name}")
                return True
            else:
                logger.error(f"Failed to store data from {source_name}")
                return False
                
        except Exception as e:
            logger.error(f"Error ingesting data from {source_name}: {e}")
            return False
    
    def _generate_sample_data(self, source_name: str) -> pd.DataFrame:
        """Generate sample data for testing"""
        n_samples = 100
        
        if source_name == 'satellite':
            data = {
                'timestamp': pd.date_range(start=datetime.now() - timedelta(days=30), 
                                         periods=n_samples, freq='H'),
                'latitude': np.random.uniform(-90, 90, n_samples),
                'longitude': np.random.uniform(-180, 180, n_samples),
                'temperature': np.random.normal(15, 10, n_samples),
                'humidity': np.random.uniform(0, 100, n_samples),
                'pressure': np.random.normal(1013, 50, n_samples),
                'solar_radiation': np.random.uniform(0, 1000, n_samples),
                'source': 'satellite'
            }
        elif source_name == 'ground_station':
            data = {
                'timestamp': pd.date_range(start=datetime.now() - timedelta(days=30), 
                                         periods=n_samples, freq='H'),
                'latitude': np.random.uniform(-90, 90, n_samples),
                'longitude': np.random.uniform(-180, 180, n_samples),
                'temp': np.random.normal(20, 15, n_samples),
                'humidity': np.random.uniform(0, 100, n_samples),
                'pressure': np.random.normal(1013, 30, n_samples),
                'wind_speed': np.random.uniform(0, 50, n_samples),
                'source': 'ground_station'
            }
        else:  # climate_model
            data = {
                'timestamp': pd.date_range(start=datetime.now() - timedelta(days=30), 
                                         periods=n_samples, freq='H'),
                'latitude': np.random.uniform(-90, 90, n_samples),
                'longitude': np.random.uniform(-180, 180, n_samples),
                'temperature': np.random.normal(18, 12, n_samples),
                'precipitation': np.random.uniform(0, 200, n_samples),
                'solar_radiation': np.random.uniform(0, 1200, n_samples),
                'source': 'climate_model'
            }
        
        return pd.DataFrame(data)
    
    def _transform_data(self, data: pd.DataFrame, source_name: str) -> pd.DataFrame:
        """Transform data to standard format"""
        transformed = data.copy()
        
        # Add metadata
        transformed['ingestion_timestamp'] = datetime.now()
        transformed['data_source'] = source_name
        transformed['data_quality_score'] = 0.9  # Simplified quality score
        
        # Standardize column names
        column_mapping = {
            'temp': 'temperature',
            'wind_speed': 'wind_speed',
            'precip': 'precipitation',
            'solar_rad': 'solar_radiation'
        }
        
        transformed = transformed.rename(columns=column_mapping)
        
        # Ensure required columns exist
        required_columns = ['timestamp', 'latitude', 'longitude', 'temperature']
        for col in required_columns:
            if col not in transformed.columns:
                if col == 'timestamp':
                    transformed[col] = datetime.now()
                else:
                    transformed[col] = 0.0
        
        # Fill missing values
        numeric_columns = transformed.select_dtypes(include=[np.number]).columns
        transformed[numeric_columns] = transformed[numeric_columns].fillna(0)
        
        return transformed
    
    def _store_in_bronze(self, data: pd.DataFrame, source_name: str) -> bool:
        """Store data in Bronze layer"""
        try:
            # Create table if it doesn't exist
            self._create_bronze_table(source_name)
            
            # Insert data
            table_name = f"bronze_{source_name}_data"
            records = data.to_dict('records')
            
            # Simple insert for now
            for record in records:
                columns = list(record.keys())
                placeholders = ', '.join([f':{col}' for col in columns])
                insert_query = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders})"
                self.db_manager.execute_query(insert_query, params=record)
            
            logger.info(f"Stored {len(records)} records in {table_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error storing data in Bronze layer: {e}")
            return False
    
    def _create_bronze_table(self, source_name: str):
        """Create Bronze layer table"""
        table_name = f"bronze_{source_name}_data"
        
        create_table_query = f"""
            CREATE TABLE IF NOT EXISTS {table_name} (
                id SERIAL PRIMARY KEY,
                timestamp TIMESTAMP NOT NULL,
                latitude DOUBLE PRECISION NOT NULL,
                longitude DOUBLE PRECISION NOT NULL,
                temperature DOUBLE PRECISION,
                humidity DOUBLE PRECISION,
                pressure DOUBLE PRECISION,
                wind_speed DOUBLE PRECISION,
                precipitation DOUBLE PRECISION,
                solar_radiation DOUBLE PRECISION,
                co2_level DOUBLE PRECISION,
                data_source VARCHAR(50),
                data_quality_score DOUBLE PRECISION,
                ingestion_timestamp TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """
        
        self.db_manager.execute_query(create_table_query)
        logger.info(f"Created/verified table {table_name}")
    
    def ingest_all_sources(self) -> Dict[str, bool]:
        """Ingest data from all configured sources"""
        logger.info("Starting ingestion from all sources")
        
        results = {}
        for source_name in self.sources.keys():
            try:
                success = self.ingest_from_source(source_name)
                results[source_name] = success
            except Exception as e:
                logger.error(f"Failed to ingest from {source_name}: {e}")
                results[source_name] = False
        
        return results
