"""
NOAA Climate Data Integration

This module provides integration with NOAA (National Oceanic and Atmospheric Administration)
climate data sources including weather stations, historical data, and real-time observations.
"""

import logging
import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
import time
import json
from pathlib import Path

logger = logging.getLogger(__name__)

class NOAAIntegration:
    """NOAA climate data integration"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize NOAA integration
        
        Args:
            api_key: NOAA API key (optional for some endpoints)
        """
        self.api_key = api_key
        self.base_url = "https://www.ncei.noaa.gov/api"
        self.weather_url = "https://api.weather.gov"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Climaris Climate Platform (contact@climaris.com)'
        })
        
        logger.info("NOAA Integration initialized")
    
    def get_weather_stations(self, state: str = None, country: str = "US") -> List[Dict[str, Any]]:
        """
        Get weather stations from NOAA
        
        Args:
            state: US state code (e.g., 'CA', 'NY')
            country: Country code (default: 'US')
            
        Returns:
            List of weather station data
        """
        try:
            # Get stations from NOAA
            url = f"{self.weather_url}/stations"
            
            params = {}
            if state:
                params['state'] = state
            
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            stations = []
            
            for feature in data.get('features', []):
                properties = feature.get('properties', {})
                geometry = feature.get('geometry', {})
                
                if geometry and geometry.get('type') == 'Point':
                    coordinates = geometry.get('coordinates', [])
                    if len(coordinates) >= 2:
                        station = {
                            'station_id': properties.get('stationIdentifier'),
                            'station_name': properties.get('name'),
                            'latitude': coordinates[1],
                            'longitude': coordinates[0],
                            'elevation': properties.get('elevation', {}).get('value'),
                            'country': country,
                            'state': properties.get('state'),
                            'timezone': properties.get('timeZone'),
                            'station_type': 'weather_station',
                            'status': 'active' if properties.get('status') == 'ACTIVE' else 'inactive'
                        }
                        stations.append(station)
            
            logger.info(f"Retrieved {len(stations)} weather stations")
            return stations
            
        except Exception as e:
            logger.error(f"Error getting weather stations: {e}")
            return []
    
    def get_current_weather(self, station_id: str) -> Optional[Dict[str, Any]]:
        """
        Get current weather observations for a station
        
        Args:
            station_id: Weather station identifier
            
        Returns:
            Current weather data
        """
        try:
            url = f"{self.weather_url}/stations/{station_id}/observations/current"
            
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            properties = data.get('properties', {})
            
            if not properties:
                return None
            
            # Extract weather data
            weather_data = {
                'station_id': station_id,
                'timestamp': properties.get('timestamp'),
                'temperature': self._extract_temperature(properties),
                'humidity': self._extract_humidity(properties),
                'pressure': self._extract_pressure(properties),
                'wind_speed': self._extract_wind_speed(properties),
                'wind_direction': self._extract_wind_direction(properties),
                'visibility': self._extract_visibility(properties),
                'cloud_cover': self._extract_cloud_cover(properties),
                'raw_data': properties
            }
            
            logger.info(f"Retrieved current weather for station {station_id}")
            return weather_data
            
        except Exception as e:
            logger.error(f"Error getting current weather for station {station_id}: {e}")
            return None
    
    def get_historical_data(self, station_id: str, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """
        Get historical weather data for a station
        
        Args:
            station_id: Weather station identifier
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            
        Returns:
            List of historical weather data
        """
        try:
            # Convert dates to datetime objects
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            end_dt = datetime.strptime(end_date, '%Y-%m-%d')
            
            # Get data for each day
            historical_data = []
            current_date = start_dt
            
            while current_date <= end_dt:
                date_str = current_date.strftime('%Y-%m-%d')
                
                url = f"{self.weather_url}/stations/{station_id}/observations"
                params = {
                    'start': f"{date_str}T00:00:00Z",
                    'end': f"{date_str}T23:59:59Z"
                }
                
                response = self.session.get(url, params=params, timeout=30)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    for feature in data.get('features', []):
                        properties = feature.get('properties', {})
                        
                        weather_data = {
                            'station_id': station_id,
                            'timestamp': properties.get('timestamp'),
                            'temperature': self._extract_temperature(properties),
                            'humidity': self._extract_humidity(properties),
                            'pressure': self._extract_pressure(properties),
                            'wind_speed': self._extract_wind_speed(properties),
                            'wind_direction': self._extract_wind_direction(properties),
                            'visibility': self._extract_visibility(properties),
                            'cloud_cover': self._extract_cloud_cover(properties),
                            'raw_data': properties
                        }
                        
                        historical_data.append(weather_data)
                
                current_date += timedelta(days=1)
                time.sleep(0.1)  # Rate limiting
            
            logger.info(f"Retrieved {len(historical_data)} historical records for station {station_id}")
            return historical_data
            
        except Exception as e:
            logger.error(f"Error getting historical data for station {station_id}: {e}")
            return []
    
    def get_climate_data(self, dataset: str = "daily-summaries", 
                        start_date: str = None, end_date: str = None,
                        location: str = None) -> List[Dict[str, Any]]:
        """
        Get climate data from NOAA NCEI
        
        Args:
            dataset: Dataset name (daily-summaries, hourly, etc.)
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            location: Location filter (lat,lon or state)
            
        Returns:
            List of climate data records
        """
        try:
            url = f"{self.base_url}/{dataset}"
            
            params = {
                'datasetid': 'GHCND',  # Global Historical Climatology Network Daily
                'startdate': start_date or (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'),
                'enddate': end_date or datetime.now().strftime('%Y-%m-%d'),
                'limit': 1000
            }
            
            if location:
                if ',' in location:
                    # Latitude, longitude
                    lat, lon = location.split(',')
                    params['locationid'] = f"FIPS:{lat},{lon}"
                else:
                    # State code
                    params['locationid'] = f"FIPS:{location}"
            
            response = self.session.get(url, params=params, timeout=60)
            response.raise_for_status()
            
            data = response.json()
            climate_data = []
            
            for record in data.get('results', []):
                climate_record = {
                    'station_id': record.get('station'),
                    'date': record.get('date'),
                    'datatype': record.get('datatype'),
                    'value': record.get('value'),
                    'attributes': record.get('attributes'),
                    'raw_data': record
                }
                climate_data.append(climate_record)
            
            logger.info(f"Retrieved {len(climate_data)} climate records")
            return climate_data
            
        except Exception as e:
            logger.error(f"Error getting climate data: {e}")
            return []
    
    def _extract_temperature(self, properties: Dict[str, Any]) -> Optional[float]:
        """Extract temperature from weather properties"""
        temp_data = properties.get('temperature', {})
        if temp_data and temp_data.get('value') is not None:
            # Convert from Celsius to Celsius (already in Celsius)
            return float(temp_data['value'])
        return None
    
    def _extract_humidity(self, properties: Dict[str, Any]) -> Optional[float]:
        """Extract humidity from weather properties"""
        humidity_data = properties.get('relativeHumidity', {})
        if humidity_data and humidity_data.get('value') is not None:
            return float(humidity_data['value'])
        return None
    
    def _extract_pressure(self, properties: Dict[str, Any]) -> Optional[float]:
        """Extract atmospheric pressure from weather properties"""
        pressure_data = properties.get('barometricPressure', {})
        if pressure_data and pressure_data.get('value') is not None:
            # Convert from Pascal to hPa
            return float(pressure_data['value']) / 100
        return None
    
    def _extract_wind_speed(self, properties: Dict[str, Any]) -> Optional[float]:
        """Extract wind speed from weather properties"""
        wind_data = properties.get('windSpeed', {})
        if wind_data and wind_data.get('value') is not None:
            return float(wind_data['value'])
        return None
    
    def _extract_wind_direction(self, properties: Dict[str, Any]) -> Optional[float]:
        """Extract wind direction from weather properties"""
        wind_data = properties.get('windDirection', {})
        if wind_data and wind_data.get('value') is not None:
            return float(wind_data['value'])
        return None
    
    def _extract_visibility(self, properties: Dict[str, Any]) -> Optional[float]:
        """Extract visibility from weather properties"""
        visibility_data = properties.get('visibility', {})
        if visibility_data and visibility_data.get('value') is not None:
            return float(visibility_data['value'])
        return None
    
    def _extract_cloud_cover(self, properties: Dict[str, Any]) -> Optional[float]:
        """Extract cloud cover from weather properties"""
        cloud_data = properties.get('skyCondition', {})
        if cloud_data and cloud_data.get('value') is not None:
            return float(cloud_data['value'])
        return None
    
    def get_station_metadata(self, station_id: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed metadata for a weather station
        
        Args:
            station_id: Weather station identifier
            
        Returns:
            Station metadata
        """
        try:
            url = f"{self.weather_url}/stations/{station_id}"
            
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            properties = data.get('properties', {})
            geometry = data.get('geometry', {})
            
            if not properties:
                return None
            
            metadata = {
                'station_id': station_id,
                'station_name': properties.get('name'),
                'latitude': geometry.get('coordinates', [None, None])[1],
                'longitude': geometry.get('coordinates', [None, None])[0],
                'elevation': properties.get('elevation', {}).get('value'),
                'timezone': properties.get('timeZone'),
                'state': properties.get('state'),
                'county': properties.get('county'),
                'fire_weather_zone': properties.get('fireWeatherZone'),
                'status': properties.get('status'),
                'raw_data': data
            }
            
            logger.info(f"Retrieved metadata for station {station_id}")
            return metadata
            
        except Exception as e:
            logger.error(f"Error getting station metadata for {station_id}: {e}")
            return None

