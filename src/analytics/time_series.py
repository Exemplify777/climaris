"""
Time Series Analysis Module for Climaris

This module provides advanced time series analysis capabilities including:
- Trend detection and analysis
- Seasonal pattern identification
- Anomaly detection
- Forecasting and prediction
- Statistical analysis of climate data
"""

import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
from scipy import stats
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error
import warnings
warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)

class TimeSeriesAnalyzer:
    """Advanced time series analysis for climate data"""
    
    def __init__(self, db_manager=None):
        self.db_manager = db_manager
        self.scaler = StandardScaler()
        
    def load_climate_data(self, station_id: str = None, 
                         measurement_type: str = None,
                         days: int = 365) -> pd.DataFrame:
        """Load climate data for time series analysis"""
        try:
            query = """
                SELECT 
                    station_id,
                    measurement_type,
                    value,
                    unit,
                    timestamp,
                    latitude,
                    longitude
                FROM climate_measurements 
                WHERE timestamp >= NOW() - INTERVAL '%s days'
            """
            
            params = [days]
            
            if station_id:
                query += " AND station_id = %s"
                params.append(station_id)
                
            if measurement_type:
                query += " AND measurement_type = %s"
                params.append(measurement_type)
                
            query += " ORDER BY timestamp ASC"
            
            result = self.db_manager.execute_query(query, params=params, fetch=True)
            
            if result is not None and not result.empty:
                result['timestamp'] = pd.to_datetime(result['timestamp'])
                result = result.set_index('timestamp')
                return result
            else:
                logger.warning("No climate data found for analysis")
                return pd.DataFrame()
                
        except Exception as e:
            logger.error(f"Error loading climate data: {e}")
            return pd.DataFrame()
    
    def detect_trends(self, data: pd.DataFrame, 
                     measurement_type: str = 'temperature',
                     window: int = 30) -> Dict[str, Any]:
        """Detect trends in climate data"""
        try:
            # Filter data by measurement type
            if measurement_type in data['measurement_type'].values:
                filtered_data = data[data['measurement_type'] == measurement_type]['value']
            else:
                logger.warning(f"Measurement type {measurement_type} not found")
                return {}
            
            if len(filtered_data) < window:
                logger.warning("Insufficient data for trend analysis")
                return {}
            
            # Calculate rolling statistics
            rolling_mean = filtered_data.rolling(window=window).mean()
            rolling_std = filtered_data.rolling(window=window).std()
            
            # Linear trend analysis
            x = np.arange(len(filtered_data))
            y = filtered_data.values
            
            # Remove NaN values
            mask = ~np.isnan(y)
            x_clean = x[mask]
            y_clean = y[mask]
            
            if len(x_clean) < 2:
                return {}
            
            # Linear regression for trend
            slope, intercept, r_value, p_value, std_err = stats.linregress(x_clean, y_clean)
            
            # Calculate trend strength
            trend_strength = abs(r_value)
            
            # Determine trend direction
            if slope > 0.01:
                trend_direction = "increasing"
            elif slope < -0.01:
                trend_direction = "decreasing"
            else:
                trend_direction = "stable"
            
            # Calculate change over time period
            time_span = (filtered_data.index[-1] - filtered_data.index[0]).days
            total_change = slope * len(filtered_data)
            annual_change = (total_change / time_span) * 365 if time_span > 0 else 0
            
            return {
                'measurement_type': measurement_type,
                'trend_direction': trend_direction,
                'trend_strength': trend_strength,
                'slope': slope,
                'r_squared': r_value ** 2,
                'p_value': p_value,
                'annual_change': annual_change,
                'total_change': total_change,
                'data_points': len(filtered_data),
                'time_span_days': time_span,
                'rolling_mean': rolling_mean.dropna().tolist()[-10:],  # Last 10 values
                'rolling_std': rolling_std.dropna().tolist()[-10:]
            }
            
        except Exception as e:
            logger.error(f"Error detecting trends: {e}")
            return {}
    
    def detect_seasonality(self, data: pd.DataFrame, 
                          measurement_type: str = 'temperature',
                          period: int = 365) -> Dict[str, Any]:
        """Detect seasonal patterns in climate data"""
        try:
            # Filter data by measurement type
            if measurement_type in data['measurement_type'].values:
                filtered_data = data[data['measurement_type'] == measurement_type]['value']
            else:
                logger.warning(f"Measurement type {measurement_type} not found")
                return {}
            
            if len(filtered_data) < period:
                logger.warning("Insufficient data for seasonality analysis")
                return {}
            
            # Resample to daily data
            daily_data = filtered_data.resample('D').mean()
            
            # Remove NaN values
            daily_data = daily_data.dropna()
            
            if len(daily_data) < period:
                return {}
            
            # Calculate seasonal statistics
            daily_data = daily_data.copy()
            daily_data['day_of_year'] = daily_data.index.dayofyear
            daily_data['month'] = daily_data.index.month
            
            # Monthly averages
            monthly_avg = daily_data.groupby('month')['value'].mean()
            
            # Seasonal range
            seasonal_range = monthly_avg.max() - monthly_avg.min()
            
            # Peak and trough months
            peak_month = monthly_avg.idxmax()
            trough_month = monthly_avg.idxmin()
            
            # Calculate seasonality strength (coefficient of variation)
            seasonal_cv = monthly_avg.std() / monthly_avg.mean() if monthly_avg.mean() != 0 else 0
            
            # Detect if there's a clear seasonal pattern
            is_seasonal = seasonal_cv > 0.1  # Threshold for seasonality
            
            return {
                'measurement_type': measurement_type,
                'is_seasonal': is_seasonal,
                'seasonal_strength': seasonal_cv,
                'seasonal_range': seasonal_range,
                'peak_month': int(peak_month),
                'trough_month': int(trough_month),
                'monthly_averages': monthly_avg.to_dict(),
                'data_points': len(daily_data),
                'period_days': period
            }
            
        except Exception as e:
            logger.error(f"Error detecting seasonality: {e}")
            return {}
    
    def detect_anomalies(self, data: pd.DataFrame, 
                        measurement_type: str = 'temperature',
                        contamination: float = 0.1) -> Dict[str, Any]:
        """Detect anomalies in climate data using Isolation Forest"""
        try:
            # Filter data by measurement type
            if measurement_type in data['measurement_type'].values:
                filtered_data = data[data['measurement_type'] == measurement_type]['value']
            else:
                logger.warning(f"Measurement type {measurement_type} not found")
                return {}
            
            if len(filtered_data) < 10:
                logger.warning("Insufficient data for anomaly detection")
                return {}
            
            # Remove NaN values
            clean_data = filtered_data.dropna()
            
            if len(clean_data) < 10:
                return {}
            
            # Prepare data for anomaly detection
            X = clean_data.values.reshape(-1, 1)
            
            # Apply Isolation Forest
            iso_forest = IsolationForest(contamination=contamination, random_state=42)
            anomaly_labels = iso_forest.fit_predict(X)
            
            # Get anomaly scores
            anomaly_scores = iso_forest.decision_function(X)
            
            # Identify anomalies
            anomalies = clean_data[anomaly_labels == -1]
            normal_data = clean_data[anomaly_labels == 1]
            
            # Calculate statistics
            anomaly_count = len(anomalies)
            total_count = len(clean_data)
            anomaly_percentage = (anomaly_count / total_count) * 100
            
            # Get anomaly details
            anomaly_details = []
            for timestamp, value in anomalies.items():
                anomaly_details.append({
                    'timestamp': timestamp.isoformat(),
                    'value': float(value),
                    'score': float(anomaly_scores[clean_data.index == timestamp][0])
                })
            
            return {
                'measurement_type': measurement_type,
                'anomaly_count': anomaly_count,
                'total_count': total_count,
                'anomaly_percentage': anomaly_percentage,
                'anomaly_details': anomaly_details,
                'normal_mean': float(normal_data.mean()) if len(normal_data) > 0 else None,
                'normal_std': float(normal_data.std()) if len(normal_data) > 0 else None,
                'anomaly_mean': float(anomalies.mean()) if len(anomalies) > 0 else None,
                'contamination': contamination
            }
            
        except Exception as e:
            logger.error(f"Error detecting anomalies: {e}")
            return {}
    
    def forecast_values(self, data: pd.DataFrame, 
                       measurement_type: str = 'temperature',
                       forecast_days: int = 30) -> Dict[str, Any]:
        """Generate forecasts for climate data"""
        try:
            # Filter data by measurement type
            if measurement_type in data['measurement_type'].values:
                filtered_data = data[data['measurement_type'] == measurement_type]['value']
            else:
                logger.warning(f"Measurement type {measurement_type} not found")
                return {}
            
            if len(filtered_data) < 30:
                logger.warning("Insufficient data for forecasting")
                return {}
            
            # Resample to daily data
            daily_data = filtered_data.resample('D').mean().dropna()
            
            if len(daily_data) < 30:
                return {}
            
            # Prepare data for forecasting
            X = np.arange(len(daily_data)).reshape(-1, 1)
            y = daily_data.values
            
            # Train linear regression model
            model = LinearRegression()
            model.fit(X, y)
            
            # Generate forecasts
            last_index = len(daily_data)
            forecast_indices = np.arange(last_index, last_index + forecast_days).reshape(-1, 1)
            forecast_values = model.predict(forecast_indices)
            
            # Generate forecast dates
            last_date = daily_data.index[-1]
            forecast_dates = [last_date + timedelta(days=i+1) for i in range(forecast_days)]
            
            # Calculate confidence intervals (simplified)
            residuals = y - model.predict(X)
            mse = mean_squared_error(y, model.predict(X))
            std_error = np.sqrt(mse)
            
            # 95% confidence interval
            confidence_interval = 1.96 * std_error
            upper_bound = forecast_values + confidence_interval
            lower_bound = forecast_values - confidence_interval
            
            # Calculate forecast accuracy metrics
            train_predictions = model.predict(X)
            mae = mean_absolute_error(y, train_predictions)
            rmse = np.sqrt(mean_squared_error(y, train_predictions))
            
            # Prepare forecast data
            forecast_data = []
            for i, (date, value, upper, lower) in enumerate(zip(forecast_dates, forecast_values, upper_bound, lower_bound)):
                forecast_data.append({
                    'date': date.isoformat(),
                    'forecast_value': float(value),
                    'upper_bound': float(upper),
                    'lower_bound': float(lower),
                    'day_ahead': i + 1
                })
            
            return {
                'measurement_type': measurement_type,
                'forecast_days': forecast_days,
                'forecast_data': forecast_data,
                'model_metrics': {
                    'mae': float(mae),
                    'rmse': float(rmse),
                    'r_squared': float(model.score(X, y))
                },
                'confidence_level': 0.95,
                'last_actual_date': daily_data.index[-1].isoformat(),
                'last_actual_value': float(daily_data.iloc[-1])
            }
            
        except Exception as e:
            logger.error(f"Error generating forecasts: {e}")
            return {}
    
    def comprehensive_analysis(self, station_id: str = None,
                              measurement_types: List[str] = None,
                              days: int = 365) -> Dict[str, Any]:
        """Perform comprehensive time series analysis"""
        try:
            if measurement_types is None:
                measurement_types = ['temperature', 'humidity', 'pressure', 'precipitation']
            
            # Load data
            data = self.load_climate_data(station_id=station_id, days=days)
            
            if data.empty:
                return {'error': 'No data available for analysis'}
            
            results = {
                'analysis_timestamp': datetime.now().isoformat(),
                'station_id': station_id,
                'analysis_period_days': days,
                'measurement_types': measurement_types,
                'data_summary': {
                    'total_records': len(data),
                    'date_range': {
                        'start': data.index.min().isoformat(),
                        'end': data.index.max().isoformat()
                    },
                    'available_measurements': data['measurement_type'].unique().tolist()
                }
            }
            
            # Perform analysis for each measurement type
            for measurement_type in measurement_types:
                if measurement_type in data['measurement_type'].values:
                    logger.info(f"Analyzing {measurement_type}...")
                    
                    # Trend analysis
                    trend_results = self.detect_trends(data, measurement_type)
                    if trend_results:
                        results[f'{measurement_type}_trends'] = trend_results
                    
                    # Seasonality analysis
                    seasonality_results = self.detect_seasonality(data, measurement_type)
                    if seasonality_results:
                        results[f'{measurement_type}_seasonality'] = seasonality_results
                    
                    # Anomaly detection
                    anomaly_results = self.detect_anomalies(data, measurement_type)
                    if anomaly_results:
                        results[f'{measurement_type}_anomalies'] = anomaly_results
                    
                    # Forecasting
                    forecast_results = self.forecast_values(data, measurement_type)
                    if forecast_results:
                        results[f'{measurement_type}_forecast'] = forecast_results
            
            return results
            
        except Exception as e:
            logger.error(f"Error in comprehensive analysis: {e}")
            return {'error': str(e)}
    
    def get_climate_summary(self, station_id: str = None, days: int = 30) -> Dict[str, Any]:
        """Get a summary of recent climate conditions"""
        try:
            data = self.load_climate_data(station_id=station_id, days=days)
            
            if data.empty:
                return {'error': 'No data available'}
            
            summary = {
                'station_id': station_id,
                'summary_period_days': days,
                'generated_at': datetime.now().isoformat()
            }
            
            # Analyze each measurement type
            if 'measurement_type' in data.columns:
                for measurement_type in data['measurement_type'].unique():
                    type_data = data[data['measurement_type'] == measurement_type]['value']
                    
                    if len(type_data) > 0:
                        summary[measurement_type] = {
                            'current_value': float(type_data.iloc[-1]) if len(type_data) > 0 else None,
                            'average': float(type_data.mean()),
                            'minimum': float(type_data.min()),
                            'maximum': float(type_data.max()),
                            'standard_deviation': float(type_data.std()),
                            'data_points': len(type_data),
                            'latest_timestamp': type_data.index[-1].isoformat()
                        }
            
            return summary
            
        except Exception as e:
            logger.error(f"Error generating climate summary: {e}")
            return {'error': str(e)}
