# Climaris Admin Guide

This comprehensive guide covers system administration, deployment, monitoring, and maintenance of the Climaris platform.

> **📚 Related Guides**: [Installation Guide](../getting-started/installation.md) | [Security Guide](../security/security-guide.md) | [Deployment Guide](../deployment/README.md) | [Architecture Overview](../architecture/README.md)

## 🏗️ **System Architecture Overview**

```mermaid
graph TB
    subgraph "Load Balancer"
        LB[Nginx Load Balancer]
    end
    
    subgraph "Application Layer"
        API[FastAPI Server]
        WS[WebSocket Server]
        DASHBOARD[Dashboard Server]
    end
    
    subgraph "Data Layer"
        DB[(PostgreSQL + PostGIS)]
        CACHE[(Redis Cache)]
        FILES[File Storage]
    end
    
    subgraph "Processing Layer"
        AIRFLOW[Apache Airflow]
        ML[ML Services]
        ANALYTICS[Analytics Engine]
    end
    
    subgraph "External Services"
        GEOSERVER[GeoServer]
        MLFLOW[MLflow]
        MONITOR[Prometheus + Grafana]
    end
    
    subgraph "Infrastructure"
        K8S[Kubernetes Cluster]
        DOCKER[Docker Containers]
        STORAGE[Persistent Storage]
    end
    
    LB --> API
    LB --> WS
    LB --> DASHBOARD
    
    API --> DB
    API --> CACHE
    WS --> CACHE
    DASHBOARD --> API
    
    AIRFLOW --> DB
    AIRFLOW --> FILES
    ML --> DB
    ML --> CACHE
    ANALYTICS --> DB
    
    API --> GEOSERVER
    ML --> MLFLOW
    API --> MONITOR
    WS --> MONITOR
    
    K8S --> DOCKER
    DOCKER --> STORAGE
    
    style LB fill:#e1f5fe
    style API fill:#e8f5e8
    style WS fill:#fff3e0
    style DB fill:#f3e5f5
    style CACHE fill:#e0f2f1
    style AIRFLOW fill:#fce4ec
```

## 📋 **Table of Contents**

