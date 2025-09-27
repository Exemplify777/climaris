# Installation Guide

Detailed installation instructions for Climaris on various platforms.

## 📋 **System Requirements**

### **Minimum Requirements**
- **OS**: Linux (Ubuntu 20.04+), macOS 10.15+, Windows 10+
- **Python**: 3.11+ (3.13+ recommended)
- **RAM**: 4GB minimum, 8GB+ recommended
- **Storage**: 10GB available space
- **Network**: Internet connection for data sources

### **Recommended Requirements**
- **OS**: Linux (Ubuntu 22.04+)
- **Python**: 3.13+
- **RAM**: 16GB+
- **Storage**: 100GB+ SSD
- **CPU**: 4+ cores
- **Network**: Stable broadband connection

## 🐍 **Python Installation**

### **Using pip (Recommended)**
```bash
# Install from PyPI (when available)
pip install climaris

# Or install from source
pip install git+https://github.com/Exemplify777/climaris.git
```

### **From Source**
```bash
# Clone repository
git clone https://github.com/Exemplify777/climaris.git
cd climaris

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements/prod.txt
```

## 🐳 **Docker Installation**

### **Docker Compose (Recommended)**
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
```

### **Docker Build**
```bash
# Build custom image
docker build -t climaris:latest .

# Run container
docker run -p 5002:5002 -p 5432:5432 -p 6379:6379 climaris:latest
```

## 🗄️ **Database Setup**

### **PostgreSQL with PostGIS**
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install postgresql postgresql-contrib postgis

# macOS
brew install postgresql postgis

# Windows
# Download from https://www.postgresql.org/download/windows/

# Create database
sudo -u postgres psql
CREATE DATABASE climaris;
CREATE USER climaris WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE climaris TO climaris;
\q

# Enable PostGIS
psql -U climaris -d climaris -c "CREATE EXTENSION postgis;"
```

### **Redis**
```bash
# Ubuntu/Debian
sudo apt install redis-server

# macOS
brew install redis

# Windows
# Download from https://github.com/microsoftarchive/redis/releases

# Start Redis
redis-server
```

## ⚙️ **Configuration**

### **Environment Variables**
```bash
# Copy example configuration
cp config/environment.example .env

# Edit configuration
nano .env
```

### **Required Settings**
```bash
# Database
POSTGRES_DB=climaris
POSTGRES_USER=climaris
POSTGRES_PASSWORD=your_secure_password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=your_redis_password

# API
API_HOST=0.0.0.0
API_PORT=5002
SECRET_KEY=your_secret_key

# Security
JWT_SECRET_KEY=your_jwt_secret
ENCRYPTION_KEY=your_encryption_key
```

### **Optional Settings**
```bash
# MLflow
MLFLOW_TRACKING_URI=http://localhost:5000

# Airflow
AIRFLOW_HOME=/opt/airflow

# GeoServer
GEOSERVER_URL=http://localhost:8081/geoserver
GEOSERVER_USER=admin
GEOSERVER_PASSWORD=geoserver

# Monitoring
PROMETHEUS_URL=http://localhost:9090
GRAFANA_URL=http://localhost:3000
```

## 🚀 **Initial Setup**

### **Database Initialization**
```bash
# Run database setup
python scripts/setup_database.py

# Create admin user
python scripts/create_admin_user.py --email admin@example.com --password admin123
```

### **Verify Installation**
```bash
# Check API health
curl http://localhost:5002/health

# Check database connection
python scripts/check_database.py

# Run tests
python -m pytest tests/unit/ -v
```

## 🔧 **Platform-Specific Instructions**

### **Ubuntu 22.04+**
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.13
sudo apt install software-properties-common
sudo add-apt-repository ppa:deadsnakes/ppa
sudo apt update
sudo apt install python3.13 python3.13-venv python3.13-dev

# Install dependencies
sudo apt install postgresql postgresql-contrib postgis redis-server git

# Install Climaris
git clone https://github.com/Exemplify777/climaris.git
cd climaris
python3.13 -m venv venv
source venv/bin/activate
pip install -r requirements/prod.txt
```

### **macOS**
```bash
# Install Homebrew (if not installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install dependencies
brew install python@3.13 postgresql postgis redis git

# Install Climaris
git clone https://github.com/Exemplify777/climaris.git
cd climaris
python3.13 -m venv venv
source venv/bin/activate
pip install -r requirements/prod.txt
```

### **Windows**
```powershell
# Install Python 3.13 from https://python.org
# Install PostgreSQL from https://postgresql.org/download/windows/
# Install Redis from https://github.com/microsoftarchive/redis/releases

# Install Climaris
git clone https://github.com/Exemplify777/climaris.git
cd climaris
python -m venv venv
venv\Scripts\activate
pip install -r requirements/prod.txt
```

## 🐳 **Docker Installation**

### **Docker Compose**
```bash
# Install Docker and Docker Compose
# Ubuntu: https://docs.docker.com/engine/install/ubuntu/
# macOS: https://docs.docker.com/desktop/mac/install/
# Windows: https://docs.docker.com/desktop/windows/install/

# Clone and start Climaris
git clone https://github.com/Exemplify777/climaris.git
cd climaris
docker-compose -f docker-compose.prod.yml up -d
```

### **Kubernetes**
```bash
# Install kubectl and minikube
# https://kubernetes.io/docs/tasks/tools/

# Deploy to Kubernetes
kubectl apply -f k8s/
```

## 🔍 **Verification**

### **Health Checks**
```bash
# API health
curl http://localhost:5002/health

# Database health
python scripts/check_database.py

# Redis health
python scripts/check_redis.py

# All services
python scripts/health_check.py
```

### **Test Data**
```bash
# Load sample data
python scripts/load_sample_data.py

# Run demo
python scripts/demo_climaris.py
```

## 🆘 **Troubleshooting**

### **Common Issues**

#### **Python Version Issues**
```bash
# Check Python version
python --version

# Should be 3.11+ (3.13+ recommended)
# If not, install correct version
```

#### **Database Connection Issues**
```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Check database exists
psql -U postgres -c "\l"

# Check PostGIS extension
psql -U climaris -d climaris -c "SELECT PostGIS_version();"
```

#### **Redis Connection Issues**
```bash
# Check Redis status
sudo systemctl status redis

# Test Redis connection
redis-cli ping
```

#### **Port Conflicts**
```bash
# Check if ports are in use
netstat -tulpn | grep :5002
netstat -tulpn | grep :5432
netstat -tulpn | grep :6379

# Kill processes if needed
sudo kill -9 <PID>
```

### **Getting Help**

- **Documentation**: Check this guide and other docs
- **GitHub Issues**: Report bugs and request help
- **Community**: Join discussions and ask questions
- **Logs**: Check application logs for errors

## 📚 **Next Steps**

1. **Read the [Quick Start Guide](QUICK_START.md)** for immediate usage
2. **Follow the [User Guide](USER_GUIDE.md)** for detailed instructions
3. **Check the [Admin Guide](ADMIN_GUIDE.md)** for system management
4. **Explore the [API Documentation](API_DOCUMENTATION.md)** for integration

---

**Installation complete! Welcome to Climaris! 🌍🌡️📊**
