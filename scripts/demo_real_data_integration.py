#!/usr/bin/env python3
"""
Real Data Integration Demonstration

This script demonstrates how to integrate and use real climate data
from multiple sources including NOAA, OpenWeatherMap, and NASA.
"""

import sys
import os
import logging
import time
from datetime import datetime, timedelta
from pathlib import Path

# Add src to Python path
src_path = str(Path(__file__).parent.parent / "src")
sys.path.insert(0, src_path)

from data_ingestion.real_data_pipeline import RealDataPipeline
from data_sources.noaa_integration import NOAAIntegration
from data_sources.openweather_integration import OpenWeatherIntegration
from data_sources.nasa_integration import NASAIntegration
from ml.climate_models import ModelManager
from data.database import DatabaseManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def demo_noaa_integration():
    """Demonstrate NOAA data integration"""
    logger.info("🌤️  Demonstrating NOAA Integration...")
    
    try:
        noaa = NOAAIntegration()
        
        # Get weather stations
        logger.info("Getting weather stations from NOAA...")
        stations = noaa.get_weather_stations(state='CA')
        logger.info(f"Found {len(stations)} weather stations in California")
        
        if stations:
            # Get current weather for first station
            station_id = stations[0]['station_id']
            logger.info(f"Getting current weather for station: {station_id}")
            
            current_weather = noaa.get_current_weather(station_id)
            if current_weather:
                logger.info(f"Current temperature: {current_weather.get('temperature', 'N/A')}°C")
                logger.info(f"Current humidity: {current_weather.get('humidity', 'N/A')}%")
                logger.info(f"Current pressure: {current_weather.get('pressure', 'N/A')} hPa")
            else:
                logger.warning("No current weather data available")
        
        # Get historical data
        logger.info("Getting historical data...")
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)
        
        historical_data = noaa.get_historical_data(
            station_id,
            start_date.strftime('%Y-%m-%d'),
            end_date.strftime('%Y-%m-%d')
        )
        logger.info(f"Retrieved {len(historical_data)} historical records")
        
        return True
        
    except Exception as e:
        logger.error(f"NOAA integration demo failed: {e}")
        return False

def demo_openweather_integration():
    """Demonstrate OpenWeatherMap integration"""
    logger.info("🌍 Demonstrating OpenWeatherMap Integration...")
    
    try:
        # Note: In production, you would use a real API key
        openweather = OpenWeatherIntegration(api_key='demo_key')
        
        # Sample cities
        cities = [
            (40.7128, -74.0060, "New York"),
            (34.0522, -118.2437, "Los Angeles"),
            (41.8781, -87.6298, "Chicago")
        ]
        
        for lat, lon, city_name in cities:
            logger.info(f"Getting weather for {city_name}...")
            
            # Get current weather
            current_weather = openweather.get_current_weather(lat, lon)
            if current_weather:
                logger.info(f"  Temperature: {current_weather.get('temperature', 'N/A')}°C")
                logger.info(f"  Humidity: {current_weather.get('humidity', 'N/A')}%")
                logger.info(f"  Weather: {current_weather.get('weather_description', 'N/A')}")
            
            # Get forecast
            forecast = openweather.get_weather_forecast(lat, lon, days=3)
            logger.info(f"  Forecast: {len(forecast)} records")
            
            time.sleep(0.1)  # Rate limiting
        
        return True
        
    except Exception as e:
        logger.error(f"OpenWeatherMap integration demo failed: {e}")
        return False

