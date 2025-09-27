#!/usr/bin/env python3
"""
Database Setup Script

This script sets up the Climaris database with all necessary tables and schemas.
"""

import sys
import os
import logging
from pathlib import Path

# Add src to Python path
src_path = str(Path(__file__).parent.parent / "src")
sys.path.insert(0, src_path)

from data.database import DatabaseManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def setup_database():
    """Set up the Climaris database"""
    logger.info("🗄️  Setting up Climaris database...")
    
    try:
        db_manager = DatabaseManager()
        
        # Create schemas
        logger.info("Creating schemas...")
        schemas = [
            "CREATE SCHEMA IF NOT EXISTS bronze;",
            "CREATE SCHEMA IF NOT EXISTS silver;",
            "CREATE SCHEMA IF NOT EXISTS gold;",
            "CREATE SCHEMA IF NOT EXISTS ml;",
            "CREATE SCHEMA IF NOT EXISTS monitoring;",
            "CREATE SCHEMA IF NOT EXISTS auth;"
        ]
        
        for schema_sql in schemas:
            db_manager.execute_query(schema_sql)
        
        # Create climate stations table
        logger.info("Creating climate_stations table...")
        stations_sql = """
        CREATE TABLE IF NOT EXISTS bronze.climate_stations (
            station_id VARCHAR(50) PRIMARY KEY,
            station_name VARCHAR(200) NOT NULL,
            latitude FLOAT NOT NULL,
            longitude FLOAT NOT NULL,
            elevation FLOAT,
            country VARCHAR(100),
            climate_zone VARCHAR(50),
            station_type VARCHAR(50),
            status VARCHAR(20) DEFAULT 'active',
            installation_date TIMESTAMP,
            last_maintenance TIMESTAMP,
            metadata_json JSONB,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        db_manager.execute_query(stations_sql)
        
        # Create climate measurements table
        logger.info("Creating climate_measurements table...")
        measurements_sql = """
        CREATE TABLE IF NOT EXISTS bronze.climate_measurements (
            measurement_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            station_id VARCHAR(50) REFERENCES bronze.climate_stations(station_id),
            measurement_type VARCHAR(50) NOT NULL,
            value FLOAT NOT NULL,
            unit VARCHAR(20) NOT NULL,
            timestamp TIMESTAMP NOT NULL,
            latitude FLOAT,
            longitude FLOAT,
            elevation FLOAT,
            source_system VARCHAR(50),
            quality_score FLOAT,
            validation_status VARCHAR(20),
            raw_data JSONB,
            file_path VARCHAR(500),
            checksum VARCHAR(64),
            metadata_json JSONB,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        db_manager.execute_query(measurements_sql)
        
        # Create processed climate data table
        logger.info("Creating processed_climate_data table...")
        processed_sql = """
        CREATE TABLE IF NOT EXISTS silver.processed_climate_data (
            data_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            station_id VARCHAR(50) NOT NULL,
            measurement_type VARCHAR(50) NOT NULL,
            value FLOAT NOT NULL,
            unit VARCHAR(20) NOT NULL,
            timestamp TIMESTAMP NOT NULL,
            latitude FLOAT NOT NULL,
            longitude FLOAT NOT NULL,
            elevation FLOAT,
            quality_score FLOAT NOT NULL,
            validation_status VARCHAR(20) NOT NULL,
            processing_notes TEXT,
            source_measurement_id UUID,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        db_manager.execute_query(processed_sql)
        
        # Create climate risk indicators table
        logger.info("Creating climate_risk_indicators table...")
        risk_sql = """
        CREATE TABLE IF NOT EXISTS gold.climate_risk_indicators (
            indicator_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            location_id VARCHAR(50) NOT NULL,
            risk_type VARCHAR(100) NOT NULL,
            risk_score FLOAT NOT NULL,
            risk_category VARCHAR(20) NOT NULL,
            confidence_level FLOAT NOT NULL,
            calculation_date TIMESTAMP NOT NULL,
            latitude FLOAT NOT NULL,
            longitude FLOAT NOT NULL,
            elevation FLOAT,
            geometry TEXT,
            calculation_method VARCHAR(100),
            input_data_sources TEXT[],
            thresholds_used JSONB,
            metadata_json JSONB,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        db_manager.execute_query(risk_sql)
        
        # Create climate statistics table
        logger.info("Creating climate_statistics table...")
        stats_sql = """
        CREATE TABLE IF NOT EXISTS gold.climate_statistics (
            stat_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            location_id VARCHAR(50) NOT NULL,
            stat_type VARCHAR(50) NOT NULL,
            measurement_type VARCHAR(50) NOT NULL,
            time_period VARCHAR(20) NOT NULL,
            start_date TIMESTAMP NOT NULL,
            end_date TIMESTAMP NOT NULL,
            mean_value FLOAT,
            min_value FLOAT,
            max_value FLOAT,
            median_value FLOAT,
            std_deviation FLOAT,
            variance FLOAT,
            percentile_25 FLOAT,
            percentile_75 FLOAT,
            percentile_90 FLOAT,
            percentile_95 FLOAT,
            percentile_99 FLOAT,
            data_points_count INTEGER,
            latitude FLOAT NOT NULL,
            longitude FLOAT NOT NULL,
            elevation FLOAT,
            geometry TEXT,
            calculation_method VARCHAR(100),
            metadata_json JSONB,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        db_manager.execute_query(stats_sql)
        
        # Create ML models table
        logger.info("Creating ml_models table...")
        ml_models_sql = """
        CREATE TABLE IF NOT EXISTS ml.ml_models (
            model_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            model_name VARCHAR(100) NOT NULL,
            model_type VARCHAR(50) NOT NULL,
            model_version VARCHAR(20) NOT NULL,
            model_purpose VARCHAR(200),
            training_data_period VARCHAR(50),
            model_architecture JSONB,
            hyperparameters JSONB,
            performance_metrics JSONB,
            training_status VARCHAR(20) DEFAULT 'pending',
            model_path VARCHAR(500),
            model_size_mb FLOAT,
            created_by VARCHAR(100),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        db_manager.execute_query(ml_models_sql)
        
        # Create ML predictions table
        logger.info("Creating ml_predictions table...")
        ml_predictions_sql = """
        CREATE TABLE IF NOT EXISTS ml.ml_predictions (
            prediction_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            model_id UUID REFERENCES ml.ml_models(model_id),
            prediction_type VARCHAR(50) NOT NULL,
            input_data JSONB,
            prediction_value FLOAT,
            prediction_confidence FLOAT,
            prediction_interval_lower FLOAT,
            prediction_interval_upper FLOAT,
            location_id VARCHAR(50),
            latitude FLOAT,
            longitude FLOAT,
            prediction_date TIMESTAMP NOT NULL,
            target_date TIMESTAMP,
            actual_value FLOAT,
            prediction_error FLOAT,
            metadata_json JSONB,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        db_manager.execute_query(ml_predictions_sql)
        
        # Create users table
        logger.info("Creating users table...")
        users_sql = """
        CREATE TABLE IF NOT EXISTS auth.users (
            user_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            username VARCHAR(50) UNIQUE NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            role VARCHAR(20) NOT NULL,
            permissions TEXT[],
            is_active BOOLEAN DEFAULT TRUE,
            last_login TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        db_manager.execute_query(users_sql)
        
        # Create system alerts table
        logger.info("Creating system_alerts table...")
        alerts_sql = """
        CREATE TABLE IF NOT EXISTS monitoring.system_alerts (
            alert_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            alert_type VARCHAR(50) NOT NULL,
            severity VARCHAR(20) NOT NULL,
            title VARCHAR(200) NOT NULL,
            message TEXT NOT NULL,
            status VARCHAR(20) DEFAULT 'active',
            source_component VARCHAR(50),
            affected_system VARCHAR(50),
            location VARCHAR(100),
            threshold_value FLOAT,
            actual_value FLOAT,
            metadata_json JSONB,
            acknowledged_by VARCHAR(100),
            acknowledged_at TIMESTAMP,
            resolved_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        db_manager.execute_query(alerts_sql)
        
        # Create data ingestion logs table
        logger.info("Creating data_ingestion_logs table...")
        ingestion_logs_sql = """
        CREATE TABLE IF NOT EXISTS monitoring.data_ingestion_logs (
            log_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            ingestion_id VARCHAR(100) NOT NULL,
            source_system VARCHAR(50) NOT NULL,
            ingestion_type VARCHAR(50) NOT NULL,
            status VARCHAR(20) NOT NULL,
            records_processed INTEGER DEFAULT 0,
            records_successful INTEGER DEFAULT 0,
            records_failed INTEGER DEFAULT 0,
            start_time TIMESTAMP NOT NULL,
            end_time TIMESTAMP,
            duration_seconds FLOAT,
            error_message TEXT,
            file_path VARCHAR(500),
            file_size_bytes INTEGER,
            checksum VARCHAR(64),
            metadata_json JSONB,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        db_manager.execute_query(ingestion_logs_sql)
        
        # Create API access logs table
        logger.info("Creating api_access_logs table...")
        api_logs_sql = """
        CREATE TABLE IF NOT EXISTS monitoring.api_access_logs (
            log_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            user_id UUID REFERENCES auth.users(user_id),
            endpoint VARCHAR(200) NOT NULL,
            method VARCHAR(10) NOT NULL,
            status_code INTEGER NOT NULL,
            response_time_ms FLOAT,
            request_size_bytes INTEGER,
            response_size_bytes INTEGER,
            ip_address VARCHAR(45),
            user_agent VARCHAR(500),
            request_params JSONB,
            error_message TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        db_manager.execute_query(api_logs_sql)
        
        # Create temperature anomalies table
        logger.info("Creating temperature_anomalies table...")
        temp_anomalies_sql = """
        CREATE TABLE IF NOT EXISTS gold.temperature_anomalies (
            year INTEGER PRIMARY KEY,
            temperature_anomaly FLOAT NOT NULL,
            uncertainty FLOAT,
            source VARCHAR(100),
            dataset VARCHAR(100),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        db_manager.execute_query(temp_anomalies_sql)
        
        # Create climate indicators table
        logger.info("Creating climate_indicators table...")
        climate_indicators_sql = """
        CREATE TABLE IF NOT EXISTS gold.climate_indicators (
            indicator_name VARCHAR(100) PRIMARY KEY,
            indicator_value FLOAT NOT NULL,
            indicator_unit VARCHAR(50),
            description TEXT,
            trend VARCHAR(50),
            confidence VARCHAR(50),
            source VARCHAR(100),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        db_manager.execute_query(climate_indicators_sql)
        
        # Create satellite data table
        logger.info("Creating satellite_data table...")
        satellite_data_sql = """
        CREATE TABLE IF NOT EXISTS bronze.satellite_data (
            data_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            latitude FLOAT NOT NULL,
            longitude FLOAT NOT NULL,
            date DATE NOT NULL,
            data_type VARCHAR(50) NOT NULL,
            data_value FLOAT NOT NULL,
            source VARCHAR(100),
            satellite VARCHAR(50),
            raw_data JSONB,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        db_manager.execute_query(satellite_data_sql)
        
        # Create indexes
        logger.info("Creating indexes...")
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_station_location ON bronze.climate_stations(latitude, longitude);",
            "CREATE INDEX IF NOT EXISTS idx_station_country ON bronze.climate_stations(country);",
            "CREATE INDEX IF NOT EXISTS idx_station_status ON bronze.climate_stations(status);",
            "CREATE INDEX IF NOT EXISTS idx_measurement_station ON bronze.climate_measurements(station_id);",
            "CREATE INDEX IF NOT EXISTS idx_measurement_type ON bronze.climate_measurements(measurement_type);",
            "CREATE INDEX IF NOT EXISTS idx_measurement_timestamp ON bronze.climate_measurements(timestamp);",
            "CREATE INDEX IF NOT EXISTS idx_measurement_location ON bronze.climate_measurements(latitude, longitude);",
            "CREATE INDEX IF NOT EXISTS idx_measurement_quality ON bronze.climate_measurements(quality_score);",
            "CREATE INDEX IF NOT EXISTS idx_processed_station ON silver.processed_climate_data(station_id);",
            "CREATE INDEX IF NOT EXISTS idx_processed_type ON silver.processed_climate_data(measurement_type);",
            "CREATE INDEX IF NOT EXISTS idx_processed_timestamp ON silver.processed_climate_data(timestamp);",
            "CREATE INDEX IF NOT EXISTS idx_processed_location ON silver.processed_climate_data(latitude, longitude);",
            "CREATE INDEX IF NOT EXISTS idx_processed_quality ON silver.processed_climate_data(quality_score);",
            "CREATE INDEX IF NOT EXISTS idx_risk_location ON gold.climate_risk_indicators(location_id);",
            "CREATE INDEX IF NOT EXISTS idx_risk_type ON gold.climate_risk_indicators(risk_type);",
            "CREATE INDEX IF NOT EXISTS idx_risk_score ON gold.climate_risk_indicators(risk_score);",
            "CREATE INDEX IF NOT EXISTS idx_risk_category ON gold.climate_risk_indicators(risk_category);",
            "CREATE INDEX IF NOT EXISTS idx_risk_calculation_date ON gold.climate_risk_indicators(calculation_date);",
            "CREATE INDEX IF NOT EXISTS idx_risk_location_coords ON gold.climate_risk_indicators(latitude, longitude);",
            "CREATE INDEX IF NOT EXISTS idx_stat_location ON gold.climate_statistics(location_id);",
            "CREATE INDEX IF NOT EXISTS idx_stat_type ON gold.climate_statistics(stat_type);",
            "CREATE INDEX IF NOT EXISTS idx_stat_measurement_type ON gold.climate_statistics(measurement_type);",
            "CREATE INDEX IF NOT EXISTS idx_stat_time_period ON gold.climate_statistics(time_period);",
            "CREATE INDEX IF NOT EXISTS idx_stat_dates ON gold.climate_statistics(start_date, end_date);",
            "CREATE INDEX IF NOT EXISTS idx_model_name ON ml.ml_models(model_name);",
            "CREATE INDEX IF NOT EXISTS idx_model_type ON ml.ml_models(model_type);",
            "CREATE INDEX IF NOT EXISTS idx_model_version ON ml.ml_models(model_version);",
            "CREATE INDEX IF NOT EXISTS idx_model_status ON ml.ml_models(training_status);",
            "CREATE INDEX IF NOT EXISTS idx_prediction_model ON ml.ml_predictions(model_id);",
            "CREATE INDEX IF NOT EXISTS idx_prediction_type ON ml.ml_predictions(prediction_type);",
            "CREATE INDEX IF NOT EXISTS idx_prediction_date ON ml.ml_predictions(prediction_date);",
            "CREATE INDEX IF NOT EXISTS idx_prediction_location ON ml.ml_predictions(latitude, longitude);",
            "CREATE INDEX IF NOT EXISTS idx_user_username ON auth.users(username);",
            "CREATE INDEX IF NOT EXISTS idx_user_email ON auth.users(email);",
            "CREATE INDEX IF NOT EXISTS idx_user_role ON auth.users(role);",
            "CREATE INDEX IF NOT EXISTS idx_user_active ON auth.users(is_active);",
            "CREATE INDEX IF NOT EXISTS idx_alert_type ON monitoring.system_alerts(alert_type);",
            "CREATE INDEX IF NOT EXISTS idx_alert_severity ON monitoring.system_alerts(severity);",
            "CREATE INDEX IF NOT EXISTS idx_alert_status ON monitoring.system_alerts(status);",
            "CREATE INDEX IF NOT EXISTS idx_alert_created ON monitoring.system_alerts(created_at);",
            "CREATE INDEX IF NOT EXISTS idx_ingestion_source ON monitoring.data_ingestion_logs(source_system);",
            "CREATE INDEX IF NOT EXISTS idx_ingestion_status ON monitoring.data_ingestion_logs(status);",
            "CREATE INDEX IF NOT EXISTS idx_ingestion_start_time ON monitoring.data_ingestion_logs(start_time);",
            "CREATE INDEX IF NOT EXISTS idx_ingestion_type ON monitoring.data_ingestion_logs(ingestion_type);",
            "CREATE INDEX IF NOT EXISTS idx_api_user ON monitoring.api_access_logs(user_id);",
            "CREATE INDEX IF NOT EXISTS idx_api_endpoint ON monitoring.api_access_logs(endpoint);",
            "CREATE INDEX IF NOT EXISTS idx_api_status ON monitoring.api_access_logs(status_code);",
            "CREATE INDEX IF NOT EXISTS idx_api_created ON monitoring.api_access_logs(created_at);",
            "CREATE INDEX IF NOT EXISTS idx_satellite_location ON bronze.satellite_data(latitude, longitude);",
            "CREATE INDEX IF NOT EXISTS idx_satellite_date ON bronze.satellite_data(date);",
            "CREATE INDEX IF NOT EXISTS idx_satellite_type ON bronze.satellite_data(data_type);"
        ]
        
        for index_sql in indexes:
            try:
                db_manager.execute_query(index_sql)
            except Exception as e:
                logger.warning(f"Error creating index: {e}")
        
        # Grant permissions
        logger.info("Setting up permissions...")
        permissions = [
            "GRANT USAGE ON SCHEMA bronze TO climaris;",
            "GRANT USAGE ON SCHEMA silver TO climaris;",
            "GRANT USAGE ON SCHEMA gold TO climaris;",
            "GRANT USAGE ON SCHEMA ml TO climaris;",
            "GRANT USAGE ON SCHEMA monitoring TO climaris;",
            "GRANT USAGE ON SCHEMA auth TO climaris;",
            "GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA bronze TO climaris;",
            "GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA silver TO climaris;",
            "GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA gold TO climaris;",
            "GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA ml TO climaris;",
            "GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA monitoring TO climaris;",
            "GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA auth TO climaris;",
            "GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA bronze TO climaris;",
            "GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA silver TO climaris;",
            "GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA gold TO climaris;",
            "GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA ml TO climaris;",
            "GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA monitoring TO climaris;",
            "GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA auth TO climaris;"
        ]
        
        for permission_sql in permissions:
            try:
                db_manager.execute_query(permission_sql)
            except Exception as e:
                logger.warning(f"Error setting permissions: {e}")
        
        logger.info("✅ Database setup completed successfully!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Database setup failed: {e}")
        return False

def main():
    """Main function"""
    logger.info("🚀 Starting Climaris Database Setup...")
    logger.info("=" * 50)
    
    if setup_database():
        logger.info("🎉 Database setup completed successfully!")
        logger.info("🗄️  All tables, schemas, and indexes created!")
        logger.info("🌍 Ready to ingest real climate data!")
        return 0
    else:
        logger.error("❌ Database setup failed!")
        return 1

if __name__ == "__main__":
    sys.exit(main())

