"""
Database Manager for Climaris

This module provides database connectivity and operations for the Climaris platform.
"""

import logging
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
import os
from typing import Optional, Dict, Any, List

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manager for database operations"""
    
    def __init__(self, connection_string: Optional[str] = None, mock_mode: bool = False):
        """
        Initialize Database Manager
        
        Args:
            connection_string: Database connection string
            mock_mode: If True, use mock data instead of real database
        """
        self.mock_mode = mock_mode
        
        if connection_string is None and not mock_mode:
            # Default connection string for development
            connection_string = os.getenv(
                'DATABASE_URL',
                'postgresql://climaris:climaris@localhost:5432/climaris'
            )
        
        self.connection_string = connection_string
        self.engine = None
        
        if not mock_mode:
            try:
                self.engine = create_engine(connection_string)
                logger.info("Database connection established")
            except Exception as e:
                logger.error(f"Failed to establish database connection: {e}")
                raise
        else:
            logger.info("Database manager running in mock mode")
    
    def execute_query(self, query: str, params: Optional[Dict[str, Any]] = None, 
                     fetch: bool = False) -> Optional[pd.DataFrame]:
        """
        Execute a database query
        
        Args:
            query: SQL query to execute
            params: Query parameters
            fetch: Whether to fetch results
            
        Returns:
            DataFrame with results if fetch=True, None otherwise
        """
        if self.mock_mode:
            # Return mock data for testing
            if "bronze_climate_data" in query:
                return self._get_mock_bronze_data()
            elif "silver_climate_data" in query:
                return self._get_mock_silver_data()
            elif "gold_climate_risk_indicators" in query:
                return self._get_mock_gold_data()
            elif "gold_climate_risk_indicators" in query.lower():
                return self._get_mock_gold_data()
            else:
                # Default to gold data for any other query
                return self._get_mock_gold_data()
        
        try:
            with self.engine.begin() as connection:
                if fetch:
                    result = connection.execute(text(query), params or {})
                    return pd.DataFrame(result.fetchall(), columns=result.keys())
                else:
                    connection.execute(text(query), params or {})
                    return None
                    
        except SQLAlchemyError as e:
            logger.error(f"Database error: {e}")
            raise
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            raise
    
    def test_connection(self) -> bool:
        """
        Test database connection
        
        Returns:
            True if connection successful
        """
        if self.mock_mode:
            return True
            
        try:
            with self.engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            return True
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False
    
    def _get_mock_bronze_data(self) -> pd.DataFrame:
        """Get mock Bronze layer data"""
        import numpy as np
        from datetime import datetime, timedelta
        
        n_samples = 100
        data = {
            'timestamp': pd.date_range(start=datetime.now() - timedelta(days=30), 
                                     periods=n_samples, freq='H'),
            'latitude': np.random.uniform(-90, 90, n_samples),
            'longitude': np.random.uniform(-180, 180, n_samples),
            'temperature': np.random.normal(15, 10, n_samples),
            'humidity': np.random.uniform(0, 100, n_samples),
            'pressure': np.random.normal(1013, 50, n_samples),
            'source': np.random.choice(['satellite', 'ground_station', 'climate_model'], n_samples)
        }
        return pd.DataFrame(data)
    
    def _get_mock_silver_data(self) -> pd.DataFrame:
        """Get mock Silver layer data"""
        import numpy as np
        from datetime import datetime, timedelta
        
        n_samples = 100
        data = {
            'timestamp': pd.date_range(start=datetime.now() - timedelta(days=30), 
                                     periods=n_samples, freq='H'),
            'latitude': np.random.uniform(-90, 90, n_samples),
            'longitude': np.random.uniform(-180, 180, n_samples),
            'temperature': np.random.normal(15, 10, n_samples),
            'humidity': np.random.uniform(0, 100, n_samples),
            'pressure': np.random.normal(1013, 50, n_samples),
            'wind_speed': np.random.uniform(0, 50, n_samples),
            'precipitation': np.random.uniform(0, 100, n_samples),
            'solar_radiation': np.random.uniform(0, 1000, n_samples),
            'quality_score': np.random.uniform(0.8, 1.0, n_samples)
        }
        return pd.DataFrame(data)
    
    def _get_mock_gold_data(self) -> pd.DataFrame:
        """Get mock Gold layer data"""
        import numpy as np
        from datetime import datetime, timedelta
        
        n_samples = 100
        data = {
            'timestamp': pd.date_range(start=datetime.now() - timedelta(days=30), 
                                     periods=n_samples, freq='h'),
            'latitude': np.random.uniform(-90, 90, n_samples),
            'longitude': np.random.uniform(-180, 180, n_samples),
            'temperature': np.random.normal(15, 10, n_samples),
            'humidity': np.random.uniform(0, 100, n_samples),
            'pressure': np.random.normal(1013, 50, n_samples),
            'wind_speed': np.random.uniform(0, 50, n_samples),
            'precipitation': np.random.uniform(0, 100, n_samples),
            'solar_radiation': np.random.uniform(0, 1000, n_samples),
            'co2_level': np.random.normal(400, 50, n_samples),
            'risk_score': np.random.uniform(0, 1, n_samples),
            'risk_category': np.random.choice(['low', 'medium', 'high', 'extreme'], n_samples),
            'confidence_score': np.random.uniform(0.7, 1.0, n_samples),
            'created_at': pd.date_range(start=datetime.now() - timedelta(days=30), 
                                      periods=n_samples, freq='h'),
            # Additional columns required by the model
            'location_id': np.random.choice(['loc_001', 'loc_002', 'loc_003'], n_samples),
            'value': np.random.normal(15, 10, n_samples),  # Temperature value for model
            'elevation': np.random.uniform(0, 3000, n_samples)
        }
        return pd.DataFrame(data)
    
    def get_table_info(self, table_name: str) -> Optional[Dict[str, Any]]:
        """
        Get information about a table
        
        Args:
            table_name: Name of the table
            
        Returns:
            Dictionary with table information
        """
        try:
            query = """
                SELECT 
                    column_name, 
                    data_type, 
                    is_nullable,
                    column_default
                FROM information_schema.columns 
                WHERE table_name = :table_name
                ORDER BY ordinal_position
            """
            
            result = self.execute_query(query, {'table_name': table_name}, fetch=True)
            
            if result is not None and not result.empty:
                return {
                    'table_name': table_name,
                    'columns': result.to_dict('records'),
                    'column_count': len(result)
                }
            else:
                return None
                
        except Exception as e:
            logger.error(f"Error getting table info: {e}")
            return None
    
    def table_exists(self, table_name: str) -> bool:
        """
        Check if a table exists
        
        Args:
            table_name: Name of the table
            
        Returns:
            True if table exists
        """
        try:
            query = """
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = :table_name
                )
            """
            
            result = self.execute_query(query, {'table_name': table_name}, fetch=True)
            
            if result is not None and not result.empty:
                return result.iloc[0, 0]
            else:
                return False
                
        except Exception as e:
            logger.error(f"Error checking table existence: {e}")
            return False
    
    def get_table_count(self, table_name: str) -> int:
        """
        Get row count for a table
        
        Args:
            table_name: Name of the table
            
        Returns:
            Number of rows in the table
        """
        try:
            query = f"SELECT COUNT(*) as count FROM {table_name}"
            result = self.execute_query(query, fetch=True)
            
            if result is not None and not result.empty:
                return result.iloc[0]['count']
            else:
                return 0
                
        except Exception as e:
            logger.error(f"Error getting table count: {e}")
            return 0
    
    def close(self):
        """Close database connection"""
        if self.engine:
            self.engine.dispose()
            logger.info("Database connection closed")

