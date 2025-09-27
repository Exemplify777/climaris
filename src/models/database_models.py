"""
Database Models for Climaris

This module defines SQLAlchemy models for the Climaris platform,
including climate data, risk indicators, and system metadata.
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, JSON, ForeignKey, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

Base = declarative_base()

class ClimateStation(Base):
    """Climate monitoring station model"""
    __tablename__ = 'climate_stations'
    __table_args__ = {'schema': 'bronze'}
    
    station_id = Column(String(50), primary_key=True)
    station_name = Column(String(200), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    elevation = Column(Float)
    country = Column(String(100))
    climate_zone = Column(String(50))
    station_type = Column(String(50))  # ground_station, satellite, weather_balloon
    status = Column(String(20), default='active')  # active, inactive, maintenance
    installation_date = Column(DateTime)
    last_maintenance = Column(DateTime)
    metadata_json = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    measurements = relationship("ClimateMeasurement", back_populates="station")
    
    # Indexes
    __table_args__ = (
        Index('idx_station_location', 'latitude', 'longitude'),
        Index('idx_station_country', 'country'),
        Index('idx_station_status', 'status'),
    )

class ClimateMeasurement(Base):
    """Climate measurement model"""
    __tablename__ = 'climate_measurements'
    __table_args__ = {'schema': 'bronze'}
    
    measurement_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    station_id = Column(String(50), ForeignKey('bronze.climate_stations.station_id'), nullable=False)
    measurement_type = Column(String(50), nullable=False)  # temperature, humidity, pressure, etc.
    value = Column(Float, nullable=False)
    unit = Column(String(20), nullable=False)
    timestamp = Column(DateTime, nullable=False)
    latitude = Column(Float)
    longitude = Column(Float)
    elevation = Column(Float)
    source_system = Column(String(50))  # ground_station, satellite, model
    quality_score = Column(Float)  # 0-1 quality score
    validation_status = Column(String(20))  # valid, invalid, pending
    raw_data = Column(JSON)  # Original raw data
    file_path = Column(String(500))  # Path to source file
    checksum = Column(String(64))  # Data integrity checksum
    metadata_json = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    station = relationship("ClimateStation", back_populates="measurements")
    
    # Indexes
    __table_args__ = (
        Index('idx_measurement_station', 'station_id'),
        Index('idx_measurement_type', 'measurement_type'),
        Index('idx_measurement_timestamp', 'timestamp'),
        Index('idx_measurement_location', 'latitude', 'longitude'),
        Index('idx_measurement_quality', 'quality_score'),
    )

class ProcessedClimateData(Base):
    """Processed climate data model (Silver layer)"""
    __tablename__ = 'processed_climate_data'
    __table_args__ = {'schema': 'silver'}
    
    data_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    station_id = Column(String(50), nullable=False)
    measurement_type = Column(String(50), nullable=False)
    value = Column(Float, nullable=False)
    unit = Column(String(20), nullable=False)
    timestamp = Column(DateTime, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    elevation = Column(Float)
    quality_score = Column(Float, nullable=False)
    validation_status = Column(String(20), nullable=False)
    processing_notes = Column(Text)
    source_measurement_id = Column(UUID(as_uuid=True))  # Reference to bronze layer
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Indexes
    __table_args__ = (
        Index('idx_processed_station', 'station_id'),
        Index('idx_processed_type', 'measurement_type'),
        Index('idx_processed_timestamp', 'timestamp'),
        Index('idx_processed_location', 'latitude', 'longitude'),
        Index('idx_processed_quality', 'quality_score'),
    )

class ClimateRiskIndicator(Base):
    """Climate risk indicator model (Gold layer)"""
    __tablename__ = 'climate_risk_indicators'
    __table_args__ = {'schema': 'gold'}
    
    indicator_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    location_id = Column(String(50), nullable=False)
    risk_type = Column(String(100), nullable=False)  # heat_stress, flood_risk, drought_risk, etc.
    risk_score = Column(Float, nullable=False)  # 0-1 risk score
    risk_category = Column(String(20), nullable=False)  # low, medium, high, critical
    confidence_level = Column(Float, nullable=False)  # 0-1 confidence in the assessment
    calculation_date = Column(DateTime, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    elevation = Column(Float)
    geometry = Column(Text)  # GeoJSON geometry
    calculation_method = Column(String(100))  # Method used for calculation
    input_data_sources = Column(ARRAY(String))  # Sources used in calculation
    thresholds_used = Column(JSON)  # Thresholds and parameters used
    metadata_json = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Indexes
    __table_args__ = (
        Index('idx_risk_location', 'location_id'),
        Index('idx_risk_type', 'risk_type'),
        Index('idx_risk_score', 'risk_score'),
        Index('idx_risk_category', 'risk_category'),
        Index('idx_risk_calculation_date', 'calculation_date'),
        Index('idx_risk_location_coords', 'latitude', 'longitude'),
    )

class ClimateStatistics(Base):
    """Climate statistics model (Gold layer)"""
    __tablename__ = 'climate_statistics'
    __table_args__ = {'schema': 'gold'}
    
    stat_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    location_id = Column(String(50), nullable=False)
    stat_type = Column(String(50), nullable=False)  # daily, monthly, yearly, seasonal
    measurement_type = Column(String(50), nullable=False)
    time_period = Column(String(20), nullable=False)  # 2025-01, 2025-Q1, etc.
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    mean_value = Column(Float)
    min_value = Column(Float)
    max_value = Column(Float)
    median_value = Column(Float)
    std_deviation = Column(Float)
    variance = Column(Float)
    percentile_25 = Column(Float)
    percentile_75 = Column(Float)
    percentile_90 = Column(Float)
    percentile_95 = Column(Float)
    percentile_99 = Column(Float)
    data_points_count = Column(Integer)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    elevation = Column(Float)
    geometry = Column(Text)  # GeoJSON geometry
    calculation_method = Column(String(100))
    metadata_json = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Indexes
    __table_args__ = (
        Index('idx_stat_location', 'location_id'),
        Index('idx_stat_type', 'stat_type'),
        Index('idx_stat_measurement_type', 'measurement_type'),
        Index('idx_stat_time_period', 'time_period'),
        Index('idx_stat_dates', 'start_date', 'end_date'),
    )

class DataIngestionLog(Base):
    """Data ingestion log model"""
    __tablename__ = 'data_ingestion_logs'
    __table_args__ = {'schema': 'monitoring'}
    
    log_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ingestion_id = Column(String(100), nullable=False)
    source_system = Column(String(50), nullable=False)
    ingestion_type = Column(String(50), nullable=False)  # batch, real_time, manual
    status = Column(String(20), nullable=False)  # success, failed, partial
    records_processed = Column(Integer, default=0)
    records_successful = Column(Integer, default=0)
    records_failed = Column(Integer, default=0)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime)
    duration_seconds = Column(Float)
    error_message = Column(Text)
    file_path = Column(String(500))
    file_size_bytes = Column(Integer)
    checksum = Column(String(64))
    metadata_json = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Indexes
    __table_args__ = (
        Index('idx_ingestion_source', 'source_system'),
        Index('idx_ingestion_status', 'status'),
        Index('idx_ingestion_start_time', 'start_time'),
        Index('idx_ingestion_type', 'ingestion_type'),
    )

class SystemAlert(Base):
    """System alert model"""
    __tablename__ = 'system_alerts'
    __table_args__ = {'schema': 'monitoring'}
    
    alert_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    alert_type = Column(String(50), nullable=False)  # data_quality, system_health, climate_risk
    severity = Column(String(20), nullable=False)  # low, medium, high, critical
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    status = Column(String(20), default='active')  # active, acknowledged, resolved
    source_component = Column(String(50))  # api, database, airflow, etc.
    affected_system = Column(String(50))
    location = Column(String(100))
    threshold_value = Column(Float)
    actual_value = Column(Float)
    metadata_json = Column(JSON)
    acknowledged_by = Column(String(100))
    acknowledged_at = Column(DateTime)
    resolved_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Indexes
    __table_args__ = (
        Index('idx_alert_type', 'alert_type'),
        Index('idx_alert_severity', 'severity'),
        Index('idx_alert_status', 'status'),
        Index('idx_alert_created', 'created_at'),
    )

class MLModel(Base):
    """Machine learning model metadata"""
    __tablename__ = 'ml_models'
    __table_args__ = {'schema': 'ml'}
    
    model_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    model_name = Column(String(100), nullable=False)
    model_type = Column(String(50), nullable=False)  # regression, classification, time_series
    model_version = Column(String(20), nullable=False)
    model_purpose = Column(String(200))  # temperature_prediction, risk_assessment, etc.
    training_data_period = Column(String(50))  # 2023-2024, last_2_years, etc.
    model_architecture = Column(JSON)  # Model structure and parameters
    hyperparameters = Column(JSON)  # Training hyperparameters
    performance_metrics = Column(JSON)  # Accuracy, RMSE, etc.
    training_status = Column(String(20), default='pending')  # pending, training, completed, failed
    model_path = Column(String(500))  # Path to saved model
    model_size_mb = Column(Float)
    created_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Indexes
    __table_args__ = (
        Index('idx_model_name', 'model_name'),
        Index('idx_model_type', 'model_type'),
        Index('idx_model_version', 'model_version'),
        Index('idx_model_status', 'training_status'),
    )

class MLPrediction(Base):
    """Machine learning prediction results"""
    __tablename__ = 'ml_predictions'
    __table_args__ = {'schema': 'ml'}
    
    prediction_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    model_id = Column(UUID(as_uuid=True), ForeignKey('ml.ml_models.model_id'), nullable=False)
    prediction_type = Column(String(50), nullable=False)  # temperature, risk_score, anomaly
    input_data = Column(JSON)  # Input features used for prediction
    prediction_value = Column(Float)
    prediction_confidence = Column(Float)  # 0-1 confidence score
    prediction_interval_lower = Column(Float)
    prediction_interval_upper = Column(Float)
    location_id = Column(String(50))
    latitude = Column(Float)
    longitude = Column(Float)
    prediction_date = Column(DateTime, nullable=False)
    target_date = Column(DateTime)  # Date being predicted for
    actual_value = Column(Float)  # Actual value if available
    prediction_error = Column(Float)  # Error if actual value available
    metadata_json = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    model = relationship("MLModel")
    
    # Indexes
    __table_args__ = (
        Index('idx_prediction_model', 'model_id'),
        Index('idx_prediction_type', 'prediction_type'),
        Index('idx_prediction_date', 'prediction_date'),
        Index('idx_prediction_location', 'latitude', 'longitude'),
    )

class User(Base):
    """User model for authentication"""
    __tablename__ = 'users'
    __table_args__ = {'schema': 'auth'}
    
    user_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)  # admin, analyst, viewer
    permissions = Column(ARRAY(String))  # List of permissions
    is_active = Column(Boolean, default=True)
    last_login = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Indexes
    __table_args__ = (
        Index('idx_user_username', 'username'),
        Index('idx_user_email', 'email'),
        Index('idx_user_role', 'role'),
        Index('idx_user_active', 'is_active'),
    )

class APIAccessLog(Base):
    """API access log model"""
    __tablename__ = 'api_access_logs'
    __table_args__ = {'schema': 'monitoring'}
    
    log_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey('auth.users.user_id'))
    endpoint = Column(String(200), nullable=False)
    method = Column(String(10), nullable=False)
    status_code = Column(Integer, nullable=False)
    response_time_ms = Column(Float)
    request_size_bytes = Column(Integer)
    response_size_bytes = Column(Integer)
    ip_address = Column(String(45))  # IPv6 compatible
    user_agent = Column(String(500))
    request_params = Column(JSON)
    error_message = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User")
    
    # Indexes
    __table_args__ = (
        Index('idx_api_user', 'user_id'),
        Index('idx_api_endpoint', 'endpoint'),
        Index('idx_api_status', 'status_code'),
        Index('idx_api_created', 'created_at'),
    )
