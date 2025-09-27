"""
Custom Prometheus Metrics for Climaris

This module provides custom metrics for monitoring climate data
and platform performance.
"""

import logging
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from prometheus_client import Counter, Histogram, Gauge, Summary, Info, CollectorRegistry
import psutil

logger = logging.getLogger(__name__)

class ClimateMetrics:
    """Custom metrics for climate data monitoring"""
    
    def __init__(self, registry: CollectorRegistry = None):
        """
        Initialize climate metrics
        
        Args:
            registry: Prometheus collector registry
        """
        self.registry = registry or CollectorRegistry()
        
        # Data ingestion metrics
        self.data_ingestion_total = Counter(
            'climaris_data_ingestion_total',
            'Total number of data ingestion operations',
            ['source_system', 'status'],
            registry=self.registry
        )
        
        self.data_ingestion_duration = Histogram(
            'climaris_data_ingestion_duration_seconds',
            'Duration of data ingestion operations',
            ['source_system'],
            buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0, 60.0],
            registry=self.registry
        )
        
        self.data_quality_score = Gauge(
            'climaris_data_quality_score',
            'Data quality score (0-1)',
            ['data_layer'],
            registry=self.registry
        )
        
        # Climate data metrics
        self.temperature_measurements = Gauge(
            'climaris_temperature_celsius',
            'Temperature measurements in Celsius',
            ['station_id', 'location'],
            registry=self.registry
        )
        
        self.humidity_measurements = Gauge(
            'climaris_humidity_percent',
            'Humidity measurements in percentage',
            ['station_id', 'location'],
            registry=self.registry
        )
        
        self.pressure_measurements = Gauge(
            'climaris_pressure_hpa',
            'Atmospheric pressure measurements in hPa',
            ['station_id', 'location'],
            registry=self.registry
        )
        
        self.wind_speed_measurements = Gauge(
            'climaris_wind_speed_ms',
            'Wind speed measurements in m/s',
            ['station_id', 'location'],
            registry=self.registry
        )
        
        self.precipitation_measurements = Gauge(
            'climaris_precipitation_mm',
            'Precipitation measurements in mm',
            ['station_id', 'location'],
            registry=self.registry
        )
        
        # Risk indicators
        self.climate_risk_score = Gauge(
            'climaris_climate_risk_score',
            'Climate risk score (0-1)',
            ['location', 'risk_type'],
            registry=self.registry
        )
        
        self.extreme_weather_events = Counter(
            'climaris_extreme_weather_events_total',
            'Total number of extreme weather events',
            ['event_type', 'severity'],
            registry=self.registry
        )
        
        # Data pipeline metrics
        self.data_processing_duration = Histogram(
            'climaris_data_processing_duration_seconds',
            'Duration of data processing operations',
            ['pipeline_stage'],
            buckets=[1.0, 5.0, 10.0, 30.0, 60.0, 300.0, 600.0, 1800.0],
            registry=self.registry
        )
        
        self.data_validation_errors = Counter(
            'climaris_data_validation_errors_total',
            'Total number of data validation errors',
            ['validation_rule', 'data_layer'],
            registry=self.registry
        )
        
        self.data_transformation_errors = Counter(
            'climaris_data_transformation_errors_total',
            'Total number of data transformation errors',
            ['transformation_type', 'data_layer'],
            registry=self.registry
        )
        
        # API metrics
        self.api_requests_total = Counter(
            'climaris_api_requests_total',
            'Total number of API requests',
            ['method', 'endpoint', 'status_code'],
            registry=self.registry
        )
        
        self.api_request_duration = Histogram(
            'climaris_api_request_duration_seconds',
            'Duration of API requests',
            ['method', 'endpoint'],
            buckets=[0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0],
            registry=self.registry
        )
        
        self.api_active_connections = Gauge(
            'climaris_api_active_connections',
            'Number of active API connections',
            registry=self.registry
        )
        
        # Database metrics
        self.database_connections = Gauge(
            'climaris_database_connections',
            'Number of database connections',
            ['database', 'status'],
            registry=self.registry
        )
        
        self.database_query_duration = Histogram(
            'climaris_database_query_duration_seconds',
            'Duration of database queries',
            ['query_type'],
            buckets=[0.001, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0],
            registry=self.registry
        )
        
        self.database_errors = Counter(
            'climaris_database_errors_total',
            'Total number of database errors',
            ['error_type', 'database'],
            registry=self.registry
        )
        
        # System metrics
        self.system_cpu_usage = Gauge(
            'climaris_system_cpu_usage_percent',
            'System CPU usage percentage',
            ['cpu_core'],
            registry=self.registry
        )
        
        self.system_memory_usage = Gauge(
            'climaris_system_memory_usage_bytes',
            'System memory usage in bytes',
            ['memory_type'],
            registry=self.registry
        )
        
        self.system_disk_usage = Gauge(
            'climaris_system_disk_usage_bytes',
            'System disk usage in bytes',
            ['mountpoint'],
            registry=self.registry
        )
        
        # Alert metrics
        self.alerts_total = Counter(
            'climaris_alerts_total',
            'Total number of alerts',
            ['alert_type', 'severity', 'status'],
            registry=self.registry
        )
        
        self.active_alerts = Gauge(
            'climaris_active_alerts',
            'Number of active alerts',
            ['alert_type', 'severity'],
            registry=self.registry
        )
        
        # ML metrics
        self.ml_model_training_duration = Histogram(
            'climaris_ml_model_training_duration_seconds',
            'Duration of ML model training',
            ['model_type'],
            buckets=[60.0, 300.0, 600.0, 1800.0, 3600.0, 7200.0, 14400.0, 28800.0],
            registry=self.registry
        )
        
        self.ml_model_accuracy = Gauge(
            'climaris_ml_model_accuracy',
            'ML model accuracy score',
            ['model_type', 'model_version'],
            registry=self.registry
        )
        
        self.ml_predictions_total = Counter(
            'climaris_ml_predictions_total',
            'Total number of ML predictions',
            ['model_type', 'prediction_type'],
            registry=self.registry
        )
        
        # Geospatial metrics
        self.geospatial_requests_total = Counter(
            'climaris_geospatial_requests_total',
            'Total number of geospatial requests',
            ['service_type', 'format'],
            registry=self.registry
        )
        
        self.geospatial_data_size = Gauge(
            'climaris_geospatial_data_size_bytes',
            'Size of geospatial data in bytes',
            ['data_type'],
            registry=self.registry
        )
        
        # Platform info
        self.platform_info = Info(
            'climaris_platform_info',
            'Information about the Climaris platform',
            registry=self.registry
        )
        
        # Set platform info
        self.platform_info.info({
            'version': '1.0.0',
            'environment': 'development',
            'python_version': '3.9',
            'startup_time': datetime.now().isoformat()
        })
        
        logger.info("ClimateMetrics initialized")
    
    def record_data_ingestion(self, source_system: str, status: str, duration: float):
        """Record data ingestion metrics"""
        self.data_ingestion_total.labels(
            source_system=source_system,
            status=status
        ).inc()
        
        self.data_ingestion_duration.labels(
            source_system=source_system
        ).observe(duration)
    
    def record_data_quality(self, data_layer: str, quality_score: float):
        """Record data quality metrics"""
        self.data_quality_score.labels(data_layer=data_layer).set(quality_score)
    
    def record_climate_measurement(self, measurement_type: str, value: float, 
                                 station_id: str, location: str):
        """Record climate measurement metrics"""
        if measurement_type == 'temperature':
            self.temperature_measurements.labels(
                station_id=station_id,
                location=location
            ).set(value)
        elif measurement_type == 'humidity':
            self.humidity_measurements.labels(
                station_id=station_id,
                location=location
            ).set(value)
        elif measurement_type == 'pressure':
            self.pressure_measurements.labels(
                station_id=station_id,
                location=location
            ).set(value)
        elif measurement_type == 'wind_speed':
            self.wind_speed_measurements.labels(
                station_id=station_id,
                location=location
            ).set(value)
        elif measurement_type == 'precipitation':
            self.precipitation_measurements.labels(
                station_id=station_id,
                location=location
            ).set(value)
    
    def record_climate_risk(self, location: str, risk_type: str, risk_score: float):
        """Record climate risk metrics"""
        self.climate_risk_score.labels(
            location=location,
            risk_type=risk_type
        ).set(risk_score)
    
    def record_extreme_weather_event(self, event_type: str, severity: str):
        """Record extreme weather event"""
        self.extreme_weather_events.labels(
            event_type=event_type,
            severity=severity
        ).inc()
    
    def record_data_processing(self, pipeline_stage: str, duration: float):
        """Record data processing metrics"""
        self.data_processing_duration.labels(
            pipeline_stage=pipeline_stage
        ).observe(duration)
    
    def record_validation_error(self, validation_rule: str, data_layer: str):
        """Record data validation error"""
        self.data_validation_errors.labels(
            validation_rule=validation_rule,
            data_layer=data_layer
        ).inc()
    
    def record_transformation_error(self, transformation_type: str, data_layer: str):
        """Record data transformation error"""
        self.data_transformation_errors.labels(
            transformation_type=transformation_type,
            data_layer=data_layer
        ).inc()
    
    def record_api_request(self, method: str, endpoint: str, status_code: int, duration: float):
        """Record API request metrics"""
        self.api_requests_total.labels(
            method=method,
            endpoint=endpoint,
            status_code=status_code
        ).inc()
        
        self.api_request_duration.labels(
            method=method,
            endpoint=endpoint
        ).observe(duration)
    
    def record_database_query(self, query_type: str, duration: float):
        """Record database query metrics"""
        self.database_query_duration.labels(
            query_type=query_type
        ).observe(duration)
    
    def record_database_error(self, error_type: str, database: str):
        """Record database error"""
        self.database_errors.labels(
            error_type=error_type,
            database=database
        ).inc()
    
    def record_alert(self, alert_type: str, severity: str, status: str):
        """Record alert metrics"""
        self.alerts_total.labels(
            alert_type=alert_type,
            severity=severity,
            status=status
        ).inc()
    
    def record_ml_training(self, model_type: str, duration: float):
        """Record ML training metrics"""
        self.ml_model_training_duration.labels(
            model_type=model_type
        ).observe(duration)
    
    def record_ml_accuracy(self, model_type: str, model_version: str, accuracy: float):
        """Record ML model accuracy"""
        self.ml_model_accuracy.labels(
            model_type=model_type,
            model_version=model_version
        ).set(accuracy)
    
    def record_ml_prediction(self, model_type: str, prediction_type: str):
        """Record ML prediction"""
        self.ml_predictions_total.labels(
            model_type=model_type,
            prediction_type=prediction_type
        ).inc()
    
    def record_geospatial_request(self, service_type: str, format: str):
        """Record geospatial request"""
        self.geospatial_requests_total.labels(
            service_type=service_type,
            format=format
        ).inc()
    
    def update_system_metrics(self):
        """Update system metrics"""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1, percpu=True)
            for i, cpu_usage in enumerate(cpu_percent):
                self.system_cpu_usage.labels(cpu_core=f'cpu{i}').set(cpu_usage)
            
            # Memory usage
            memory = psutil.virtual_memory()
            self.system_memory_usage.labels(memory_type='used').set(memory.used)
            self.system_memory_usage.labels(memory_type='available').set(memory.available)
            self.system_memory_usage.labels(memory_type='total').set(memory.total)
            
            # Disk usage
            disk_usage = psutil.disk_usage('/')
            self.system_disk_usage.labels(mountpoint='/').set(disk_usage.used)
            
        except Exception as e:
            logger.error(f"Error updating system metrics: {e}")
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get metrics summary"""
        try:
            # This would typically query the metrics registry
            # For now, return a basic summary
            return {
                'total_metrics': len(self.registry.collect()),
                'registry_type': type(self.registry).__name__,
                'last_updated': datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Error getting metrics summary: {e}")
            return {}

# Global metrics instance
climate_metrics = ClimateMetrics()
