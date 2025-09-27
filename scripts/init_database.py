#!/usr/bin/env python3
"""
Database Initialization Script for Climaris

This script initializes the Climaris database with the Medallion Architecture schema.
"""

import sys
import os
import logging
from pathlib import Path

# Add src to Python path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from utils.database import DatabaseManager, test_database_connection

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def init_database():
    """Initialize the Climaris database"""
    logger.info("Starting Climaris database initialization...")
    
    # Test database connection
    logger.info("Testing database connection...")
    if not test_database_connection():
        logger.error("Failed to connect to database. Please check your configuration.")
        return False
    
    logger.info("Database connection successful!")
    
    # Initialize database manager
    db_manager = DatabaseManager()
    
    # Check if schemas exist
    logger.info("Checking database schemas...")
    schemas = ['bronze', 'silver', 'gold', 'airflow', 'mlflow', 'monitoring']
    
    for schema in schemas:
        try:
            result = db_manager.execute_query(
                "SELECT schema_name FROM information_schema.schemata WHERE schema_name = %s",
                {'schema': schema}
            )
            if result:
                logger.info(f"Schema '{schema}' already exists")
            else:
                logger.info(f"Schema '{schema}' does not exist - will be created by init script")
        except Exception as e:
            logger.warning(f"Could not check schema '{schema}': {e}")
    
    # Check if PostGIS extension is enabled
    logger.info("Checking PostGIS extension...")
    try:
        result = db_manager.execute_query(
            "SELECT extname FROM pg_extension WHERE extname = 'postgis'"
        )
        if result:
            logger.info("PostGIS extension is enabled")
        else:
            logger.warning("PostGIS extension not found - will be enabled by init script")
    except Exception as e:
        logger.warning(f"Could not check PostGIS extension: {e}")
    
    # Check table counts
    logger.info("Checking existing data...")
    tables_to_check = [
        ('bronze', 'climate_data'),
        ('silver', 'climate_measurements'),
        ('gold', 'climate_risk_indicators')
    ]
    
    for schema, table in tables_to_check:
        try:
            count = db_manager.get_table_count(schema, table)
            logger.info(f"Table {schema}.{table}: {count} rows")
        except Exception as e:
            logger.warning(f"Could not check {schema}.{table}: {e}")
    
    logger.info("Database initialization check completed!")
    logger.info("The database initialization script (01-init-database.sql) will be run by Docker")
    logger.info("when the PostgreSQL container starts for the first time.")
    
    return True


def main():
    """Main function"""
    try:
        success = init_database()
        if success:
            logger.info("Database initialization completed successfully!")
            sys.exit(0)
        else:
            logger.error("Database initialization failed!")
            sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error during database initialization: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
