# Climaris User Guide

Welcome to Climaris! This comprehensive user guide will help you get the most out of the climate risk analysis platform.

> **📚 Related Guides**: [Quick Start](../getting-started/quick-start.md) | [Analytics Guide](analytics-guide.md) | [WebSocket Guide](websocket-guide.md) | [Multi-tenant Guide](multi-tenant-guide.md) | [FAQ](faq.md) | [Troubleshooting](troubleshooting.md)

## 🎯 **User Journey Overview**

```mermaid
graph TD
    A[New User] --> B[Quick Start]
    B --> C[Explore Dashboard]
    C --> D[Upload Data]
    D --> E[Run Analytics]
    E --> F[View Insights]
    F --> G[Export Results]
    G --> H[Advanced Features]
    
    H --> I[Real-time Monitoring]
    H --> J[API Integration]
    H --> K[Multi-tenant Setup]
    H --> L[Custom Dashboards]
    
    style A fill:#e1f5fe
    style B fill:#e8f5e8
    style C fill:#fff3e0
    style D fill:#f3e5f5
    style E fill:#e0f2f1
    style F fill:#fce4ec
    style G fill:#f1f8e9
    style H fill:#e8eaf6
```

## 📋 **Table of Contents**

1. [Getting Started](#getting-started)
2. [Platform Overview](#platform-overview)
3. [Data Management](#data-management)
4. [Analytics & Insights](#analytics--insights)
5. [Real-time Monitoring](#real-time-monitoring)
6. [Multi-tenant Features](#multi-tenant-features)
7. [API Usage](#api-usage)
8. [Troubleshooting](#troubleshooting)
9. [Best Practices](#best-practices)

---

## 🚀 **Getting Started**

### **What is Climaris?**

Climaris is an open source climate risk analysis platform that provides:
- **Real-time climate data analysis**
- **Machine learning-powered predictions**
- **Geospatial visualization and mapping**
- **Multi-tenant organization management**
- **Comprehensive API access**

### **Quick Setup**

1. **Access the Platform**
   ```bash
   # Start the platform
   python scripts/start_climaris_simple.py
   
   # Access the web interface
   # Open http://localhost:5002 in your browser
   ```

2. **First Login**
   - Default credentials: `admin@climaris.org` / `admin123`
   - Change password on first login
   - Set up your organization profile

3. **Initial Configuration**
   - Configure data sources
   - Set up monitoring stations
   - Define analysis parameters

---

## 🏗️ **Platform Overview**

### **Main Dashboard**

The Climaris dashboard provides:
- **Real-time climate data** from multiple sources
- **Risk assessment indicators** with color-coded alerts
- **Interactive maps** showing climate patterns
- **Analytics charts** with trend analysis
- **System status** and health indicators

### **Navigation Menu**

- **🏠 Dashboard**: Main overview and real-time data
- **📊 Analytics**: Advanced analysis tools
- **🗺️ Maps**: Geospatial visualization
- **📈 Reports**: Generated reports and exports
- **⚙️ Settings**: Configuration and preferences
- **👥 Organizations**: Multi-tenant management (admin)

### **Key Features**

#### **Real-time Data Streaming**
- Live climate data updates every 30 seconds
- WebSocket connections for instant updates
- Push notifications for alerts and warnings

#### **Advanced Analytics**
- Trend analysis and forecasting
- Seasonality detection
- Anomaly identification
- Risk assessment scoring

#### **Geospatial Analysis**
- Interactive maps with multiple layers
- Heat maps for climate patterns
- Location-based risk assessment
- Export to various formats

---

## 📊 **Data Management**

### **Data Sources**

Climaris supports multiple data sources:

#### **Weather Stations**
- Ground-based weather stations
- Real-time temperature, humidity, precipitation
- Historical data access
- Quality validation and cleaning

#### **Satellite Data**
- Remote sensing data
- Global coverage
- High-resolution imagery
- Multi-spectral analysis

#### **Climate Models**
- Numerical weather prediction
- Climate projections
- Ensemble forecasting
- Long-term trends

### **Data Ingestion**

#### **Automatic Ingestion**
- Scheduled data collection
- Real-time streaming
- Quality validation
- Error handling and retry logic

#### **Manual Upload**
- CSV/JSON file upload
- Data format validation
- Mapping configuration
- Preview before import

#### **API Integration**
- RESTful API endpoints
- WebSocket streaming
- Authentication and authorization
- Rate limiting and quotas

### **Data Quality**

#### **Validation Rules**
- Range checks for temperature, humidity, etc.
- Temporal consistency validation
- Spatial correlation checks
- Missing data detection

#### **Quality Metrics**
- Data completeness percentage
- Accuracy scores
- Timeliness indicators
- Source reliability ratings

---

## 📈 **Analytics & Insights**

### **Time Series Analysis**

#### **Trend Detection**
- Linear regression analysis
- Trend strength calculation
- Statistical significance testing
- Confidence intervals

#### **Seasonality Analysis**
- Monthly pattern identification
- Seasonal decomposition
- Cyclical behavior detection
- Anomaly detection

#### **Forecasting**
- Short-term predictions (1-7 days)
- Medium-term forecasts (1-4 weeks)
- Long-term projections (1-12 months)
- Confidence intervals and accuracy metrics

### **Risk Assessment**

#### **Climate Risk Indicators**
- Temperature risk scores
- Precipitation risk levels
- Extreme weather probability
- Composite risk indices

#### **Spatial Analysis**
- Geographic risk distribution
- Hotspot identification
- Regional comparisons
- Risk propagation modeling

#### **Temporal Analysis**
- Historical risk trends
- Future risk projections
- Seasonal risk patterns
- Event frequency analysis

### **Visualization Tools**

#### **Interactive Charts**
- Time series plots
- Scatter plots and correlations
- Heat maps and contour plots
- Box plots and distributions

#### **Dashboard Widgets**
- Real-time gauges
- Trend indicators
- Alert panels
- Summary statistics

#### **Export Options**
- PNG/PDF image export
- CSV data export
- JSON API responses
- Interactive HTML reports

---

## ⚡ **Real-time Monitoring**

### **Live Data Streams**

#### **WebSocket Connections**
```javascript
// Connect to real-time data stream
const ws = new WebSocket('ws://localhost:5002/ws/climate-data');

ws.onmessage = function(event) {
    const data = JSON.parse(event.data);
    console.log('New climate data:', data);
};
```

#### **Data Types**
- **Temperature**: Real-time temperature readings
- **Humidity**: Current humidity levels
- **Precipitation**: Rainfall and snowfall data
- **Wind**: Speed and direction measurements
- **Pressure**: Atmospheric pressure readings

### **Alerts and Notifications**

#### **Alert Types**
- **Temperature Alerts**: Extreme temperature warnings
- **Precipitation Alerts**: Heavy rainfall notifications
- **Wind Alerts**: High wind speed warnings
- **Quality Alerts**: Data quality issues
- **System Alerts**: Platform health notifications

#### **Notification Channels**
- **In-app Notifications**: Dashboard alerts
- **Email Notifications**: Email alerts
- **Webhook Integration**: External system integration
- **SMS Alerts**: Mobile notifications (if configured)

### **Monitoring Dashboards**

#### **Real-time Dashboard**
- Live data feeds
- Current conditions
- Recent trends
- Alert status

#### **Historical Dashboard**
- Past data analysis
- Trend comparisons
- Event timelines
- Performance metrics

---

## 🏢 **Multi-tenant Features**

### **Organization Management**

#### **Creating Organizations**
- Organization profile setup
- Admin user assignment
- Resource allocation
- Subscription tier selection

#### **User Management**
- User invitation and onboarding
- Role-based access control
- Permission management
- Activity monitoring

### **Data Isolation**

#### **Tenant-specific Data**
- Isolated data storage
- Secure data access
- Cross-tenant protection
- Audit logging

#### **Resource Limits**
- API call quotas
- Data storage limits
- User count restrictions
- Feature access controls

### **Subscription Tiers**

#### **Free Tier**
- 5 weather stations
- 10,000 data points
- Basic analytics
- Community support

#### **Basic Tier**
- 25 weather stations
- 100,000 data points
- Advanced analytics
- Email support

#### **Professional Tier**
- 100 weather stations
- 1,000,000 data points
- Premium analytics
- Priority support

#### **Enterprise Tier**
- 1,000 weather stations
- 10,000,000 data points
- Custom analytics
- Dedicated support

---

## 🔌 **API Usage**

### **Authentication**

#### **API Keys**
```bash
# Get API key from settings
curl -X GET "http://localhost:5002/api/tenants/current" \
  -H "X-API-Key: your-api-key"
```

#### **JWT Tokens**
```bash
# Login and get token
curl -X POST "http://localhost:5002/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password"}'
```

### **Core Endpoints**

#### **Climate Data**
```bash
# Get current climate data
curl -X GET "http://localhost:5002/api/climate-data" \
  -H "X-API-Key: your-api-key"

# Get historical data
curl -X GET "http://localhost:5002/api/climate-data/history?days=30" \
  -H "X-API-Key: your-api-key"
```

#### **Analytics**
```bash
# Get trend analysis
curl -X GET "http://localhost:5002/api/analytics/trend?station_id=ST001" \
  -H "X-API-Key: your-api-key"

# Get risk assessment
curl -X GET "http://localhost:5002/api/analytics/risk?location=40.7128,-74.0060" \
  -H "X-API-Key: your-api-key"
```

#### **Organizations**
```bash
# Get organization info
curl -X GET "http://localhost:5002/api/tenants/current" \
  -H "X-API-Key: your-api-key"

# Get usage statistics
curl -X GET "http://localhost:5002/api/tenants/current/usage" \
  -H "X-API-Key: your-api-key"
```

### **WebSocket API**

#### **Real-time Data**
```javascript
// Connect to climate data stream
const ws = new WebSocket('ws://localhost:5002/ws/climate-data');

// Connect to alerts stream
const alertsWs = new WebSocket('ws://localhost:5002/ws/alerts');

// Connect to ML predictions stream
const mlWs = new WebSocket('ws://localhost:5002/ws/ml-predictions');
```

---

## 🔧 **Troubleshooting**

### **Common Issues**

#### **Connection Problems**
- **Issue**: Cannot connect to platform
- **Solution**: Check if services are running
- **Command**: `python scripts/start_climaris_simple.py`

#### **Data Not Loading**
- **Issue**: Dashboard shows no data
- **Solution**: Check data sources and connections
- **Check**: Data ingestion logs and API status

#### **WebSocket Disconnections**
- **Issue**: Real-time updates stop working
- **Solution**: Check network connection and refresh page
- **Prevention**: Implement reconnection logic

#### **API Rate Limiting**
- **Issue**: API calls are being rate limited
- **Solution**: Check API usage and upgrade subscription
- **Monitor**: Usage statistics in organization settings

### **Performance Issues**

#### **Slow Dashboard Loading**
- **Cause**: Large datasets or network issues
- **Solution**: Use data filtering and pagination
- **Optimization**: Enable caching and compression

#### **High Memory Usage**
- **Cause**: Large datasets in memory
- **Solution**: Implement data streaming and pagination
- **Monitoring**: Check system resources

### **Getting Help**

#### **Documentation**
- Check this user guide
- Review API documentation
- Read troubleshooting guides

#### **Community Support**
- GitHub Issues: Report bugs and request features
- GitHub Discussions: Ask questions and share ideas
- Community Forum: Connect with other users

#### **Professional Support**
- Email support (Basic+ tiers)
- Priority support (Professional+ tiers)
- Dedicated support (Enterprise tier)

---

## 💡 **Best Practices**

### **Data Management**

#### **Data Quality**
- Regularly validate data sources
- Monitor data completeness
- Set up quality alerts
- Review and clean data regularly

#### **Performance Optimization**
- Use appropriate data filters
- Implement caching strategies
- Monitor API usage
- Optimize query patterns

### **Security**

#### **API Security**
- Use strong API keys
- Rotate keys regularly
- Monitor API usage
- Implement rate limiting

#### **Data Protection**
- Follow data privacy guidelines
- Implement access controls
- Monitor user activities
- Regular security audits

### **Monitoring**

#### **System Health**
- Monitor platform performance
- Set up alerting
- Regular health checks
- Performance optimization

#### **Data Monitoring**
- Track data quality metrics
- Monitor ingestion rates
- Set up data alerts
- Regular data validation

---

## 📚 **Additional Resources**

### **Documentation**
- [API Reference](API_DOCUMENTATION.md)
- [WebSocket Guide](WEBSOCKET_GUIDE.md)
- [Analytics Guide](ANALYTICS_GUIDE.md)
- [Multi-tenant Guide](MULTI_TENANT_GUIDE.md)

### **Examples**
- [Code Examples](EXAMPLES.md)
- [API Examples](API_EXAMPLES.md)
- [Dashboard Examples](DASHBOARD_EXAMPLES.md)

### **Community**
- [Contributing Guide](../CONTRIBUTING.md)
- [GitHub Repository](https://github.com/Exemplify777/climaris)
- [Community Forum](https://github.com/Exemplify777/climaris/discussions)

---

**Happy analyzing! 🌍🌡️📊**

*This user guide will help you make the most of Climaris. For additional help, check the troubleshooting section or reach out to the community.*
