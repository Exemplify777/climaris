"""
Geospatial API for Climaris

This module provides geospatial API endpoints for map services,
spatial queries, and geographic data visualization.
"""

from flask import Flask, jsonify, request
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

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize database manager
db_manager = DatabaseManager()

@app.route('/api/geospatial/health', methods=['GET'])
def health_check():
    """Health check endpoint for geospatial API"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'service': 'climaris-geospatial-api'
    })

@app.route('/api/geospatial/stations', methods=['GET'])
def get_stations_geospatial():
    """Get climate stations with geospatial data"""
    try:
        # Get query parameters
        bounds = request.args.get('bounds')  # min_lat,min_lon,max_lat,max_lon
        zoom_level = int(request.args.get('zoom', 10))
        limit = int(request.args.get('limit', 1000))
        
        # Build spatial query
        query = """
        SELECT 
            station_id,
            station_name,
            latitude,
            longitude,
            elevation,
            country,
            climate_zone,
            station_type,
            status,
            ST_AsGeoJSON(ST_SetSRID(ST_MakePoint(longitude, latitude), 4326)) as geometry
        FROM bronze.climate_stations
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
        
        query += f" ORDER BY station_name LIMIT {limit}"
        
        result = db_manager.execute_query(query, params=params, fetch=True)
        
        if result is not None and not result.empty:
            stations = result.to_dict('records')
            
            # Convert to GeoJSON format
            geojson = {
                'type': 'FeatureCollection',
                'features': []
            }
            
            for station in stations:
                feature = {
                    'type': 'Feature',
                    'geometry': json.loads(station['geometry']) if station['geometry'] else None,
                    'properties': {
                        'station_id': station['station_id'],
                        'station_name': station['station_name'],
                        'elevation': station['elevation'],
                        'country': station['country'],
                        'climate_zone': station['climate_zone'],
                        'station_type': station['station_type'],
                        'status': station['status']
                    }
                }
                geojson['features'].append(feature)
            
            return jsonify({
                'success': True,
                'data': geojson,
                'count': len(stations),
                'bounds': bounds,
                'zoom_level': zoom_level
            })
        else:
            return jsonify({
                'success': True,
                'data': {
                    'type': 'FeatureCollection',
                    'features': []
                },
                'count': 0,
                'message': 'No stations found for the given bounds'
            })
            
    except Exception as e:
        logger.error(f"Error fetching geospatial stations: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/geospatial/measurements', methods=['GET'])
def get_measurements_geospatial():
    """Get climate measurements with geospatial data"""
    try:
        # Get query parameters
        bounds = request.args.get('bounds')
        measurement_type = request.args.get('type')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        limit = int(request.args.get('limit', 1000))
        
        # Build spatial query
        query = """
        SELECT 
            measurement_id,
            station_id,
            measurement_type,
            value,
            unit,
            timestamp,
            latitude,
            longitude,
            elevation,
            quality_score,
            validation_status,
            ST_AsGeoJSON(ST_SetSRID(ST_MakePoint(longitude, latitude), 4326)) as geometry
        FROM bronze.climate_measurements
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
        
        if measurement_type:
            query += " AND measurement_type = :measurement_type"
            params['measurement_type'] = measurement_type
        
        if start_date:
            query += " AND timestamp >= :start_date"
            params['start_date'] = start_date
        
        if end_date:
            query += " AND timestamp <= :end_date"
            params['end_date'] = end_date
        
        query += f" ORDER BY timestamp DESC LIMIT {limit}"
        
        result = db_manager.execute_query(query, params=params, fetch=True)
        
        if result is not None and not result.empty:
            measurements = result.to_dict('records')
            
            # Convert to GeoJSON format
            geojson = {
                'type': 'FeatureCollection',
                'features': []
            }
            
            for measurement in measurements:
                feature = {
                    'type': 'Feature',
                    'geometry': json.loads(measurement['geometry']) if measurement['geometry'] else None,
                    'properties': {
                        'measurement_id': str(measurement['measurement_id']),
                        'station_id': measurement['station_id'],
                        'measurement_type': measurement['measurement_type'],
                        'value': measurement['value'],
                        'unit': measurement['unit'],
                        'timestamp': measurement['timestamp'].isoformat() if measurement['timestamp'] else None,
                        'elevation': measurement['elevation'],
                        'quality_score': measurement['quality_score'],
                        'validation_status': measurement['validation_status']
                    }
                }
                geojson['features'].append(feature)
            
            return jsonify({
                'success': True,
                'data': geojson,
                'count': len(measurements),
                'filters': {
                    'bounds': bounds,
                    'measurement_type': measurement_type,
                    'start_date': start_date,
                    'end_date': end_date,
                    'limit': limit
                }
            })
        else:
            return jsonify({
                'success': True,
                'data': {
                    'type': 'FeatureCollection',
                    'features': []
                },
                'count': 0,
                'message': 'No measurements found for the given criteria'
            })
            
    except Exception as e:
        logger.error(f"Error fetching geospatial measurements: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/geospatial/risk-indicators', methods=['GET'])
def get_risk_indicators_geospatial():
    """Get climate risk indicators with geospatial data"""
    try:
        # Get query parameters
        bounds = request.args.get('bounds')
        risk_type = request.args.get('risk_type')
        risk_category = request.args.get('risk_category')
        limit = int(request.args.get('limit', 1000))
        
        # Build spatial query
        query = """
        SELECT 
            indicator_id,
            location_id,
            risk_type,
            risk_score,
            risk_category,
            confidence_level,
            calculation_date,
            latitude,
            longitude,
            elevation,
            geometry,
            metadata
        FROM gold.climate_risk_indicators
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
        
        if risk_type:
            query += " AND risk_type = :risk_type"
            params['risk_type'] = risk_type
        
        if risk_category:
            query += " AND risk_category = :risk_category"
            params['risk_category'] = risk_category
        
        query += f" ORDER BY risk_score DESC LIMIT {limit}"
        
        result = db_manager.execute_query(query, params=params, fetch=True)
        
        if result is not None and not result.empty:
            indicators = result.to_dict('records')
            
            # Convert to GeoJSON format
            geojson = {
                'type': 'FeatureCollection',
                'features': []
            }
            
            for indicator in indicators:
                # Use geometry if available, otherwise create point
                if indicator['geometry']:
                    geometry = json.loads(indicator['geometry'])
                else:
                    geometry = {
                        'type': 'Point',
                        'coordinates': [indicator['longitude'], indicator['latitude']]
                    }
                
                feature = {
                    'type': 'Feature',
                    'geometry': geometry,
                    'properties': {
                        'indicator_id': str(indicator['indicator_id']),
                        'location_id': indicator['location_id'],
                        'risk_type': indicator['risk_type'],
                        'risk_score': indicator['risk_score'],
                        'risk_category': indicator['risk_category'],
                        'confidence_level': indicator['confidence_level'],
                        'calculation_date': indicator['calculation_date'].isoformat() if indicator['calculation_date'] else None,
                        'elevation': indicator['elevation'],
                        'metadata': indicator['metadata']
                    }
                }
                geojson['features'].append(feature)
            
            return jsonify({
                'success': True,
                'data': geojson,
                'count': len(indicators),
                'filters': {
                    'bounds': bounds,
                    'risk_type': risk_type,
                    'risk_category': risk_category,
                    'limit': limit
                }
            })
        else:
            return jsonify({
                'success': True,
                'data': {
                    'type': 'FeatureCollection',
                    'features': []
                },
                'count': 0,
                'message': 'No risk indicators found for the given criteria'
            })
            
    except Exception as e:
        logger.error(f"Error fetching geospatial risk indicators: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/geospatial/heatmap', methods=['GET'])
def get_heatmap_data():
    """Get heatmap data for climate measurements"""
    try:
        # Get query parameters
        bounds = request.args.get('bounds')
        measurement_type = request.args.get('type', 'temperature')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        grid_size = float(request.args.get('grid_size', 0.1))  # Degrees
        
        # Build spatial query for heatmap
        query = """
        SELECT 
            ROUND(latitude / :grid_size) * :grid_size as grid_lat,
            ROUND(longitude / :grid_size) * :grid_size as grid_lon,
            AVG(value) as avg_value,
            COUNT(*) as point_count,
            MAX(value) as max_value,
            MIN(value) as min_value,
            STDDEV(value) as std_value
        FROM bronze.climate_measurements
        WHERE measurement_type = :measurement_type
        """
        
        params = {
            'grid_size': grid_size,
            'measurement_type': measurement_type
        }
        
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
        
        if start_date:
            query += " AND timestamp >= :start_date"
            params['start_date'] = start_date
        
        if end_date:
            query += " AND timestamp <= :end_date"
            params['end_date'] = end_date
        
        query += """
        GROUP BY grid_lat, grid_lon
        HAVING COUNT(*) >= 3
        ORDER BY avg_value DESC
        """
        
        result = db_manager.execute_query(query, params=params, fetch=True)
        
        if result is not None and not result.empty:
            heatmap_data = result.to_dict('records')
            
            # Convert to format suitable for heatmap visualization
            heatmap_points = []
            for point in heatmap_data:
                heatmap_points.append({
                    'lat': float(point['grid_lat']),
                    'lng': float(point['grid_lon']),
                    'value': float(point['avg_value']),
                    'count': int(point['point_count']),
                    'max_value': float(point['max_value']),
                    'min_value': float(point['min_value']),
                    'std_value': float(point['std_value']) if point['std_value'] else 0
                })
            
            return jsonify({
                'success': True,
                'data': heatmap_points,
                'count': len(heatmap_points),
                'grid_size': grid_size,
                'measurement_type': measurement_type,
                'filters': {
                    'bounds': bounds,
                    'start_date': start_date,
                    'end_date': end_date
                }
            })
        else:
            return jsonify({
                'success': True,
                'data': [],
                'count': 0,
                'message': 'No heatmap data found for the given criteria'
            })
            
    except Exception as e:
        logger.error(f"Error fetching heatmap data: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/geospatial/bounds', methods=['GET'])
def get_data_bounds():
    """Get bounds of all available data"""
    try:
        # Get bounds for stations
        stations_query = """
        SELECT 
            MIN(latitude) as min_lat,
            MAX(latitude) as max_lat,
            MIN(longitude) as min_lon,
            MAX(longitude) as max_lon
        FROM bronze.climate_stations
        """
        
        stations_result = db_manager.execute_query(stations_query, fetch=True)
        
        # Get bounds for measurements
        measurements_query = """
        SELECT 
            MIN(latitude) as min_lat,
            MAX(latitude) as max_lat,
            MIN(longitude) as min_lon,
            MAX(longitude) as max_lon
        FROM bronze.climate_measurements
        WHERE latitude IS NOT NULL AND longitude IS NOT NULL
        """
        
        measurements_result = db_manager.execute_query(measurements_query, fetch=True)
        
        bounds = {
            'stations': {
                'min_lat': None,
                'max_lat': None,
                'min_lon': None,
                'max_lon': None
            },
            'measurements': {
                'min_lat': None,
                'max_lat': None,
                'min_lon': None,
                'max_lon': None
            }
        }
        
        if stations_result is not None and not stations_result.empty:
            station = stations_result.iloc[0]
            bounds['stations'] = {
                'min_lat': float(station['min_lat']) if station['min_lat'] else None,
                'max_lat': float(station['max_lat']) if station['max_lat'] else None,
                'min_lon': float(station['min_lon']) if station['min_lon'] else None,
                'max_lon': float(station['max_lon']) if station['max_lon'] else None
            }
        
        if measurements_result is not None and not measurements_result.empty:
            measurement = measurements_result.iloc[0]
            bounds['measurements'] = {
                'min_lat': float(measurement['min_lat']) if measurement['min_lat'] else None,
                'max_lat': float(measurement['max_lat']) if measurement['max_lat'] else None,
                'min_lon': float(measurement['min_lon']) if measurement['min_lon'] else None,
                'max_lon': float(measurement['max_lon']) if measurement['max_lon'] else None
            }
        
        return jsonify({
            'success': True,
            'data': bounds
        })
        
    except Exception as e:
        logger.error(f"Error fetching data bounds: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/geospatial/statistics', methods=['GET'])
def get_geospatial_statistics():
    """Get geospatial statistics"""
    try:
        # Get measurement counts by region
        region_query = """
        SELECT 
            CASE 
                WHEN latitude >= 60 THEN 'Arctic'
                WHEN latitude >= 30 THEN 'Temperate North'
                WHEN latitude >= 0 THEN 'Tropical'
                WHEN latitude >= -30 THEN 'Temperate South'
                ELSE 'Antarctic'
            END as region,
            measurement_type,
            COUNT(*) as measurement_count,
            AVG(value) as avg_value,
            MIN(value) as min_value,
            MAX(value) as max_value
        FROM bronze.climate_measurements
        WHERE latitude IS NOT NULL AND longitude IS NOT NULL
        GROUP BY region, measurement_type
        ORDER BY region, measurement_type
        """
        
        region_result = db_manager.execute_query(region_query, fetch=True)
        
        # Get station distribution
        station_query = """
        SELECT 
            country,
            climate_zone,
            COUNT(*) as station_count
        FROM bronze.climate_stations
        GROUP BY country, climate_zone
        ORDER BY station_count DESC
        """
        
        station_result = db_manager.execute_query(station_query, fetch=True)
        
        statistics = {
            'regions': region_result.to_dict('records') if region_result is not None else [],
            'stations': station_result.to_dict('records') if station_result is not None else []
        }
        
        return jsonify({
            'success': True,
            'data': statistics
        })
        
    except Exception as e:
        logger.error(f"Error fetching geospatial statistics: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    logger.info("Starting Climaris Geospatial API...")
    app.run(host='0.0.0.0', port=5003, debug=True)
