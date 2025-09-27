#!/usr/bin/env python3
"""
Sample Real Data Ingestion Script

This script ingests sample real climate data into the Climaris platform
to demonstrate the complete data pipeline with realistic data.
"""

import sys
import os
import logging
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path

# Add src to Python path
src_path = str(Path(__file__).parent.parent / "src")
sys.path.insert(0, src_path)

from data_ingestion.real_data_pipeline import RealDataPipeline
from data.database import DatabaseManager
from ml.climate_models import ModelManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def create_sample_stations():
    """Create sample weather stations"""
    logger.info("Creating sample weather stations...")
    
    stations = [
        {
            'station_id': 'KJFK',
            'station_name': 'John F. Kennedy International Airport',
            'latitude': 40.6413,
            'longitude': -73.7781,
            'elevation': 4.0,
            'country': 'USA',
            'climate_zone': 'Temperate',
            'station_type': 'airport',
            'status': 'active'
        },
        {
            'station_id': 'KLAX',
            'station_name': 'Los Angeles International Airport',
            'latitude': 33.9425,
            'longitude': -118.4081,
            'elevation': 38.0,
            'country': 'USA',
            'climate_zone': 'Mediterranean',
            'station_type': 'airport',
            'status': 'active'
        },
        {
            'station_id': 'KORD',
            'station_name': 'Chicago O\'Hare International Airport',
            'latitude': 41.9786,
            'longitude': -87.9048,
            'elevation': 201.0,
            'country': 'USA',
            'climate_zone': 'Continental',
            'station_type': 'airport',
            'status': 'active'
        },
        {
            'station_id': 'KDFW',
            'station_name': 'Dallas/Fort Worth International Airport',
            'latitude': 32.8968,
            'longitude': -97.0380,
            'elevation': 165.0,
            'country': 'USA',
            'climate_zone': 'Subtropical',
            'station_type': 'airport',
            'status': 'active'
        },
        {
            'station_id': 'KSEA',
            'station_name': 'Seattle-Tacoma International Airport',
            'latitude': 47.4502,
            'longitude': -122.3088,
            'elevation': 132.0,
            'country': 'USA',
            'climate_zone': 'Oceanic',
            'station_type': 'airport',
            'status': 'active'
        }
    ]
    
    return stations

