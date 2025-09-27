# Analytics Guide

Comprehensive guide to using Climaris analytics features for climate data analysis and insights.

> **📚 Related Guides**: [User Guide](user-guide.md) | [WebSocket Guide](websocket-guide.md) | [API Documentation](../api-reference/api-documentation.md) | [Examples](../examples/examples.md)

## 🔄 **Analytics Workflow**

```mermaid
graph TD
    A[Data Input] --> B[Data Validation]
    B --> C[Time Series Processing]
    C --> D[Statistical Analysis]
    D --> E[ML Model Application]
    E --> F[Risk Assessment]
    F --> G[Forecasting]
    G --> H[Anomaly Detection]
    H --> I[Results Visualization]
    I --> J[Export/API Output]
    
    subgraph "Data Sources"
        DS1[Climate Stations]
        DS2[Satellite Data]
        DS3[Weather APIs]
        DS4[User Uploads]
    end
    
    subgraph "Analysis Types"
        AT1[Trend Analysis]
        AT2[Seasonality Detection]
        AT3[Risk Scoring]
        AT4[Pattern Recognition]
    end
    
    subgraph "Output Formats"
        OF1[Interactive Charts]
        OF2[Geospatial Maps]
        OF3[API Responses]
        OF4[Export Files]
    end
    
    DS1 --> A
    DS2 --> A
    DS3 --> A
    DS4 --> A
    
    D --> AT1
    D --> AT2
    E --> AT3
    E --> AT4
    
    I --> OF1
    I --> OF2
    J --> OF3
    J --> OF4
    
    style A fill:#e1f5fe
    style B fill:#e8f5e8
    style C fill:#fff3e0
    style D fill:#f3e5f5
    style E fill:#e0f2f1
    style F fill:#fce4ec
    style G fill:#f1f8e9
    style H fill:#e8eaf6
    style I fill:#fce4ec
    style J fill:#e1f5fe
```

## 📋 **Table of Contents**