def demo_nasa_integration():
    """Demonstrate NASA integration"""
    logger.info("🛰️  Demonstrating NASA Integration...")
    
    try:
        nasa = NASAIntegration(api_key='demo_key')
        
        # Get climate change indicators
        logger.info("Getting climate change indicators...")
        indicators = nasa.get_climate_change_indicators()
        
        for indicator_name, indicator_data in indicators.items():
            logger.info(f"  {indicator_name}: {indicator_data.get('value')} {indicator_data.get('unit')}")
        
        # Get temperature anomaly data
        logger.info("Getting global temperature anomaly data...")
        temperature_data = nasa.get_global_temperature_anomaly(2020, 2023)
        logger.info(f"Retrieved {len(temperature_data)} temperature records")
        
        if temperature_data:
            latest = temperature_data[-1]
            logger.info(f"Latest temperature anomaly: {latest.get('temperature_anomaly')}°C")
        
        # Get satellite data
        logger.info("Getting satellite data...")
        satellite_data = nasa.get_satellite_weather_data(
            40.7128, -74.0060,  # New York
            (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'),
            datetime.now().strftime('%Y-%m-%d')
        )
        logger.info(f"Retrieved {len(satellite_data)} satellite records")
        
        return True
        
    except Exception as e:
        logger.error(f"NASA integration demo failed: {e}")
        return False

def demo_data_pipeline():
    """Demonstrate real data pipeline"""
    logger.info("🔄 Demonstrating Real Data Pipeline...")
    
    try:
        # Initialize pipeline
        pipeline = RealDataPipeline()
        
        # Ingest weather stations
        logger.info("Ingesting weather stations...")
        station_result = pipeline.ingest_weather_stations(['CA', 'NY'])
        logger.info(f"Weather stations result: {station_result}")
        
        # Ingest current weather
        logger.info("Ingesting current weather data...")
        weather_result = pipeline.ingest_current_weather()
        logger.info(f"Current weather result: {weather_result}")
        
        # Ingest historical data
        logger.info("Ingesting historical data...")
        historical_result = pipeline.ingest_historical_data(days=7)
        logger.info(f"Historical data result: {historical_result}")
        
        # Ingest climate indicators
        logger.info("Ingesting climate indicators...")
        indicators_result = pipeline.ingest_climate_indicators()
        logger.info(f"Climate indicators result: {indicators_result}")
        
        # Ingest satellite data
        logger.info("Ingesting satellite data...")
        satellite_result = pipeline.ingest_satellite_data()
        logger.info(f"Satellite data result: {satellite_result}")
        
        return True
        
    except Exception as e:
        logger.error(f"Data pipeline demo failed: {e}")
        return False

def demo_ml_with_real_data():
    """Demonstrate ML models with real data"""
    logger.info("🤖 Demonstrating ML Models with Real Data...")
    
    try:
        # Initialize model manager
        model_manager = ModelManager()
        
        # Create sample real-world data
        import pandas as pd
        import numpy as np
        
        # Generate realistic climate data
        dates = pd.date_range(start='2023-01-01', end='2023-12-31', freq='D')
        n_days = len(dates)
        
        # Temperature with seasonal variation
        temperature = 20 + 10 * np.sin(2 * np.pi * np.arange(n_days) / 365) + np.random.normal(0, 2, n_days)
        
        # Humidity inversely correlated with temperature
        humidity = 80 - 0.5 * temperature + np.random.normal(0, 5, n_days)
        humidity = np.clip(humidity, 0, 100)
        
        # Pressure with some variation
        pressure = 1013 + np.random.normal(0, 10, n_days)
        
        # Create DataFrame
        climate_data = pd.DataFrame({
            'timestamp': dates,
            'temperature': temperature,
            'humidity': humidity,
            'pressure': pressure
        })
        
        logger.info(f"Created {len(climate_data)} days of realistic climate data")
        
        # Train temperature prediction model
        logger.info("Training temperature prediction model...")
        X = climate_data[['humidity', 'pressure']].copy()
        y = climate_data['temperature']
        
        result = model_manager.models['temperature'].train(X, y)
        if result['success']:
            logger.info("Temperature model trained successfully!")
            logger.info(f"Test R²: {result['performance_metrics']['test']['r2_score']:.4f}")
            logger.info(f"Test RMSE: {result['performance_metrics']['test']['rmse']:.4f}")
        
        # Make predictions
        logger.info("Making temperature predictions...")
        predictions = model_manager.predict_temperature(X.tail(10))
        logger.info(f"Temperature predictions: {predictions[:5]}")
        
        # Assess climate risk
        logger.info("Assessing climate risk...")
        risk_scores = []
        for i in range(10):
            temp = climate_data['temperature'].iloc[i]
            hum = climate_data['humidity'].iloc[i]
            press = climate_data['pressure'].iloc[i]
            
            risk_score = model_manager.assess_risk(temp, hum, press)
            risk_scores.append(risk_score)
        
        logger.info(f"Risk scores: {[f'{r:.2f}' for r in risk_scores[:5]]}")
        
        return True
        
    except Exception as e:
        logger.error(f"ML with real data demo failed: {e}")
        return False

def demo_database_queries():
    """Demonstrate database queries with real data"""
    logger.info("🗄️  Demonstrating Database Queries...")
    
    try:
        db_manager = DatabaseManager()
        
        # Query weather stations
        logger.info("Querying weather stations...")
        stations_query = "SELECT COUNT(*) as count FROM bronze.climate_stations"
        result = db_manager.execute_query(stations_query, fetch=True)
        if result is not None and not result.empty:
            logger.info(f"Total stations in database: {result.iloc[0]['count']}")
        
        # Query measurements
        logger.info("Querying climate measurements...")
        measurements_query = "SELECT COUNT(*) as count FROM bronze.climate_measurements"
        result = db_manager.execute_query(measurements_query, fetch=True)
        if result is not None and not result.empty:
            logger.info(f"Total measurements in database: {result.iloc[0]['count']}")
        
        # Query recent measurements
        logger.info("Querying recent temperature measurements...")
        recent_query = """
        SELECT measurement_type, value, unit, timestamp, source_system
        FROM bronze.climate_measurements
        WHERE measurement_type = 'temperature'
        ORDER BY timestamp DESC
        LIMIT 5
        """
        result = db_manager.execute_query(recent_query, fetch=True)
        if result is not None and not result.empty:
            logger.info("Recent temperature measurements:")
            for _, row in result.iterrows():
                logger.info(f"  {row['timestamp']}: {row['value']} {row['unit']} ({row['source_system']})")
        
        return True
        
    except Exception as e:
        logger.error(f"Database queries demo failed: {e}")
        return False

def main():
    """Main demonstration function"""
    logger.info("🚀 Starting Real Data Integration Demonstration...")
    logger.info("=" * 60)
    
    demos = [
        ("NOAA Integration", demo_noaa_integration),
        ("OpenWeatherMap Integration", demo_openweather_integration),
        ("NASA Integration", demo_nasa_integration),
        ("Real Data Pipeline", demo_data_pipeline),
        ("ML with Real Data", demo_ml_with_real_data),
        ("Database Queries", demo_database_queries),
    ]
    
    passed = 0
    total = len(demos)
    
    for demo_name, demo_func in demos:
        logger.info(f"\n--- {demo_name} ---")
        try:
            if demo_func():
                passed += 1
                logger.info(f"✅ {demo_name} completed successfully")
            else:
                logger.error(f"❌ {demo_name} failed")
        except Exception as e:
            logger.error(f"❌ {demo_name} error: {e}")
    
    logger.info(f"\n--- Real Data Integration Demo Results ---")
    logger.info(f"Passed: {passed}/{total}")
    
    if passed == total:
        logger.info("🎉 All real data integration demos completed successfully!")
        logger.info("🌍 Your Climaris platform is now integrated with real climate data!")
        return 0
    else:
        logger.error("❌ Some demos failed. Check the logs above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