1. [System Overview](#system-overview)
2. [Installation & Setup](#installation--setup)
3. [Configuration Management](#configuration-management)
4. [User & Organization Management](#user--organization-management)
5. [System Monitoring](#system-monitoring)
6. [Security Administration](#security-administration)
7. [Backup & Recovery](#backup--recovery)
8. [Performance Tuning](#performance-tuning)
9. [Troubleshooting](#troubleshooting)
10. [Maintenance](#maintenance)

---

## 🏗️ **System Overview**

### **Architecture Components**

#### **Core Services**
- **API Server**: FastAPI-based REST API and WebSocket server
- **Database**: PostgreSQL with PostGIS for spatial data
- **Cache**: Redis for session management and caching
- **Message Broker**: Redis for real-time messaging
- **ML Services**: Machine learning model training and inference
- **Analytics Engine**: Time series analysis and forecasting

#### **Infrastructure Services**
- **Airflow**: Workflow orchestration and scheduling
- **GeoServer**: Geospatial data serving and mapping
- **MLflow**: Machine learning model management
- **Prometheus**: Metrics collection and monitoring
- **Grafana**: Visualization and alerting dashboards
- **Nginx**: Load balancer and reverse proxy

#### **Data Pipeline**
- **Bronze Layer**: Raw data ingestion and storage
- **Silver Layer**: Data cleaning and validation
- **Gold Layer**: Analytics-ready aggregated data
- **ML Layer**: Machine learning features and predictions

---

## 🚀 **Installation & Setup**

### **Prerequisites**

#### **System Requirements**
- **OS**: Linux (Ubuntu 20.04+), macOS, or Windows
- **CPU**: 4+ cores recommended
- **RAM**: 8GB minimum, 16GB+ recommended
- **Storage**: 100GB+ available space
- **Network**: Stable internet connection

#### **Software Dependencies**
- **Python**: 3.11+ (3.13+ recommended)
- **Docker**: 20.10+ (for containerized deployment)
- **PostgreSQL**: 13+ with PostGIS extension
- **Redis**: 6.0+
- **Git**: For version control

### **Installation Methods**

#### **Docker Compose (Recommended)**
```bash
# Clone repository
git clone https://github.com/Exemplify777/climaris.git
cd climaris

# Copy environment configuration
cp config/environment.example .env

# Edit configuration
nano .env

# Start services
docker-compose -f docker-compose.prod.yml up -d

# Check service status
docker-compose ps
```

#### **Manual Installation**
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements/prod.txt

# Initialize database
python scripts/setup_database.py

# Start services
python scripts/start_climaris_simple.py
```

### **Initial Configuration**

#### **Environment Variables**
```bash
# Database configuration
POSTGRES_DB=climaris
POSTGRES_USER=climaris
POSTGRES_PASSWORD=secure_password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

# Redis configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=redis_password

# API configuration
API_HOST=0.0.0.0
API_PORT=5002
SECRET_KEY=your-secret-key

# Security settings
JWT_SECRET_KEY=your-jwt-secret
ENCRYPTION_KEY=your-encryption-key
```

#### **Database Setup**
```bash
# Create database and extensions
psql -U postgres -c "CREATE DATABASE climaris;"
psql -U postgres -d climaris -c "CREATE EXTENSION postgis;"

# Run migrations
python scripts/setup_database.py

# Create admin user
python scripts/create_admin_user.py
```

---

## ⚙️ **Configuration Management**

### **Service Configuration**

#### **API Server Configuration**
```yaml
# config/api.yml
server:
  host: 0.0.0.0
  port: 5002
  workers: 4
  timeout: 30

database:
  url: postgresql://climaris:password@localhost:5432/climaris
  pool_size: 10
  max_overflow: 20

redis:
  url: redis://localhost:6379/0
  max_connections: 20

security:
  jwt_secret: your-jwt-secret
  jwt_expiry: 3600
  rate_limit: 1000
```

#### **Database Configuration**
```sql
-- PostgreSQL configuration
-- postgresql.conf
shared_preload_libraries = 'postgis'
max_connections = 200
shared_buffers = 256MB
effective_cache_size = 1GB
work_mem = 4MB
maintenance_work_mem = 64MB
```

#### **Redis Configuration**
```conf
# redis.conf
maxmemory 512mb
maxmemory-policy allkeys-lru
save 900 1
save 300 10
save 60 10000
```

### **Multi-tenant Configuration**

#### **Tenant Settings**
```json
{
  "default_tenant": {
    "name": "Default Organization",
    "tier": "enterprise",
    "limits": {
      "max_stations": 1000,
      "max_data_points": 10000000,
      "max_api_calls_per_hour": 100000,
      "max_storage_mb": 100000,
      "max_users": 1000
    }
  }
}
```

#### **Resource Limits**
```yaml
# config/limits.yml
tiers:
  free:
    max_stations: 5
    max_data_points: 10000
    max_api_calls_per_hour: 100
    max_storage_mb: 100
    max_users: 2
  
  basic:
    max_stations: 25
    max_data_points: 100000
    max_api_calls_per_hour: 1000
    max_storage_mb: 1000
    max_users: 10
  
  professional:
    max_stations: 100
    max_data_points: 1000000
    max_api_calls_per_hour: 10000
    max_storage_mb: 10000
    max_users: 50
  
  enterprise:
    max_stations: 1000
    max_data_points: 10000000
    max_api_calls_per_hour: 100000
    max_storage_mb: 100000
    max_users: 1000
```

---

## 👥 **User & Organization Management**

### **User Management**

#### **Creating Users**
```bash
# Create admin user
python scripts/create_admin_user.py --email admin@example.com --password secure123

# Create regular user
python scripts/create_user.py --email user@example.com --password password123 --role user
```

#### **User Roles**
- **Super Admin**: Full system access
- **Admin**: Organization management
- **Analyst**: Data analysis and reporting
- **Viewer**: Read-only access
- **API User**: API-only access

#### **Role Permissions**
```yaml
# config/permissions.yml
roles:
  super_admin:
    - system:all
    - users:all
    - organizations:all
    - data:all
    - analytics:all
  
  admin:
    - users:manage
    - organizations:manage
    - data:manage
    - analytics:all
  
  analyst:
    - data:read
    - analytics:all
    - reports:create
  
  viewer:
    - data:read
    - analytics:read
    - reports:read
  
  api_user:
    - api:all
    - data:read
```

### **Organization Management**

#### **Creating Organizations**
```bash
# Create organization
python scripts/create_organization.py \
  --name "Acme Weather Corp" \
  --domain "acme-weather.com" \
  --tier "professional" \
  --admin "admin@acme-weather.com"
```

#### **Organization Settings**
```json
{
  "organization": {
    "name": "Acme Weather Corp",
    "domain": "acme-weather.com",
    "tier": "professional",
    "settings": {
      "timezone": "America/New_York",
      "date_format": "MM/DD/YYYY",
      "temperature_unit": "F",
      "precipitation_unit": "in",
      "wind_speed_unit": "mph"
    },
    "limits": {
      "max_stations": 100,
      "max_data_points": 1000000,
      "max_api_calls_per_hour": 10000,
      "max_storage_mb": 10000,
      "max_users": 50
    }
  }
}
```

### **API Key Management**

#### **Generating API Keys**
```bash
# Generate API key for organization
python scripts/generate_api_key.py \
  --organization "acme-weather.com" \
  --name "Production API Key" \
  --permissions "data:read,analytics:all"
```

#### **API Key Monitoring**
```bash
# List API keys
python scripts/list_api_keys.py --organization "acme-weather.com"

# Revoke API key
python scripts/revoke_api_key.py --key "climaris_abc123_xyz789"
```

---

## 📊 **System Monitoring**

### **Health Monitoring**

#### **Service Health Checks**
```bash
# Check API health
curl -f http://localhost:5002/health

# Check database connectivity
python scripts/check_database.py

# Check Redis connectivity
python scripts/check_redis.py

# Check all services
python scripts/health_check.py
```

#### **Prometheus Metrics**
```yaml
# prometheus.yml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'climaris-api'
    static_configs:
      - targets: ['localhost:5002']
  
  - job_name: 'climaris-database'
    static_configs:
      - targets: ['localhost:5432']
  
  - job_name: 'climaris-redis'
    static_configs:
      - targets: ['localhost:6379']
```

#### **Grafana Dashboards**
- **System Overview**: CPU, memory, disk usage
- **API Performance**: Request rates, response times, errors
- **Database Metrics**: Connection pools, query performance
- **Business Metrics**: User activity, data ingestion rates

### **Log Management**

#### **Log Configuration**
```yaml
# config/logging.yml
version: 1
disable_existing_loggers: false

formatters:
  standard:
    format: '%(asctime)s [%(levelname)s] %(name)s: %(message)s'
  
  detailed:
    format: '%(asctime)s [%(levelname)s] %(name)s:%(lineno)d: %(message)s'

handlers:
  console:
    class: logging.StreamHandler
    level: INFO
    formatter: standard
  
  file:
    class: logging.handlers.RotatingFileHandler
    level: DEBUG
    formatter: detailed
    filename: logs/climaris.log
    maxBytes: 10485760  # 10MB
    backupCount: 5

loggers:
  climaris:
    level: DEBUG
    handlers: [console, file]
    propagate: false
```

#### **Log Analysis**
```bash
# View recent logs
tail -f logs/climaris.log

# Search for errors
grep -i error logs/climaris.log

# Monitor API requests
grep "API request" logs/climaris.log | tail -100
```

### **Performance Monitoring**

#### **Key Metrics**
- **Response Time**: API response times
- **Throughput**: Requests per second
- **Error Rate**: Error percentage
- **Resource Usage**: CPU, memory, disk
- **Database Performance**: Query times, connections

#### **Alerting Rules**
```yaml
# config/alerts.yml
alerts:
  high_error_rate:
    condition: "error_rate > 5%"
    duration: "5m"
    severity: "warning"
  
  high_response_time:
    condition: "response_time_p95 > 2s"
    duration: "5m"
    severity: "warning"
  
  high_cpu_usage:
    condition: "cpu_usage > 80%"
    duration: "10m"
    severity: "critical"
  
  database_connections:
    condition: "db_connections > 80%"
    duration: "5m"
    severity: "warning"
```

---

## 🔒 **Security Administration**

### **Authentication & Authorization**

#### **JWT Configuration**
```yaml
# config/jwt.yml
jwt:
  secret_key: "your-super-secret-jwt-key"
  algorithm: "HS256"
  access_token_expire_minutes: 30
  refresh_token_expire_days: 7
  issuer: "climaris"
  audience: "climaris-users"
```

#### **Password Policies**
```yaml
# config/password_policy.yml
password_policy:
  min_length: 8
  require_uppercase: true
  require_lowercase: true
  require_numbers: true
  require_special_chars: true
  max_age_days: 90
  history_count: 5
```

#### **Session Management**
```yaml
# config/sessions.yml
sessions:
  timeout_minutes: 30
  max_concurrent: 5
  secure_cookies: true
  http_only: true
  same_site: "strict"
```

### **API Security**

#### **Rate Limiting**
```yaml
# config/rate_limiting.yml
rate_limits:
  default:
    requests_per_minute: 100
    burst_size: 200
  
  api_keys:
    free: 100
    basic: 1000
    professional: 10000
    enterprise: 100000
  
  ip_limits:
    default: 1000
    blocked: 0
```

#### **CORS Configuration**
```yaml
# config/cors.yml
cors:
  allow_origins:
    - "https://climaris.example.com"
    - "https://app.climaris.example.com"
  allow_methods:
    - "GET"
    - "POST"
    - "PUT"
    - "DELETE"
    - "OPTIONS"
  allow_headers:
    - "Authorization"
    - "Content-Type"
    - "X-API-Key"
  allow_credentials: true
  max_age: 3600
```

### **Data Security**

#### **Encryption**
```yaml
# config/encryption.yml
encryption:
  algorithm: "AES-256-GCM"
  key_rotation_days: 90
  encrypt_sensitive_fields: true
  fields:
    - "password"
    - "api_key"
    - "personal_data"
```

#### **Data Masking**
```sql
-- Mask sensitive data in logs
CREATE OR REPLACE FUNCTION mask_sensitive_data(data TEXT)
RETURNS TEXT AS $$
BEGIN
  RETURN regexp_replace(data, 'password=[^&]*', 'password=***', 'gi');
END;
$$ LANGUAGE plpgsql;
```

### **Audit Logging**

#### **Audit Configuration**
```yaml
# config/audit.yml
audit:
  enabled: true
  log_level: "INFO"
  events:
    - "user_login"
    - "user_logout"
    - "data_access"
    - "data_modification"
    - "admin_actions"
    - "api_usage"
  
  fields:
    - "user_id"
    - "action"
    - "resource"
    - "ip_address"
    - "timestamp"
    - "result"
```

#### **Audit Queries**
```sql
-- View user activity
SELECT 
  user_id,
  action,
  resource,
  ip_address,
  timestamp,
  result
FROM audit_logs
WHERE timestamp >= NOW() - INTERVAL '24 hours'
ORDER BY timestamp DESC;

-- API usage by user
SELECT 
  user_id,
  COUNT(*) as api_calls,
  COUNT(DISTINCT DATE(timestamp)) as active_days
FROM audit_logs
WHERE action = 'api_request'
  AND timestamp >= NOW() - INTERVAL '30 days'
GROUP BY user_id;
```

---

## 💾 **Backup & Recovery**

### **Database Backup**

#### **Automated Backups**
```bash
#!/bin/bash
# scripts/backup_database.sh

BACKUP_DIR="/backups/climaris"
DATE=$(date +%Y%m%d_%H%M%S)
DB_NAME="climaris"

# Create backup directory
mkdir -p $BACKUP_DIR

# Full database backup
pg_dump -h localhost -U climaris -d $DB_NAME \
  --format=custom \
  --compress=9 \
  --file="$BACKUP_DIR/climaris_$DATE.dump"

# Keep only last 30 days of backups
find $BACKUP_DIR -name "climaris_*.dump" -mtime +30 -delete

echo "Backup completed: climaris_$DATE.dump"
```

#### **Backup Scheduling**
```yaml
# config/backup.yml
backup:
  database:
    schedule: "0 2 * * *"  # Daily at 2 AM
    retention_days: 30
    compression: true
  
  files:
    schedule: "0 3 * * *"  # Daily at 3 AM
    retention_days: 7
    include:
      - "logs/"
      - "config/"
      - "uploads/"
```

### **Data Recovery**

#### **Database Recovery**
```bash
# Restore from backup
pg_restore -h localhost -U climaris -d climaris_new \
  --clean \
  --if-exists \
  /backups/climaris/climaris_20240911_020000.dump

# Verify restoration
psql -h localhost -U climaris -d climaris_new -c "SELECT COUNT(*) FROM climate_measurements;"
```

#### **Point-in-Time Recovery**
```bash
# Enable WAL archiving
# postgresql.conf
wal_level = replica
archive_mode = on
archive_command = 'cp %p /backups/wal/%f'

# Restore to specific point in time
pg_basebackup -h localhost -U climaris -D /backups/basebackup
pg_receivewal -h localhost -U climaris -D /backups/wal
```

### **Disaster Recovery**

#### **Recovery Procedures**
1. **Assess Damage**: Identify affected systems and data
2. **Restore Services**: Start with critical services
3. **Restore Data**: Restore from most recent backup
4. **Verify Integrity**: Check data consistency
5. **Resume Operations**: Gradually restore full functionality

#### **Recovery Testing**
```bash
# Test backup restoration
python scripts/test_backup_restore.py

# Test disaster recovery procedures
python scripts/test_disaster_recovery.py

# Validate data integrity
python scripts/validate_data_integrity.py
```

---

## ⚡ **Performance Tuning**

### **Database Optimization**

#### **Query Optimization**
```sql
-- Create indexes for common queries
CREATE INDEX idx_climate_measurements_timestamp ON climate_measurements(timestamp);
CREATE INDEX idx_climate_measurements_station_id ON climate_measurements(station_id);
CREATE INDEX idx_climate_measurements_type ON climate_measurements(measurement_type);

-- Analyze query performance
EXPLAIN ANALYZE SELECT * FROM climate_measurements 
WHERE station_id = 'ST001' AND timestamp >= NOW() - INTERVAL '7 days';
```

#### **Connection Pooling**
```yaml
# config/database.yml
database:
  pool_size: 20
  max_overflow: 30
  pool_timeout: 30
  pool_recycle: 3600
  pool_pre_ping: true
```

### **API Performance**

#### **Caching Strategy**
```yaml
# config/cache.yml
cache:
  redis:
    default_ttl: 300  # 5 minutes
    max_connections: 20
  
  endpoints:
    climate_data:
      ttl: 60  # 1 minute
      key_pattern: "climate_data:{station_id}:{date}"
    
    analytics:
      ttl: 3600  # 1 hour
      key_pattern: "analytics:{type}:{params}"
```

#### **Response Compression**
```yaml
# config/compression.yml
compression:
  enabled: true
  level: 6
  min_size: 1024
  content_types:
    - "application/json"
    - "text/html"
    - "text/css"
    - "application/javascript"
```

### **System Optimization**

#### **Resource Limits**
```yaml
# config/resources.yml
resources:
  api_server:
    cpu_limit: "2"
    memory_limit: "4Gi"
    cpu_request: "1"
    memory_request: "2Gi"
  
  database:
    cpu_limit: "4"
    memory_limit: "8Gi"
    cpu_request: "2"
    memory_request: "4Gi"
  
  redis:
    cpu_limit: "1"
    memory_limit: "2Gi"
    cpu_request: "0.5"
    memory_request: "1Gi"
```

#### **Monitoring Thresholds**
```yaml
# config/monitoring.yml
monitoring:
  cpu_warning: 70
  cpu_critical: 90
  memory_warning: 80
  memory_critical: 95
  disk_warning: 85
  disk_critical: 95
  response_time_warning: 1000  # ms
  response_time_critical: 2000  # ms
```

---

## 🔧 **Troubleshooting**

### **Common Issues**

#### **Service Startup Issues**
```bash
# Check service status
docker-compose ps

# View service logs
docker-compose logs api
docker-compose logs database
docker-compose logs redis

# Restart services
docker-compose restart api
```

#### **Database Connection Issues**
```bash
# Test database connectivity
psql -h localhost -U climaris -d climaris -c "SELECT 1;"

# Check database status
systemctl status postgresql

# View database logs
tail -f /var/log/postgresql/postgresql-13-main.log
```

#### **API Performance Issues**
```bash
# Check API health
curl -f http://localhost:5002/health

# Monitor API metrics
curl http://localhost:9090/metrics | grep climaris_api

# Check response times
curl -w "@curl-format.txt" -o /dev/null -s http://localhost:5002/api/climate-data
```

### **Debugging Tools**

#### **Log Analysis**
```bash
# Real-time log monitoring
tail -f logs/climaris.log | grep ERROR

# Search for specific patterns
grep -i "timeout" logs/climaris.log

# Analyze API requests
grep "API request" logs/climaris.log | jq '.'
```

#### **Performance Profiling**
```bash
# Profile API performance
python scripts/profile_api.py

# Database query analysis
python scripts/analyze_queries.py

# Memory usage analysis
python scripts/memory_profiler.py
```

### **Emergency Procedures**

#### **Service Recovery**
1. **Identify Issue**: Check logs and metrics
2. **Isolate Problem**: Stop affected services
3. **Apply Fix**: Update configuration or code
4. **Restart Services**: Gradually restart services
5. **Verify Functionality**: Test critical features

#### **Data Recovery**
1. **Stop Services**: Prevent data corruption
2. **Restore Backup**: Use most recent backup
3. **Verify Data**: Check data integrity
4. **Restart Services**: Resume normal operations
5. **Monitor Closely**: Watch for issues

---

## 🔄 **Maintenance**

### **Regular Maintenance Tasks**

#### **Daily Tasks**
- Monitor system health and performance
- Check backup completion
- Review error logs
- Monitor resource usage

#### **Weekly Tasks**
- Review security logs
- Update system packages
- Clean up old logs
- Verify data integrity

#### **Monthly Tasks**
- Review and rotate API keys
- Update security patches
- Performance optimization
- Capacity planning

### **Update Procedures**

#### **Application Updates**
```bash
# Backup current version
python scripts/backup_application.py

# Pull latest changes
git pull origin main

# Update dependencies
pip install -r requirements/prod.txt

# Run migrations
python scripts/migrate_database.py

# Restart services
docker-compose restart
```

#### **Database Updates**
```bash
# Backup database
python scripts/backup_database.py

# Run database migrations
python scripts/migrate_database.py

# Verify data integrity
python scripts/verify_data_integrity.py
```

### **Monitoring & Alerting**

#### **Health Checks**
```bash
# Automated health check
python scripts/health_check.py --all

# Service-specific checks
python scripts/check_api.py
python scripts/check_database.py
python scripts/check_redis.py
```

#### **Alert Configuration**
```yaml
# config/alerts.yml
alerts:
  email:
    smtp_server: "smtp.gmail.com"
    smtp_port: 587
    username: "alerts@climaris.com"
    password: "app_password"
    recipients:
      - "admin@climaris.com"
      - "ops@climaris.com"
  
  webhook:
    url: "https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK"
    channel: "#alerts"
```

---

## 📚 **Additional Resources**

### **Documentation**
- [Deployment Guide](deployment/README.md)
- [Security Guide](SECURITY_GUIDE.md)
- [Monitoring Guide](MONITORING_GUIDE.md)
- [API Documentation](API_DOCUMENTATION.md)

### **Scripts**
- [Admin Scripts](../scripts/)
- [Health Check Scripts](../scripts/health/)
- [Backup Scripts](../scripts/backup/)

### **Community**
- [GitHub Issues](https://github.com/Exemplify777/climaris/issues)
- [GitHub Discussions](https://github.com/Exemplify777/climaris/discussions)
- [Contributing Guide](../CONTRIBUTING.md)

---

**Happy administering! 🔧⚙️📊**

*This admin guide provides comprehensive information for managing the Climaris platform. For additional help, check the troubleshooting section or reach out to the community.*
