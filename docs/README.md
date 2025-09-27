# Climaris Documentation

Welcome to the Climaris documentation! This guide will help you get started with the platform.

## 🚀 **Quick Start**

### Prerequisites

- **Python**: 3.13+ (fully tested and compatible)
- **Docker**: 20.10+ (for containerized deployment)
- **PostgreSQL**: 13+ with PostGIS extension
- **Redis**: 6.0+ (for caching and message broker)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Exemplify777/climaris.git
   cd climaris
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements/dev.txt
   ```

4. **Set up environment**
   ```bash
   cp config/environment.example .env
   # Edit .env with your configuration
   ```

5. **Initialize database**
   ```bash
   python scripts/setup_database.py
   ```

6. **Run the platform**
   ```bash
   python scripts/start_climaris_simple.py
   ```

### Docker Deployment

```bash
# Development environment
docker-compose -f docker-compose.dev.yml up -d

# Production environment
docker-compose -f docker-compose.prod.yml up -d
```

## 📚 **Documentation Structure**

### **Getting Started**
- **[README.md](README.md)** - Main getting started guide
- **[Installation Guide](INSTALLATION.md)** - Detailed installation instructions
- **[Quick Start](QUICK_START.md)** - Get up and running quickly

### **Architecture & Design**
- **[Architecture Overview](architecture/README.md)** - System architecture and design patterns
- **[ML Models](ml/README.md)** - Machine learning models and pipelines
- **[Data Pipeline](pipelines/README.md)** - Data processing pipeline documentation

### **Deployment & Operations**
- **[Deployment Guide](deployment/README.md)** - Deployment guides and configurations
- **[Production Deployment](PRODUCTION_DEPLOYMENT.md)** - Production deployment instructions
- **[Monitoring](MONITORING.md)** - Monitoring and observability setup

### **API & Development**
- **[API Documentation](API_DOCUMENTATION.md)** - Complete API reference
- **[Development Guide](DEVELOPMENT_GUIDE.md)** - Development setup and guidelines
- **[Contributing](CONTRIBUTING.md)** - How to contribute to the project

### **Troubleshooting & Support**
- **[Troubleshooting](troubleshooting.md)** - Common issues and solutions
- **[FAQ](faq.md)** - Frequently asked questions
- **[Support](SUPPORT.md)** - Getting help and support

## 🏗️ **Platform Components**

### **Core Infrastructure**
- **Database Manager**: SQLAlchemy + PostGIS integration
- **Data Ingestion**: Multi-source data collection
- **Great Expectations**: Data validation and quality
- **Model Manager**: ML training and evaluation
- **GeoServer Manager**: Geospatial service management
- **Airflow DAGs**: Workflow orchestration

### **Advanced Features**
- **Multi-tenant Architecture**: Organization isolation and management
- **Real-time Analytics**: WebSocket support for live data streaming
- **Security Features**: Rate limiting and access control
- **Data Export**: Multiple format support (CSV, JSON, Excel, GeoJSON)

### **Machine Learning**
- **Random Forest**: Climate risk classification and regression
- **LSTM Networks**: Time series forecasting and prediction
- **Graph Neural Networks**: Spatial climate risk analysis
- **Model Management**: MLflow integration for model tracking

## 🔧 **Development Setup**

### **Local Development**

1. **Clone and setup**
   ```bash
   git clone https://github.com/Exemplify777/climaris.git
   cd climaris
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements/dev.txt
   ```

2. **Configure environment**
   ```bash
   cp config/environment.example .env
   # Edit .env with your configuration
   ```

3. **Initialize database**
   ```bash
   python scripts/setup_database.py
   ```

4. **Run tests**
   ```bash
   python -m pytest tests/ -v
   ```

### **Docker Development**

```bash
# Start development stack
docker-compose -f docker-compose.dev.yml up -d

# Access services
# Airflow: http://localhost:8080
# GeoServer: http://localhost:8081
# MLflow: http://localhost:5000
```

## 🧪 **Testing**

### **Running Tests**

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test categories
python -m pytest tests/unit/ -v
python -m pytest tests/integration/ -v
python -m pytest tests/e2e/ -v

# Run with coverage
python -m pytest tests/ --cov=src --cov-report=html
```

### **Test Categories**

- **Unit Tests**: Test individual components in isolation
- **Integration Tests**: Test component interactions
- **End-to-End Tests**: Test complete workflows
- **Performance Tests**: Test system performance

## 🌍 **Use Cases**

- **Climate Risk Assessment**: Analyze climate risks for specific locations
- **Weather Forecasting**: Predict weather patterns and extreme events
- **Agricultural Planning**: Support crop planning and yield prediction
- **Urban Planning**: Assess climate impacts on urban areas
- **Research**: Academic and scientific climate research
- **Enterprise**: Multi-tenant climate risk management for organizations

## 🔒 **Security & Compliance**

- **Authentication**: JWT-based authentication system
- **Authorization**: Role-based access control (RBAC)
- **Data Encryption**: Encryption at rest and in transit
- **Rate Limiting**: API rate limiting and abuse prevention
- **Audit Logging**: Comprehensive audit trails
- **GDPR Compliance**: Data privacy and protection features

## 📊 **Performance**

- **Scalability**: Horizontal scaling with Docker and Kubernetes
- **Performance**: Optimized for high-throughput data processing
- **Monitoring**: Comprehensive monitoring with Prometheus and Grafana
- **Caching**: Redis-based caching for improved performance

## 🤝 **Contributing**

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### **Development Process**

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests (`python -m pytest tests/ -v`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## 📞 **Support**

### **Getting Help**

- **Documentation**: Check the [docs/](docs/) directory
- **Issues**: Report bugs and request features via [GitHub Issues](https://github.com/Exemplify777/climaris/issues)
- **Discussions**: Join community discussions via [GitHub Discussions](https://github.com/Exemplify777/climaris/discussions)

### **Common Commands**

```bash
# Check platform status
python scripts/start_climaris_simple.py

# Run full demo
python scripts/demo_climaris.py

# Start services
docker-compose -f docker-compose.dev.yml up -d

# Run tests
python -m pytest tests/
```

## 📄 **License**

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

**Start your climate analysis journey today! 🌍🌡️📊**