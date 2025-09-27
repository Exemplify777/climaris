# Climaris Platform - Production Deployment Guide

## 🚀 **Production Deployment Overview**

This guide provides comprehensive instructions for deploying the Climaris geospatial climate risk analysis platform to production environments.

## 📋 **Prerequisites**

### System Requirements
- **CPU**: 8+ cores (16+ recommended for production)
- **RAM**: 32GB+ (64GB+ recommended for production)
- **Storage**: 500GB+ SSD storage
- **Network**: High-speed internet connection for data ingestion
- **OS**: Linux (Ubuntu 20.04+ or CentOS 8+)

### Software Dependencies
- **Docker**: 20.10+
- **Docker Compose**: 2.0+
- **Kubernetes**: 1.24+ (for K8s deployment)
- **Python**: 3.9+ (for local development)

## 🐳 **Docker Deployment**

### Quick Start with Docker Compose

1. **Clone and Setup**
```bash
git clone <repository-url>
cd Climaris
cp config/environment.example .env
# Edit .env with your production values
```

2. **Start Production Stack**
```bash
docker-compose -f docker-compose.prod.yml up -d
```

3. **Verify Services**
```bash
docker-compose -f docker-compose.prod.yml ps
```

### Production Docker Compose Configuration

The `docker-compose.prod.yml` includes:
- **PostgreSQL + PostGIS**: Production database with persistence
- **Redis**: Caching and message broker
- **Apache Airflow**: Workflow orchestration
- **GeoServer**: Geospatial data publishing
- **MLflow**: ML experiment tracking
- **Prometheus + Grafana**: Monitoring and alerting

### Environment Variables

Key production environment variables:
```bash
# Database
POSTGRES_PASSWORD=<strong-password>
DATABASE_URL=postgresql://climaris:<password>@postgres:5432/climaris

# Airflow
AIRFLOW__CORE__FERNET_KEY=<generated-fernet-key>
AIRFLOW__CORE__SECRET_KEY=<strong-secret-key>

# GeoServer
GEOSERVER_ADMIN_PASSWORD=<strong-password>

# MLflow
MLFLOW_TRACKING_URI=http://mlflow:5000
```

## ☸️ **Kubernetes Deployment**

### Production Kubernetes Manifests

1. **Create Namespace**
```bash
kubectl create namespace climaris
kubectl config set-context --current --namespace=climaris
```

2. **Deploy Database**
```bash
kubectl apply -f k8s/postgres/
kubectl apply -f k8s/redis/
```

3. **Deploy Core Services**
```bash
kubectl apply -f k8s/airflow/
kubectl apply -f k8s/geoserver/
kubectl apply -f k8s/mlflow/
```

4. **Deploy Monitoring**
```bash
kubectl apply -f k8s/monitoring/
```

### Production K8s Configuration

- **Resource Limits**: Configured for production workloads
- **Persistent Storage**: PVCs for data persistence
- **High Availability**: Multi-replica deployments
- **Ingress**: Load balancer configuration
- **Secrets**: Secure credential management

## 🔧 **Configuration Management**

### Production Configuration Files

1. **Database Configuration**
```yaml
# config/database.prod.yml
database:
  host: postgres-service
  port: 5432
  name: climaris
  user: climaris
  password: ${POSTGRES_PASSWORD}
  pool_size: 20
  max_overflow: 30
```

2. **Airflow Configuration**
```yaml
# config/airflow.prod.yml
airflow:
  executor: CeleryExecutor
  workers: 4
  parallelism: 32
  dag_concurrency: 16
  max_active_runs_per_dag: 16
```

3. **MLflow Configuration**
```yaml
# config/mlflow.prod.yml
mlflow:
  tracking_uri: http://mlflow-service:5000
  registry_uri: sqlite:///mlflow.db
  experiment_name: climaris_production
```

### Environment-Specific Configs

- **Development**: `config/dev/`
- **Staging**: `config/staging/`
- **Production**: `config/prod/`

## 📊 **Data Pipeline Configuration**

### Production Data Sources

1. **Satellite Data**
```yaml
satellite:
  sources:
    - name: "NOAA_GOES"
      api_key: ${NOAA_API_KEY}
      frequency: "15min"
    - name: "NASA_MODIS"
      api_key: ${NASA_API_KEY}
      frequency: "daily"
```

2. **Ground Station Data**
```yaml
ground_stations:
  sources:
    - name: "WeatherUnderground"
      api_key: ${WU_API_KEY}
      frequency: "hourly"
    - name: "OpenWeatherMap"
      api_key: ${OWM_API_KEY}
      frequency: "hourly"
```

3. **Climate Model Data**
```yaml
climate_models:
  sources:
    - name: "ECMWF"
      api_key: ${ECMWF_API_KEY}
      frequency: "6hourly"
    - name: "GFS"
      api_key: ${GFS_API_KEY}
      frequency: "6hourly"
```

## 🔒 **Security Configuration**

### Authentication & Authorization

1. **Airflow Security**
```yaml
airflow:
  security:
    auth_backend: "airflow.api.auth.backend.basic_auth"
    rbac: true
    admin_users: ["admin@climaris.com"]
```

2. **GeoServer Security**
```yaml
geoserver:
  security:
    admin_password: ${GEOSERVER_ADMIN_PASSWORD}
    ssl_enabled: true
    cors_enabled: false
```

