"""
Data Validation Module for Climaris

This module provides comprehensive data validation rules and quality checks
for climate data in the Climaris platform.
"""

import logging
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any, List, Tuple, Optional
import re

logger = logging.getLogger(__name__)

class ClimateDataValidator:
    """Validator for climate data quality and consistency"""
    
    def __init__(self):
        """Initialize the data validator"""
        self.validation_rules = self._load_validation_rules()
        logger.info("ClimateDataValidator initialized")
    
    def _load_validation_rules(self) -> Dict[str, Any]:
        """Load validation rules for different data types"""
        return {
            'temperature': {
                'min_value': -89.2,  # Lowest recorded temperature on Earth
                'max_value': 56.7,   # Highest recorded temperature on Earth
                'required': True,
                'data_type': 'float'
            },
            'humidity': {
                'min_value': 0.0,
                'max_value': 100.0,
                'required': True,
                'data_type': 'float'
            },
            'pressure': {
                'min_value': 870.0,  # Lowest recorded atmospheric pressure
                'max_value': 1085.0, # Highest recorded atmospheric pressure
                'required': True,
                'data_type': 'float'
            },
            'wind_speed': {
                'min_value': 0.0,
                'max_value': 150.0,  # Extreme wind speed threshold
                'required': False,
                'data_type': 'float'
            },
            'precipitation': {
                'min_value': 0.0,
                'max_value': 2000.0, # Extreme precipitation threshold (mm/day)
                'required': False,
                'data_type': 'float'
            },
            'latitude': {
                'min_value': -90.0,
                'max_value': 90.0,
                'required': True,
                'data_type': 'float'
            },
            'longitude': {
                'min_value': -180.0,
                'max_value': 180.0,
                'required': True,
                'data_type': 'float'
            },
            'elevation': {
                'min_value': -500.0,  # Below sea level
                'max_value': 9000.0,  # Mount Everest height
                'required': False,
                'data_type': 'float'
            }
        }
    
    def validate_climate_measurement(self, measurement: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate a single climate measurement
        
        Args:
            measurement: Dictionary containing measurement data
            
        Returns:
            Dictionary with validation results
        """
        validation_result = {
            'is_valid': True,
            'errors': [],
            'warnings': [],
            'quality_score': 1.0
        }
        
        # Check required fields
        for field, rules in self.validation_rules.items():
            if rules['required'] and field not in measurement:
                validation_result['errors'].append(f"Missing required field: {field}")
                validation_result['is_valid'] = False
                validation_result['quality_score'] = 0.0
        
        if not validation_result['is_valid']:
            return validation_result
        
        # Validate each field
        for field, value in measurement.items():
            if field in self.validation_rules:
                field_result = self._validate_field(field, value)
                validation_result['errors'].extend(field_result['errors'])
                validation_result['warnings'].extend(field_result['warnings'])
                
                if field_result['errors']:
                    validation_result['is_valid'] = False
                    validation_result['quality_score'] *= 0.5
                elif field_result['warnings']:
                    validation_result['quality_score'] *= 0.9
        
        # Validate data consistency
        consistency_result = self._validate_consistency(measurement)
        validation_result['errors'].extend(consistency_result['errors'])
        validation_result['warnings'].extend(consistency_result['warnings'])
        
        if consistency_result['errors']:
            validation_result['is_valid'] = False
            validation_result['quality_score'] *= 0.7
        
        return validation_result
    
    def _validate_field(self, field_name: str, value: Any) -> Dict[str, List[str]]:
        """Validate a single field value"""
        result = {'errors': [], 'warnings': []}
        
        if value is None or pd.isna(value):
            if self.validation_rules[field_name]['required']:
                result['errors'].append(f"{field_name} is required but is null")
            return result
        
        rules = self.validation_rules[field_name]
        
        # Type validation
        try:
            if rules['data_type'] == 'float':
                value = float(value)
            elif rules['data_type'] == 'int':
                value = int(value)
        except (ValueError, TypeError):
            result['errors'].append(f"{field_name} must be of type {rules['data_type']}")
            return result
        
        # Range validation
        if value < rules['min_value']:
            result['errors'].append(
                f"{field_name} value {value} is below minimum {rules['min_value']}"
            )
        elif value > rules['max_value']:
            result['errors'].append(
                f"{field_name} value {value} is above maximum {rules['max_value']}"
            )
        
        # Specific field validations
        if field_name == 'temperature':
            if value < -50 or value > 50:
                result['warnings'].append(f"Temperature {value}°C is extreme")
        
        elif field_name == 'humidity':
            if value > 95:
                result['warnings'].append(f"Humidity {value}% is very high")
        
        elif field_name == 'pressure':
            if value < 950 or value > 1050:
                result['warnings'].append(f"Pressure {value} hPa is extreme")
        
        elif field_name == 'wind_speed':
            if value > 50:
                result['warnings'].append(f"Wind speed {value} m/s is very high")
        
        return result
    
    def _validate_consistency(self, measurement: Dict[str, Any]) -> Dict[str, List[str]]:
        """Validate data consistency across fields"""
        result = {'errors': [], 'warnings': []}
        
        # Check temperature-humidity consistency
        if 'temperature' in measurement and 'humidity' in measurement:
            temp = measurement['temperature']
            humidity = measurement['humidity']
            
            # High humidity with very low temperature might indicate sensor issues
            if temp < -20 and humidity > 80:
                result['warnings'].append(
                    "High humidity with very low temperature may indicate sensor issues"
                )
        
        # Check pressure-elevation consistency
        if 'pressure' in measurement and 'elevation' in measurement:
            pressure = measurement['pressure']
            elevation = measurement['elevation']
            
            # Rough pressure-elevation relationship check
            expected_pressure = 1013.25 * (1 - 0.0065 * elevation / 288.15) ** 5.255
            pressure_diff = abs(pressure - expected_pressure)
            
            if pressure_diff > 50:  # 50 hPa difference threshold
                result['warnings'].append(
                    f"Pressure {pressure} hPa doesn't match elevation {elevation}m "
                    f"(expected ~{expected_pressure:.1f} hPa)"
                )
        
        # Check coordinate consistency
        if 'latitude' in measurement and 'longitude' in measurement:
            lat = measurement['latitude']
            lon = measurement['longitude']
            
            # Check for impossible coordinates
            if lat == 0 and lon == 0:
                result['warnings'].append("Coordinates (0,0) may indicate missing location data")
        
        return result
    
    def validate_batch(self, measurements: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Validate a batch of climate measurements
        
        Args:
            measurements: List of measurement dictionaries
            
        Returns:
            Dictionary with batch validation results
        """
        batch_result = {
            'total_measurements': len(measurements),
            'valid_measurements': 0,
            'invalid_measurements': 0,
            'overall_quality_score': 0.0,
            'common_errors': {},
            'common_warnings': {},
            'detailed_results': []
        }
        
        if not measurements:
            return batch_result
        
        error_counts = {}
        warning_counts = {}
        quality_scores = []
        
        for i, measurement in enumerate(measurements):
            result = self.validate_climate_measurement(measurement)
            batch_result['detailed_results'].append({
                'index': i,
                'measurement': measurement,
                'validation': result
            })
            
            if result['is_valid']:
                batch_result['valid_measurements'] += 1
            else:
                batch_result['invalid_measurements'] += 1
            
            quality_scores.append(result['quality_score'])
            
            # Count common errors and warnings
            for error in result['errors']:
                error_counts[error] = error_counts.get(error, 0) + 1
            
            for warning in result['warnings']:
                warning_counts[warning] = warning_counts.get(warning, 0) + 1
        
        batch_result['overall_quality_score'] = np.mean(quality_scores)
        batch_result['common_errors'] = error_counts
        batch_result['common_warnings'] = warning_counts
        
        return batch_result
    
    def validate_temporal_consistency(self, measurements: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Validate temporal consistency of measurements
        
        Args:
            measurements: List of measurements with timestamps
            
        Returns:
            Dictionary with temporal validation results
        """
        result = {
            'is_temporally_consistent': True,
            'gaps': [],
            'duplicates': [],
            'out_of_order': [],
            'anomalies': []
        }
        
        if len(measurements) < 2:
            return result
        
        # Sort by timestamp
        sorted_measurements = sorted(
            measurements, 
            key=lambda x: pd.to_datetime(x.get('timestamp', ''))
        )
        
        # Check for duplicates
        timestamps = [m.get('timestamp') for m in sorted_measurements]
        seen_timestamps = set()
        for i, timestamp in enumerate(timestamps):
            if timestamp in seen_timestamps:
                result['duplicates'].append({
                    'index': i,
                    'timestamp': timestamp
                })
            seen_timestamps.add(timestamp)
        
        # Check for gaps and out-of-order timestamps
        for i in range(1, len(sorted_measurements)):
            prev_time = pd.to_datetime(sorted_measurements[i-1].get('timestamp', ''))
            curr_time = pd.to_datetime(sorted_measurements[i].get('timestamp', ''))
            
            time_diff = (curr_time - prev_time).total_seconds()
            
            # Check for out-of-order timestamps
            if time_diff < 0:
                result['out_of_order'].append({
                    'index': i,
                    'timestamp': curr_time,
                    'previous_timestamp': prev_time
                })
                result['is_temporally_consistent'] = False
            
            # Check for large gaps (more than 24 hours)
            elif time_diff > 86400:  # 24 hours in seconds
                result['gaps'].append({
                    'index': i,
                    'gap_duration_hours': time_diff / 3600,
                    'timestamp': curr_time,
                    'previous_timestamp': prev_time
                })
        
        return result
    
    def generate_quality_report(self, validation_results: Dict[str, Any]) -> str:
        """
        Generate a human-readable quality report
        
        Args:
            validation_results: Results from batch validation
            
        Returns:
            Formatted quality report string
        """
        report = []
        report.append("=" * 60)
        report.append("CLIMARIS DATA QUALITY REPORT")
        report.append("=" * 60)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        # Summary
        report.append("SUMMARY:")
        report.append(f"  Total measurements: {validation_results['total_measurements']}")
        report.append(f"  Valid measurements: {validation_results['valid_measurements']}")
        report.append(f"  Invalid measurements: {validation_results['invalid_measurements']}")
        report.append(f"  Overall quality score: {validation_results['overall_quality_score']:.2f}")
        report.append("")
        
        # Common errors
        if validation_results['common_errors']:
            report.append("COMMON ERRORS:")
            for error, count in sorted(validation_results['common_errors'].items(), 
                                    key=lambda x: x[1], reverse=True):
                report.append(f"  {count:3d}x {error}")
            report.append("")
        
        # Common warnings
        if validation_results['common_warnings']:
            report.append("COMMON WARNINGS:")
            for warning, count in sorted(validation_results['common_warnings'].items(), 
                                      key=lambda x: x[1], reverse=True):
                report.append(f"  {count:3d}x {warning}")
            report.append("")
        
        # Quality assessment
        quality_score = validation_results['overall_quality_score']
        if quality_score >= 0.9:
            assessment = "EXCELLENT"
        elif quality_score >= 0.7:
            assessment = "GOOD"
        elif quality_score >= 0.5:
            assessment = "FAIR"
        else:
            assessment = "POOR"
        
        report.append(f"QUALITY ASSESSMENT: {assessment}")
        report.append("=" * 60)
        
        return "\n".join(report)
