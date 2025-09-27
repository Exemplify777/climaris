"""
Real Data Ingestion Pipeline

This module provides a comprehensive data ingestion pipeline that integrates
real climate data from multiple sources including NOAA, OpenWeatherMap, and NASA.
"""

import logging
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
import time
import json
from pathlib import Path
import sys

# Add src to Python path
src_path = str(Path(__file__).parent.parent)
sys.path.insert(0, src_path)

from data_sources.noaa_integration import NOAAIntegration
from data_sources.openweather_integration import OpenWeatherIntegration
from data_sources.nasa_integration import NASAIntegration
from data.database import DatabaseManager
from validation.data_validator import ClimateDataValidator

logger = logging.getLogger(__name__)

class RealDataPipeline:
    """Real data ingestion pipeline"""
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize real data pipeline
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or self._get_default_config()
        self.db_manager = DatabaseManager()
        self.validator = ClimateDataValidator()
        
        # Initialize data sources
        self.noaa = NOAAIntegration(api_key=self.config.get('noaa_api_key'))
        self.openweather = OpenWeatherIntegration(api_key=self.config.get('openweather_api_key'))
        self.nasa = NASAIntegration(api_key=self.config.get('nasa_api_key'))
        
        logger.info("Real Data Pipeline initialized")
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration"""
        return {
            'noaa_api_key': None,  # NOAA doesn't require API key for most endpoints
            'openweather_api_key': 'demo_key',  # Replace with real API key
            'nasa_api_key': 'demo_key',  # Replace with real API key
            'ingestion_batch_size': 100,
            'rate_limit_delay': 0.1,  # seconds between requests
            'max_retries': 3,
            'data_quality_threshold': 0.8
        }
    
    def ingest_weather_stations(self, states: List[str] = None) -> Dict[str, Any]:
        """
        Ingest weather stations from NOAA
        
        Args:
            states: List of US state codes to ingest
            
        Returns:
            Ingestion results
        """
        try:
            logger.info("Starting weather stations ingestion...")
            
            if states is None:
                states = ['CA', 'NY', 'TX', 'FL', 'WA', 'OR', 'CO', 'AZ']
            
            all_stations = []
            
            for state in states:
                logger.info(f"Ingesting stations for state: {state}")
                stations = self.noaa.get_weather_stations(state=state)
                all_stations.extend(stations)
                time.sleep(self.config['rate_limit_delay'])
            
            # Validate and clean data
            validated_stations = []
            for station in all_stations:
                if self.validator.validate_station_data(station):
                    validated_stations.append(station)
            
            # Store in database
            stored_count = 0
            for station in validated_stations:
                try:
                    self._store_station(station)
                    stored_count += 1
                except Exception as e:
                    logger.error(f"Error storing station {station.get('station_id')}: {e}")
            
            result = {
                'total_stations': len(all_stations),
                'validated_stations': len(validated_stations),
                'stored_stations': stored_count,
                'states_processed': states,
                'timestamp': datetime.now().isoformat()
            }
            
            logger.info(f"Weather stations ingestion completed: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Error ingesting weather stations: {e}")
            return {'error': str(e)}
    
    def ingest_current_weather(self, station_ids: List[str] = None) -> Dict[str, Any]:
        """
        Ingest current weather data from multiple sources
        
        Args:
            station_ids: List of station IDs to ingest
            
        Returns:
            Ingestion results
        """
        try:
            logger.info("Starting current weather ingestion...")
            
            if station_ids is None:
                # Get some sample station IDs
                station_ids = ['KORD', 'KJFK', 'KLAX', 'KDFW', 'KSEA']
            
            all_measurements = []
            
            # Ingest from NOAA
            for station_id in station_ids:
                try:
                    weather_data = self.noaa.get_current_weather(station_id)
                    if weather_data:
                        measurements = self._convert_weather_to_measurements(weather_data)
                        all_measurements.extend(measurements)
                    time.sleep(self.config['rate_limit_delay'])
                except Exception as e:
                    logger.error(f"Error getting weather for station {station_id}: {e}")
            
            # Ingest from OpenWeatherMap (sample cities)
            sample_cities = [
                (40.7128, -74.0060),  # New York
                (34.0522, -118.2437),  # Los Angeles
                (41.8781, -87.6298),  # Chicago
                (29.7604, -95.3698),  # Houston
                (33.4484, -112.0740)   # Phoenix
            ]
            
            for lat, lon in sample_cities:
                try:
                    weather_data = self.openweather.get_current_weather(lat, lon)
                    if weather_data:
                        measurements = self._convert_openweather_to_measurements(weather_data)
                        all_measurements.extend(measurements)
                    time.sleep(self.config['rate_limit_delay'])
                except Exception as e:
                    logger.error(f"Error getting weather for {lat}, {lon}: {e}")
            
            # Validate and store data
            validated_measurements = []
            for measurement in all_measurements:
                if self.validator.validate_measurement_data(measurement):
                    validated_measurements.append(measurement)
            
            stored_count = 0
            for measurement in validated_measurements:
                try:
                    self._store_measurement(measurement)
                    stored_count += 1
                except Exception as e:
                    logger.error(f"Error storing measurement: {e}")
            
            result = {
                'total_measurements': len(all_measurements),
                'validated_measurements': len(validated_measurements),
                'stored_measurements': stored_count,
                'sources': ['NOAA', 'OpenWeatherMap'],
                'timestamp': datetime.now().isoformat()
            }
            
            logger.info(f"Current weather ingestion completed: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Error ingesting current weather: {e}")
            return {'error': str(e)}
    
    def ingest_historical_data(self, station_ids: List[str] = None, days: int = 30) -> Dict[str, Any]:
        """
        Ingest historical weather data
        
        Args:
            station_ids: List of station IDs to ingest
            days: Number of days to ingest
            
        Returns:
            Ingestion results
        """
        try:
            logger.info(f"Starting historical data ingestion for {days} days...")
            
            if station_ids is None:
                station_ids = ['KORD', 'KJFK', 'KLAX']
            
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            all_measurements = []
            
            # Ingest from NOAA
            for station_id in station_ids:
                try:
                    historical_data = self.noaa.get_historical_data(
                        station_id,
                        start_date.strftime('%Y-%m-%d'),
                        end_date.strftime('%Y-%m-%d')
                    )
                    
                    for weather_data in historical_data:
                        measurements = self._convert_weather_to_measurements(weather_data)
                        all_measurements.extend(measurements)
                    
                    time.sleep(self.config['rate_limit_delay'])
                except Exception as e:
                    logger.error(f"Error getting historical data for station {station_id}: {e}")
            
            # Ingest from OpenWeatherMap
            sample_cities = [
                (40.7128, -74.0060),  # New York
                (34.0522, -118.2437),  # Los Angeles
            ]
            
            for lat, lon in sample_cities:
                try:
                    historical_data = self.openweather.get_historical_weather(
                        lat, lon,
                        start_date.strftime('%Y-%m-%d'),
                        end_date.strftime('%Y-%m-%d')
                    )
                    
                    for weather_data in historical_data:
                        measurements = self._convert_openweather_to_measurements(weather_data)
                        all_measurements.extend(measurements)
                    
                    time.sleep(self.config['rate_limit_delay'])
                except Exception as e:
                    logger.error(f"Error getting historical data for {lat}, {lon}: {e}")
            
            # Validate and store data
            validated_measurements = []
            for measurement in all_measurements:
                if self.validator.validate_measurement_data(measurement):
                    validated_measurements.append(measurement)
            
            stored_count = 0
            for measurement in validated_measurements:
                try:
                    self._store_measurement(measurement)
                    stored_count += 1
                except Exception as e:
                    logger.error(f"Error storing measurement: {e}")
            
            result = {
                'total_measurements': len(all_measurements),
                'validated_measurements': len(validated_measurements),
                'stored_measurements': stored_count,
                'days_ingested': days,
                'sources': ['NOAA', 'OpenWeatherMap'],
                'timestamp': datetime.now().isoformat()
            }
            
            logger.info(f"Historical data ingestion completed: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Error ingesting historical data: {e}")
            return {'error': str(e)}
    
    def ingest_climate_indicators(self) -> Dict[str, Any]:
        """
        Ingest climate change indicators from NASA
        
        Returns:
            Ingestion results
        """
        try:
            logger.info("Starting climate indicators ingestion...")
            
            # Get climate change indicators
            indicators = self.nasa.get_climate_change_indicators()
            
            # Get temperature anomaly data
            temperature_data = self.nasa.get_global_temperature_anomaly(2000, 2023)
            
            # Store climate indicators
            stored_indicators = 0
            for indicator_name, indicator_data in indicators.items():
                try:
                    self._store_climate_indicator(indicator_name, indicator_data)
                    stored_indicators += 1
                except Exception as e:
                    logger.error(f"Error storing climate indicator {indicator_name}: {e}")
            
            # Store temperature anomaly data
            stored_temperature = 0
            for temp_record in temperature_data:
                try:
                    self._store_temperature_anomaly(temp_record)
                    stored_temperature += 1
                except Exception as e:
                    logger.error(f"Error storing temperature anomaly: {e}")
            
            result = {
                'climate_indicators_stored': stored_indicators,
                'temperature_records_stored': stored_temperature,
                'source': 'NASA',
                'timestamp': datetime.now().isoformat()
            }
            
            logger.info(f"Climate indicators ingestion completed: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Error ingesting climate indicators: {e}")
            return {'error': str(e)}
    
    def ingest_satellite_data(self, locations: List[Tuple[float, float]] = None) -> Dict[str, Any]:
        """
        Ingest satellite data from NASA
        
        Args:
            locations: List of (lat, lon) tuples
            
        Returns:
            Ingestion results
        """
        try:
            logger.info("Starting satellite data ingestion...")
            
            if locations is None:
                locations = [
                    (40.7128, -74.0060),  # New York
                    (34.0522, -118.2437),  # Los Angeles
                    (41.8781, -87.6298),  # Chicago
                ]
            
            end_date = datetime.now()
            start_date = end_date - timedelta(days=7)
            
            all_satellite_data = []
            
            for lat, lon in locations:
                try:
                    # Get satellite weather data
                    weather_data = self.nasa.get_satellite_weather_data(
                        lat, lon,
                        start_date.strftime('%Y-%m-%d'),
                        end_date.strftime('%Y-%m-%d')
                    )
                    all_satellite_data.extend(weather_data)
                    
                    # Get Earth observations
                    observations = self.nasa.get_earth_observations(
                        lat, lon,
                        start_date.strftime('%Y-%m-%d'),
                        end_date.strftime('%Y-%m-%d')
                    )
                    all_satellite_data.extend(observations)
                    
                    time.sleep(self.config['rate_limit_delay'])
                except Exception as e:
                    logger.error(f"Error getting satellite data for {lat}, {lon}: {e}")
            
            # Store satellite data
            stored_count = 0
            for data_record in all_satellite_data:
                try:
                    self._store_satellite_data(data_record)
                    stored_count += 1
                except Exception as e:
                    logger.error(f"Error storing satellite data: {e}")
            
            result = {
                'total_records': len(all_satellite_data),
                'stored_records': stored_count,
                'locations_processed': len(locations),
                'source': 'NASA',
                'timestamp': datetime.now().isoformat()
            }
            
            logger.info(f"Satellite data ingestion completed: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Error ingesting satellite data: {e}")
            return {'error': str(e)}
    
    def _convert_weather_to_measurements(self, weather_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Convert weather data to measurement format"""
        measurements = []
        
        if weather_data.get('temperature') is not None:
            measurements.append({
                'station_id': weather_data.get('station_id', 'unknown'),
                'measurement_type': 'temperature',
                'value': weather_data['temperature'],
                'unit': 'celsius',
                'timestamp': weather_data.get('timestamp'),
                'latitude': weather_data.get('latitude'),
                'longitude': weather_data.get('longitude'),
                'source_system': 'noaa',
                'quality_score': 0.9,
                'validation_status': 'valid',
                'raw_data': weather_data.get('raw_data', {})
            })
        
        if weather_data.get('humidity') is not None:
            measurements.append({
                'station_id': weather_data.get('station_id', 'unknown'),
                'measurement_type': 'humidity',
                'value': weather_data['humidity'],
                'unit': 'percent',
                'timestamp': weather_data.get('timestamp'),
                'latitude': weather_data.get('latitude'),
                'longitude': weather_data.get('longitude'),
                'source_system': 'noaa',
                'quality_score': 0.9,
                'validation_status': 'valid',
                'raw_data': weather_data.get('raw_data', {})
            })
        
        if weather_data.get('pressure') is not None:
            measurements.append({
                'station_id': weather_data.get('station_id', 'unknown'),
                'measurement_type': 'pressure',
                'value': weather_data['pressure'],
                'unit': 'hpa',
                'timestamp': weather_data.get('timestamp'),
                'latitude': weather_data.get('latitude'),
                'longitude': weather_data.get('longitude'),
                'source_system': 'noaa',
                'quality_score': 0.9,
                'validation_status': 'valid',
                'raw_data': weather_data.get('raw_data', {})
            })
        
        return measurements
    
    def _convert_openweather_to_measurements(self, weather_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Convert OpenWeatherMap data to measurement format"""
        measurements = []
        
        if weather_data.get('temperature') is not None:
            measurements.append({
                'station_id': f"OWM_{weather_data.get('city_name', 'unknown')}",
                'measurement_type': 'temperature',
                'value': weather_data['temperature'],
                'unit': 'celsius',
                'timestamp': weather_data.get('timestamp'),
                'latitude': weather_data.get('latitude'),
                'longitude': weather_data.get('longitude'),
                'source_system': 'openweathermap',
                'quality_score': 0.85,
                'validation_status': 'valid',
                'raw_data': weather_data.get('raw_data', {})
            })
        
        if weather_data.get('humidity') is not None:
            measurements.append({
                'station_id': f"OWM_{weather_data.get('city_name', 'unknown')}",
                'measurement_type': 'humidity',
                'value': weather_data['humidity'],
                'unit': 'percent',
                'timestamp': weather_data.get('timestamp'),
                'latitude': weather_data.get('latitude'),
                'longitude': weather_data.get('longitude'),
                'source_system': 'openweathermap',
                'quality_score': 0.85,
                'validation_status': 'valid',
                'raw_data': weather_data.get('raw_data', {})
            })
        
        if weather_data.get('pressure') is not None:
            measurements.append({
                'station_id': f"OWM_{weather_data.get('city_name', 'unknown')}",
                'measurement_type': 'pressure',
                'value': weather_data['pressure'],
                'unit': 'hpa',
                'timestamp': weather_data.get('timestamp'),
                'latitude': weather_data.get('latitude'),
                'longitude': weather_data.get('longitude'),
                'source_system': 'openweathermap',
                'quality_score': 0.85,
                'validation_status': 'valid',
                'raw_data': weather_data.get('raw_data', {})
            })
        
        return measurements
    
    def _store_station(self, station: Dict[str, Any]) -> bool:
        """Store station data in database"""
        try:
            query = """
            INSERT INTO bronze.climate_stations (
                station_id, station_name, latitude, longitude, elevation,
                country, climate_zone, station_type, status, metadata_json
            ) VALUES (
                :station_id, :station_name, :latitude, :longitude, :elevation,
                :country, :climate_zone, :station_type, :status, :metadata_json
            ) ON CONFLICT (station_id) DO UPDATE SET
                station_name = EXCLUDED.station_name,
                latitude = EXCLUDED.latitude,
                longitude = EXCLUDED.longitude,
                elevation = EXCLUDED.elevation,
                country = EXCLUDED.country,
                climate_zone = EXCLUDED.climate_zone,
                station_type = EXCLUDED.station_type,
                status = EXCLUDED.status,
                metadata_json = EXCLUDED.metadata_json,
                updated_at = CURRENT_TIMESTAMP
            """
            
            self.db_manager.execute_query(query, params=station)
            return True
            
        except Exception as e:
            logger.error(f"Error storing station: {e}")
            return False
    
    def _store_measurement(self, measurement: Dict[str, Any]) -> bool:
        """Store measurement data in database"""
        try:
            query = """
            INSERT INTO bronze.climate_measurements (
                station_id, measurement_type, value, unit, timestamp,
                latitude, longitude, source_system, quality_score,
                validation_status, raw_data
            ) VALUES (
                :station_id, :measurement_type, :value, :unit, :timestamp,
                :latitude, :longitude, :source_system, :quality_score,
                :validation_status, :raw_data
            )
            """
            
            self.db_manager.execute_query(query, params=measurement)
            return True
            
        except Exception as e:
            logger.error(f"Error storing measurement: {e}")
            return False
    
    def _store_climate_indicator(self, indicator_name: str, indicator_data: Dict[str, Any]) -> bool:
        """Store climate indicator data"""
        try:
            # Store in a climate indicators table
            query = """
            INSERT INTO gold.climate_indicators (
                indicator_name, indicator_value, indicator_unit,
                description, trend, confidence, source, created_at
            ) VALUES (
                :indicator_name, :indicator_value, :indicator_unit,
                :description, :trend, :confidence, :source, :created_at
            ) ON CONFLICT (indicator_name) DO UPDATE SET
                indicator_value = EXCLUDED.indicator_value,
                indicator_unit = EXCLUDED.indicator_unit,
                description = EXCLUDED.description,
                trend = EXCLUDED.trend,
                confidence = EXCLUDED.confidence,
                source = EXCLUDED.source,
                updated_at = CURRENT_TIMESTAMP
            """
            
            params = {
                'indicator_name': indicator_name,
                'indicator_value': indicator_data.get('value'),
                'indicator_unit': indicator_data.get('unit'),
                'description': indicator_data.get('description'),
                'trend': indicator_data.get('trend'),
                'confidence': indicator_data.get('confidence'),
                'source': 'NASA',
                'created_at': datetime.now()
            }
            
            self.db_manager.execute_query(query, params=params)
            return True
            
        except Exception as e:
            logger.error(f"Error storing climate indicator: {e}")
            return False
    
    def _store_temperature_anomaly(self, temp_record: Dict[str, Any]) -> bool:
        """Store temperature anomaly data"""
        try:
            query = """
            INSERT INTO gold.temperature_anomalies (
                year, temperature_anomaly, uncertainty, source, dataset
            ) VALUES (
                :year, :temperature_anomaly, :uncertainty, :source, :dataset
            ) ON CONFLICT (year) DO UPDATE SET
                temperature_anomaly = EXCLUDED.temperature_anomaly,
                uncertainty = EXCLUDED.uncertainty,
                source = EXCLUDED.source,
                dataset = EXCLUDED.dataset,
                updated_at = CURRENT_TIMESTAMP
            """
            
            self.db_manager.execute_query(query, params=temp_record)
            return True
            
        except Exception as e:
            logger.error(f"Error storing temperature anomaly: {e}")
            return False
    
    def _store_satellite_data(self, data_record: Dict[str, Any]) -> bool:
        """Store satellite data"""
        try:
            query = """
            INSERT INTO bronze.satellite_data (
                latitude, longitude, date, data_type, data_value,
                source, satellite, raw_data
            ) VALUES (
                :latitude, :longitude, :date, :data_type, :data_value,
                :source, :satellite, :raw_data
            )
            """
            
            # Extract data type and value
            data_type = None
            data_value = None
            
            if 'ndvi' in data_record:
                data_type = 'ndvi'
                data_value = data_record['ndvi']
            elif 'lst' in data_record:
                data_type = 'land_surface_temperature'
                data_value = data_record['lst']
            elif 'temperature_2m' in data_record:
                data_type = 'temperature_2m'
                data_value = data_record['temperature_2m']
            
            if data_type and data_value is not None:
                params = {
                    'latitude': data_record.get('latitude'),
                    'longitude': data_record.get('longitude'),
                    'date': data_record.get('date'),
                    'data_type': data_type,
                    'data_value': data_value,
                    'source': data_record.get('source', 'NASA'),
                    'satellite': data_record.get('satellite', 'MODIS'),
                    'raw_data': json.dumps(data_record.get('raw_data', {}))
                }
                
                self.db_manager.execute_query(query, params=params)
            
            return True
            
        except Exception as e:
            logger.error(f"Error storing satellite data: {e}")
            return False
