#!/usr/bin/env python3
"""
Test script for Climaris data ingestion pipeline
This script tests the basic functionality of the data ingestion system
"""

import sys
import os
import logging
from pathlib import Path

# Add src to Python path
src_path = str(Path(__file__).parent.parent / "src")
sys.path.insert(0, src_path)

from data.database import DatabaseManager
from data.ingestion import ClimateDataIngestion

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_database_connection():
    """Test database connectivity"""
    logger.info("Testing database connection...")
    
    try:
        db_manager = DatabaseManager()
        if db_manager.test_connection():
            logger.info("✅ Database connection successful")
            return True
        else:
            logger.error("❌ Database connection failed")
            return False
    except Exception as e:
        logger.error(f"❌ Database connection error: {e}")
        return False

def test_data_ingestion():
    """Test data ingestion functionality"""
    logger.info("Testing data ingestion...")
    
    try:
        ingestion_manager = ClimateDataIngestion(mock_mode=True)
        
        # Test ingestion from a sample source
        result = ingestion_manager.ingest_from_source('ground_station')
        
        if result:
            logger.info("✅ Data ingestion successful")
            return True
        else:
            logger.error("❌ Data ingestion failed")
            return False
            
    except Exception as e:
        logger.error(f"❌ Data ingestion error: {e}")
        return False

def test_schema_validation():
    """Test schema validation"""
    logger.info("Testing schema validation...")
    
    try:
        db_manager = DatabaseManager()
        
        # Test if required schemas exist
        schemas = ['bronze', 'silver', 'gold', 'airflow', 'mlflow', 'monitoring']
        
        for schema in schemas:
            result = db_manager.execute_query(f"SELECT schema_name FROM information_schema.schemata WHERE schema_name = '{schema}'")
            if result and len(result) > 0:
                logger.info(f"✅ Schema '{schema}' exists")
            else:
                logger.warning(f"⚠️ Schema '{schema}' not found")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Schema validation error: {e}")
        return False

def main():
    """Main test function"""
    logger.info("Starting Climaris data ingestion tests...")
    
    tests = [
        ("Database Connection", test_database_connection),
        ("Schema Validation", test_schema_validation),
        ("Data Ingestion", test_data_ingestion),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        logger.info(f"\n--- Running {test_name} Test ---")
        try:
            if test_func():
                passed += 1
                logger.info(f"✅ {test_name} test passed")
            else:
                logger.error(f"❌ {test_name} test failed")
        except Exception as e:
            logger.error(f"❌ {test_name} test error: {e}")
    
    logger.info(f"\n--- Test Results ---")
    logger.info(f"Passed: {passed}/{total}")
    
    if passed == total:
        logger.info("🎉 All tests passed! Data ingestion pipeline is working correctly.")
        return 0
    else:
        logger.error("❌ Some tests failed. Please check the logs above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
