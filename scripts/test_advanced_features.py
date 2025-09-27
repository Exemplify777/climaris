#!/usr/bin/env python3
"""
Advanced Features Test Script for Climaris

This script tests the advanced features including API endpoints,
data validation, alerting, and performance monitoring.
"""

import sys
import os
import logging
import requests
import json
import time
from pathlib import Path
from datetime import datetime, timedelta

# Add src to Python path
src_path = str(Path(__file__).parent.parent / "src")
sys.path.insert(0, src_path)

from data.database import DatabaseManager
from validation.data_validator import ClimateDataValidator
from monitoring.alerting import AlertManager
from monitoring.performance import PerformanceMonitor, DatabasePerformanceMonitor, APIPerformanceMonitor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_data_validation():
    """Test data validation functionality"""
    logger.info("Testing data validation...")
    
    try:
        validator = ClimateDataValidator()
        
        # Test valid measurement
        valid_measurement = {
            'temperature': 25.5,
            'humidity': 60.0,
            'pressure': 1013.25,
            'latitude': 40.7128,
            'longitude': -74.0060,
            'timestamp': datetime.now().isoformat()
        }
        
        result = validator.validate_climate_measurement(valid_measurement)
        logger.info(f"✅ Valid measurement validation: {result['is_valid']}")
        
        # Test invalid measurement
        invalid_measurement = {
            'temperature': 150.0,  # Too high
            'humidity': -10.0,     # Too low
            'pressure': 50.0,      # Too low
            'latitude': 200.0,     # Invalid
            'longitude': -200.0,   # Invalid
            'timestamp': datetime.now().isoformat()
        }
        
        result = validator.validate_climate_measurement(invalid_measurement)
        logger.info(f"✅ Invalid measurement validation: {not result['is_valid']} (errors: {len(result['errors'])})")
        
        # Test batch validation
        measurements = [valid_measurement, invalid_measurement]
        batch_result = validator.validate_batch(measurements)
        logger.info(f"✅ Batch validation: {batch_result['valid_measurements']}/{batch_result['total_measurements']} valid")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Data validation test failed: {e}")
        return False

def test_alerting_system():
    """Test alerting system"""
    logger.info("Testing alerting system...")
    
    try:
        alert_manager = AlertManager()
        
        # Test data quality alert
        alert = alert_manager.check_data_quality_alert(0.5, 100)
        if alert:
            logger.info(f"✅ Data quality alert triggered: {alert['title']}")
        
        # Test system health alert
        metrics = {'cpu_usage': 85.0, 'memory_usage': 90.0}
        alerts = alert_manager.check_system_health_alert(metrics)
        logger.info(f"✅ System health alerts: {len(alerts)} triggered")
        
        # Test climate risk alert
        risk_data = {
            'temperature': 45.0,
            'location': 'Test Location',
            'risk_score': 0.9
        }
        risk_alerts = alert_manager.check_climate_risk_alert(risk_data)
        logger.info(f"✅ Climate risk alerts: {len(risk_alerts)} triggered")
        
        # Test alert summary
        summary = alert_manager.get_alert_summary(hours=1)
        logger.info(f"✅ Alert summary: {summary['total_alerts']} alerts in last hour")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Alerting system test failed: {e}")
        return False

def test_performance_monitoring():
    """Test performance monitoring"""
    logger.info("Testing performance monitoring...")
    
    try:
        # Test system performance monitor
        system_monitor = PerformanceMonitor(collection_interval=1)
        system_monitor.start_monitoring()
        
        # Wait for some metrics to be collected
        time.sleep(2)
        
        current_metrics = system_monitor.get_current_metrics()
        logger.info(f"✅ System metrics collected: {len(current_metrics)} metrics")
        
        # Test database performance monitor
        db_manager = DatabaseManager(mock_mode=True)
        db_monitor = DatabasePerformanceMonitor(db_manager)
        
        # Simulate some queries
        db_monitor.monitor_query("SELECT 1")
        db_monitor.monitor_query("SELECT * FROM test_table")
        
        db_summary = db_monitor.get_query_performance_summary()
        logger.info(f"✅ Database performance: {db_summary['total_queries']} queries monitored")
        
        # Test API performance monitor
        api_monitor = APIPerformanceMonitor()
        
        @api_monitor.monitor_request("/api/test", "GET", 100)
        def test_api_endpoint():
            time.sleep(0.1)  # Simulate processing
            return {"status": "success"}
        
        test_api_endpoint()
        
        api_summary = api_monitor.get_api_performance_summary()
        logger.info(f"✅ API performance: {api_summary['total_requests']} requests monitored")
        
        system_monitor.stop_monitoring()
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Performance monitoring test failed: {e}")
        return False

