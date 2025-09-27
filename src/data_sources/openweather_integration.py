"""
OpenWeatherMap Integration

This module provides integration with OpenWeatherMap API for real-time
weather data, forecasts, and historical climate data.
"""

import logging
import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
import time
import json

logger = logging.getLogger(__name__)

class OpenWeatherIntegration:
    """OpenWeatherMap API integration"""
    
    def __init__(self, api_key: str):
        """
        Initialize OpenWeatherMap integration
        
        Args:
            api_key: OpenWeatherMap API key
        """
        self.api_key = api_key
        self.base_url = "https://api.openweathermap.org/data/2.5"
        self.historical_url = "https://history.openweathermap.org/data/2.5"
        self.session = requests.Session()
        
        logger.info("OpenWeatherMap Integration initialized")
    
    def get_current_weather(self, lat: float, lon: float, units: str = "metric") -> Optional[Dict[str, Any]]:
        """
        Get current weather data for coordinates
        
        Args:
            lat: Latitude
            lon: Longitude
            units: Temperature units (metric, imperial, kelvin)
            
        Returns:
            Current weather data
        """
        try:
            url = f"{self.base_url}/weather"
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.api_key,
                'units': units
            }
            
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            weather_data = {
                'latitude': lat,
                'longitude': lon,
                'timestamp': datetime.now().isoformat(),
                'temperature': data.get('main', {}).get('temp'),
                'feels_like': data.get('main', {}).get('feels_like'),
                'humidity': data.get('main', {}).get('humidity'),
                'pressure': data.get('main', {}).get('pressure'),
                'visibility': data.get('visibility'),
                'wind_speed': data.get('wind', {}).get('speed'),
                'wind_direction': data.get('wind', {}).get('deg'),
                'cloud_cover': data.get('clouds', {}).get('all'),
                'weather_description': data.get('weather', [{}])[0].get('description'),
                'weather_main': data.get('weather', [{}])[0].get('main'),
                'weather_icon': data.get('weather', [{}])[0].get('icon'),
                'sunrise': data.get('sys', {}).get('sunrise'),
                'sunset': data.get('sys', {}).get('sunset'),
                'country': data.get('sys', {}).get('country'),
                'city_name': data.get('name'),
                'raw_data': data
            }
            
            logger.info(f"Retrieved current weather for {lat}, {lon}")
            return weather_data
            
        except Exception as e:
            logger.error(f"Error getting current weather: {e}")
            return None
    
    def get_weather_forecast(self, lat: float, lon: float, days: int = 5, units: str = "metric") -> List[Dict[str, Any]]:
        """
        Get weather forecast for coordinates
        
        Args:
            lat: Latitude
            lon: Longitude
            days: Number of forecast days (1-5)
            units: Temperature units (metric, imperial, kelvin)
            
        Returns:
            List of forecast data
        """
        try:
            url = f"{self.base_url}/forecast"
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.api_key,
                'units': units
            }
            
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            forecasts = []
            
            for item in data.get('list', []):
                forecast = {
                    'latitude': lat,
                    'longitude': lon,
                    'timestamp': datetime.fromtimestamp(item.get('dt')).isoformat(),
                    'temperature': item.get('main', {}).get('temp'),
                    'feels_like': item.get('main', {}).get('feels_like'),
                    'humidity': item.get('main', {}).get('humidity'),
                    'pressure': item.get('main', {}).get('pressure'),
                    'wind_speed': item.get('wind', {}).get('speed'),
                    'wind_direction': item.get('wind', {}).get('deg'),
                    'cloud_cover': item.get('clouds', {}).get('all'),
                    'weather_description': item.get('weather', [{}])[0].get('description'),
                    'weather_main': item.get('weather', [{}])[0].get('main'),
                    'weather_icon': item.get('weather', [{}])[0].get('icon'),
                    'precipitation_probability': item.get('pop', 0) * 100,
                    'rain_volume': item.get('rain', {}).get('3h', 0),
                    'snow_volume': item.get('snow', {}).get('3h', 0),
                    'raw_data': item
                }
                forecasts.append(forecast)
            
            logger.info(f"Retrieved {len(forecasts)} forecast records")
            return forecasts
            
        except Exception as e:
            logger.error(f"Error getting weather forecast: {e}")
            return []
    
    def get_historical_weather(self, lat: float, lon: float, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """
        Get historical weather data for coordinates
        
        Args:
            lat: Latitude
            lon: Longitude
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            
        Returns:
            List of historical weather data
        """
        try:
            # Convert dates to timestamps
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            end_dt = datetime.strptime(end_date, '%Y-%m-%d')
            
            historical_data = []
            current_date = start_dt
            
            while current_date <= end_dt:
                # Get data for each day
                timestamp = int(current_date.timestamp())
                
                url = f"{self.historical_url}/history/city"
                params = {
                    'lat': lat,
                    'lon': lon,
                    'type': 'hour',
                    'start': timestamp,
                    'end': timestamp + 86400,  # 24 hours
                    'appid': self.api_key
                }
                
                response = self.session.get(url, params=params, timeout=30)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    for item in data.get('list', []):
                        weather_data = {
                            'latitude': lat,
                            'longitude': lon,
                            'timestamp': datetime.fromtimestamp(item.get('dt')).isoformat(),
                            'temperature': item.get('main', {}).get('temp'),
                            'feels_like': item.get('main', {}).get('feels_like'),
                            'humidity': item.get('main', {}).get('humidity'),
                            'pressure': item.get('main', {}).get('pressure'),
                            'wind_speed': item.get('wind', {}).get('speed'),
                            'wind_direction': item.get('wind', {}).get('deg'),
                            'cloud_cover': item.get('clouds', {}).get('all'),
                            'weather_description': item.get('weather', [{}])[0].get('description'),
                            'weather_main': item.get('weather', [{}])[0].get('main'),
                            'rain_volume': item.get('rain', {}).get('1h', 0),
                            'snow_volume': item.get('snow', {}).get('1h', 0),
                            'raw_data': item
                        }
                        historical_data.append(weather_data)
                
                current_date += timedelta(days=1)
                time.sleep(0.1)  # Rate limiting
            
            logger.info(f"Retrieved {len(historical_data)} historical records")
            return historical_data
            
        except Exception as e:
            logger.error(f"Error getting historical weather: {e}")
            return []
    
    def get_air_pollution(self, lat: float, lon: float) -> Optional[Dict[str, Any]]:
        """
        Get air pollution data for coordinates
        
        Args:
            lat: Latitude
            lon: Longitude
            
        Returns:
            Air pollution data
        """
        try:
            url = f"{self.base_url}/air_pollution"
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.api_key
            }
            
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            pollution_data = {
                'latitude': lat,
                'longitude': lon,
                'timestamp': datetime.now().isoformat(),
                'aqi': data.get('list', [{}])[0].get('main', {}).get('aqi'),
                'co': data.get('list', [{}])[0].get('components', {}).get('co'),
                'no': data.get('list', [{}])[0].get('components', {}).get('no'),
                'no2': data.get('list', [{}])[0].get('components', {}).get('no2'),
                'o3': data.get('list', [{}])[0].get('components', {}).get('o3'),
                'so2': data.get('list', [{}])[0].get('components', {}).get('so2'),
                'pm2_5': data.get('list', [{}])[0].get('components', {}).get('pm2_5'),
                'pm10': data.get('list', [{}])[0].get('components', {}).get('pm10'),
                'nh3': data.get('list', [{}])[0].get('components', {}).get('nh3'),
                'raw_data': data
            }
            
            logger.info(f"Retrieved air pollution data for {lat}, {lon}")
            return pollution_data
            
        except Exception as e:
            logger.error(f"Error getting air pollution data: {e}")
            return None
    
    def get_uv_index(self, lat: float, lon: float) -> Optional[Dict[str, Any]]:
        """
        Get UV index data for coordinates
        
        Args:
            lat: Latitude
            lon: Longitude
            
        Returns:
            UV index data
        """
        try:
            url = f"{self.base_url}/uvi"
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.api_key
            }
            
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            uv_data = {
                'latitude': lat,
                'longitude': lon,
                'timestamp': datetime.fromtimestamp(data.get('dt')).isoformat(),
                'uv_index': data.get('value'),
                'raw_data': data
            }
            
            logger.info(f"Retrieved UV index data for {lat}, {lon}")
            return uv_data
            
        except Exception as e:
            logger.error(f"Error getting UV index data: {e}")
            return None
    
    def search_cities(self, city_name: str, country_code: str = None, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Search for cities by name
        
        Args:
            city_name: Name of the city
            country_code: Country code (e.g., 'US', 'GB')
            limit: Maximum number of results
            
        Returns:
            List of city data
        """
        try:
            url = f"{self.base_url}/find"
            params = {
                'q': city_name,
                'appid': self.api_key,
                'limit': limit
            }
            
            if country_code:
                params['q'] = f"{city_name},{country_code}"
            
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            cities = []
            
            for item in data.get('list', []):
                city = {
                    'city_id': item.get('id'),
                    'city_name': item.get('name'),
                    'country': item.get('sys', {}).get('country'),
                    'latitude': item.get('coord', {}).get('lat'),
                    'longitude': item.get('coord', {}).get('lon'),
                    'population': item.get('population'),
                    'timezone': item.get('timezone'),
                    'raw_data': item
                }
                cities.append(city)
            
            logger.info(f"Found {len(cities)} cities for '{city_name}'")
            return cities
            
        except Exception as e:
            logger.error(f"Error searching cities: {e}")
            return []

