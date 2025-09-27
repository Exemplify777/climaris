# Examples

Practical examples and code samples for using Climaris.

## 📋 **Table of Contents**

1. [Quick Start Examples](#quick-start-examples)
2. [API Examples](#api-examples)
3. [WebSocket Examples](#websocket-examples)
4. [Analytics Examples](#analytics-examples)
5. [Multi-tenant Examples](#multi-tenant-examples)
6. [Integration Examples](#integration-examples)
7. [Dashboard Examples](#dashboard-examples)

---

## 🚀 **Quick Start Examples**

### **Basic API Usage**

#### **Python - Simple Data Retrieval**
```python
import requests
import json

# Basic API usage
api_key = "your-api-key"
base_url = "http://localhost:5002"

# Get health status
response = requests.get(f"{base_url}/health")
print(f"Status: {response.json()['status']}")

# Get climate data
headers = {"X-API-Key": api_key}
response = requests.get(f"{base_url}/api/climate-data", headers=headers)
data = response.json()
print(f"Found {len(data['data'])} data points")
```

#### **JavaScript - Basic Dashboard**
```javascript
// Simple dashboard setup
class ClimarisDashboard {
    constructor(apiKey, baseUrl = 'http://localhost:5002') {
        this.apiKey = apiKey;
        this.baseUrl = baseUrl;
    }
    
    async getClimateData() {
        const response = await fetch(`${this.baseUrl}/api/climate-data`, {
            headers: { 'X-API-Key': this.apiKey }
        });
        return await response.json();
    }
    
    async displayData() {
        const data = await this.getClimateData();
        const container = document.getElementById('climate-data');
        
        data.data.forEach(point => {
            const div = document.createElement('div');
            div.innerHTML = `
                <h3>${point.station_id}</h3>
                <p>Temperature: ${point.temperature}°C</p>
                <p>Humidity: ${point.humidity}%</p>
                <p>Time: ${new Date(point.timestamp).toLocaleString()}</p>
            `;
            container.appendChild(div);
        });
    }
}

// Usage
const dashboard = new ClimarisDashboard('your-api-key');
dashboard.displayData();
```

---

## 🔌 **API Examples**

### **Authentication Examples**

#### **API Key Authentication**
```python
import requests

class ClimarisAPI:
    def __init__(self, api_key, base_url="http://localhost:5002"):
        self.api_key = api_key
        self.base_url = base_url
        self.headers = {
            "X-API-Key": api_key,
            "Content-Type": "application/json"
        }
    
    def get_climate_data(self, station_id=None, limit=100):
        """Get climate data with optional filtering"""
        params = {"limit": limit}
        if station_id:
            params["station_id"] = station_id
        
        response = requests.get(
            f"{self.base_url}/api/climate-data",
            headers=self.headers,
            params=params
        )
        return response.json()
    
    def post_climate_data(self, data):
        """Post new climate data"""
        response = requests.post(
            f"{self.base_url}/api/climate-data",
            headers=self.headers,
            json=data
        )
        return response.json()

# Usage
api = ClimarisAPI("your-api-key")
data = api.get_climate_data(station_id="ST001", limit=50)
print(f"Retrieved {len(data['data'])} data points")
```

#### **JWT Authentication**
```python
import requests
from datetime import datetime, timedelta

class ClimarisJWT:
    def __init__(self, base_url="http://localhost:5002"):
        self.base_url = base_url
        self.token = None
        self.token_expiry = None
    
    def login(self, email, password):
        """Login and get JWT token"""
        response = requests.post(
            f"{self.base_url}/api/auth/login",
            json={"email": email, "password": password}
        )
        
        if response.status_code == 200:
            data = response.json()
            self.token = data["access_token"]
            self.token_expiry = datetime.now() + timedelta(seconds=data["expires_in"])
            return True
        return False
    
    def get_headers(self):
        """Get headers with JWT token"""
        if not self.token or datetime.now() >= self.token_expiry:
            raise Exception("Not authenticated or token expired")
        
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
    
    def get_climate_data(self):
        """Get climate data using JWT"""
        response = requests.get(
            f"{self.base_url}/api/climate-data",
            headers=self.get_headers()
        )
        return response.json()

# Usage
auth = ClimarisJWT()
if auth.login("user@example.com", "password"):
    data = auth.get_climate_data()
    print(f"Retrieved {len(data['data'])} data points")
```

### **Data Management Examples**

#### **Upload Climate Data**
```python
import pandas as pd
import requests

def upload_climate_data(api_key, csv_file_path):
    """Upload climate data from CSV file"""
    # Read CSV file
    df = pd.read_csv(csv_file_path)
    
    # Convert to API format
    data_points = []
    for _, row in df.iterrows():
        data_point = {
            "station_id": row["station_id"],
            "measurement_type": row["measurement_type"],
            "value": float(row["value"]),
            "unit": row["unit"],
            "timestamp": row["timestamp"],
            "latitude": float(row["latitude"]),
            "longitude": float(row["longitude"])
        }
        data_points.append(data_point)
    
    # Upload data
    api = ClimarisAPI(api_key)
    results = []
    
    for data_point in data_points:
        try:
            result = api.post_climate_data(data_point)
            results.append({"success": True, "data": result})
        except Exception as e:
            results.append({"success": False, "error": str(e)})
    
    return results

# Usage
results = upload_climate_data("your-api-key", "climate_data.csv")
successful = sum(1 for r in results if r["success"])
print(f"Successfully uploaded {successful}/{len(results)} data points")
```

#### **Batch Data Processing**
```python
import asyncio
import aiohttp

async def batch_upload_data(api_key, data_points, batch_size=100):
    """Upload data in batches for better performance"""
    api = ClimarisAPI(api_key)
    
    # Split data into batches
    batches = [data_points[i:i + batch_size] for i in range(0, len(data_points), batch_size)]
    
    async with aiohttp.ClientSession() as session:
        tasks = []
        for batch in batches:
            task = upload_batch(session, api, batch)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks)
        return results

async def upload_batch(session, api, batch):
    """Upload a single batch of data"""
    results = []
    for data_point in batch:
        try:
            async with session.post(
                f"{api.base_url}/api/climate-data",
                headers=api.headers,
                json=data_point
            ) as response:
                result = await response.json()
                results.append({"success": True, "data": result})
        except Exception as e:
            results.append({"success": False, "error": str(e)})
    
    return results

# Usage
data_points = [...]  # Your data points
results = await batch_upload_data("your-api-key", data_points)
```

---

## ⚡ **WebSocket Examples**

### **Real-time Data Streaming**

#### **Python WebSocket Client**
```python
import asyncio
import websockets
import json

class ClimarisWebSocket:
    def __init__(self, base_url="ws://localhost:5002"):
        self.base_url = base_url
        self.connections = {}
    
    async def connect(self, endpoint, on_message, on_error=None):
        """Connect to WebSocket endpoint"""
        uri = f"{self.base_url}/ws/{endpoint}"
        
        try:
            async with websockets.connect(uri) as websocket:
                self.connections[endpoint] = websocket
                
                async for message in websocket:
                    data = json.loads(message)
                    await on_message(data)
                    
        except websockets.exceptions.ConnectionClosed:
            print(f"Connection closed for {endpoint}")
        except Exception as e:
            print(f"Error in {endpoint}: {e}")
            if on_error:
                await on_error(e)
    
    async def start_multiple_streams(self):
        """Start multiple WebSocket streams"""
        async def handle_climate_data(data):
            print(f"Climate data: {data['station_id']} - {data['data']['temperature']}°C")
        
        async def handle_alerts(alert):
            print(f"Alert: {alert['message']} - {alert['severity']}")
        
        # Start multiple connections
        await asyncio.gather(
            self.connect("climate-data", handle_climate_data),
            self.connect("alerts", handle_alerts)
        )

# Usage
ws_client = ClimarisWebSocket()
asyncio.run(ws_client.start_multiple_streams())
```

#### **JavaScript WebSocket Client**
```javascript
class ClimarisWebSocket {
    constructor(baseUrl = 'ws://localhost:5002') {
        this.baseUrl = baseUrl;
        this.connections = {};
    }
    
    connect(endpoint, onMessage, onError) {
        const ws = new WebSocket(`${this.baseUrl}/ws/${endpoint}`);
        
        ws.onopen = () => {
            console.log(`Connected to ${endpoint}`);
        };
        
        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            onMessage(data);
        };
        
        ws.onerror = (error) => {
            console.error(`WebSocket error for ${endpoint}:`, error);
            if (onError) onError(error);
        };
        
        ws.onclose = () => {
            console.log(`Disconnected from ${endpoint}`);
        };
        
        this.connections[endpoint] = ws;
        return ws;
    }
    
    disconnect(endpoint) {
        if (this.connections[endpoint]) {
            this.connections[endpoint].close();
            delete this.connections[endpoint];
        }
    }
}

// Usage
const ws = new ClimarisWebSocket();

ws.connect('climate-data', (data) => {
    console.log(`Temperature: ${data.data.temperature}°C`);
});

ws.connect('alerts', (alert) => {
    console.log(`Alert: ${alert.message}`);
});
```

### **Real-time Dashboard**

#### **HTML Dashboard with WebSocket**
```html
<!DOCTYPE html>
<html>
<head>
    <title>Climaris Real-time Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        .dashboard { display: flex; flex-wrap: wrap; }
        .widget { margin: 10px; padding: 20px; border: 1px solid #ccc; }
        .metric { font-size: 24px; font-weight: bold; }
        .chart-container { width: 400px; height: 300px; }
    </style>
</head>
<body>
    <div class="dashboard">
        <div class="widget">
            <h3>Current Temperature</h3>
            <div class="metric" id="current-temp">--°C</div>
        </div>
        
        <div class="widget">
            <h3>Temperature Chart</h3>
            <div class="chart-container">
                <canvas id="temp-chart"></canvas>
            </div>
        </div>
        
        <div class="widget">
            <h3>Alerts</h3>
            <div id="alerts"></div>
        </div>
    </div>

    <script>
        class ClimarisDashboard {
            constructor() {
                this.ws = new ClimarisWebSocket();
                this.tempData = [];
                this.initChart();
                this.startStreams();
            }
            
            initChart() {
                const ctx = document.getElementById('temp-chart').getContext('2d');
                this.chart = new Chart(ctx, {
                    type: 'line',
                    data: {
                        labels: [],
                        datasets: [{
                            label: 'Temperature',
                            data: [],
                            borderColor: 'rgb(75, 192, 192)',
                            tension: 0.1
                        }]
                    },
                    options: {
                        responsive: true,
                        scales: {
                            y: { beginAtZero: false }
                        }
                    }
                });
            }
            
            startStreams() {
                this.ws.connect('climate-data', (data) => {
                    this.updateTemperature(data);
                });
                
                this.ws.connect('alerts', (alert) => {
                    this.addAlert(alert);
                });
            }
            
            updateTemperature(data) {
                // Update current temperature
                document.getElementById('current-temp').textContent = 
                    `${data.data.temperature}°C`;
                
                // Update chart
                this.tempData.push({
                    time: new Date(data.timestamp).toLocaleTimeString(),
                    temp: data.data.temperature
                });
                
                // Keep only last 20 data points
                if (this.tempData.length > 20) {
                    this.tempData.shift();
                }
                
                this.chart.data.labels = this.tempData.map(d => d.time);
                this.chart.data.datasets[0].data = this.tempData.map(d => d.temp);
                this.chart.update();
            }
            
            addAlert(alert) {
                const alertsDiv = document.getElementById('alerts');
                const alertElement = document.createElement('div');
                alertElement.className = `alert alert-${alert.severity}`;
                alertElement.innerHTML = `
                    <strong>${alert.category}:</strong> ${alert.message}
                    <small>${new Date(alert.timestamp).toLocaleString()}</small>
                `;
                alertsDiv.appendChild(alertElement);
            }
        }
        
        // Initialize dashboard
        new ClimarisDashboard();
    </script>
</body>
</html>
```

---

## 📊 **Analytics Examples**

### **Trend Analysis**

#### **Python Trend Analysis**
```python
import requests
import pandas as pd
import matplotlib.pyplot as plt

class ClimarisAnalytics:
    def __init__(self, api_key, base_url="http://localhost:5002"):
        self.api_key = api_key
        self.base_url = base_url
        self.headers = {"X-API-Key": api_key}
    
    def analyze_trends(self, station_id, measurement_type, days=30):
        """Analyze trends for a specific station"""
        # Get trend analysis
        response = requests.get(
            f"{self.base_url}/api/analytics/trend",
            headers=self.headers,
            params={
                "station_id": station_id,
                "measurement_type": measurement_type,
                "period": f"{days}d"
            }
        )
        
        trend_data = response.json()
        
        # Get historical data for visualization
        response = requests.get(
            f"{self.base_url}/api/climate-data",
            headers=self.headers,
            params={
                "station_id": station_id,
                "measurement_type": measurement_type,
                "days": days
            }
        )
        
        historical_data = response.json()
        
        return {
            "trend": trend_data,
            "historical": historical_data
        }
    
    def plot_trends(self, analysis_data, measurement_type):
        """Plot trend analysis results"""
        df = pd.DataFrame(analysis_data["historical"]["data"])
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        
        plt.figure(figsize=(12, 6))
        plt.plot(df["timestamp"], df["value"], label=f"{measurement_type} Data")
        
        # Add trend line
        trend = analysis_data["trend"]
        if trend["trend_direction"] == "increasing":
            color = "red"
        elif trend["trend_direction"] == "decreasing":
            color = "blue"
        else:
            color = "gray"
        
        plt.title(f"{measurement_type} Trend Analysis")
        plt.xlabel("Time")
        plt.ylabel(f"{measurement_type} Value")
        plt.legend()
        plt.grid(True)
        plt.show()

# Usage
analytics = ClimarisAnalytics("your-api-key")
analysis = analytics.analyze_trends("ST001", "temperature", 30)
analytics.plot_trends(analysis, "temperature")
```

#### **JavaScript Analytics Dashboard**
```javascript
class ClimarisAnalytics {
    constructor(apiKey, baseUrl = 'http://localhost:5002') {
        this.apiKey = apiKey;
        this.baseUrl = baseUrl;
    }
    
    async analyzeTrends(stationId, measurementType, days = 30) {
        const response = await fetch(
            `${this.baseUrl}/api/analytics/trend?station_id=${stationId}&measurement_type=${measurementType}&period=${days}d`,
            { headers: { 'X-API-Key': this.apiKey } }
        );
        return await response.json();
    }
    
    async getRiskAssessment(stationId, days = 30) {
        const response = await fetch(
            `${this.baseUrl}/api/analytics/risk?station_id=${stationId}&timeframe=${days}d`,
            { headers: { 'X-API-Key': this.apiKey } }
        );
        return await response.json();
    }
    
    async createAnalyticsDashboard(stationId) {
        const [trends, risk] = await Promise.all([
            this.analyzeTrends(stationId, 'temperature', 30),
            this.getRiskAssessment(stationId, 30)
        ]);
        
        // Update dashboard elements
        document.getElementById('trend-direction').textContent = trends.trend_direction;
        document.getElementById('trend-slope').textContent = trends.slope.toFixed(3);
        document.getElementById('risk-level').textContent = risk.risk_level;
        document.getElementById('risk-score').textContent = risk.overall_risk.toFixed(2);
        
        return { trends, risk };
    }
}

// Usage
const analytics = new ClimarisAnalytics('your-api-key');
analytics.createAnalyticsDashboard('ST001');
```

### **Risk Assessment**

#### **Python Risk Analysis**
```python
def comprehensive_risk_analysis(api_key, station_id, days=30):
    """Perform comprehensive risk analysis"""
    analytics = ClimarisAnalytics(api_key)
    
    # Get risk assessment
    risk_response = requests.get(
        f"{analytics.base_url}/api/analytics/risk",
        headers=analytics.headers,
        params={
            "station_id": station_id,
            "timeframe": f"{days}d",
            "risk_factors": ["temperature", "precipitation", "wind"]
        }
    )
    
    risk_data = risk_response.json()
    
    # Get anomaly detection
    anomaly_response = requests.get(
        f"{analytics.base_url}/api/analytics/anomalies",
        headers=analytics.headers,
        params={
            "station_id": station_id,
            "period": f"{days}d"
        }
    )
    
    anomaly_data = anomaly_response.json()
    
    # Generate risk report
    report = {
        "station_id": station_id,
        "analysis_period": f"{days} days",
        "overall_risk": risk_data["overall_risk"],
        "risk_level": risk_data["risk_level"],
        "risk_factors": risk_data["risk_factors"],
        "anomalies_detected": len(anomaly_data["detected_anomalies"]),
        "recommendations": risk_data["recommendations"]
    }
    
    return report

# Usage
risk_report = comprehensive_risk_analysis("your-api-key", "ST001", 30)
print(f"Risk Level: {risk_report['risk_level']}")
print(f"Anomalies: {risk_report['anomalies_detected']}")
```

---

## 🏢 **Multi-tenant Examples**

### **Organization Management**

#### **Python Multi-tenant Setup**
```python
class ClimarisMultiTenant:
    def __init__(self, admin_api_key, base_url="http://localhost:5002"):
        self.admin_api_key = admin_api_key
        self.base_url = base_url
        self.headers = {"X-API-Key": admin_api_key}
    
    def setup_organization(self, name, domain, tier="professional"):
        """Complete organization setup"""
        # Create organization
        org_data = {
            "name": name,
            "domain": domain,
            "tier": tier
        }
        
        org_response = requests.post(
            f"{self.base_url}/api/tenants",
            json=org_data,
            headers=self.headers
        )
        
        organization = org_response.json()
        
        # Create admin user
        user_data = {
            "email": f"admin@{domain}",
            "password": "admin123",
            "role": "admin",
            "organization_id": organization["id"]
        }
        
        user_response = requests.post(
            f"{self.base_url}/api/users",
            json=user_data,
            headers=self.headers
        )
        
        user = user_response.json()
        
        # Create API key
        api_key_data = {
            "name": "Default API Key",
            "permissions": ["data:read", "analytics:all", "users:manage"]
        }
        
        api_key_response = requests.post(
            f"{self.base_url}/api/tenants/current/api-keys",
            json=api_key_data,
            headers={"X-API-Key": organization["api_key"]}
        )
        
        api_key = api_key_response.json()
        
        return {
            "organization": organization,
            "user": user,
            "api_key": api_key
        }

# Usage
mt = ClimarisMultiTenant("admin-api-key")
setup = mt.setup_organization("Acme Weather", "acme-weather.com", "professional")
print(f"Organization created: {setup['organization']['id']}")
print(f"API Key: {setup['api_key']['key']}")
```

### **Usage Monitoring**

#### **Python Usage Monitor**
```python
class UsageMonitor:
    def __init__(self, org_api_key, base_url="http://localhost:5002"):
        self.org_api_key = org_api_key
        self.base_url = base_url
        self.headers = {"X-API-Key": org_api_key}
    
    def get_usage_summary(self):
        """Get comprehensive usage summary"""
        response = requests.get(
            f"{self.base_url}/api/tenants/current/usage",
            headers=self.headers
        )
        
        usage = response.json()
        
        # Calculate utilization percentages
        utilization = {}
        for key in usage["usage"]:
            if key in usage["limits"]:
                limit_key = f"max_{key}" if not key.endswith("_count") else f"max_{key.replace('_count', 's')}"
                if limit_key in usage["limits"]:
                    utilization[key] = (usage["usage"][key] / usage["limits"][limit_key]) * 100
        
        return {
            "usage": usage["usage"],
            "limits": usage["limits"],
            "utilization": utilization
        }
    
    def check_limits(self, threshold=0.8):
        """Check if any limits are approaching threshold"""
        summary = self.get_usage_summary()
        alerts = []
        
        for key, utilization in summary["utilization"].items():
            if utilization > threshold * 100:
                alerts.append({
                    "resource": key,
                    "utilization": utilization,
                    "status": "warning" if utilization < 90 else "critical"
                })
        
        return alerts

# Usage
monitor = UsageMonitor("org-api-key")
summary = monitor.get_usage_summary()
alerts = monitor.check_limits(0.8)

if alerts:
    print("Usage alerts:")
    for alert in alerts:
        print(f"{alert['resource']}: {alert['utilization']:.1f}% ({alert['status']})")
```

---

## 🔗 **Integration Examples**

### **Weather Station Integration**

#### **Arduino Weather Station**
```cpp
// Arduino code for weather station integration
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";
const char* api_url = "http://your-climaris-server:5002/api/climate-data";
const char* api_key = "your-api-key";

void setup() {
  Serial.begin(115200);
  WiFi.begin(ssid, password);
  
  while (WiFi.status() != WL_CONNECTED) {
    delay(1000);
    Serial.println("Connecting to WiFi...");
  }
  
  Serial.println("Connected to WiFi");
}

void loop() {
  // Read sensor data
  float temperature = readTemperature();
  float humidity = readHumidity();
  float pressure = readPressure();
  
  // Send data to Climaris
  sendToClimaris(temperature, humidity, pressure);
  
  delay(30000); // Send every 30 seconds
}

void sendToClimaris(float temp, float hum, float press) {
  HTTPClient http;
  http.begin(api_url);
  http.addHeader("Content-Type", "application/json");
  http.addHeader("X-API-Key", api_key);
  
  // Create JSON payload
  DynamicJsonDocument doc(1024);
  doc["station_id"] = "ARDUINO_001";
  doc["measurement_type"] = "temperature";
  doc["value"] = temp;
  doc["unit"] = "C";
  doc["timestamp"] = getCurrentTimestamp();
  doc["latitude"] = 40.7128;
  doc["longitude"] = -74.0060;
  
  String payload;
  serializeJson(doc, payload);
  
  int httpResponseCode = http.POST(payload);
  
  if (httpResponseCode > 0) {
    Serial.println("Data sent successfully");
  } else {
    Serial.println("Error sending data");
  }
  
  http.end();
}
```

### **Raspberry Pi Integration**

#### **Python Raspberry Pi Script**
```python
import time
import json
import requests
from datetime import datetime
import Adafruit_DHT

class RaspberryPiWeatherStation:
    def __init__(self, api_key, station_id="RPI_001"):
        self.api_key = api_key
        self.station_id = station_id
        self.base_url = "http://your-climaris-server:5002"
        self.headers = {
            "X-API-Key": api_key,
            "Content-Type": "application/json"
        }
        
        # DHT22 sensor on GPIO pin 4
        self.sensor = Adafruit_DHT.DHT22
        self.pin = 4
    
    def read_sensors(self):
        """Read data from sensors"""
        humidity, temperature = Adafruit_DHT.read_retry(self.sensor, self.pin)
        
        if temperature is not None and humidity is not None:
            return {
                "temperature": round(temperature, 2),
                "humidity": round(humidity, 2)
            }
        else:
            return None
    
    def send_data(self, data):
        """Send data to Climaris API"""
        payload = {
            "station_id": self.station_id,
            "measurement_type": "temperature",
            "value": data["temperature"],
            "unit": "C",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "latitude": 40.7128,
            "longitude": -74.0060
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/api/climate-data",
                headers=self.headers,
                json=payload
            )
            
            if response.status_code == 201:
                print(f"Data sent: {data['temperature']}°C, {data['humidity']}%")
            else:
                print(f"Error sending data: {response.status_code}")
                
        except Exception as e:
            print(f"Error: {e}")
    
    def run(self):
        """Main loop"""
        while True:
            data = self.read_sensors()
            if data:
                self.send_data(data)
            time.sleep(30)  # Send every 30 seconds

# Usage
station = RaspberryPiWeatherStation("your-api-key")
station.run()
```

---

## 📚 **Additional Resources**

- [API Documentation](API_DOCUMENTATION.md)
- [User Guide](USER_GUIDE.md)
- [Analytics Guide](ANALYTICS_GUIDE.md)
- [WebSocket Guide](WEBSOCKET_GUIDE.md)
- [Multi-tenant Guide](MULTI_TENANT_GUIDE.md)

---

**Start building with Climaris! 🚀💻📊**

*These examples provide practical implementations for using Climaris in various scenarios. For additional help, check the specific guides or reach out to the community.*
