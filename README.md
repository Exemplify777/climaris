# 🌍 Climaris - Open Source Climate Risk Analysis Platform

[![Python](https://img.shields.io/badge/Python-3.13+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-168%20Passing-brightgreen.svg)](tests/)
[![Coverage](https://img.shields.io/badge/Coverage-97.6%25-brightgreen.svg)](tests/)

**Climaris** is an open source, production-ready geospatial climate risk analysis platform that provides comprehensive capabilities for climate data processing, machine learning, and geospatial analysis. Built with enterprise-grade technologies and following industry best practices.

## 🌟 **Key Features**

- **🏗️ Medallion Architecture**: Bronze (raw) → Silver (validated) → Gold (analytics-ready) data layers
- **🤖 Advanced ML Models**: Random Forest, LSTM, and Graph Neural Networks for climate risk prediction
- **🔍 Data Validation**: Great Expectations validation suites for automated data quality assurance
- **🌍 Geospatial Services**: OGC-compliant WMS/WFS services via GeoServer
- **🔄 Workflow Orchestration**: Apache Airflow for complete pipeline automation
- **📊 Production Monitoring**: Prometheus + Grafana for observability and alerting
- **🐳 Containerized Deployment**: Docker and Kubernetes support for scalability
- **🔒 Enterprise Security**: Authentication, authorization, and encryption
- **🏢 Multi-tenant Architecture**: Support for multiple organizations with data isolation
- **⚡ Real-time Analytics**: WebSocket support for live climate data streaming

## 🏗️ **Architecture**

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Data Sources  │    │  Data Pipeline  │    │   Analytics &   │
│                 │    │                 │    │   ML Models     │
│ • Satellite     │───▶│ • Bronze Layer  │───▶│ • Random Forest │
│ • Ground Station│    │ • Silver Layer  │    │ • LSTM Models   │
│ • Climate Models│    │ • Gold Layer    │    │ • GNN Models    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │  Geospatial     │
                       │   Services      │
                       │                 │
                       │ • GeoServer     │
                       │ • PostGIS       │
                       │ • OGC Services  │
                       └─────────────────┘
```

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

## 📚 **Documentation**

- **[Getting Started](docs/getting-started/)** - Installation and quick start guides
- **[User Guides](docs/user-guides/)** - Complete user documentation
- **[Admin Guides](docs/admin-guides/)** - System administration
- **[Developer Guides](docs/developer-guides/)** - Development and contributing
- **[API Reference](docs/api-reference/)** - Complete API documentation
- **[Architecture](docs/architecture/)** - System design and architecture
- **[Deployment](docs/deployment/)** - Deployment guides
- **[Security](docs/security/)** - Security administration
- **[Examples](docs/examples/)** - Code examples and tutorials

## 🧪 **Testing**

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

## 🏗️ **Development**

### Project Structure

```
climaris/
├── src/                    # Source code
│   ├── api/               # API endpoints and WebSocket handlers
│   ├── analytics/         # Time series analysis and forecasting
│   ├── data/              # Data management and ingestion
│   ├── ml/                # Machine learning models
│   ├── security/          # Authentication and rate limiting
│   ├── tenant/            # Multi-tenant architecture
│   └── ...
├── tests/                 # Test suite
├── docs/                  # Documentation
├── config/                # Configuration files
├── scripts/               # Utility scripts
└── docker/                # Docker configurations
```

### Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests (`python -m pytest tests/ -v`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## 🔧 **Core Components**

### **Data Pipeline**
- **Bronze Layer**: Raw data ingestion from multiple sources
- **Silver Layer**: Data cleaning, validation, and standardization
- **Gold Layer**: Business-ready aggregated data and analytics

### **Machine Learning**
- **Random Forest**: Climate risk classification and regression
- **LSTM Networks**: Time series forecasting and prediction
- **Graph Neural Networks**: Spatial climate risk analysis

### **Geospatial Services**
- **PostGIS**: Spatial database with advanced geospatial functions
- **GeoServer**: OGC-compliant web services (WMS, WFS, WCS)
- **Map Integration**: Support for various mapping libraries

### **Real-time Features**
- **WebSocket Support**: Live climate data streaming
- **Real-time Analytics**: Time series analysis and forecasting
- **Live Monitoring**: Real-time system monitoring and alerts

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

## 🤝 **Community**

- **Issues**: [GitHub Issues](https://github.com/Exemplify777/climaris/issues)
- **Discussions**: [GitHub Discussions](https://github.com/Exemplify777/climaris/discussions)
- **Documentation**: [Full Documentation](docs/)
- **Contributing**: [Contributing Guide](CONTRIBUTING.md)

## 📄 **License**

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 **Acknowledgments**

- Built with modern Python technologies and best practices
- Inspired by the need for accessible climate risk analysis tools
- Community-driven development and open source principles

## 🆘 **Support**

- **Documentation**: Check the [docs/](docs/) directory
- **Issues**: Report bugs and request features via [GitHub Issues](https://github.com/Exemplify777/climaris/issues)
- **Discussions**: Join community discussions via [GitHub Discussions](https://github.com/Exemplify777/climaris/discussions)

---

**Start your climate analysis journey today! 🌍🌡️📊**

*Climaris - Making climate risk analysis accessible to everyone.*