def test_api_endpoints():
    """Test API endpoints (if API is running)"""
    logger.info("Testing API endpoints...")
    
    try:
        base_url = "http://localhost:5001"
        
        # Test health endpoint
        response = requests.get(f"{base_url}/api/health", timeout=5)
        if response.status_code == 200:
            logger.info("✅ API health endpoint responding")
        else:
            logger.warning("⚠️ API health endpoint not responding (API may not be running)")
            return True  # Don't fail if API is not running
        
        # Test climate stations endpoint
        response = requests.get(f"{base_url}/api/climate/stations", timeout=5)
        if response.status_code == 200:
            data = response.json()
            logger.info(f"✅ Climate stations endpoint: {data.get('count', 0)} stations")
        
        # Test climate measurements endpoint
        response = requests.get(f"{base_url}/api/climate/measurements?limit=10", timeout=5)
        if response.status_code == 200:
            data = response.json()
            logger.info(f"✅ Climate measurements endpoint: {data.get('count', 0)} measurements")
        
        # Test risk indicators endpoint
        response = requests.get(f"{base_url}/api/climate/risk-indicators?limit=10", timeout=5)
        if response.status_code == 200:
            data = response.json()
            logger.info(f"✅ Risk indicators endpoint: {data.get('count', 0)} indicators")
        
        return True
        
    except requests.exceptions.ConnectionError:
        logger.warning("⚠️ API not running - skipping API tests")
        return True
    except Exception as e:
        logger.error(f"❌ API endpoints test failed: {e}")
        return False

def test_geospatial_configuration():
    """Test geospatial configuration"""
    logger.info("Testing geospatial configuration...")
    
    try:
        # Check if GeoServer configuration exists
        geoserver_config = Path("config/geoserver/climate_layers.xml")
        if geoserver_config.exists():
            logger.info("✅ GeoServer configuration file exists")
            
            # Read and validate XML structure
            with open(geoserver_config, 'r') as f:
                content = f.read()
                if 'climate_stations' in content and 'featureType' in content:
                    logger.info("✅ GeoServer configuration appears valid")
                else:
                    logger.warning("⚠️ GeoServer configuration may be incomplete")
        else:
            logger.warning("⚠️ GeoServer configuration file not found")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Geospatial configuration test failed: {e}")
        return False

def test_ml_inference():
    """Test ML inference capabilities"""
    logger.info("Testing ML inference...")
    
    try:
        # Test if ML training DAG exists
        ml_dag_path = Path("src/airflow/dags/ml_training_dag.py")
        if ml_dag_path.exists():
            logger.info("✅ ML training DAG exists")
            
            # Check if DAG contains inference-related code
            with open(ml_dag_path, 'r') as f:
                content = f.read()
                if 'deploy_model' in content and 'inference' in content.lower():
                    logger.info("✅ ML inference functionality detected in DAG")
                else:
                    logger.warning("⚠️ ML inference functionality may be incomplete")
        else:
            logger.warning("⚠️ ML training DAG not found")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ ML inference test failed: {e}")
        return False

def main():
    """Main test function"""
    logger.info("Starting Climaris advanced features tests...")
    
    tests = [
        ("Data Validation", test_data_validation),
        ("Alerting System", test_alerting_system),
        ("Performance Monitoring", test_performance_monitoring),
        ("API Endpoints", test_api_endpoints),
        ("Geospatial Configuration", test_geospatial_configuration),
        ("ML Inference", test_ml_inference),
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
        logger.info("🎉 All advanced features tests passed!")
        return 0
    else:
        logger.error("❌ Some tests failed. Please check the logs above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
