#!/usr/bin/env python3
"""
Analytics Test Script for Climaris

This script tests the advanced analytics functionality including
time series analysis, trend detection, anomaly detection, and forecasting.
"""

import sys
import os
import logging
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Add src to Python path
src_path = str(Path(__file__).parent.parent / "src")
sys.path.insert(0, src_path)

from analytics.time_series import TimeSeriesAnalyzer
from data.database import DatabaseManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_sample_data():
    """Create sample climate data for testing"""
    logger.info("Creating sample climate data...")
    
    # Create date range
    start_date = datetime.now() - timedelta(days=365)
    dates = pd.date_range(start=start_date, end=datetime.now(), freq='H')
    
    # Create sample data
    data = []
    
    for i, date in enumerate(dates):
        # Temperature with seasonal pattern and trend
        temp_base = 20 + 10 * np.sin(2 * np.pi * i / (24 * 365))  # Seasonal
        temp_trend = 0.001 * i  # Slight warming trend
        temp_noise = np.random.normal(0, 2)  # Random noise
        temperature = temp_base + temp_trend + temp_noise
        
        # Humidity with seasonal pattern
        humidity_base = 60 + 20 * np.sin(2 * np.pi * i / (24 * 365) + np.pi/2)
        humidity_noise = np.random.normal(0, 5)
        humidity = max(0, min(100, humidity_base + humidity_noise))
        
        # Pressure with slight trend
        pressure_base = 1013 + 0.0001 * i
        pressure_noise = np.random.normal(0, 3)
        pressure = pressure_base + pressure_noise
        
        # Precipitation (occasional)
        precipitation = np.random.exponential(0.5) if np.random.random() < 0.1 else 0
        
        # Add some anomalies
        if np.random.random() < 0.02:  # 2% chance of anomaly
            temperature += np.random.normal(0, 10)
            humidity += np.random.normal(0, 20)
        
        data.append({
            'station_id': 'TEST001',
            'measurement_type': 'temperature',
            'value': temperature,
            'unit': 'C',
            'timestamp': date,
            'latitude': 40.7128,
            'longitude': -74.0060
        })
        
        data.append({
            'station_id': 'TEST001',
            'measurement_type': 'humidity',
            'value': humidity,
            'unit': '%',
            'timestamp': date,
            'latitude': 40.7128,
            'longitude': -74.0060
        })
        
        data.append({
            'station_id': 'TEST001',
            'measurement_type': 'pressure',
            'value': pressure,
            'unit': 'hPa',
            'timestamp': date,
            'latitude': 40.7128,
            'longitude': -74.0060
        })
        
        if precipitation > 0:
            data.append({
                'station_id': 'TEST001',
                'measurement_type': 'precipitation',
                'value': precipitation,
                'unit': 'mm',
                'timestamp': date,
                'latitude': 40.7128,
                'longitude': -74.0060
            })
    
    return pd.DataFrame(data)

def test_trend_analysis(analyzer, data):
    """Test trend analysis"""
    logger.info("Testing trend analysis...")
    
    for measurement_type in ['temperature', 'humidity', 'pressure']:
        logger.info(f"Analyzing trends for {measurement_type}...")
        results = analyzer.detect_trends(data, measurement_type)
        
        if results:
            logger.info(f"✅ {measurement_type} trends:")
            logger.info(f"   Direction: {results['trend_direction']}")
            logger.info(f"   Strength: {results['trend_strength']:.3f}")
            logger.info(f"   Annual change: {results['annual_change']:.3f}")
            logger.info(f"   R-squared: {results['r_squared']:.3f}")
        else:
            logger.warning(f"❌ No trend data for {measurement_type}")

def test_seasonality_analysis(analyzer, data):
    """Test seasonality analysis"""
    logger.info("Testing seasonality analysis...")
    
    for measurement_type in ['temperature', 'humidity', 'pressure']:
        logger.info(f"Analyzing seasonality for {measurement_type}...")
        results = analyzer.detect_seasonality(data, measurement_type)
        
        if results:
            logger.info(f"✅ {measurement_type} seasonality:")
            logger.info(f"   Is seasonal: {results['is_seasonal']}")
            logger.info(f"   Seasonal strength: {results['seasonal_strength']:.3f}")
            logger.info(f"   Peak month: {results['peak_month']}")
            logger.info(f"   Trough month: {results['trough_month']}")
        else:
            logger.warning(f"❌ No seasonality data for {measurement_type}")

def test_anomaly_detection(analyzer, data):
    """Test anomaly detection"""
    logger.info("Testing anomaly detection...")
    
    for measurement_type in ['temperature', 'humidity', 'pressure']:
        logger.info(f"Detecting anomalies for {measurement_type}...")
        results = analyzer.detect_anomalies(data, measurement_type)
        
        if results:
            logger.info(f"✅ {measurement_type} anomalies:")
            logger.info(f"   Anomaly count: {results['anomaly_count']}")
            logger.info(f"   Anomaly percentage: {results['anomaly_percentage']:.2f}%")
            logger.info(f"   Normal mean: {results['normal_mean']:.2f}")
            logger.info(f"   Anomaly mean: {results['anomaly_mean']:.2f}")
        else:
            logger.warning(f"❌ No anomaly data for {measurement_type}")

