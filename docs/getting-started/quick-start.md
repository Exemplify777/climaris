# Quick Start Guide

Get up and running with Climaris in minutes!

> **📚 Related Guides**: [Installation Guide](installation.md) | [User Guide](../user-guides/user-guide.md) | [Troubleshooting](../user-guides/troubleshooting.md)

## 🎯 **What You'll Learn**

This guide will help you:
- Set up Climaris in under 5 minutes
- Access the web dashboard
- Run your first climate analysis
- Understand the basic workflow

## 🔄 **Quick Start Workflow**

```mermaid
graph LR
    A[Clone Repository] --> B[Install Dependencies]
    B --> C[Start Platform]
    C --> D[Access Dashboard]
    D --> E[Run Analysis]
    E --> F[View Results]
    
    style A fill:#e1f5fe
    style B fill:#e8f5e8
    style C fill:#fff3e0
    style D fill:#f3e5f5
    style E fill:#e0f2f1
    style F fill:#fce4ec
```

## 🚀 **5-Minute Setup**

### **Prerequisites**
- Python 3.11+ installed
- Git installed
- 5 minutes of your time

### **Step 1: Clone and Install**
```bash
# Clone the repository
git clone https://github.com/Exemplify777/climaris.git
cd climaris

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements/dev.txt
```

### **Step 2: Quick Start**
```bash
# Start the platform
python scripts/start_climaris_simple.py

# Open your browser to http://localhost:5002
```

### **Step 3: Explore**
- View the dashboard with sample data
- Try the analytics features
- Check out the API documentation
- Explore the real-time data streams

## 🐳 **Docker Quick Start**

```bash
# Start with Docker
docker-compose -f docker-compose.dev.yml up -d

# Access services
# API: http://localhost:5002
# Airflow: http://localhost:8080
# GeoServer: http://localhost:8081
```

## 📊 **What You'll See**

- **Real-time Dashboard**: Live climate data
- **Analytics Tools**: Trend analysis and forecasting
- **Interactive Maps**: Geospatial visualization
- **API Endpoints**: RESTful API access
- **WebSocket Streams**: Real-time data updates

## 🎯 **Next Steps**

1. **Read the [User Guide](../user-guides/user-guide.md)** for detailed usage
2. **Check the [API Documentation](../api-reference/api-documentation.md)** for integration
3. **Explore [Examples](../examples/examples.md)** for code samples
4. **Join the [Community](https://github.com/Exemplify777/climaris/discussions)**

## 🔗 **Related Documentation**

- **[Installation Guide](installation.md)** - Detailed installation instructions
- **[User Guide](../user-guides/user-guide.md)** - Complete user manual
- **[Analytics Guide](../user-guides/analytics-guide.md)** - Advanced analytics features
- **[WebSocket Guide](../user-guides/websocket-guide.md)** - Real-time data streaming
- **[Troubleshooting](../user-guides/troubleshooting.md)** - Common issues and solutions

---

**Welcome to Climaris! 🌍🌡️📊**
