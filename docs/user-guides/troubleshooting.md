# Troubleshooting Guide

## Table of Contents

1. [Common Issues](#common-issues)
2. [Environment Setup Problems](#environment-setup-problems)
3. [Database Issues](#database-issues)
4. [Airflow Problems](#airflow-problems)
5. [ML Pipeline Issues](#ml-pipeline-issues)
6. [Geospatial Services](#geospatial-services)
7. [Performance Issues](#performance-issues)
8. [Security Issues](#security-issues)
9. [Getting Help](#getting-help)

## Common Issues

### Docker Containers Won't Start

**Symptoms:**
- Containers fail to start or exit immediately
- Port conflicts
- Permission errors

**Solutions:**

1. **Check port conflicts:**
   ```bash
   # Check if ports are in use
   sudo netstat -tulpn | grep :8080
   sudo netstat -tulpn | grep :8081
   sudo netstat -tulpn | grep :5000
   sudo netstat -tulpn | grep :5432
   
   # Kill processes using these ports if needed
   sudo kill -9 <PID>
   ```

2. **Check Docker daemon:**
   ```bash
   # Restart Docker service
   sudo systemctl restart docker
   
   # Check Docker status
   sudo systemctl status docker
   ```

3. **Check Docker permissions:**
   ```bash
   # Add user to docker group
   sudo usermod -aG docker $USER
   
   # Log out and back in, or run:
   newgrp docker
   ```

4. **Check available resources:**
   ```bash
   # Check memory usage
   free -h
   
   # Check disk space
   df -h
   
   # Check CPU usage
   top
   ```

### Environment Variables Not Set

**Symptoms:**
- Services can't connect to each other
- Authentication failures
- Configuration errors

**Solutions:**

1. **Check environment file:**
   ```bash
   # Verify .env file exists
   ls -la .env
   
   # Check environment variables
   cat .env
   ```

2. **Set required variables:**
   ```bash
   # Create .env file if missing
   cp .env.example .env
   
   # Edit environment variables
   nano .env
   ```

3. **Verify variable loading:**
   ```bash
   # Test environment variable loading
   source .env && echo $POSTGRES_PASSWORD
   ```

## Environment Setup Problems

### Python Virtual Environment Issues

**Symptoms:**
- Package import errors
- Version conflicts
- Permission errors

**Solutions:**

1. **Recreate virtual environment:**
   ```bash
   # Remove existing environment
   rm -rf venv/
   
   # Create new environment
   python3 -m venv venv
   source venv/bin/activate
   
   # Install dependencies
   pip install -r requirements/dev.txt
   ```

2. **Check Python version:**
   ```bash
   # Verify Python version
   python --version
   
   # Should be 3.9 or higher
   ```

3. **Update pip:**
   ```bash
   pip install --upgrade pip
   ```

### Dependencies Installation Issues

**Symptoms:**
- Package installation failures
- Compilation errors
- Missing system libraries

**Solutions:**

1. **Install system dependencies:**
   ```bash
   # Ubuntu/Debian
   sudo apt-get update
   sudo apt-get install -y build-essential python3-dev libpq-dev
   
   # CentOS/RHEL
   sudo yum groupinstall "Development Tools"
   sudo yum install python3-devel postgresql-devel
   ```

2. **Use conda for complex packages:**
   ```bash
   # Install conda
   wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
   bash Miniconda3-latest-Linux-x86_64.sh
   
   # Create conda environment
   conda create -n climaris python=3.9
   conda activate climaris
   ```

3. **Install packages individually:**
   ```bash
   # Install problematic packages separately
   pip install numpy pandas
   pip install scikit-learn
   pip install tensorflow
   ```

## Database Issues

### PostgreSQL Connection Problems

**Symptoms:**
- Connection refused errors
- Authentication failures
- Database not found

**Solutions:**

1. **Check PostgreSQL status:**
   ```bash
   # Check if PostgreSQL is running
   docker-compose ps postgres
   
   # Check logs
   docker-compose logs postgres
   ```

2. **Verify connection parameters:**
   ```bash
   # Test connection
   psql -h localhost -p 5432 -U climaris -d climaris
   
   # Check environment variables
   echo $POSTGRES_HOST
   echo $POSTGRES_PORT
   echo $POSTGRES_USER
   echo $POSTGRES_DB
   ```

3. **Reset database:**
   ```bash
   # Stop and remove containers
   docker-compose down -v
   
   # Start fresh
   docker-compose up -d postgres
   
   # Wait for database to be ready
   sleep 30
   
   # Initialize database
   python scripts/init_database.py
   ```

### PostGIS Extension Issues

**Symptoms:**
- Spatial functions not available
- Extension installation errors
- Geometry type errors

**Solutions:**

1. **Check PostGIS installation:**
   ```sql
   -- Connect to database and check extensions
   \dx
   
   -- Install PostGIS if missing
   CREATE EXTENSION IF NOT EXISTS postgis;
   CREATE EXTENSION IF NOT EXISTS postgis_topology;
   ```

2. **Verify PostGIS version:**
   ```sql
   -- Check PostGIS version
   SELECT PostGIS_Version();
   
   -- Should be 3.0 or higher
   ```

3. **Test spatial functions:**
   ```sql
   -- Test basic spatial function
   SELECT ST_AsText(ST_GeomFromText('POINT(0 0)'));
   ```

### Data Import Issues

**Symptoms:**
- Data import failures
- Schema mismatch errors
- Performance problems

**Solutions:**

1. **Check data format:**
   ```bash
   # Validate CSV files
   head -5 data/sample.csv
   
   # Check encoding
   file -i data/sample.csv
   ```

2. **Use proper import tools:**
   ```bash
   # Use COPY for large datasets
   psql -d climaris -c "\COPY table_name FROM 'data.csv' CSV HEADER"
   
   # Use pgAdmin for interactive imports
   ```

3. **Optimize import performance:**
   ```sql
   -- Disable indexes during import
   DROP INDEX IF EXISTS idx_table_column;
   
   -- Import data
   COPY table_name FROM 'data.csv' CSV HEADER;
   
   -- Recreate indexes
   CREATE INDEX idx_table_column ON table_name(column_name);
   ```

## Airflow Problems

### DAG Failures

**Symptoms:**
- DAGs not running
- Task failures
- Dependency issues

**Solutions:**

1. **Check DAG status:**
   ```bash
   # Access Airflow web UI
   # Go to http://localhost:8080
   # Check DAG status and logs
   ```

2. **Check task logs:**
   ```bash
   # View task logs
   docker-compose logs airflow-webserver
   docker-compose logs airflow-scheduler
   ```

3. **Verify DAG syntax:**
   ```python
   # Test DAG import
   python -c "from src.airflow.dags import your_dag; print('DAG loaded successfully')"
   ```

4. **Check dependencies:**
   ```bash
   # Verify all services are running
   docker-compose ps
   
   # Check service connectivity
   docker-compose exec airflow-webserver ping postgres
   ```

### Airflow Configuration Issues

**Symptoms:**
- Airflow won't start
- Configuration errors
- Permission issues

**Solutions:**

1. **Check Airflow configuration:**
   ```bash
   # View Airflow config
   docker-compose exec airflow-webserver airflow config list
   
   # Check environment variables
   docker-compose exec airflow-webserver env | grep AIRFLOW
   ```

2. **Reset Airflow database:**
   ```bash
   # Initialize Airflow database
   docker-compose exec airflow-webserver airflow db init
   
   # Create admin user
   docker-compose exec airflow-webserver airflow users create \
     --username admin \
     --firstname Admin \
     --lastname User \
     --role Admin \
     --email admin@example.com \
     --password admin
   ```

3. **Check file permissions:**
   ```bash
   # Fix permissions
   sudo chown -R $USER:$USER ./logs
   sudo chown -R $USER:$USER ./dags
   ```

## ML Pipeline Issues

### Model Training Failures

**Symptoms:**
- Training jobs fail
- Memory errors
- GPU issues

**Solutions:**

1. **Check resource availability:**
   ```bash
   # Check memory usage
   free -h
   
   # Check GPU availability
   nvidia-smi
   
   # Check disk space
   df -h
   ```

2. **Reduce batch size:**
   ```python
   # In model configuration
   BATCH_SIZE = 32  # Reduce from 64 or 128
   ```

3. **Use data generators:**
   ```python
   # Use generators for large datasets
   def data_generator():
       for batch in large_dataset:
           yield batch
   ```

### MLflow Issues

**Symptoms:**
- Experiment tracking failures
- Model registration errors
- Artifact storage issues

**Solutions:**

1. **Check MLflow server:**
   ```bash
   # Check MLflow status
   curl http://localhost:5000/health
   
   # Check MLflow logs
   docker-compose logs mlflow
   ```

2. **Verify tracking URI:**
   ```python
   # Set tracking URI
   import mlflow
   mlflow.set_tracking_uri("http://localhost:5000")
   
   # Test connection
   mlflow.list_experiments()
   ```

3. **Check artifact storage:**
   ```bash
   # Verify artifact directory
   ls -la mlruns/
   
   # Check permissions
   chmod -R 755 mlruns/
   ```

### Model Deployment Issues

**Symptoms:**
- Model serving failures
- Prediction errors
- Performance problems

**Solutions:**

1. **Check model server:**
   ```bash
   # Test model server health
   curl http://localhost:5001/health
   
   # Check model server logs
   docker-compose logs model-server
   ```

2. **Verify model loading:**
   ```python
   # Test model loading
   import mlflow
   model = mlflow.sklearn.load_model("models:/model-name/Production")
   
   # Test prediction
   prediction = model.predict(test_data)
   ```

3. **Check model dependencies:**
   ```bash
   # Verify all dependencies are installed
   pip list | grep -E "(sklearn|tensorflow|torch)"
   ```

## Geospatial Services

### GeoServer Issues

**Symptoms:**
- GeoServer won't start
- Layer loading failures
- WMS/WFS errors

**Solutions:**

1. **Check GeoServer status:**
   ```bash
   # Check GeoServer container
   docker-compose ps geoserver
   
   # Check GeoServer logs
   docker-compose logs geoserver
   ```

2. **Verify GeoServer configuration:**
   ```bash
   # Access GeoServer admin
   # Go to http://localhost:8081/geoserver
   # Username: admin, Password: geoserver
   ```

3. **Check data store connection:**
   ```bash
   # Test database connection from GeoServer
   # Go to Stores > Add new Store > PostGIS
   # Test connection parameters
   ```

### Spatial Data Issues

**Symptoms:**
- Geometry errors
- Coordinate system problems
- Spatial query failures

**Solutions:**

1. **Check geometry validity:**
   ```sql
   -- Check for invalid geometries
   SELECT COUNT(*) FROM table_name 
   WHERE NOT ST_IsValid(geometry_column);
   
   -- Fix invalid geometries
   UPDATE table_name 
   SET geometry_column = ST_MakeValid(geometry_column)
   WHERE NOT ST_IsValid(geometry_column);
   ```

2. **Verify coordinate systems:**
   ```sql
   -- Check coordinate system
   SELECT ST_SRID(geometry_column) FROM table_name LIMIT 1;
   
   -- Transform to WGS84 if needed
   UPDATE table_name 
   SET geometry_column = ST_Transform(geometry_column, 4326);
   ```

3. **Create spatial indexes:**
   ```sql
   -- Create spatial index
   CREATE INDEX idx_geometry ON table_name USING GIST (geometry_column);
   
   -- Analyze table
   ANALYZE table_name;
   ```

## Performance Issues

### Slow Query Performance

**Symptoms:**
- Long query execution times
- High CPU usage
- Memory pressure

**Solutions:**

1. **Analyze query performance:**
   ```sql
   -- Enable query logging
   SET log_statement = 'all';
   SET log_min_duration_statement = 1000;
   
   -- Analyze slow queries
   EXPLAIN ANALYZE SELECT * FROM large_table WHERE condition;
   ```

2. **Optimize indexes:**
   ```sql
   -- Create appropriate indexes
   CREATE INDEX idx_column ON table_name(column_name);
   CREATE INDEX idx_spatial ON table_name USING GIST (geometry_column);
   
   -- Check index usage
   SELECT schemaname, tablename, indexname, idx_scan, idx_tup_read, idx_tup_fetch
   FROM pg_stat_user_indexes;
   ```

3. **Partition large tables:**
   ```sql
   -- Create partitioned table
   CREATE TABLE measurements (
       id SERIAL,
       timestamp TIMESTAMP,
       value DECIMAL
   ) PARTITION BY RANGE (timestamp);
   
   -- Create partitions
   CREATE TABLE measurements_2024 PARTITION OF measurements
   FOR VALUES FROM ('2024-01-01') TO ('2025-01-01');
   ```

### Memory Issues

**Symptoms:**
- Out of memory errors
- Slow performance
- Service crashes

**Solutions:**

1. **Check memory usage:**
   ```bash
   # Monitor memory usage
   htop
   free -h
   
   # Check container memory limits
   docker stats
   ```

2. **Adjust memory limits:**
   ```yaml
   # In docker-compose.yml
   services:
     postgres:
       deploy:
         resources:
           limits:
             memory: 4G
           reservations:
             memory: 2G
   ```

3. **Optimize PostgreSQL memory:**
   ```sql
   -- Adjust PostgreSQL memory settings
   ALTER SYSTEM SET shared_buffers = '1GB';
   ALTER SYSTEM SET effective_cache_size = '3GB';
   ALTER SYSTEM SET work_mem = '64MB';
   ```

## Security Issues

### Authentication Problems

**Symptoms:**
- Login failures
- Token expiration
- Permission denied errors

**Solutions:**

1. **Check authentication configuration:**
   ```bash
   # Verify OAuth settings
   echo $OAUTH_CLIENT_ID
   echo $OAUTH_CLIENT_SECRET
   echo $OAUTH_REDIRECT_URI
   ```

2. **Reset admin credentials:**
   ```bash
   # Reset Airflow admin password
   docker-compose exec airflow-webserver airflow users create \
     --username admin \
     --firstname Admin \
     --lastname User \
     --role Admin \
     --email admin@example.com \
     --password newpassword
   ```

3. **Check SSL certificates:**
   ```bash
   # Verify SSL certificate
   openssl s_client -connect localhost:443 -servername localhost
   
   # Check certificate expiration
   openssl x509 -in certificate.crt -text -noout
   ```

### Network Security Issues

**Symptoms:**
- Connection refused
- Firewall blocking
- Network timeouts

**Solutions:**

1. **Check firewall settings:**
   ```bash
   # Check firewall status
   sudo ufw status
   
   # Allow required ports
   sudo ufw allow 8080
   sudo ufw allow 8081
   sudo ufw allow 5000
   sudo ufw allow 5432
   ```

2. **Verify network connectivity:**
   ```bash
   # Test connectivity
   ping localhost
   telnet localhost 8080
   curl http://localhost:8080
   ```

3. **Check Docker network:**
   ```bash
   # List Docker networks
   docker network ls
   
   # Inspect network
   docker network inspect climaris_default
   ```

## Getting Help

### Diagnostic Information

When reporting issues, include:

1. **System information:**
   ```bash
   # OS information
   uname -a
   cat /etc/os-release
   
   # Docker version
   docker --version
   docker-compose --version
   
   # Python version
   python --version
   ```

2. **Service status:**
   ```bash
   # Container status
   docker-compose ps
   
   # Service logs
   docker-compose logs
   ```

3. **Configuration files:**
   ```bash
   # Environment variables
   cat .env
   
   # Docker compose file
   cat docker-compose.yml
   ```

### Support Channels

1. **GitHub Issues**: Report bugs and request features
2. **GitHub Discussions**: Ask questions and share ideas
3. **Documentation**: Check comprehensive documentation
4. **Community**: Join the Climaris community

### Escalation Process

1. **Search existing issues** to avoid duplicates
2. **Provide detailed information** including logs and configuration
3. **Include reproduction steps** for the issue
4. **Tag issues appropriately** (bug, feature, documentation, etc.)
5. **Follow up** on issue resolution

### Common Commands

```bash
# Restart all services
docker-compose restart

# View logs for specific service
docker-compose logs -f service_name

# Execute command in container
docker-compose exec service_name command

# Check resource usage
docker stats

# Clean up Docker resources
docker system prune -a

# Reset entire environment
docker-compose down -v
docker-compose up -d
```