def test_forecasting(analyzer, data):
    """Test forecasting"""
    logger.info("Testing forecasting...")
    
    for measurement_type in ['temperature', 'humidity', 'pressure']:
        logger.info(f"Generating forecast for {measurement_type}...")
        results = analyzer.forecast_values(data, measurement_type, forecast_days=7)
        
        if results:
            logger.info(f"✅ {measurement_type} forecast:")
            logger.info(f"   Forecast days: {results['forecast_days']}")
            logger.info(f"   Model R-squared: {results['model_metrics']['r_squared']:.3f}")
            logger.info(f"   MAE: {results['model_metrics']['mae']:.3f}")
            logger.info(f"   RMSE: {results['model_metrics']['rmse']:.3f}")
            
            # Show first few forecast values
            for i, forecast in enumerate(results['forecast_data'][:3]):
                logger.info(f"   Day {i+1}: {forecast['forecast_value']:.2f} "
                          f"(±{forecast['upper_bound'] - forecast['forecast_value']:.2f})")
        else:
            logger.warning(f"❌ No forecast data for {measurement_type}")

def test_comprehensive_analysis(analyzer, data):
    """Test comprehensive analysis"""
    logger.info("Testing comprehensive analysis...")
    
    results = analyzer.comprehensive_analysis(
        station_id='TEST001',
        measurement_types=['temperature', 'humidity', 'pressure'],
        days=365
    )
    
    if 'error' not in results:
        logger.info("✅ Comprehensive analysis completed:")
        logger.info(f"   Analysis timestamp: {results['analysis_timestamp']}")
        logger.info(f"   Total records: {results['data_summary']['total_records']}")
        logger.info(f"   Available measurements: {results['data_summary']['available_measurements']}")
        
        # Show summary for each measurement type
        for measurement_type in ['temperature', 'humidity', 'pressure']:
            if f'{measurement_type}_trends' in results:
                trend = results[f'{measurement_type}_trends']
                logger.info(f"   {measurement_type}: {trend['trend_direction']} trend "
                          f"(strength: {trend['trend_strength']:.3f})")
    else:
        logger.error(f"❌ Comprehensive analysis failed: {results['error']}")

def test_climate_summary(analyzer, data):
    """Test climate summary"""
    logger.info("Testing climate summary...")
    
    results = analyzer.get_climate_summary(station_id='TEST001', days=30)
    
    if 'error' not in results:
        logger.info("✅ Climate summary:")
        logger.info(f"   Station: {results['station_id']}")
        logger.info(f"   Summary period: {results['summary_period_days']} days")
        
        for measurement_type, stats in results.items():
            if measurement_type not in ['station_id', 'summary_period_days', 'generated_at']:
                logger.info(f"   {measurement_type}:")
                logger.info(f"     Current: {stats['current_value']:.2f}")
                logger.info(f"     Average: {stats['average']:.2f}")
                logger.info(f"     Range: {stats['minimum']:.2f} - {stats['maximum']:.2f}")
    else:
        logger.error(f"❌ Climate summary failed: {results['error']}")

def main():
    """Main test function"""
    logger.info("🚀 Starting Analytics Tests for Climaris")
    logger.info("=" * 60)
    
    try:
        # Initialize analyzer
        db_manager = DatabaseManager(mock_mode=True)
        analyzer = TimeSeriesAnalyzer(db_manager)
        
        # Create sample data
        logger.info("Creating sample data...")
        sample_data = create_sample_data()
        logger.info(f"Created {len(sample_data)} sample records")
        
        # Convert to the format expected by analyzer
        sample_data['timestamp'] = pd.to_datetime(sample_data['timestamp'])
        sample_data = sample_data.set_index('timestamp')
        
        # Run tests
        logger.info("\n" + "=" * 60)
        test_trend_analysis(analyzer, sample_data)
        
        logger.info("\n" + "=" * 60)
        test_seasonality_analysis(analyzer, sample_data)
        
        logger.info("\n" + "=" * 60)
        test_anomaly_detection(analyzer, sample_data)
        
        logger.info("\n" + "=" * 60)
        test_forecasting(analyzer, sample_data)
        
        logger.info("\n" + "=" * 60)
        test_comprehensive_analysis(analyzer, sample_data)
        
        logger.info("\n" + "=" * 60)
        test_climate_summary(analyzer, sample_data)
        
        logger.info("\n🎉 Analytics tests completed successfully!")
        
    except Exception as e:
        logger.error(f"❌ Test failed: {e}")
        raise

if __name__ == "__main__":
    main()
