#!/bin/bash

echo "🔧 Setting up Airflow in Docker - Working Solution"
echo "=================================================="

# Stop any existing Airflow containers
echo "1. Stopping existing Airflow containers..."
sudo docker-compose -f docker-compose.dev.yml stop airflow-webserver airflow-scheduler airflow-worker airflow-init 2>/dev/null || true
sudo docker-compose -f docker-compose.dev.yml rm -f airflow-webserver airflow-scheduler airflow-worker airflow-init 2>/dev/null || true

# Create proper log directories with correct permissions
echo "2. Creating log directories..."
sudo mkdir -p logs/airflow/{scheduler,webserver,worker}
sudo chmod -R 777 logs/airflow

# Create a simple Airflow configuration
echo "3. Creating working Airflow configuration..."
cat > docker-compose.airflow-working.yml << 'EOF'
version: '3.8'

services:
  # Use existing PostgreSQL and Redis
  postgres:
    image: postgis/postgis:15-3.3
    container_name: climaris-postgres
    environment:
      POSTGRES_DB: climaris
      POSTGRES_USER: climaris
      POSTGRES_PASSWORD: climaris
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U climaris -d climaris"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - climaris-network

  redis:
    image: redis:7-alpine
    container_name: climaris-redis
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - climaris-network

  # Airflow with SQLite (simpler setup)
  airflow-webserver:
    image: apache/airflow:2.7.1
    container_name: climaris-airflow-webserver
    environment:
      AIRFLOW__CORE__EXECUTOR: LocalExecutor
      AIRFLOW__CORE__FERNET_KEY: 'your-fernet-key-here'
      AIRFLOW__CORE__DAGS_ARE_PAUSED_AT_CREATION: 'true'
      AIRFLOW__CORE__LOAD_EXAMPLES: 'false'
      AIRFLOW__API__AUTH_BACKENDS: 'airflow.api.auth.backend.session,airflow.api.auth.backend.basic_auth'
      AIRFLOW__LOGGING__LOGGING_LEVEL: 'INFO'
      AIRFLOW__CORE__DEFAULT_UI_TIMEZONE: 'UTC'
    volumes:
      - ./src/airflow:/opt/airflow/dags
      - ./logs/airflow:/opt/airflow/logs
      - airflow_db:/opt/airflow/airflow.db
    ports:
      - "8080:8080"
    networks:
      - climaris-network
    command: >
      bash -c "
        airflow db init &&
        airflow users create --username admin --firstname Admin --lastname User --role Admin --email admin@climaris.local --password admin &&
        airflow webserver --port 8080
      "

  airflow-scheduler:
    image: apache/airflow:2.7.1
    container_name: climaris-airflow-scheduler
    depends_on:
      - airflow-webserver
    environment:
      AIRFLOW__CORE__EXECUTOR: LocalExecutor
      AIRFLOW__CORE__FERNET_KEY: 'your-fernet-key-here'
      AIRFLOW__CORE__DAGS_ARE_PAUSED_AT_CREATION: 'true'
      AIRFLOW__CORE__LOAD_EXAMPLES: 'false'
      AIRFLOW__LOGGING__LOGGING_LEVEL: 'INFO'
      AIRFLOW__CORE__DEFAULT_UI_TIMEZONE: 'UTC'
    volumes:
      - ./src/airflow:/opt/airflow/dags
      - ./logs/airflow:/opt/airflow/logs
      - airflow_db:/opt/airflow/airflow.db
    networks:
      - climaris-network
    command: airflow scheduler

volumes:
  postgres_data:
  airflow_db:

networks:
  climaris-network:
    driver: bridge
EOF

echo "4. Starting Airflow with working configuration..."
sudo docker-compose -f docker-compose.airflow-working.yml up -d

echo "5. Waiting for services to start..."
sleep 30

echo "6. Checking service status..."
sudo docker-compose -f docker-compose.airflow-working.yml ps

echo ""
echo "🎉 Airflow setup complete!"
echo "Access Airflow at: http://localhost:8080"
echo "Login: admin / admin"
echo ""
echo "To integrate with existing services, you can:"
echo "1. Use this working Airflow setup"
echo "2. Connect it to your existing PostgreSQL/Redis"
echo "3. Or use the hybrid approach (local Airflow + Docker services)"
