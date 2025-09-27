-- Climaris Database Initialization Script
-- This script sets up the initial database structure for the Medallion Architecture

-- Create schemas for Medallion Architecture layers
CREATE SCHEMA IF NOT EXISTS bronze;
CREATE SCHEMA IF NOT EXISTS silver;
CREATE SCHEMA IF NOT EXISTS gold;

-- Create schemas for supporting components
CREATE SCHEMA IF NOT EXISTS airflow;
CREATE SCHEMA IF NOT EXISTS mlflow;
CREATE SCHEMA IF NOT EXISTS monitoring;

-- Enable PostGIS extension
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_topology;

-- Create Bronze Layer Tables (Raw Data Landing Zone)
CREATE TABLE IF NOT EXISTS bronze.climate_data (
    id SERIAL PRIMARY KEY,
    source_system VARCHAR(50) NOT NULL,
    ingestion_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    raw_data JSONB NOT NULL,
    file_path VARCHAR(500),
    checksum VARCHAR(64),
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS bronze.satellite_data (
    id SERIAL PRIMARY KEY,
    satellite_name VARCHAR(100) NOT NULL,
    sensor_type VARCHAR(50),
    acquisition_time TIMESTAMP,
    raw_data JSONB NOT NULL,
    file_path VARCHAR(500),
    checksum VARCHAR(64),
    metadata JSONB,
    ingestion_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS bronze.ground_station_data (
    id SERIAL PRIMARY KEY,
    station_id VARCHAR(50) NOT NULL,
    station_name VARCHAR(100),
    measurement_time TIMESTAMP,
    raw_data JSONB NOT NULL,
    file_path VARCHAR(500),
    checksum VARCHAR(64),
    metadata JSONB,
    ingestion_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create Silver Layer Tables (Validated and Cleansed Data)
CREATE TABLE IF NOT EXISTS silver.climate_measurements (
    measurement_id SERIAL PRIMARY KEY,
    location_id VARCHAR(50),
    measurement_type VARCHAR(50) NOT NULL,
    value DECIMAL(10,4),
    unit VARCHAR(20),
    timestamp TIMESTAMP NOT NULL,
    latitude DECIMAL(10,6),
    longitude DECIMAL(10,6),
    elevation DECIMAL(8,2),
    source_system VARCHAR(50),
    quality_score DECIMAL(3,2),
    validation_status VARCHAR(20) DEFAULT 'validated',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS silver.spatial_data (
    spatial_id SERIAL PRIMARY KEY,
    location_id VARCHAR(50),
    geometry GEOMETRY(GEOMETRY, 4326),
    properties JSONB,
    source_system VARCHAR(50),
    quality_score DECIMAL(3,2),
    validation_status VARCHAR(20) DEFAULT 'validated',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create Gold Layer Tables (Analytics Ready)
CREATE TABLE IF NOT EXISTS gold.climate_risk_indicators (
    indicator_id SERIAL PRIMARY KEY,
    location_id VARCHAR(50),
    risk_type VARCHAR(50) NOT NULL,
    risk_score DECIMAL(5,2),
    risk_category VARCHAR(20),
    confidence_level DECIMAL(3,2),
    calculation_date DATE,
    geometry GEOMETRY(GEOMETRY, 4326),
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS gold.climate_statistics (
    stat_id SERIAL PRIMARY KEY,
    location_id VARCHAR(50),
    stat_type VARCHAR(50) NOT NULL,
    time_period VARCHAR(20),
    start_date DATE,
    end_date DATE,
    mean_value DECIMAL(10,4),
    min_value DECIMAL(10,4),
    max_value DECIMAL(10,4),
    std_deviation DECIMAL(10,4),
    geometry GEOMETRY(GEOMETRY, 4326),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS gold.ml_features (
    feature_id SERIAL PRIMARY KEY,
    location_id VARCHAR(50),
    feature_name VARCHAR(100) NOT NULL,
    feature_value DECIMAL(15,6),
    feature_type VARCHAR(50),
    calculation_date DATE,
    geometry GEOMETRY(GEOMETRY, 4326),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create Indexes for Performance
CREATE INDEX IF NOT EXISTS idx_bronze_climate_data_source ON bronze.climate_data(source_system);
CREATE INDEX IF NOT EXISTS idx_bronze_climate_data_timestamp ON bronze.climate_data(ingestion_timestamp);
CREATE INDEX IF NOT EXISTS idx_bronze_climate_data_checksum ON bronze.climate_data(checksum);

CREATE INDEX IF NOT EXISTS idx_silver_measurements_location ON silver.climate_measurements(location_id);
CREATE INDEX IF NOT EXISTS idx_silver_measurements_timestamp ON silver.climate_measurements(timestamp);
CREATE INDEX IF NOT EXISTS idx_silver_measurements_type ON silver.climate_measurements(measurement_type);
CREATE INDEX IF NOT EXISTS idx_silver_measurements_geometry ON silver.climate_measurements USING GIST (ST_SetSRID(ST_MakePoint(longitude, latitude), 4326));

CREATE INDEX IF NOT EXISTS idx_silver_spatial_geometry ON silver.spatial_data USING GIST (geometry);
CREATE INDEX IF NOT EXISTS idx_silver_spatial_location ON silver.spatial_data(location_id);

CREATE INDEX IF NOT EXISTS idx_gold_risk_location ON gold.climate_risk_indicators(location_id);
CREATE INDEX IF NOT EXISTS idx_gold_risk_type ON gold.climate_risk_indicators(risk_type);
CREATE INDEX IF NOT EXISTS idx_gold_risk_date ON gold.climate_risk_indicators(calculation_date);
CREATE INDEX IF NOT EXISTS idx_gold_risk_geometry ON gold.climate_risk_indicators USING GIST (geometry);

CREATE INDEX IF NOT EXISTS idx_gold_stats_location ON gold.climate_statistics(location_id);
CREATE INDEX IF NOT EXISTS idx_gold_stats_type ON gold.climate_statistics(stat_type);
CREATE INDEX IF NOT EXISTS idx_gold_stats_geometry ON gold.climate_statistics USING GIST (geometry);

CREATE INDEX IF NOT EXISTS idx_gold_features_location ON gold.ml_features(location_id);
CREATE INDEX IF NOT EXISTS idx_gold_features_name ON gold.ml_features(feature_name);
CREATE INDEX IF NOT EXISTS idx_gold_features_geometry ON gold.ml_features USING GIST (geometry);

-- Create Metadata Tables
CREATE TABLE IF NOT EXISTS monitoring.data_lineage (
    lineage_id SERIAL PRIMARY KEY,
    source_table VARCHAR(100),
    target_table VARCHAR(100),
    transformation_type VARCHAR(50),
    transformation_sql TEXT,
    execution_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20),
    records_processed INTEGER,
    metadata JSONB
);

CREATE TABLE IF NOT EXISTS monitoring.data_quality (
    quality_id SERIAL PRIMARY KEY,
    table_name VARCHAR(100),
    column_name VARCHAR(100),
    quality_check VARCHAR(100),
    check_result BOOLEAN,
    error_message TEXT,
    execution_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB
);

-- Create Views for Common Queries
CREATE OR REPLACE VIEW gold.climate_risk_summary AS
SELECT 
    location_id,
    risk_type,
    AVG(risk_score) as avg_risk_score,
    MAX(risk_score) as max_risk_score,
    COUNT(*) as risk_assessments,
    MAX(calculation_date) as latest_assessment
FROM gold.climate_risk_indicators
GROUP BY location_id, risk_type;

-- Grant Permissions
GRANT USAGE ON SCHEMA bronze, silver, gold, airflow, mlflow, monitoring TO climaris;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA bronze, silver, gold, airflow, mlflow, monitoring TO climaris;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA bronze, silver, gold, airflow, mlflow, monitoring TO climaris;

-- Insert Sample Data for Testing
INSERT INTO bronze.climate_data (source_system, raw_data, file_path, checksum) VALUES
('test_satellite', '{"temperature": 25.5, "humidity": 60, "pressure": 1013.25}', '/data/satellite/test1.json', 'abc123'),
('test_ground_station', '{"temperature": 24.8, "humidity": 58, "pressure": 1012.80}', '/data/ground/test1.json', 'def456');

-- Log initialization completion
INSERT INTO monitoring.data_lineage (source_table, target_table, transformation_type, status, records_processed) VALUES
('init', 'bronze.climate_data', 'schema_creation', 'completed', 0),
('init', 'silver.climate_measurements', 'schema_creation', 'completed', 0),
('init', 'gold.climate_risk_indicators', 'schema_creation', 'completed', 0);
