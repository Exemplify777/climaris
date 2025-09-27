"""
Data Export Module for Climaris

This module provides data export functionality for various formats
including CSV, JSON, Excel, and geospatial formats.
"""

import logging
import pandas as pd
import json
import csv
import io
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Union, BinaryIO
from pathlib import Path
import zipfile
import tempfile
import os

logger = logging.getLogger(__name__)

class DataExporter:
    """Data exporter for various formats"""
    
    def __init__(self, db_manager):
        """
        Initialize data exporter
        
        Args:
            db_manager: Database manager instance
        """
        self.db_manager = db_manager
        logger.info("DataExporter initialized")
    
    def export_climate_measurements(self, filters: Dict[str, Any] = None, 
                                  format: str = 'csv') -> Union[str, bytes]:
        """
        Export climate measurements
        
        Args:
            filters: Filter parameters
            format: Export format (csv, json, excel, geojson)
            
        Returns:
            Exported data as string or bytes
        """
        try:
            # Build query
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
                source_system,
                quality_score,
                validation_status,
                metadata
            FROM bronze.climate_measurements
            WHERE 1=1
            """
            
            params = {}
            
            if filters and filters is not None:
                if 'station_id' in filters:
                    query += " AND station_id = :station_id"
                    params['station_id'] = filters['station_id']
                
                if 'measurement_type' in filters:
                    query += " AND measurement_type = :measurement_type"
                    params['measurement_type'] = filters['measurement_type']
                
                if 'start_date' in filters:
                    query += " AND timestamp >= :start_date"
                    params['start_date'] = filters['start_date']
                
                if 'end_date' in filters:
                    query += " AND timestamp <= :end_date"
                    params['end_date'] = filters['end_date']
                
                if 'min_quality_score' in filters:
                    query += " AND quality_score >= :min_quality_score"
                    params['min_quality_score'] = filters['min_quality_score']
            
            query += " ORDER BY timestamp DESC"
            
            # Add limit if specified
            if filters and 'limit' in filters:
                query += f" LIMIT {filters['limit']}"
            
            # Execute query
            result = self.db_manager.execute_query(query, params=params, fetch=True)
            
            if result is None or result.empty:
                return self._empty_export(format)
            
            # Convert to requested format
            if format == 'csv':
                return self._export_to_csv(result)
            elif format == 'json':
                return self._export_to_json(result)
            elif format == 'excel':
                return self._export_to_excel(result)
            elif format == 'geojson':
                return self._export_to_geojson(result)
            else:
                raise ValueError(f"Unsupported format: {format}")
                
        except Exception as e:
            logger.error(f"Error exporting climate measurements: {e}")
            raise
    
    def export_climate_stations(self, filters: Dict[str, Any] = None, 
                              format: str = 'csv') -> Union[str, bytes]:
        """
        Export climate stations
        
        Args:
            filters: Filter parameters
            format: Export format (csv, json, excel, geojson)
            
        Returns:
            Exported data as string or bytes
        """
        try:
            # Build query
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
                installation_date,
                last_maintenance,
                metadata
            FROM bronze.climate_stations
            WHERE 1=1
            """
            
            params = {}
            
            if filters and filters is not None:
                if 'country' in filters:
                    query += " AND country = :country"
                    params['country'] = filters['country']
                
                if 'climate_zone' in filters:
                    query += " AND climate_zone = :climate_zone"
                    params['climate_zone'] = filters['climate_zone']
                
                if 'status' in filters:
                    query += " AND status = :status"
                    params['status'] = filters['status']
            
            query += " ORDER BY station_name"
            
            # Execute query
            result = self.db_manager.execute_query(query, params=params, fetch=True)
            
            if result is None or result.empty:
                return self._empty_export(format)
            
            # Convert to requested format
            if format == 'csv':
                return self._export_to_csv(result)
            elif format == 'json':
                return self._export_to_json(result)
            elif format == 'excel':
                return self._export_to_excel(result)
            elif format == 'geojson':
                return self._export_to_geojson(result)
            else:
                raise ValueError(f"Unsupported format: {format}")
                
        except Exception as e:
            logger.error(f"Error exporting climate stations: {e}")
            raise
    
    def export_risk_indicators(self, filters: Dict[str, Any] = None, 
                             format: str = 'csv') -> Union[str, bytes]:
        """
        Export climate risk indicators
        
        Args:
            filters: Filter parameters
            format: Export format (csv, json, excel, geojson)
            
        Returns:
            Exported data as string or bytes
        """
        try:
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
                latitude,
                longitude,
                elevation,
                geometry,
                metadata
            FROM gold.climate_risk_indicators
            WHERE 1=1
            """
            
            params = {}
            
            if filters and filters is not None:
                if 'risk_type' in filters:
                    query += " AND risk_type = :risk_type"
                    params['risk_type'] = filters['risk_type']
                
                if 'risk_category' in filters:
                    query += " AND risk_category = :risk_category"
                    params['risk_category'] = filters['risk_category']
                
                if 'min_risk_score' in filters:
                    query += " AND risk_score >= :min_risk_score"
                    params['min_risk_score'] = filters['min_risk_score']
                
                if 'start_date' in filters:
                    query += " AND calculation_date >= :start_date"
                    params['start_date'] = filters['start_date']
                
                if 'end_date' in filters:
                    query += " AND calculation_date <= :end_date"
                    params['end_date'] = filters['end_date']
            
            query += " ORDER BY risk_score DESC"
            
            # Add limit if specified
            if filters and 'limit' in filters:
                query += f" LIMIT {filters['limit']}"
            
            # Execute query
            result = self.db_manager.execute_query(query, params=params, fetch=True)
            
            if result is None or result.empty:
                return self._empty_export(format)
            
            # Convert to requested format
            if format == 'csv':
                return self._export_to_csv(result)
            elif format == 'json':
                return self._export_to_json(result)
            elif format == 'excel':
                return self._export_to_excel(result)
            elif format == 'geojson':
                return self._export_to_geojson(result)
            else:
                raise ValueError(f"Unsupported format: {format}")
                
        except Exception as e:
            logger.error(f"Error exporting risk indicators: {e}")
            raise
    
    def export_climate_statistics(self, filters: Dict[str, Any] = None, 
                                format: str = 'csv') -> Union[str, bytes]:
        """
        Export climate statistics
        
        Args:
            filters: Filter parameters
            format: Export format (csv, json, excel)
            
        Returns:
            Exported data as string or bytes
        """
        try:
            # Build query
            query = """
            SELECT 
                stat_id,
                location_id,
                stat_type,
                measurement_type,
                time_period,
                start_date,
                end_date,
                mean_value,
                min_value,
                max_value,
                median_value,
                std_deviation,
                variance,
                percentile_25,
                percentile_75,
                percentile_90,
                percentile_95,
                percentile_99,
                data_points_count,
                latitude,
                longitude,
                elevation,
                geometry,
                calculation_method,
                metadata
            FROM gold.climate_statistics
            WHERE 1=1
            """
            
            params = {}
            
            if filters and filters is not None:
                if 'stat_type' in filters:
                    query += " AND stat_type = :stat_type"
                    params['stat_type'] = filters['stat_type']
                
                if 'measurement_type' in filters:
                    query += " AND measurement_type = :measurement_type"
                    params['measurement_type'] = filters['measurement_type']
                
                if 'time_period' in filters:
                    query += " AND time_period = :time_period"
                    params['time_period'] = filters['time_period']
            
            query += " ORDER BY end_date DESC"
            
            # Execute query
            result = self.db_manager.execute_query(query, params=params, fetch=True)
            
            if result is None or result.empty:
                return self._empty_export(format)
            
            # Convert to requested format
            if format == 'csv':
                return self._export_to_csv(result)
            elif format == 'json':
                return self._export_to_json(result)
            elif format == 'excel':
                return self._export_to_excel(result)
            else:
                raise ValueError(f"Unsupported format: {format}")
                
        except Exception as e:
            logger.error(f"Error exporting climate statistics: {e}")
            raise
    
    def export_ml_predictions(self, filters: Dict[str, Any] = None, 
                            format: str = 'csv') -> Union[str, bytes]:
        """
        Export ML predictions
        
        Args:
            filters: Filter parameters
            format: Export format (csv, json, excel)
            
        Returns:
            Exported data as string or bytes
        """
        try:
            # Build query
            query = """
            SELECT 
                p.prediction_id,
                p.model_id,
                m.model_name,
                m.model_type,
                p.prediction_type,
                p.prediction_value,
                p.prediction_confidence,
                p.prediction_interval_lower,
                p.prediction_interval_upper,
                p.location_id,
                p.latitude,
                p.longitude,
                p.prediction_date,
                p.target_date,
                p.actual_value,
                p.prediction_error,
                p.metadata
            FROM ml.ml_predictions p
            JOIN ml.ml_models m ON p.model_id = m.model_id
            WHERE 1=1
            """
            
            params = {}
            
            if filters and filters is not None:
                if 'model_name' in filters:
                    query += " AND m.model_name = :model_name"
                    params['model_name'] = filters['model_name']
                
                if 'prediction_type' in filters:
                    query += " AND p.prediction_type = :prediction_type"
                    params['prediction_type'] = filters['prediction_type']
                
                if 'start_date' in filters:
                    query += " AND p.prediction_date >= :start_date"
                    params['start_date'] = filters['start_date']
                
                if 'end_date' in filters:
                    query += " AND p.prediction_date <= :end_date"
                    params['end_date'] = filters['end_date']
            
            query += " ORDER BY p.prediction_date DESC"
            
            # Execute query
            result = self.db_manager.execute_query(query, params=params, fetch=True)
            
            if result is None or result.empty:
                return self._empty_export(format)
            
            # Convert to requested format
            if format == 'csv':
                return self._export_to_csv(result)
            elif format == 'json':
                return self._export_to_json(result)
            elif format == 'excel':
                return self._export_to_excel(result)
            else:
                raise ValueError(f"Unsupported format: {format}")
                
        except Exception as e:
            logger.error(f"Error exporting ML predictions: {e}")
            raise
    
    def export_full_dataset(self, filters: Dict[str, Any] = None, 
                          format: str = 'zip') -> bytes:
        """
        Export full dataset as a ZIP file
        
        Args:
            filters: Filter parameters
            format: Export format (zip)
            
        Returns:
            ZIP file as bytes
        """
        try:
            # Create temporary directory
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_path = Path(temp_dir)
                
                # Export different data types
                datasets = {
                    'climate_measurements': self.export_climate_measurements(filters, 'csv'),
                    'climate_stations': self.export_climate_stations(filters, 'csv'),
                    'risk_indicators': self.export_risk_indicators(filters, 'csv'),
                    'climate_statistics': self.export_climate_statistics(filters, 'csv'),
                    'ml_predictions': self.export_ml_predictions(filters, 'csv')
                }
                
                # Write datasets to files
                for name, data in datasets.items():
                    file_path = temp_path / f"{name}.csv"
                    with open(file_path, 'w', newline='', encoding='utf-8') as f:
                        f.write(data)
                
                # Create metadata file
                metadata = {
                    'export_timestamp': datetime.now().isoformat(),
                    'filters_applied': filters or {},
                    'datasets_included': list(datasets.keys()),
                    'total_records': sum(len(data.split('\n')) - 1 for data in datasets.values() if isinstance(data, str))
                }
                
                metadata_path = temp_path / 'metadata.json'
                with open(metadata_path, 'w') as f:
                    json.dump(metadata, f, indent=2)
                
                # Create ZIP file
                zip_buffer = io.BytesIO()
                with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                    for file_path in temp_path.glob('*'):
                        zip_file.write(file_path, file_path.name)
                
                return zip_buffer.getvalue()
                
        except Exception as e:
            logger.error(f"Error exporting full dataset: {e}")
            raise
    
    def _export_to_csv(self, df: pd.DataFrame) -> str:
        """Export DataFrame to CSV format"""
        return df.to_csv(index=False)
    
    def _export_to_json(self, df: pd.DataFrame) -> str:
        """Export DataFrame to JSON format"""
        return df.to_json(orient='records', date_format='iso')
    
    def _export_to_excel(self, df: pd.DataFrame) -> bytes:
        """Export DataFrame to Excel format"""
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Data')
        return buffer.getvalue()
    
    def _export_to_geojson(self, df: pd.DataFrame) -> str:
        """Export DataFrame to GeoJSON format"""
        features = []
        
        for _, row in df.iterrows():
            if pd.notna(row.get('latitude')) and pd.notna(row.get('longitude')):
                feature = {
                    'type': 'Feature',
                    'geometry': {
                        'type': 'Point',
                        'coordinates': [float(row['longitude']), float(row['latitude'])]
                    },
                    'properties': {k: v for k, v in row.items() 
                                 if k not in ['latitude', 'longitude', 'geometry']}
                }
                features.append(feature)
        
        geojson = {
            'type': 'FeatureCollection',
            'features': features
        }
        
        return json.dumps(geojson, indent=2)
    
    def _empty_export(self, format: str) -> Union[str, bytes]:
        """Return empty export for the specified format"""
        if format == 'csv':
            return "No data available"
        elif format == 'json':
            return json.dumps([])
        elif format == 'excel':
            return self._export_to_excel(pd.DataFrame())
        elif format == 'geojson':
            return json.dumps({
                'type': 'FeatureCollection',
                'features': []
            })
        else:
            return "No data available"
    
    def get_export_formats(self) -> List[str]:
        """Get list of supported export formats"""
        return ['csv', 'json', 'excel', 'geojson']
    
    def get_export_info(self, data_type: str) -> Dict[str, Any]:
        """Get export information for a data type"""
        info = {
            'climate_measurements': {
                'description': 'Climate measurement data from monitoring stations',
                'formats': ['csv', 'json', 'excel', 'geojson'],
                'filters': ['station_id', 'measurement_type', 'start_date', 'end_date', 'min_quality_score']
            },
            'climate_stations': {
                'description': 'Climate monitoring station information',
                'formats': ['csv', 'json', 'excel', 'geojson'],
                'filters': ['country', 'climate_zone', 'status']
            },
            'risk_indicators': {
                'description': 'Climate risk indicators and assessments',
                'formats': ['csv', 'json', 'excel', 'geojson'],
                'filters': ['risk_type', 'risk_category', 'min_risk_score', 'start_date', 'end_date']
            },
            'climate_statistics': {
                'description': 'Statistical summaries of climate data',
                'formats': ['csv', 'json', 'excel'],
                'filters': ['stat_type', 'measurement_type', 'time_period']
            },
            'ml_predictions': {
                'description': 'Machine learning model predictions',
                'formats': ['csv', 'json', 'excel'],
                'filters': ['model_name', 'prediction_type', 'start_date', 'end_date']
            }
        }
        
        return info.get(data_type, {})
