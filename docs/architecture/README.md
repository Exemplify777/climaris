# Architecture Documentation

> **📚 Related Guides**: [Developer Guide](../developer-guides/developer-guide.md) | [Admin Guide](../admin-guides/admin-guide.md) | [Deployment Guide](../deployment/README.md) | [Security Guide](../security/security-guide.md)

## Table of Contents

1. [System Overview](#system-overview)
2. [Medallion Architecture](#medallion-architecture)
3. [Component Architecture](#component-architecture)
4. [Data Flow Architecture](#data-flow-architecture)
5. [Security Architecture](#security-architecture)
6. [Deployment Architecture](#deployment-architecture)
7. [Technology Stack](#technology-stack)

## System Overview

Climaris follows a modern, cloud-native architecture designed for scalability, reliability, and maintainability. The system implements the Medallion Architecture pattern to ensure data quality and governance while providing robust geospatial climate risk analysis capabilities.

### Architecture Principles

- **Separation of Concerns**: Clear boundaries between data ingestion, processing, analysis, and serving
- **Scalability**: Horizontal scaling capabilities for all components
- **Reliability**: Fault tolerance and graceful degradation
- **Observability**: Comprehensive logging, monitoring, and tracing
- **Security**: Defense in depth with multiple security layers
- **Testability**: Test-driven development with comprehensive test coverage

### High-Level Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        DS1[Satellite Data]
        DS2[Ground Stations]
        DS3[Climate Models]
        DS4[External APIs]
    end
    
    subgraph "API Gateway"
        AG[Load Balancer]
        AG --> Auth[Authentication]
        AG --> Rate[Rate Limiting]
    end
    
    subgraph "Orchestration"
        AF[Apache Airflow]
        AF --> DAG1[Ingestion DAGs]
        AF --> DAG2[Processing DAGs]
        AF --> DAG3[ML DAGs]
    end
    
    subgraph "Data Layers"
        subgraph "Bronze Layer"
            B1[Raw Data Storage]
            B2[Landing Zone]
        end
        
        subgraph "Silver Layer"
            S1[Validated Data]
            S2[Cleansed Data]
            S3[Standardized Data]
        end
        
        subgraph "Gold Layer"
            G1[Analytics Ready]
            G2[ML Features]
            G3[Aggregated Data]
        end
    end
    
    subgraph "ML Pipeline"
        ML1[Model Training]
        ML2[Model Evaluation]
        ML3[Model Serving]
        ML4[MLflow Tracking]
    end
    
    subgraph "Data Serving"
        GS[GeoServer]
        API[REST API]
        Cache[Redis Cache]
    end
    
    subgraph "Client Applications"
        C1[GIS Clients]
        C2[Web Applications]
        C3[Mobile Apps]
    end
    
    DS1 --> AG
    DS2 --> AG
    DS3 --> AG
    DS4 --> AG
    
    AG --> AF
    
    AF --> B1
    B1 --> S1
    S1 --> G1
    
    G1 --> ML1
    ML1 --> ML2
    ML2 --> ML3
    
    G1 --> GS
    G1 --> API
    API --> Cache
    
    GS --> C1
    API --> C2
    API --> C3
```

## Medallion Architecture

The Medallion Architecture provides a structured approach to data quality and governance through three distinct layers, each with specific responsibilities and quality standards.

### Medallion Architecture Overview

```mermaid
graph LR
    subgraph "Data Sources"
        S1[Satellite]
        S2[Ground Stations]
        S3[Climate Models]
        S4[APIs]
    end
    
    subgraph "Bronze Layer"
        B1[Raw Data Landing]
        B2[File Storage]
        B3[Metadata Tracking]
    end
    
    subgraph "Silver Layer"
        S1[Validated Data]
        S2[Cleansed Data]
        S3[Standardized Schema]
        S4[Quality Metrics]
    end
    
    subgraph "Gold Layer"
        G1[Analytics Ready]
        G2[ML Features]
        G3[Business Metrics]
        G4[Aggregated Data]
    end
    
    subgraph "Data Quality"
        DQ1[Great Expectations]
        DQ2[Validation Rules]
        DQ3[Quality Reports]
    end
    
    subgraph "Transformation"
        T1[dbt Models]
        T2[Spatial Processing]
        T3[Feature Engineering]
    end
    
    S1 --> B1
    S2 --> B1
    S3 --> B1
    S4 --> B1
    
    B1 --> DQ1
    DQ1 --> S1
    S1 --> T1
    T1 --> G1
    
    DQ1 --> DQ2
    DQ2 --> DQ3
```

### Bronze Layer (Raw Data)

**Purpose**: Landing zone for all incoming data with minimal transformation

**Characteristics**:
- Preserves original data format and structure
- No data quality enforcement
- Fast ingestion with minimal processing
- Historical data retention
- Source system replication

**Schema Design**:
```sql
-- Bronze layer tables follow source system naming
CREATE SCHEMA bronze;

-- Example: Satellite temperature data
CREATE TABLE bronze.satellite_temperature (
    id SERIAL PRIMARY KEY,
    source_system VARCHAR(100),
    ingestion_timestamp TIMESTAMP DEFAULT NOW(),
    raw_data JSONB,
    file_path VARCHAR(500),
    checksum VARCHAR(64),
    metadata JSONB
);

-- Spatial data with PostGIS
CREATE TABLE bronze.climate_zones (
    id SERIAL PRIMARY KEY,
    zone_id VARCHAR(50),
    zone_name VARCHAR(200),
    geometry GEOMETRY(POLYGON, 4326),
    properties JSONB,
    ingestion_timestamp TIMESTAMP DEFAULT NOW()
);
```

**Data Quality**:
- Basic format validation
- File integrity checks
- Source system identification
- Ingestion timestamp tracking

### Silver Layer (Validated & Cleansed)

**Purpose**: Data quality enforcement and standardization

**Characteristics**:
- Data quality validation using Great Expectations
- Standardized schemas and formats
- Data cleansing and enrichment
- Business rule enforcement
- Audit trail maintenance

**Schema Design**:
```sql
CREATE SCHEMA silver;

-- Standardized climate data
CREATE TABLE silver.climate_measurements (
    id SERIAL PRIMARY KEY,
    measurement_id VARCHAR(100) UNIQUE,
    location_id VARCHAR(100),
    measurement_type VARCHAR(50),
    value DECIMAL(10,4),
    unit VARCHAR(20),
    timestamp TIMESTAMP,
    latitude DECIMAL(10,6),
    longitude DECIMAL(10,6),
    elevation DECIMAL(8,2),
    quality_score DECIMAL(3,2),
    source_system VARCHAR(100),
    validation_status VARCHAR(20),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Spatial index for performance
CREATE INDEX idx_climate_measurements_location 
ON silver.climate_measurements USING GIST (ST_SetSRID(ST_MakePoint(longitude, latitude), 4326));

-- Validation metadata
CREATE TABLE silver.validation_results (
    id SERIAL PRIMARY KEY,
    table_name VARCHAR(100),
    validation_suite VARCHAR(100),
    validation_timestamp TIMESTAMP,
    status VARCHAR(20),
    results JSONB,
    errors JSONB
);
```

**Data Quality Rules**:
- Completeness checks (>95% data coverage)
- Range validation (temperature: -100 to 100°C)
- Spatial accuracy validation
- Temporal consistency checks
- Duplicate detection and resolution

### Gold Layer (Analytics Ready)

**Purpose**: Business-ready data for analysis and ML

**Characteristics**:
- Aggregated and derived metrics
- ML-ready feature engineering
- Optimized for query performance
- Business logic implementation
- Real-time and batch processing

**Schema Design**:
```sql
CREATE SCHEMA gold;

-- Climate risk indicators
CREATE TABLE gold.climate_risk_indicators (
    id SERIAL PRIMARY KEY,
    location_id VARCHAR(100),
    date DATE,
    temperature_anomaly DECIMAL(5,2),
    precipitation_anomaly DECIMAL(5,2),
    drought_index DECIMAL(5,2),
    flood_risk_score DECIMAL(3,2),
    heat_wave_probability DECIMAL(3,2),
    extreme_event_frequency INTEGER,
    risk_level VARCHAR(20),
    confidence_score DECIMAL(3,2),
    geometry GEOMETRY(POINT, 4326),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Aggregated statistics
CREATE TABLE gold.climate_statistics (
    id SERIAL PRIMARY KEY,
    location_id VARCHAR(100),
    time_period VARCHAR(20),
    start_date DATE,
    end_date DATE,
    avg_temperature DECIMAL(5,2),
    total_precipitation DECIMAL(8,2),
    max_temperature DECIMAL(5,2),
    min_temperature DECIMAL(5,2),
    temperature_variance DECIMAL(5,2),
    extreme_days_count INTEGER,
    geometry GEOMETRY(POLYGON, 4326),
    created_at TIMESTAMP DEFAULT NOW()
);

-- ML model outputs
CREATE TABLE gold.ml_predictions (
    id SERIAL PRIMARY KEY,
    model_id VARCHAR(100),
    location_id VARCHAR(100),
    prediction_date DATE,
    prediction_horizon INTEGER,
    risk_score DECIMAL(3,2),
    confidence_interval_lower DECIMAL(3,2),
    confidence_interval_upper DECIMAL(3,2),
    feature_importance JSONB,
    model_version VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW()
);
```

## Component Architecture

### Data Ingestion Layer

**Components**:
- **Airflow DAGs**: Orchestrate data ingestion workflows
- **Data Connectors**: Source-specific adapters for various data formats
- **Validation Engine**: Great Expectations integration for data quality
- **Metadata Manager**: Track data lineage and provenance

**Responsibilities**:
- Handle multiple data source formats
- Implement incremental and full refresh strategies
- Provide data quality validation
- Manage ingestion scheduling and monitoring

### Data Processing Layer

**Components**:
- **dbt Models**: Transform and model data across layers
- **Spatial Processor**: GeoPandas and PostGIS integration
- **Feature Engineering**: ML feature preparation
- **Aggregation Engine**: Temporal and spatial aggregations

**Responsibilities**:
- Implement business logic and transformations
- Handle spatial data processing
- Create derived metrics and indicators
- Optimize data for analysis and ML

### Machine Learning Layer

**Components**:
- **Model Training**: Automated ML pipeline orchestration
- **Feature Store**: Centralized feature management
- **Model Registry**: MLflow for model versioning
- **Inference Engine**: Real-time prediction serving

**Responsibilities**:
- Train and evaluate ML models
- Manage model lifecycle and versioning
- Provide real-time and batch inference
- Monitor model performance and drift

### Data Serving Layer

**Components**:
- **GeoServer**: OGC-compliant spatial services
- **API Gateway**: RESTful API management
- **Cache Layer**: Redis for performance optimization
- **Load Balancer**: Traffic distribution and failover

**Responsibilities**:
- Serve spatial data through standard protocols
- Provide RESTful APIs for data access
- Implement caching and performance optimization
- Handle authentication and authorization

## Data Flow Architecture

### Ingestion Flow

```mermaid
sequenceDiagram
    participant DS as Data Source
    participant AG as API Gateway
    participant AF as Airflow
    participant B as Bronze Layer
    participant GE as Great Expectations
    participant S as Silver Layer
    participant G as Gold Layer
    
    DS->>AG: Send Data
    AG->>AF: Trigger Ingestion DAG
    AF->>B: Store Raw Data
    AF->>GE: Validate Data
    alt Validation Passes
        GE->>S: Store Validated Data
        AF->>G: Transform to Gold Layer
    else Validation Fails
        GE->>AF: Report Validation Errors
        AF->>AF: Retry or Alert
    end
```

### Processing Flow

```mermaid
flowchart TD
    A[Bronze Layer] --> B[dbt Models]
    B --> C[Silver Layer]
    C --> D[Great Expectations]
    D --> E{Validation Pass?}
    E -->|Yes| F[dbt Models]
    E -->|No| G[Error Handling]
    F --> H[Gold Layer]
    H --> I[ML Features]
    I --> J[Model Training]
    J --> K[Model Evaluation]
    K --> L[Model Deployment]
    
    G --> M[Logging]
    M --> N[Alerting]
```

### Serving Flow

```mermaid
graph LR
    subgraph "Data Storage"
        GL[Gold Layer]
        ML[ML Models]
    end
    
    subgraph "Serving Layer"
        GS[GeoServer]
        API[REST API]
        Cache[Redis Cache]
    end
    
    subgraph "Client Layer"
        C1[GIS Clients]
        C2[Web Apps]
        C3[Mobile Apps]
    end
    
    GL --> GS
    GL --> API
    ML --> API
    
    GS --> Cache
    API --> Cache
    
    GS --> C1
    API --> C2
    API --> C3
```

## Security Architecture

### Authentication & Authorization

```mermaid
graph TD
    subgraph "Authentication"
        OAuth[OAuth 2.0/OpenID Connect]
        JWT[JWT Tokens]
        APIKey[API Keys]
    end
    
    subgraph "Authorization"
        RBAC[Role-Based Access Control]
        Permissions[Permission Matrix]
        Audit[Audit Logging]
    end
    
    subgraph "Security Layers"
        Network[Network Security]
        Container[Container Security]
        App[Application Security]
        Data[Data Security]
    end
    
    OAuth --> RBAC
    JWT --> RBAC
    APIKey --> RBAC
    
    RBAC --> Permissions
    Permissions --> Audit
    
    Network --> Container
    Container --> App
    App --> Data
```

### Data Security

- **Encryption at Rest**: AES-256 encryption for stored data
- **Encryption in Transit**: TLS 1.3 for all communications
- **Data Masking**: Sensitive data anonymization
- **Audit Logging**: Comprehensive access and modification logs

### Infrastructure Security

- **Network Segmentation**: VPC and subnet isolation
- **Container Security**: Image scanning and runtime protection
- **Secrets Management**: Kubernetes secrets and external vaults
- **Vulnerability Management**: Regular security scanning and patching

## Deployment Architecture

### Development Environment

```mermaid
graph TB
    subgraph "Local Development"
        Docker[Docker Compose]
        IDE[IDE/Editor]
        Git[Git Repository]
    end
    
    subgraph "Services"
        AF[Airflow]
        GS[GeoServer]
        ML[MLflow]
        DB[PostgreSQL]
        Redis[Redis]
    end
    
    subgraph "CI/CD"
        GitHub[GitHub Actions]
        Tests[Automated Tests]
        Build[Build Process]
    end
    
    Docker --> AF
    Docker --> GS
    Docker --> ML
    Docker --> DB
    Docker --> Redis
    
    Git --> GitHub
    GitHub --> Tests
    Tests --> Build
```

### Production Environment

```mermaid
graph TB
    subgraph "Load Balancer"
        LB[NGINX Load Balancer]
        SSL[SSL/TLS Termination]
        Rate[Rate Limiting]
    end
    
    subgraph "Kubernetes Cluster"
        subgraph "Application Layer"
            AF[Airflow]
            GS[GeoServer]
            ML[MLflow]
            API[API Gateway]
        end
        
        subgraph "Data Layer"
            DB[PostgreSQL Cluster]
            Redis[Redis Cluster]
            Cache[CDN]
        end
        
        subgraph "Monitoring"
            Prom[Prometheus]
            Grafana[Grafana]
            ELK[ELK Stack]
        end
    end
    
    subgraph "External Services"
        Cloud[Cloud Provider]
        Storage[Object Storage]
        Backup[Backup Service]
    end
    
    LB --> AF
    LB --> GS
    LB --> ML
    LB --> API
    
    AF --> DB
    GS --> DB
    ML --> DB
    API --> Redis
    
    Prom --> AF
    Prom --> GS
    Prom --> ML
    Prom --> API
    
    DB --> Backup
    Storage --> Backup
```

### Scalability Strategy

- **Horizontal Scaling**: Kubernetes auto-scaling based on metrics
- **Database Scaling**: Read replicas and connection pooling
- **Cache Distribution**: Redis cluster for high availability
- **CDN Integration**: Global content delivery for static assets

## Technology Stack

### Core Technologies

| Component | Technology | Version | Purpose |
|-----------|------------|---------|---------|
| **Orchestration** | Apache Airflow | 2.7+ | Workflow orchestration |
| **Database** | PostgreSQL | 13+ | Primary data store |
| **Spatial Extension** | PostGIS | 3.0+ | Geospatial capabilities |
| **Data Transformation** | dbt | 1.5+ | Data modeling and transformation |
| **Data Validation** | Great Expectations | 0.17+ | Data quality assurance |
| **Spatial Services** | GeoServer | 2.22+ | OGC-compliant services |
| **ML Platform** | MLflow | 2.0+ | ML lifecycle management |
| **Container Orchestration** | Kubernetes | 1.25+ | Container management |

### Programming Languages & Frameworks

| Language/Framework | Purpose | Key Libraries |
|-------------------|---------|---------------|
| **Python** | Primary application language | Pandas, NumPy, GeoPandas, Xarray |
| **SQL** | Data querying and manipulation | PostgreSQL, PostGIS |
| **YAML** | Configuration management | Kubernetes, Docker Compose |
| **JavaScript** | Web interface (optional) | React, Leaflet |

### ML & Data Science Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Random Forest** | Scikit-learn | Classification and regression |
| **LSTM** | TensorFlow/PyTorch | Time series forecasting |
| **GNN** | PyTorch Geometric | Spatial relationship modeling |
| **Feature Engineering** | Feature-engine | Automated feature creation |
| **Model Serving** | MLflow, TensorFlow Serving | Model deployment |

### Infrastructure & DevOps

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Containerization** | Docker | Application packaging |
| **Orchestration** | Kubernetes | Container orchestration |
| **CI/CD** | GitHub Actions | Automated deployment |
| **Monitoring** | Prometheus, Grafana | System monitoring |
| **Logging** | ELK Stack | Centralized logging |
| **Caching** | Redis | Performance optimization |
| **Load Balancing** | NGINX | Traffic distribution |