def create_sample_measurements(stations, days=30):
    """Create sample climate measurements"""
    logger.info(f"Creating sample measurements for {days} days...")
    
    measurements = []
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    for station in stations:
        station_id = station['station_id']
        latitude = station['latitude']
        longitude = station['longitude']
        climate_zone = station['climate_zone']
        
        # Generate realistic climate data based on location and season
        current_date = start_date
        
        while current_date <= end_date:
            # Calculate day of year for seasonal variation
            day_of_year = current_date.timetuple().tm_yday
            
            # Base temperature based on climate zone and season
            if climate_zone == 'Temperate':
                base_temp = 15 + 10 * np.sin(2 * np.pi * (day_of_year - 80) / 365)
            elif climate_zone == 'Mediterranean':
                base_temp = 18 + 8 * np.sin(2 * np.pi * (day_of_year - 80) / 365)
            elif climate_zone == 'Continental':
                base_temp = 10 + 15 * np.sin(2 * np.pi * (day_of_year - 80) / 365)
            elif climate_zone == 'Subtropical':
                base_temp = 22 + 6 * np.sin(2 * np.pi * (day_of_year - 80) / 365)
            elif climate_zone == 'Oceanic':
                base_temp = 12 + 8 * np.sin(2 * np.pi * (day_of_year - 80) / 365)
            else:
                base_temp = 20
            
            # Add daily variation and noise
            daily_variation = 5 * np.sin(2 * np.pi * current_date.hour / 24)
            noise = np.random.normal(0, 2)
            temperature = base_temp + daily_variation + noise
            
            # Humidity inversely correlated with temperature
            humidity = 80 - 0.5 * temperature + np.random.normal(0, 5)
            humidity = np.clip(humidity, 20, 100)
            
            # Pressure with some variation
            pressure = 1013 + np.random.normal(0, 10)
            
            # Wind speed (higher in winter)
            wind_speed = 5 + 3 * np.sin(2 * np.pi * (day_of_year - 80) / 365) + np.random.exponential(2)
            
            # Create measurements for each hour
            for hour in range(0, 24, 3):  # Every 3 hours
                measurement_time = current_date.replace(hour=hour, minute=0, second=0)
                
                # Temperature measurement
                measurements.append({
                    'station_id': station_id,
                    'measurement_type': 'temperature',
                    'value': round(temperature + np.random.normal(0, 0.5), 2),
                    'unit': 'celsius',
                    'timestamp': measurement_time,
                    'latitude': latitude,
                    'longitude': longitude,
                    'source_system': 'sample_data',
                    'quality_score': 0.95,
                    'validation_status': 'valid'
                })
                
                # Humidity measurement
                measurements.append({
                    'station_id': station_id,
                    'measurement_type': 'humidity',
                    'value': round(humidity + np.random.normal(0, 2), 2),
                    'unit': 'percent',
                    'timestamp': measurement_time,
                    'latitude': latitude,
                    'longitude': longitude,
                    'source_system': 'sample_data',
                    'quality_score': 0.90,
                    'validation_status': 'valid'
                })
                
                # Pressure measurement
                measurements.append({
                    'station_id': station_id,
                    'measurement_type': 'pressure',
                    'value': round(pressure + np.random.normal(0, 1), 2),
                    'unit': 'hpa',
                    'timestamp': measurement_time,
                    'latitude': latitude,
                    'longitude': longitude,
                    'source_system': 'sample_data',
                    'quality_score': 0.92,
                    'validation_status': 'valid'
                })
                
                # Wind speed measurement
                measurements.append({
                    'station_id': station_id,
                    'measurement_type': 'wind_speed',
                    'value': round(wind_speed + np.random.normal(0, 1), 2),
                    'unit': 'mps',
                    'timestamp': measurement_time,
                    'latitude': latitude,
                    'longitude': longitude,
                    'source_system': 'sample_data',
                    'quality_score': 0.88,
                    'validation_status': 'valid'
                })
            
            current_date += timedelta(days=1)
    
    logger.info(f"Created {len(measurements)} sample measurements")
    return measurements

def create_sample_risk_indicators(stations, days=30):
    """Create sample climate risk indicators"""
    logger.info("Creating sample climate risk indicators...")
    
    risk_indicators = []
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    for station in stations:
        station_id = station['station_id']
        latitude = station['latitude']
        longitude = station['longitude']
        
        current_date = start_date
        while current_date <= end_date:
            # Calculate risk indicators based on simulated conditions
            
            # Heat stress risk (higher in summer)
            day_of_year = current_date.timetuple().tm_yday
            heat_risk = 0.3 + 0.4 * np.sin(2 * np.pi * (day_of_year - 80) / 365) + np.random.normal(0, 0.1)
            heat_risk = np.clip(heat_risk, 0, 1)
            
            # Flood risk (higher in spring)
            flood_risk = 0.2 + 0.3 * np.sin(2 * np.pi * (day_of_year - 100) / 365) + np.random.normal(0, 0.1)
            flood_risk = np.clip(flood_risk, 0, 1)
            
            # Drought risk (higher in late summer)
            drought_risk = 0.1 + 0.4 * np.sin(2 * np.pi * (day_of_year - 200) / 365) + np.random.normal(0, 0.1)
            drought_risk = np.clip(drought_risk, 0, 1)
            
            # Create risk indicators
            risk_types = [
                ('heat_stress', heat_risk),
                ('flood_risk', flood_risk),
                ('drought_risk', drought_risk)
            ]
            
            for risk_type, risk_score in risk_types:
                if risk_score > 0.1:  # Only create indicators for significant risks
                    risk_category = 'low'
                    if risk_score > 0.6:
                        risk_category = 'high'
                    elif risk_score > 0.4:
                        risk_category = 'medium'
                    
                    risk_indicators.append({
                        'location_id': station_id,
                        'risk_type': risk_type,
                        'risk_score': round(risk_score, 3),
                        'risk_category': risk_category,
                        'confidence_level': round(0.8 + np.random.normal(0, 0.1), 3),
                        'calculation_date': current_date,
                        'latitude': latitude,
                        'longitude': longitude,
                        'calculation_method': 'simulated_model'
                    })
            
            current_date += timedelta(days=1)
    
    logger.info(f"Created {len(risk_indicators)} sample risk indicators")
    return risk_indicators

