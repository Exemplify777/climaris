"""
Climate Data REST API

This module provides REST API endpoints for accessing climate data
and climate risk indicators from the Climaris platform.
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import sys
import os
from pathlib import Path

# Add src to Python path
src_path = str(Path(__file__).parent.parent)
sys.path.insert(0, src_path)

from data.database import DatabaseManager
from data.ingestion import ClimateDataIngestion

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize database manager
db_manager = DatabaseManager()

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'service': 'climaris-climate-api'
    })

@app.route('/api/climate/stations', methods=['GET'])
def get_climate_stations():
    """Get list of climate monitoring stations"""
    try:
        # Query for climate stations
        query = """
        SELECT DISTINCT 
            station_id,
            station_name,
            latitude,
            longitude,
            elevation,
            country,
            climate_zone
        FROM silver.climate_measurements
        ORDER BY station_name
        """
        
        result = db_manager.execute_query(query, fetch=True)
        
        if result is not None and not result.empty:
            stations = result.to_dict('records')
            return jsonify({
                'success': True,
                'data': stations,
                'count': len(stations)
            })
        else:
            return jsonify({
                'success': True,
                'data': [],
                'count': 0,
                'message': 'No climate stations found'
            })
            
    except Exception as e:
        logger.error(f"Error fetching climate stations: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/climate/measurements', methods=['GET'])
def get_climate_measurements():
    """Get climate measurements with optional filtering"""
    try:
        # Get query parameters
        station_id = request.args.get('station_id')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        measurement_type = request.args.get('type')
        limit = int(request.args.get('limit', 100))
        
        # Build query
        query = """
        SELECT 
            measurement_id,
            location_id,
            measurement_type,
            value,
            unit,
            timestamp,
            latitude,
            longitude,
            elevation,
            source_system,
            quality_score,
            validation_status
        FROM silver.climate_measurements
        WHERE 1=1
        """
        
        params = {}
        
        if station_id:
            query += " AND location_id = :station_id"
            params['station_id'] = station_id
            
        if start_date:
            query += " AND timestamp >= :start_date"
            params['start_date'] = start_date
            
        if end_date:
            query += " AND timestamp <= :end_date"
            params['end_date'] = end_date
            
        if measurement_type:
            query += " AND measurement_type = :measurement_type"
            params['measurement_type'] = measurement_type
        
        query += f" ORDER BY timestamp DESC LIMIT {limit}"
        
        result = db_manager.execute_query(query, params=params, fetch=True)
        
        if result is not None and not result.empty:
            measurements = result.to_dict('records')
            return jsonify({
                'success': True,
                'data': measurements,
                'count': len(measurements),
                'filters': {
                    'station_id': station_id,
                    'start_date': start_date,
                    'end_date': end_date,
                    'type': measurement_type,
                    'limit': limit
                }
            })
        else:
            return jsonify({
                'success': True,
                'data': [],
                'count': 0,
                'message': 'No measurements found for the given criteria'
            })
            
    except Exception as e:
        logger.error(f"Error fetching climate measurements: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/climate/risk-indicators', methods=['GET'])
def get_risk_indicators():
    """Get climate risk indicators"""
    try:
        # Get query parameters
        location_id = request.args.get('location_id')
        risk_type = request.args.get('risk_type')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        limit = int(request.args.get('limit', 100))
        
        # Build query
        query = """
        SELECT 
            indicator_id,
            location_id,
            risk_type,
            risk_score,
            risk_category,
            confidence_level,
            calculation_date,
            ST_AsGeoJSON(geometry) as geometry,
            metadata
        FROM gold.climate_risk_indicators
        WHERE 1=1
        """
        
        params = {}
        
        if location_id:
            query += " AND location_id = :location_id"
            params['location_id'] = location_id
            
        if risk_type:
            query += " AND risk_type = :risk_type"
            params['risk_type'] = risk_type
            
        if start_date:
            query += " AND calculation_date >= :start_date"
            params['start_date'] = start_date
            
        if end_date:
            query += " AND calculation_date <= :end_date"
            params['end_date'] = end_date
        
        query += f" ORDER BY calculation_date DESC LIMIT {limit}"
        
        result = db_manager.execute_query(query, params=params, fetch=True)
        
        if result is not None and not result.empty:
            indicators = result.to_dict('records')
            return jsonify({
                'success': True,
                'data': indicators,
                'count': len(indicators),
                'filters': {
                    'location_id': location_id,
                    'risk_type': risk_type,
                    'start_date': start_date,
                    'end_date': end_date,
                    'limit': limit
                }
            })
        else:
            return jsonify({
                'success': True,
                'data': [],
                'count': 0,
                'message': 'No risk indicators found for the given criteria'
            })
            
    except Exception as e:
        logger.error(f"Error fetching risk indicators: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/climate/statistics', methods=['GET'])
def get_climate_statistics():
    """Get climate statistics summary"""
    try:
        location_id = request.args.get('location_id')
        stat_type = request.args.get('type')
        
        # Build query for statistics
        query = """
        SELECT 
            stat_id,
            location_id,
            stat_type,
            time_period,
            start_date,
            end_date,
            mean_value,
            min_value,
            max_value,
            std_deviation,
            ST_AsGeoJSON(geometry) as geometry
        FROM gold.climate_statistics
        WHERE 1=1
        """
        
        params = {}
        
        if location_id:
            query += " AND location_id = :location_id"
            params['location_id'] = location_id
            
        if stat_type:
            query += " AND stat_type = :stat_type"
            params['stat_type'] = stat_type
        
        query += " ORDER BY end_date DESC"
        
        result = db_manager.execute_query(query, params=params, fetch=True)
        
        if result is not None and not result.empty:
            statistics = result.to_dict('records')
            return jsonify({
                'success': True,
                'data': statistics,
                'count': len(statistics)
            })
        else:
            return jsonify({
                'success': True,
                'data': [],
                'count': 0,
                'message': 'No statistics found for the given criteria'
            })
            
    except Exception as e:
        logger.error(f"Error fetching climate statistics: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/climate/ingest', methods=['POST'])
def ingest_climate_data():
    """Ingest new climate data"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400
        
        # Validate required fields
        required_fields = ['source_system', 'raw_data']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Use the ingestion manager
        ingestion_manager = ClimateDataIngestion()
        
        # For this example, we'll simulate ingestion
        # In a real implementation, you'd process the data properly
        result = {
            'ingestion_id': f"ingest_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            'source_system': data['source_system'],
            'records_processed': 1,
            'status': 'success',
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify({
            'success': True,
            'data': result
        })
        
    except Exception as e:
        logger.error(f"Error ingesting climate data: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/climate/geospatial', methods=['GET'])
def get_geospatial_data():
    """Get geospatial climate data"""
    try:
        # Get query parameters
        bounds = request.args.get('bounds')  # Format: "min_lat,min_lon,max_lat,max_lon"
        zoom_level = int(request.args.get('zoom', 10))
        
        # Build spatial query
        query = """
        SELECT 
            location_id,
            latitude,
            longitude,
            measurement_type,
            value,
            unit,
            timestamp,
            ST_AsGeoJSON(ST_SetSRID(ST_MakePoint(longitude, latitude), 4326)) as geometry
        FROM silver.climate_measurements
        WHERE 1=1
        """
        
        params = {}
        
        if bounds:
            try:
                min_lat, min_lon, max_lat, max_lon = map(float, bounds.split(','))
                query += """
                AND latitude BETWEEN :min_lat AND :max_lat
                AND longitude BETWEEN :min_lon AND :max_lon
                """
                params.update({
                    'min_lat': min_lat,
                    'max_lat': max_lat,
                    'min_lon': min_lon,
                    'max_lon': max_lon
                })
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': 'Invalid bounds format. Use: min_lat,min_lon,max_lat,max_lon'
                }), 400
        
        # Limit results based on zoom level
        limit = min(1000, max(100, 10000 // (zoom_level + 1)))
        query += f" ORDER BY timestamp DESC LIMIT {limit}"
        
        result = db_manager.execute_query(query, params=params, fetch=True)
        
        if result is not None and not result.empty:
            geospatial_data = result.to_dict('records')
            return jsonify({
                'success': True,
                'data': geospatial_data,
                'count': len(geospatial_data),
                'bounds': bounds,
                'zoom_level': zoom_level
            })
        else:
            return jsonify({
                'success': True,
                'data': [],
                'count': 0,
                'message': 'No geospatial data found for the given bounds'
            })
            
    except Exception as e:
        logger.error(f"Error fetching geospatial data: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500

if __name__ == '__main__':
    logger.info("Starting Climaris Climate API...")
    app.run(host='0.0.0.0', port=5001, debug=True)