3. **Database Security**
```yaml
database:
  security:
    ssl_mode: "require"
    connection_pooling: true
    max_connections: 100
```

### Network Security

- **Firewall Rules**: Configure for required ports only
- **VPN Access**: Secure remote access
- **Load Balancer**: SSL termination and rate limiting
- **VPC**: Network isolation in cloud environments

## 📈 **Monitoring & Alerting**

### Prometheus Configuration

```yaml
# config/monitoring/prometheus.yml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'climaris-airflow'
    static_configs:
      - targets: ['airflow-webserver:8080']
  
  - job_name: 'climaris-postgres'
    static_configs:
      - targets: ['postgres:5432']
  
  - job_name: 'climaris-geoserver'
    static_configs:
      - targets: ['geoserver:8080']
```

### Grafana Dashboards

Pre-configured dashboards for:
- **System Metrics**: CPU, memory, disk usage
- **Application Metrics**: Response times, error rates
- **Business Metrics**: Data ingestion rates, ML model performance
- **Geospatial Metrics**: Map service performance

### Alerting Rules

```yaml
# config/monitoring/alerts.yml
groups:
  - name: climaris_alerts
    rules:
      - alert: HighCPUUsage
        expr: cpu_usage > 80
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High CPU usage detected"
      
      - alert: DatabaseConnectionFailure
        expr: up{job="climaris-postgres"} == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Database connection failed"
```

## 🔄 **CI/CD Pipeline**

### GitHub Actions Workflow

```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Run Tests
        run: |
          pip install -r requirements/dev.txt
          python -m pytest tests/ -v
      
      - name: Build Docker Images
        run: |
          docker build -t climaris:latest .
      
      - name: Deploy to Production
        run: |
          # Deploy to production environment
          kubectl apply -f k8s/
```

### Deployment Strategies

1. **Blue-Green Deployment**
   - Zero-downtime deployments
   - Quick rollback capability
   - Traffic switching

2. **Canary Deployment**
   - Gradual traffic shifting
   - Risk mitigation
   - Performance monitoring

3. **Rolling Updates**
   - Kubernetes native strategy
   - Controlled updates
   - Health checks

## 📚 **Backup & Recovery**

### Database Backup

```bash
# Automated backup script
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups/postgres"

# Create backup
pg_dump -h postgres -U climaris -d climaris > $BACKUP_DIR/climaris_$DATE.sql

# Compress backup
gzip $BACKUP_DIR/climaris_$DATE.sql

# Clean old backups (keep last 30 days)
find $BACKUP_DIR -name "*.sql.gz" -mtime +30 -delete
```

### Data Recovery

```bash
# Recovery procedure
gunzip climaris_20231201_120000.sql.gz
psql -h postgres -U climaris -d climaris < climaris_20231201_120000.sql
```

## 🚨 **Troubleshooting**

### Common Issues

1. **Database Connection Failures**
   - Check PostgreSQL service status
   - Verify connection strings
   - Check firewall rules

2. **Airflow Task Failures**
   - Check task logs
   - Verify dependencies
   - Check resource limits

3. **ML Model Training Issues**
   - Verify GPU availability
   - Check memory limits
   - Validate input data

### Log Analysis

```bash
# View service logs
docker-compose logs -f airflow-webserver
docker-compose logs -f postgres
docker-compose logs -f geoserver

# Kubernetes logs
kubectl logs -f deployment/airflow-webserver
kubectl logs -f deployment/postgres
```

## 📞 **Support & Maintenance**

### Maintenance Windows

- **Scheduled**: Weekly maintenance windows
- **Emergency**: 24/7 on-call support
- **Updates**: Monthly security patches

### Support Contacts

- **Technical Support**: tech-support@climaris.com
- **Emergency**: +1-555-EMERGENCY
- **Documentation**: docs.climaris.com

## 🎯 **Performance Optimization**

### Database Optimization

```sql
-- Create indexes for common queries
CREATE INDEX idx_climate_data_timestamp ON climate_data(timestamp);
CREATE INDEX idx_climate_data_location ON climate_data(latitude, longitude);
CREATE INDEX idx_risk_scores ON risk_indicators(risk_score);

-- Partition large tables
CREATE TABLE climate_data_y2024 PARTITION OF climate_data
FOR VALUES FROM ('2024-01-01') TO ('2025-01-01');
```

### Application Optimization

- **Connection Pooling**: Optimize database connections
- **Caching**: Redis for frequently accessed data
- **Async Processing**: Background task processing
- **Load Balancing**: Distribute traffic across instances

## 🔮 **Scaling & Future Growth**

### Horizontal Scaling

- **Database**: Read replicas, sharding
- **Application**: Multiple instances, load balancing
- **Storage**: Distributed file systems, CDN

### Cloud Migration

- **AWS**: EKS, RDS, S3
- **Azure**: AKS, Azure Database, Blob Storage
- **GCP**: GKE, Cloud SQL, Cloud Storage

---

## 🎉 **Deployment Complete!**

Your Climaris platform is now production-ready and deployed! 

**Next Steps:**
1. Monitor system health and performance
2. Configure alerts and notifications
3. Set up backup and recovery procedures
4. Train your team on platform usage
5. Begin ingesting real climate data

**For additional support, refer to:**
- [User Manual](USER_MANUAL.md)
- [API Documentation](API_DOCUMENTATION.md)
- [Troubleshooting Guide](TROUBLESHOOTING.md)

**Happy climate analysis! 🌍🌡️📊**