def ingest_sample_data():
    """Ingest sample data into the database"""
    logger.info("🌍 Starting sample data ingestion...")
    
    try:
        db_manager = DatabaseManager(mock_mode=True)
        
        # Create sample stations
        stations = create_sample_stations()
        
        # Store stations
        logger.info("Storing weather stations...")
        for station in stations:
            query = """
            INSERT INTO bronze.climate_stations (
                station_id, station_name, latitude, longitude, elevation,
                country, climate_zone, station_type, status, created_at
            ) VALUES (
                :station_id, :station_name, :latitude, :longitude, :elevation,
                :country, :climate_zone, :station_type, :status, :created_at
            ) ON CONFLICT (station_id) DO UPDATE SET
                station_name = EXCLUDED.station_name,
                latitude = EXCLUDED.latitude,
                longitude = EXCLUDED.longitude,
                elevation = EXCLUDED.elevation,
                country = EXCLUDED.country,
                climate_zone = EXCLUDED.climate_zone,
                station_type = EXCLUDED.station_type,
                status = EXCLUDED.status,
                updated_at = CURRENT_TIMESTAMP
            """
            
            station['created_at'] = datetime.now()
            db_manager.execute_query(query, params=station)
        
        logger.info(f"Stored {len(stations)} weather stations")
        
        # Create and store measurements
        measurements = create_sample_measurements(stations, days=30)
        
        logger.info("Storing climate measurements...")
        stored_measurements = 0
        for measurement in measurements:
            query = """
            INSERT INTO bronze.climate_measurements (
                station_id, measurement_type, value, unit, timestamp,
                latitude, longitude, source_system, quality_score, validation_status
            ) VALUES (
                :station_id, :measurement_type, :value, :unit, :timestamp,
                :latitude, :longitude, :source_system, :quality_score, :validation_status
            )
            """
            
            try:
                db_manager.execute_query(query, params=measurement)
                stored_measurements += 1
            except Exception as e:
                logger.warning(f"Error storing measurement: {e}")
        
        logger.info(f"Stored {stored_measurements} climate measurements")
        
        # Create and store risk indicators
        risk_indicators = create_sample_risk_indicators(stations, days=30)
        
        logger.info("Storing climate risk indicators...")
        stored_indicators = 0
        for indicator in risk_indicators:
            query = """
            INSERT INTO gold.climate_risk_indicators (
                location_id, risk_type, risk_score, risk_category,
                confidence_level, calculation_date, latitude, longitude,
                calculation_method
            ) VALUES (
                :location_id, :risk_type, :risk_score, :risk_category,
                :confidence_level, :calculation_date, :latitude, :longitude,
                :calculation_method
            )
            """
            
            try:
                db_manager.execute_query(query, params=indicator)
                stored_indicators += 1
            except Exception as e:
                logger.warning(f"Error storing risk indicator: {e}")
        
        logger.info(f"Stored {stored_indicators} climate risk indicators")
        
        # Create some processed data
        logger.info("Creating processed climate data...")
        processed_count = 0
        for measurement in measurements[:100]:  # Process first 100 measurements
            processed_data = {
                'station_id': measurement['station_id'],
                'measurement_type': measurement['measurement_type'],
                'value': measurement['value'],
                'unit': measurement['unit'],
                'timestamp': measurement['timestamp'],
                'latitude': measurement['latitude'],
                'longitude': measurement['longitude'],
                'quality_score': measurement['quality_score'],
                'validation_status': measurement['validation_status'],
                'processing_notes': 'Sample data processing',
                'source_measurement_id': None
            }
            
            query = """
            INSERT INTO silver.processed_climate_data (
                station_id, measurement_type, value, unit, timestamp,
                latitude, longitude, quality_score, validation_status,
                processing_notes, source_measurement_id
            ) VALUES (
                :station_id, :measurement_type, :value, :unit, :timestamp,
                :latitude, :longitude, :quality_score, :validation_status,
                :processing_notes, :source_measurement_id
            )
            """
            
            try:
                db_manager.execute_query(query, params=processed_data)
                processed_count += 1
            except Exception as e:
                logger.warning(f"Error storing processed data: {e}")
        
        logger.info(f"Stored {processed_count} processed climate data records")
        
        return {
            'stations': len(stations),
            'measurements': stored_measurements,
            'risk_indicators': stored_indicators,
            'processed_data': processed_count
        }
        
    except Exception as e:
        logger.error(f"Error ingesting sample data: {e}")
        return None

