"""
Climate Data Web Dashboard

This module provides a web-based dashboard for visualizing climate data
and monitoring the Climaris platform.
"""

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import logging
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import sys
import os
from pathlib import Path

# Add src to Python path
src_path = str(Path(__file__).parent.parent)
sys.path.insert(0, src_path)

from data.database import DatabaseManager
from monitoring.performance import PerformanceMonitor
from monitoring.alerting import AlertManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize components
db_manager = DatabaseManager()
performance_monitor = PerformanceMonitor()
alert_manager = AlertManager()

@app.route('/')
def dashboard():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/dashboard/overview')
def dashboard_overview():
    """Get dashboard overview data"""
    try:
        # Get system metrics
        current_metrics = performance_monitor.get_current_metrics()
        
        # Get alert summary
        alert_summary = alert_manager.get_alert_summary(hours=24)
        
        # Get data statistics (mock data for now)
        data_stats = {
            'total_measurements': 125000,
            'active_stations': 45,
            'data_quality_score': 0.87,
            'last_update': datetime.now().isoformat()
        }
        
        overview = {
            'system_health': {
                'cpu_usage': current_metrics.get('cpu_usage', 0),
                'memory_usage': current_metrics.get('memory_usage', 0),
                'disk_usage': current_metrics.get('disk_usage', 0)
            },
            'alerts': {
                'total_alerts': alert_summary['total_alerts'],
                'critical_alerts': alert_summary['by_severity'].get('critical', 0),
                'high_alerts': alert_summary['by_severity'].get('high', 0)
            },
            'data_statistics': data_stats,
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(overview)
        
    except Exception as e:
        logger.error(f"Error getting dashboard overview: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/dashboard/climate-data')
def climate_data():
    """Get climate data for visualization"""
    try:
        # Get query parameters
        hours = int(request.args.get('hours', 24))
        station_id = request.args.get('station_id')
        
        # Generate mock climate data
        end_time = datetime.now()
        start_time = end_time - timedelta(hours=hours)
        
        # Create time series data
        time_points = []
        temperature_data = []
        humidity_data = []
        pressure_data = []
        
        current_time = start_time
        while current_time <= end_time:
            time_points.append(current_time.isoformat())
            
            # Generate realistic climate data
            base_temp = 20 + 10 * np.sin((current_time.hour - 6) * np.pi / 12)
            temperature_data.append(base_temp + np.random.normal(0, 2))
            
            humidity_data.append(60 + 20 * np.sin((current_time.hour - 12) * np.pi / 12) + np.random.normal(0, 5))
            pressure_data.append(1013 + 10 * np.sin((current_time.hour - 18) * np.pi / 12) + np.random.normal(0, 1))
            
            current_time += timedelta(hours=1)
        
        climate_data = {
            'time_series': {
                'timestamps': time_points,
                'temperature': temperature_data,
                'humidity': humidity_data,
                'pressure': pressure_data
            },
            'summary': {
                'avg_temperature': np.mean(temperature_data),
                'max_temperature': np.max(temperature_data),
                'min_temperature': np.min(temperature_data),
                'avg_humidity': np.mean(humidity_data),
                'avg_pressure': np.mean(pressure_data)
            },
            'station_id': station_id,
            'time_range': {
                'start': start_time.isoformat(),
                'end': end_time.isoformat(),
                'hours': hours
            }
        }
        
        return jsonify(climate_data)
        
    except Exception as e:
        logger.error(f"Error getting climate data: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/dashboard/risk-indicators')
def risk_indicators():
    """Get climate risk indicators"""
    try:
        # Generate mock risk indicators
        risk_indicators = [
            {
                'location': 'Tropical Station 1',
                'risk_type': 'Heat Stress',
                'risk_score': 0.75,
                'category': 'High',
                'latitude': 0.0,
                'longitude': 0.0,
                'timestamp': datetime.now().isoformat()
            },
            {
                'location': 'Arctic Station 1',
                'risk_type': 'Temperature Anomaly',
                'risk_score': 0.65,
                'category': 'Medium',
                'latitude': 78.0,
                'longitude': 15.0,
                'timestamp': datetime.now().isoformat()
            },
            {
                'location': 'Desert Station 1',
                'risk_type': 'Drought',
                'risk_score': 0.85,
                'category': 'High',
                'latitude': 25.0,
                'longitude': 45.0,
                'timestamp': datetime.now().isoformat()
            }
        ]
        
        return jsonify({
            'risk_indicators': risk_indicators,
            'total_indicators': len(risk_indicators),
            'high_risk_count': len([r for r in risk_indicators if r['category'] == 'High']),
            'medium_risk_count': len([r for r in risk_indicators if r['category'] == 'Medium']),
            'low_risk_count': len([r for r in risk_indicators if r['category'] == 'Low'])
        })
        
    except Exception as e:
        logger.error(f"Error getting risk indicators: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/dashboard/performance')
def performance_metrics():
    """Get performance metrics"""
    try:
        # Get performance summary
        performance_summary = performance_monitor.get_metrics_summary(hours=1)
        
        # Get recent metrics
        recent_metrics = performance_monitor.get_metrics_history(hours=1)
        
        # Format for dashboard
        performance_data = {
            'current_metrics': performance_monitor.get_current_metrics(),
            'summary': performance_summary,
            'recent_trends': {
                'cpu_usage': [m.value for m in recent_metrics if m.name == 'cpu_usage'],
                'memory_usage': [m.value for m in recent_metrics if m.name == 'memory_usage'],
                'timestamps': [m.timestamp.isoformat() for m in recent_metrics if m.name == 'cpu_usage']
            }
        }
        
        return jsonify(performance_data)
        
    except Exception as e:
        logger.error(f"Error getting performance metrics: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/dashboard/alerts')
def alerts_data():
    """Get alerts data"""
    try:
        # Get recent alerts
        recent_alerts = alert_manager.get_alert_history(hours=24)
        
        # Get alert summary
        alert_summary = alert_manager.get_alert_summary(hours=24)
        
        alerts_data = {
            'recent_alerts': recent_alerts[-10:],  # Last 10 alerts
            'summary': alert_summary,
            'alert_trends': {
                'by_type': alert_summary['by_type'],
                'by_severity': alert_summary['by_severity']
            }
        }
        
        return jsonify(alerts_data)
        
    except Exception as e:
        logger.error(f"Error getting alerts data: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/dashboard/geospatial')
def geospatial_data():
    """Get geospatial data for map visualization"""
    try:
        # Generate mock geospatial data
        stations = [
            {
                'id': 'CLIM001',
                'name': 'Tropical Research Station',
                'latitude': 0.0,
                'longitude': 0.0,
                'temperature': 28.5,
                'humidity': 85.2,
                'pressure': 1013.25,
                'status': 'active'
            },
            {
                'id': 'CLIM002',
                'name': 'Arctic Monitoring Station',
                'latitude': 78.0,
                'longitude': 15.0,
                'temperature': -5.2,
                'humidity': 92.1,
                'pressure': 1025.80,
                'status': 'active'
            },
            {
                'id': 'CLIM003',
                'name': 'Desert Research Facility',
                'latitude': 25.0,
                'longitude': 45.0,
                'temperature': 22.3,
                'humidity': 35.2,
                'pressure': 1008.75,
                'status': 'warning'
            }
        ]
        
        return jsonify({
            'stations': stations,
            'total_stations': len(stations),
            'active_stations': len([s for s in stations if s['status'] == 'active']),
            'warning_stations': len([s for s in stations if s['status'] == 'warning'])
        })
        
    except Exception as e:
        logger.error(f"Error getting geospatial data: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Import numpy for data generation
    import numpy as np
    
    logger.info("Starting Climaris Web Dashboard...")
    app.run(host='0.0.0.0', port=5002, debug=True)