1. [Analytics Overview](#analytics-overview)
2. [Time Series Analysis](#time-series-analysis)
3. [Risk Assessment](#risk-assessment)
4. [Forecasting](#forecasting)
5. [Anomaly Detection](#anomaly-detection)
6. [Spatial Analysis](#spatial-analysis)
7. [API Usage](#api-usage)
8. [Examples](#examples)

---

## 📊 **Analytics Overview**

### **What is Climaris Analytics?**

Climaris provides powerful analytics capabilities for climate data:
- **Time Series Analysis**: Trend detection, seasonality analysis
- **Risk Assessment**: Climate risk scoring and classification
- **Forecasting**: Short and long-term predictions
- **Anomaly Detection**: Identify unusual patterns
- **Spatial Analysis**: Geographic climate patterns

### **Key Features**

#### **Real-time Analytics**
- Live data processing and analysis
- Instant insights and alerts
- WebSocket streaming of analytics results
- Interactive dashboards

#### **Historical Analysis**
- Long-term trend analysis
- Seasonal pattern detection
- Historical risk assessment
- Comparative analysis

#### **Predictive Analytics**
- Machine learning-powered forecasting
- Risk prediction models
- Scenario analysis
- Confidence intervals

---

## ⏰ **Time Series Analysis**

### **Trend Detection**

#### **Linear Trend Analysis**
```python
# API call for trend analysis
import requests

response = requests.get(
    "http://localhost:5002/api/analytics/trend",
    params={
        "station_id": "ST001",
        "measurement_type": "temperature",
        "period": "30d"
    },
    headers={"X-API-Key": "your-api-key"}
)

trend_data = response.json()
print(f"Trend: {trend_data['trend_direction']}")
print(f"Slope: {trend_data['slope']}")
print(f"R-squared: {trend_data['r_squared']}")
```

#### **Trend Analysis Results**
```json
{
    "trend_direction": "increasing",
    "slope": 0.15,
    "r_squared": 0.78,
    "p_value": 0.001,
    "confidence_level": 0.95,
    "period": "30d",
    "data_points": 720
}
```

### **Seasonality Analysis**

#### **Seasonal Decomposition**
```python
# Detect seasonal patterns
response = requests.get(
    "http://localhost:5002/api/analytics/seasonality",
    params={
        "station_id": "ST001",
        "measurement_type": "temperature",
        "period": "1y"
    }
)

seasonal_data = response.json()
print(f"Seasonal strength: {seasonal_data['seasonal_strength']}")
print(f"Peak season: {seasonal_data['peak_season']}")
```

#### **Seasonal Results**
```json
{
    "seasonal_strength": 0.85,
    "peak_season": "summer",
    "seasonal_amplitude": 12.5,
    "trend_component": 0.2,
    "seasonal_component": 0.85,
    "residual_component": 0.15
}
```

### **Cyclical Analysis**

#### **Detect Cycles**
```python
# Find cyclical patterns
response = requests.get(
    "http://localhost:5002/api/analytics/cycles",
    params={
        "station_id": "ST001",
        "measurement_type": "precipitation",
        "min_period": 7,
        "max_period": 365
    }
)

cycles = response.json()
for cycle in cycles['detected_cycles']:
    print(f"Period: {cycle['period']} days, Strength: {cycle['strength']}")
```

---

## ⚠️ **Risk Assessment**

### **Climate Risk Scoring**

#### **Calculate Risk Score**
```python
# Get climate risk assessment
response = requests.get(
    "http://localhost:5002/api/analytics/risk",
    params={
        "station_id": "ST001",
        "risk_factors": ["temperature", "precipitation", "wind"],
        "timeframe": "7d"
    }
)

risk_data = response.json()
print(f"Overall risk score: {risk_data['overall_risk']}")
print(f"Risk level: {risk_data['risk_level']}")
```

#### **Risk Assessment Results**
```json
{
    "overall_risk": 0.75,
    "risk_level": "high",
    "risk_factors": {
        "temperature": {
            "score": 0.8,
            "level": "high",
            "contribution": 0.4
        },
        "precipitation": {
            "score": 0.6,
            "level": "medium",
            "contribution": 0.3
        },
        "wind": {
            "score": 0.7,
            "level": "high",
            "contribution": 0.3
        }
    },
    "recommendations": [
        "Monitor temperature closely",
        "Prepare for high wind conditions"
    ]
}
```

### **Risk Thresholds**

#### **Configure Risk Thresholds**
```python
# Set custom risk thresholds
thresholds = {
    "temperature": {
        "low": 0.0,
        "medium": 0.4,
        "high": 0.7,
        "critical": 0.9
    },
    "precipitation": {
        "low": 0.0,
        "medium": 0.3,
        "high": 0.6,
        "critical": 0.8
    }
}

response = requests.post(
    "http://localhost:5002/api/analytics/risk/thresholds",
    json=thresholds,
    headers={"X-API-Key": "your-api-key"}
)
```

### **Risk Alerts**

#### **Set Up Risk Alerts**
```python
# Create risk alert
alert_config = {
    "station_id": "ST001",
    "risk_threshold": 0.7,
    "alert_type": "email",
    "recipients": ["admin@example.com"]
}

response = requests.post(
    "http://localhost:5002/api/analytics/alerts",
    json=alert_config
)
```

---

## 🔮 **Forecasting**

### **Short-term Forecasting**

#### **24-Hour Forecast**
```python
# Get 24-hour forecast
response = requests.get(
    "http://localhost:5002/api/analytics/forecast",
    params={
        "station_id": "ST001",
        "horizon": "24h",
        "measurement_type": "temperature"
    }
)

forecast = response.json()
for prediction in forecast['predictions']:
    print(f"{prediction['timestamp']}: {prediction['value']}°C (confidence: {prediction['confidence']})")
```

#### **Forecast Results**
```json
{
    "horizon": "24h",
    "model": "lstm",
    "confidence": 0.85,
    "predictions": [
        {
            "timestamp": "2024-09-12T00:00:00Z",
            "value": 22.5,
            "confidence": 0.9,
            "lower_bound": 20.1,
            "upper_bound": 24.9
        },
        {
            "timestamp": "2024-09-12T01:00:00Z",
            "value": 21.8,
            "confidence": 0.88,
            "lower_bound": 19.5,
            "upper_bound": 24.1
        }
    ]
}
```

### **Long-term Forecasting**

#### **Seasonal Forecast**
```python
# Get seasonal forecast
response = requests.get(
    "http://localhost:5002/api/analytics/forecast",
    params={
        "station_id": "ST001",
        "horizon": "3m",
        "measurement_type": "temperature",
        "include_seasonality": True
    }
)

seasonal_forecast = response.json()
print(f"Seasonal trend: {seasonal_forecast['seasonal_trend']}")
```

### **Ensemble Forecasting**

#### **Multiple Model Predictions**
```python
# Get ensemble forecast
response = requests.get(
    "http://localhost:5002/api/analytics/forecast/ensemble",
    params={
        "station_id": "ST001",
        "horizon": "7d",
        "models": ["lstm", "random_forest", "arima"]
    }
)

ensemble = response.json()
print(f"Ensemble confidence: {ensemble['ensemble_confidence']}")
print(f"Model agreement: {ensemble['model_agreement']}")
```

---

## 🔍 **Anomaly Detection**

### **Statistical Anomalies**

#### **Detect Anomalies**
```python
# Find anomalies in data
response = requests.get(
    "http://localhost:5002/api/analytics/anomalies",
    params={
        "station_id": "ST001",
        "measurement_type": "temperature",
        "method": "isolation_forest",
        "contamination": 0.1
    }
)

anomalies = response.json()
for anomaly in anomalies['detected_anomalies']:
    print(f"Anomaly at {anomaly['timestamp']}: {anomaly['value']} (score: {anomaly['anomaly_score']})")
```

#### **Anomaly Detection Results**
```json
{
    "method": "isolation_forest",
    "contamination": 0.1,
    "detected_anomalies": [
        {
            "timestamp": "2024-09-11T14:30:00Z",
            "value": 45.2,
            "anomaly_score": 0.95,
            "severity": "high",
            "context": "Temperature spike during afternoon"
        }
    ],
    "total_anomalies": 1,
    "anomaly_rate": 0.05
}
```

### **Real-time Anomaly Detection**

#### **Streaming Anomaly Detection**
```javascript
// WebSocket for real-time anomaly detection
const ws = new WebSocket('ws://localhost:5002/ws/anomalies');

ws.onmessage = function(event) {
    const anomaly = JSON.parse(event.data);
    if (anomaly.severity === 'high') {
        // Handle high-severity anomaly
        showAlert(anomaly);
    }
};
```

---

## 🗺️ **Spatial Analysis**

### **Geographic Patterns**

#### **Spatial Correlation**
```python
# Analyze spatial patterns
response = requests.get(
    "http://localhost:5002/api/analytics/spatial",
    params={
        "measurement_type": "temperature",
        "region": {
            "north": 40.8,
            "south": 40.6,
            "east": -73.9,
            "west": -74.1
        },
        "analysis_type": "correlation"
    }
)

spatial_data = response.json()
print(f"Spatial correlation: {spatial_data['correlation']}")
print(f"Hotspots: {len(spatial_data['hotspots'])}")
```

#### **Spatial Analysis Results**
```json
{
    "correlation": 0.78,
    "spatial_autocorrelation": 0.65,
    "hotspots": [
        {
            "latitude": 40.7128,
            "longitude": -74.0060,
            "intensity": 0.9,
            "radius": 1000
        }
    ],
    "coldspots": [
        {
            "latitude": 40.7500,
            "longitude": -73.9500,
            "intensity": 0.3,
            "radius": 800
        }
    ]
}
```

### **Heat Maps**

#### **Generate Heat Map**
```python
# Create temperature heat map
response = requests.get(
    "http://localhost:5002/api/analytics/heatmap",
    params={
        "measurement_type": "temperature",
        "resolution": "high",
        "format": "geojson"
    }
)

heatmap_data = response.json()
# Use with mapping libraries like Leaflet or Mapbox
```

---

## 🔌 **API Usage**

### **Analytics Endpoints**

#### **Available Endpoints**
```bash
# Time series analysis
GET /api/analytics/trend
GET /api/analytics/seasonality
GET /api/analytics/cycles

# Risk assessment
GET /api/analytics/risk
POST /api/analytics/risk/thresholds
GET /api/analytics/risk/history

# Forecasting
GET /api/analytics/forecast
GET /api/analytics/forecast/ensemble
GET /api/analytics/forecast/accuracy

# Anomaly detection
GET /api/analytics/anomalies
POST /api/analytics/anomalies/detect
GET /api/analytics/anomalies/history

# Spatial analysis
GET /api/analytics/spatial
GET /api/analytics/heatmap
GET /api/analytics/correlation
```

### **Authentication**

#### **API Key Authentication**
```python
import requests

headers = {
    "X-API-Key": "your-api-key",
    "Content-Type": "application/json"
}

response = requests.get(
    "http://localhost:5002/api/analytics/trend",
    headers=headers,
    params={"station_id": "ST001"}
)
```

#### **JWT Authentication**
```python
# Login and get token
login_response = requests.post(
    "http://localhost:5002/api/auth/login",
    json={
        "email": "user@example.com",
        "password": "password"
    }
)

token = login_response.json()["access_token"]

# Use token for authenticated requests
headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}
```

---

## 💡 **Examples**

### **Complete Analytics Workflow**

#### **Python Example**
```python
import requests
import pandas as pd
import matplotlib.pyplot as plt

class ClimarisAnalytics:
    def __init__(self, api_key, base_url="http://localhost:5002"):
        self.api_key = api_key
        self.base_url = base_url
        self.headers = {"X-API-Key": api_key}
    
    def analyze_station(self, station_id, days=30):
        """Complete analysis of a weather station"""
        
        # Get trend analysis
        trend = self.get_trend(station_id, days)
        print(f"Trend: {trend['trend_direction']} (slope: {trend['slope']})")
        
        # Get risk assessment
        risk = self.get_risk_assessment(station_id, days)
        print(f"Risk Level: {risk['risk_level']} (score: {risk['overall_risk']})")
        
        # Get forecast
        forecast = self.get_forecast(station_id, "7d")
        print(f"7-day forecast confidence: {forecast['confidence']}")
        
        # Detect anomalies
        anomalies = self.get_anomalies(station_id, days)
        print(f"Anomalies detected: {len(anomalies['detected_anomalies'])}")
        
        return {
            "trend": trend,
            "risk": risk,
            "forecast": forecast,
            "anomalies": anomalies
        }
    
    def get_trend(self, station_id, days):
        response = requests.get(
            f"{self.base_url}/api/analytics/trend",
            headers=self.headers,
            params={"station_id": station_id, "period": f"{days}d"}
        )
        return response.json()
    
    def get_risk_assessment(self, station_id, days):
        response = requests.get(
            f"{self.base_url}/api/analytics/risk",
            headers=self.headers,
            params={"station_id": station_id, "timeframe": f"{days}d"}
        )
        return response.json()
    
    def get_forecast(self, station_id, horizon):
        response = requests.get(
            f"{self.base_url}/api/analytics/forecast",
            headers=self.headers,
            params={"station_id": station_id, "horizon": horizon}
        )
        return response.json()
    
    def get_anomalies(self, station_id, days):
        response = requests.get(
            f"{self.base_url}/api/analytics/anomalies",
            headers=self.headers,
            params={"station_id": station_id, "period": f"{days}d"}
        )
        return response.json()

# Usage
analytics = ClimarisAnalytics("your-api-key")
results = analytics.analyze_station("ST001", days=30)
```

#### **JavaScript Example**
```javascript
class ClimarisAnalytics {
    constructor(apiKey, baseUrl = 'http://localhost:5002') {
        this.apiKey = apiKey;
        this.baseUrl = baseUrl;
    }
    
    async analyzeStation(stationId, days = 30) {
        try {
            // Get trend analysis
            const trend = await this.getTrend(stationId, days);
            console.log(`Trend: ${trend.trend_direction} (slope: ${trend.slope})`);
            
            // Get risk assessment
            const risk = await this.getRiskAssessment(stationId, days);
            console.log(`Risk Level: ${risk.risk_level} (score: ${risk.overall_risk})`);
            
            // Get forecast
            const forecast = await this.getForecast(stationId, '7d');
            console.log(`7-day forecast confidence: ${forecast.confidence}`);
            
            return { trend, risk, forecast };
        } catch (error) {
            console.error('Analysis failed:', error);
        }
    }
    
    async getTrend(stationId, days) {
        const response = await fetch(
            `${this.baseUrl}/api/analytics/trend?station_id=${stationId}&period=${days}d`,
            { headers: { 'X-API-Key': this.apiKey } }
        );
        return await response.json();
    }
    
    async getRiskAssessment(stationId, days) {
        const response = await fetch(
            `${this.baseUrl}/api/analytics/risk?station_id=${stationId}&timeframe=${days}d`,
            { headers: { 'X-API-Key': this.apiKey } }
        );
        return await response.json();
    }
    
    async getForecast(stationId, horizon) {
        const response = await fetch(
            `${this.baseUrl}/api/analytics/forecast?station_id=${stationId}&horizon=${horizon}`,
            { headers: { 'X-API-Key': this.apiKey } }
        );
        return await response.json();
    }
}

// Usage
const analytics = new ClimarisAnalytics('your-api-key');
analytics.analyzeStation('ST001', 30);
```

### **Dashboard Integration**

#### **Real-time Analytics Dashboard**
```html
<!DOCTYPE html>
<html>
<head>
    <title>Climaris Analytics Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body>
    <div id="dashboard">
        <h1>Analytics Dashboard</h1>
        
        <div class="metrics">
            <div class="metric">
                <h3>Risk Level</h3>
                <div id="risk-level">Loading...</div>
            </div>
            <div class="metric">
                <h3>Trend</h3>
                <div id="trend">Loading...</div>
            </div>
        </div>
        
        <div class="charts">
            <canvas id="trend-chart"></canvas>
            <canvas id="forecast-chart"></canvas>
        </div>
    </div>

    <script>
        const analytics = new ClimarisAnalytics('your-api-key');
        
        // Initialize charts
        const trendCtx = document.getElementById('trend-chart').getContext('2d');
        const trendChart = new Chart(trendCtx, {
            type: 'line',
            data: { labels: [], datasets: [{ label: 'Temperature', data: [] }] },
            options: { responsive: true }
        });
        
        // Load analytics data
        analytics.analyzeStation('ST001', 30).then(results => {
            // Update risk level
            document.getElementById('risk-level').textContent = 
                `${results.risk.risk_level} (${results.risk.overall_risk})`;
            
            // Update trend
            document.getElementById('trend').textContent = 
                `${results.trend.trend_direction} (${results.trend.slope})`;
            
            // Update charts with data
            // ... chart update logic
        });
    </script>
</body>
</html>
```

---

## 📚 **Additional Resources**

- [API Documentation](API_DOCUMENTATION.md)
- [User Guide](USER_GUIDE.md)
- [WebSocket Guide](WEBSOCKET_GUIDE.md)
- [Examples](EXAMPLES.md)

---

**Start analyzing climate data! 📊🔍🌡️**

*This analytics guide provides comprehensive information for using Climaris analytics features. For additional help, check the API documentation or reach out to the community.*
