# Climaris Development Guide

## 🚀 Quick Start

### Prerequisites
- Podman installed and configured
- Python 3.9+
- Git

### Starting the Development Environment

```bash
# Clone the repository
git clone <repository-url>
cd Climaris

# Start the development environment
./scripts/start_climaris_dev.sh start

# Or use the alias (after running setup_environment.sh)
climaris start
```

### Accessing Services

| Service | URL | Credentials | Description |
|---------|-----|-------------|-------------|
| Airflow UI | http://localhost:8080 | admin/admin | Workflow orchestration |
| Grafana | http://localhost:3000 | admin/admin | Monitoring dashboards |
| Prometheus | http://localhost:9090 | - | Metrics collection |
| GeoServer | http://localhost:8081 | admin/geoserver | Geospatial services |
| MLflow | http://localhost:5000 | - | ML model management |
| PostgreSQL | localhost:5432 | climaris/climaris | Main database |

## 🏗️ Architecture Overview

### Medallion Architecture
- **Bronze Layer**: Raw data ingestion
- **Silver Layer**: Cleaned and validated data
- **Gold Layer**: Analytics-ready datasets

### Core Components
- **Data Ingestion**: Multi-source climate data collection
- **Data Processing**: ETL pipelines with Airflow
- **Machine Learning**: Climate risk prediction models
- **Geospatial**: Location-based analysis with GeoServer
- **Monitoring**: Real-time dashboards with Grafana

## 📊 Data Pipeline

### 1. Data Ingestion
```python
# Example: Ingest climate data
from src.data.ingestion import DataIngestionManager

ingestion_manager = DataIngestionManager()
result = ingestion_manager.ingest_climate_data(
    source_system="weather_station",
    raw_data=climate_data,
    file_path="/data/weather/station_001.json"
)
```

### 2. Data Transformation
```python
# Example: Transform data through layers
from src.transformation.bronze_to_silver import BronzeToSilverTransformer
from src.transformation.silver_to_gold import SilverToGoldTransformer

# Bronze to Silver
bronze_transformer = BronzeToSilverTransformer()
silver_data = bronze_transformer.transform(raw_data)

# Silver to Gold
gold_transformer = SilverToGoldTransformer()
analytics_data = gold_transformer.transform(silver_data)
```

### 3. Machine Learning
```python
# Example: Train climate risk model
from src.ml.model_manager import ModelManager

model_manager = ModelManager()
model = model_manager.train_climate_risk_model(
    training_data=analytics_data,
    target_column="risk_score"
)
```

## 🔄 Airflow DAGs

### Available DAGs
1. **climate_data_ingestion**: Ingests data from various sources
2. **climate_data_transformation**: Transforms data through medallion layers
3. **ml_training**: Trains and evaluates ML models

### Creating Custom DAGs
```python
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator

def my_climate_task():
    # Your climate data processing logic
    pass

dag = DAG(
    'my_climate_dag',
    default_args={
        'owner': 'climaris-team',
        'start_date': datetime(2025, 9, 6),
    },
    schedule_interval=timedelta(hours=6),
    catchup=False
)

task = PythonOperator(
    task_id='my_climate_task',
    python_callable=my_climate_task,
    dag=dag
)
```

## 🗄️ Database Schema

### Main Schemas
- `bronze`: Raw data storage
- `silver`: Cleaned data
- `gold`: Analytics-ready data
- `airflow`: Airflow metadata
- `mlflow`: ML model metadata
- `monitoring`: System monitoring data

### Key Tables
```sql
-- Bronze layer
bronze.climate_data
bronze.satellite_data
bronze.ground_station_data

-- Silver layer
silver.climate_measurements
silver.spatial_data

-- Gold layer
gold.climate_risk_indicators
gold.climate_statistics
gold.ml_features
```

## 🧪 Testing

### Running Tests
```bash
# Run all tests
python -m pytest tests/

# Run specific test categories
python -m pytest tests/unit/
python -m pytest tests/integration/
python -m pytest tests/e2e/

# Test data ingestion
python scripts/test_data_ingestion.py
```

### Test Data
Sample data is available in `data/samples/`:
- `sample_climate_data.json`: Multi-station climate data
- `sample_satellite_data.json`: Satellite imagery data
- `sample_risk_indicators.json`: Climate risk metrics

## 📈 Monitoring

### Grafana Dashboards
- **Climaris Overview**: System health and performance
- **Climate Data**: Data ingestion and quality metrics
- **ML Models**: Model performance and drift detection

### Prometheus Metrics
- `climaris_data_points_total`: Data ingestion rate
- `climaris_temperature_*`: Temperature measurements
- `airflow_dag_run_state`: DAG execution status

## 🔧 Development Tools

### Useful Scripts
```bash
# Start development environment
./scripts/start_climaris_dev.sh start

# Check service status
./scripts/start_climaris_dev.sh status

# View logs
./scripts/start_climaris_dev.sh logs [service]

# Stop all services
./scripts/start_climaris_dev.sh stop

# Test data pipeline
python scripts/test_data_ingestion.py
```

### Environment Management
```bash
# Set up permanent environment
./scripts/setup_environment.sh

# This creates:
# - Shell aliases
# - Desktop shortcuts
# - Persistent Podman configuration
```

## 🐛 Troubleshooting

### Common Issues

#### Services Not Starting
```bash
# Check Podman service
podman system service --time=0 &

# Verify Docker host
echo $DOCKER_HOST

# Check port conflicts
netstat -tlnp | grep -E ':(5432|6379|8080|8081|3000|5000|9090)'
```

#### Database Connection Issues
```bash
# Test PostgreSQL connection
docker exec -it climaris-postgres psql -U climaris -d climaris -c "SELECT 1;"

# Check if databases exist
docker exec -it climaris-postgres psql -U climaris -d climaris -c "\l"
```

#### Airflow DAG Issues
```bash
# Check Airflow logs
docker-compose -f docker-compose.dev.yml logs airflow-webserver

# Restart Airflow services
docker-compose -f docker-compose.dev.yml restart airflow-webserver airflow-scheduler
```

### Log Locations
- Airflow: `logs/airflow/`
- Application: `logs/climaris/`
- Database: `logs/postgres/`

## 📚 Additional Resources

### Documentation
- [Architecture Overview](architecture/README.md)
- [API Documentation](api/README.md)
- [Deployment Guide](deployment/README.md)

### External Links
- [Airflow Documentation](https://airflow.apache.org/docs/)
- [PostGIS Documentation](https://postgis.net/documentation/)
- [MLflow Documentation](https://mlflow.org/docs/)

## 🤝 Contributing

### Development Workflow
1. Create feature branch
2. Make changes
3. Run tests
4. Submit pull request

### Code Standards
- Follow PEP 8 for Python
- Use type hints
- Write comprehensive tests
- Document public APIs

## 📞 Support

For questions or issues:
- Check the troubleshooting section
- Review logs in `logs/` directory
- Create an issue in the repository
- Contact the development team

---

**Happy coding! 🌍🌡️📊**