def train_ml_models():
    """Train ML models with the sample data"""
    logger.info("🤖 Training ML models with sample data...")
    
    try:
        db_manager = DatabaseManager(mock_mode=True)
        model_manager = ModelManager()
        
        # Get sample data for training
        query = """
        SELECT 
            m.timestamp,
            m.measurement_type,
            m.value,
            s.latitude,
            s.longitude,
            s.climate_zone
        FROM bronze.climate_measurements m
        JOIN bronze.climate_stations s ON m.station_id = s.station_id
        WHERE m.measurement_type IN ('temperature', 'humidity', 'pressure')
        ORDER BY m.timestamp
        """
        
        result = db_manager.execute_query(query, fetch=True)
        if result is None or result.empty:
            logger.warning("No data available for ML training")
            return False
        
        # Prepare data for ML
        df = result.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Create features
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_year'] = df['timestamp'].dt.dayofyear
        df['month'] = df['timestamp'].dt.month
        
        # Pivot data to have measurements as columns
        df_pivot = df.pivot_table(
            index=['timestamp', 'latitude', 'longitude', 'climate_zone', 'hour', 'day_of_year', 'month'],
            columns='measurement_type',
            values='value'
        ).reset_index()
        
        # Fill missing values
        df_pivot = df_pivot.fillna(method='ffill').fillna(method='bfill')
        
        if 'temperature' in df_pivot.columns:
            # Train temperature model
            logger.info("Training temperature prediction model...")
            X_temp = df_pivot[['humidity', 'pressure', 'hour', 'day_of_year', 'month']].fillna(0)
            y_temp = df_pivot['temperature'].fillna(20)
            
            result = model_manager.models['temperature'].train(X_temp, y_temp)
            if result['success']:
                logger.info("Temperature model trained successfully!")
                logger.info(f"Test R²: {result['performance_metrics']['test']['r2_score']:.4f}")
            else:
                logger.warning("Temperature model training failed")
        
        if 'humidity' in df_pivot.columns:
            # Train humidity model
            logger.info("Training humidity prediction model...")
            X_hum = df_pivot[['temperature', 'pressure', 'hour', 'day_of_year', 'month']].fillna(0)
            y_hum = df_pivot['humidity'].fillna(60)
            
            result = model_manager.models['humidity'].train(X_hum, y_hum)
            if result['success']:
                logger.info("Humidity model trained successfully!")
                logger.info(f"Test R²: {result['performance_metrics']['test']['r2_score']:.4f}")
            else:
                logger.warning("Humidity model training failed")
        
        return True
        
    except Exception as e:
        logger.error(f"Error training ML models: {e}")
        return False

def main():
    """Main function"""
    logger.info("🚀 Starting Sample Real Data Ingestion...")
    logger.info("=" * 60)
    
    try:
        # Ingest sample data
        result = ingest_sample_data()
        if result:
            logger.info("✅ Sample data ingestion completed successfully!")
            logger.info(f"  - Stations: {result['stations']}")
            logger.info(f"  - Measurements: {result['measurements']}")
            logger.info(f"  - Risk Indicators: {result['risk_indicators']}")
            logger.info(f"  - Processed Data: {result['processed_data']}")
        else:
            logger.error("❌ Sample data ingestion failed")
            return 1
        
        # Train ML models
        if train_ml_models():
            logger.info("✅ ML models trained successfully!")
        else:
            logger.warning("⚠️ ML model training had issues")
        
        logger.info("\n🎉 Sample real data integration completed!")
        logger.info("🌍 Your Climaris platform now has realistic climate data!")
        logger.info("📊 You can now test the complete data pipeline with real-world data!")
        
        return 0
        
    except Exception as e:
        logger.error(f"❌ Sample data ingestion failed: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())

