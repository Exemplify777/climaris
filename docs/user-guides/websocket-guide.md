# WebSocket Guide

Real-time data streaming with Climaris WebSocket API.

> **📚 Related Guides**: [User Guide](user-guide.md) | [Analytics Guide](analytics-guide.md) | [API Documentation](../api-reference/api-documentation.md) | [Examples](../examples/examples.md)

## 🏗️ **WebSocket Architecture**

```mermaid
graph TB
    subgraph "Client Applications"
        WEB[Web Dashboard]
        MOBILE[Mobile App]
        API_CLIENT[API Client]
        CUSTOM[Custom App]
    end
    
    subgraph "WebSocket Server"
        WS_SERVER[WebSocket Handler]
        AUTH[Authentication]
        RATE[Rate Limiting]
        FILTER[Data Filtering]
    end
    
    subgraph "Data Sources"
        CLIMATE[Climate Data]
        ML[ML Predictions]
        ALERTS[Alert System]
        DASHBOARD[Dashboard Data]
    end
    
    subgraph "Backend Services"
        API[FastAPI Server]
        DB[(Database)]
        CACHE[(Redis Cache)]
        ML_SERVICE[ML Service]
    end
    
    WEB --> WS_SERVER
    MOBILE --> WS_SERVER
    API_CLIENT --> WS_SERVER
    CUSTOM --> WS_SERVER
    
    WS_SERVER --> AUTH
    AUTH --> RATE
    RATE --> FILTER
    
    FILTER --> CLIMATE
    FILTER --> ML
    FILTER --> ALERTS
    FILTER --> DASHBOARD
    
    CLIMATE --> API
    ML --> ML_SERVICE
    ALERTS --> API
    DASHBOARD --> API
    
    API --> DB
    API --> CACHE
    ML_SERVICE --> CACHE
    
    style WS_SERVER fill:#e1f5fe
    style AUTH fill:#e8f5e8
    style RATE fill:#fff3e0
    style FILTER fill:#f3e5f5
```

## 🔌 **WebSocket Endpoints**

### **Climate Data Stream**
```javascript
const ws = new WebSocket('ws://localhost:5002/ws/climate-data');

ws.onopen = function() {
    console.log('Connected to climate data stream');
};

ws.onmessage = function(event) {
    const data = JSON.parse(event.data);
    console.log('Climate data:', data);
};

ws.onclose = function() {
    console.log('Disconnected from climate data stream');
};
```

### **Alerts Stream**
```javascript
const alertsWs = new WebSocket('ws://localhost:5002/ws/alerts');

alertsWs.onmessage = function(event) {
    const alert = JSON.parse(event.data);
    console.log('Alert received:', alert);
};
```

### **ML Predictions Stream**
```javascript
const mlWs = new WebSocket('ws://localhost:5002/ws/ml-predictions');

mlWs.onmessage = function(event) {
    const prediction = JSON.parse(event.data);
    console.log('ML prediction:', prediction);
};
```

## 📡 **Message Formats**

### **Climate Data Message**
```json
{
    "type": "climate_data",
    "timestamp": "2024-09-11T18:00:00Z",
    "station_id": "ST001",
    "data": {
        "temperature": 25.5,
        "humidity": 65.2,
        "precipitation": 0.0,
        "wind_speed": 12.3,
        "pressure": 1013.25
    },
    "location": {
        "latitude": 40.7128,
        "longitude": -74.0060
    }
}
```

### **Alert Message**
```json
{
    "type": "alert",
    "alert_id": "ALT_001",
    "severity": "warning",
    "category": "temperature",
    "message": "High temperature detected",
    "station_id": "ST001",
    "timestamp": "2024-09-11T18:00:00Z",
    "value": 35.2,
    "threshold": 30.0
}
```

### **ML Prediction Message**
```json
{
    "type": "prediction",
    "model": "random_forest",
    "station_id": "ST001",
    "prediction": {
        "risk_score": 0.75,
        "risk_level": "high",
        "confidence": 0.89
    },
    "timestamp": "2024-09-11T18:00:00Z",
    "horizon": "24h"
}
```

## 🛠️ **Client Implementation**

### **JavaScript Client**
```javascript
class ClimarisWebSocketClient {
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
            onError(error);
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
    
    disconnectAll() {
        Object.keys(this.connections).forEach(endpoint => {
            this.disconnect(endpoint);
        });
    }
}

// Usage
const client = new ClimarisWebSocketClient();

client.connect('climate-data', (data) => {
    console.log('Climate data:', data);
});

client.connect('alerts', (alert) => {
    console.log('Alert:', alert);
});
```

### **Python Client**
```python
import asyncio
import websockets
import json

class ClimarisWebSocketClient:
    def __init__(self, base_url="ws://localhost:5002"):
        self.base_url = base_url
        self.connections = {}
    
    async def connect(self, endpoint, on_message, on_error=None):
        uri = f"{self.base_url}/ws/{endpoint}"
        
        try:
            websocket = await websockets.connect(uri)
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
    
    async def disconnect(self, endpoint):
        if endpoint in self.connections:
            await self.connections[endpoint].close()
            del self.connections[endpoint]
    
    async def disconnect_all(self):
        for endpoint in list(self.connections.keys()):
            await self.disconnect(endpoint)

# Usage
async def handle_climate_data(data):
    print(f"Climate data: {data}")

async def handle_alert(alert):
    print(f"Alert: {alert}")

async def main():
    client = ClimarisWebSocketClient()
    
    # Connect to multiple streams
    await asyncio.gather(
        client.connect('climate-data', handle_climate_data),
        client.connect('alerts', handle_alert)
    )

# Run client
asyncio.run(main())
```

## 🔧 **Server-Side Implementation**

### **WebSocket Handler**
```python
# src/api/websocket_handler.py
from fastapi import WebSocket, WebSocketDisconnect
import json
import asyncio
from typing import Dict, List

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, room: str):
        await websocket.accept()
        if room not in self.active_connections:
            self.active_connections[room] = []
        self.active_connections[room].append(websocket)
    
    def disconnect(self, websocket: WebSocket, room: str):
        if room in self.active_connections:
            self.active_connections[room].remove(websocket)
    
    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)
    
    async def broadcast_to_room(self, message: str, room: str):
        if room in self.active_connections:
            for connection in self.active_connections[room]:
                try:
                    await connection.send_text(message)
                except:
                    # Remove dead connections
                    self.active_connections[room].remove(connection)

class WebSocketHandler:
    def __init__(self):
        self.manager = ConnectionManager()
        self.running = False
    
    async def start_broadcasting(self):
        """Start broadcasting data to connected clients"""
        self.running = True
        while self.running:
            # Get latest climate data
            data = await self.get_latest_climate_data()
            
            # Broadcast to climate-data room
            await self.manager.broadcast_to_room(
                json.dumps(data), 
                "climate-data"
            )
            
            # Check for alerts
            alerts = await self.check_alerts()
            for alert in alerts:
                await self.manager.broadcast_to_room(
                    json.dumps(alert), 
                    "alerts"
                )
            
            # Wait before next broadcast
            await asyncio.sleep(30)  # 30 seconds
    
    async def get_latest_climate_data(self):
        """Get latest climate data from database"""
        # Implementation to fetch data from database
        pass
    
    async def check_alerts(self):
        """Check for new alerts"""
        # Implementation to check for alerts
        pass
```

### **WebSocket Routes**
```python
# src/api/websocket_routes.py
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from .websocket_handler import WebSocketHandler

router = APIRouter()
handler = WebSocketHandler()

@router.websocket("/ws/climate-data")
async def websocket_climate_data(websocket: WebSocket):
    await handler.manager.connect(websocket, "climate-data")
    try:
        while True:
            data = await websocket.receive_text()
            # Handle incoming messages if needed
    except WebSocketDisconnect:
        handler.manager.disconnect(websocket, "climate-data")

@router.websocket("/ws/alerts")
async def websocket_alerts(websocket: WebSocket):
    await handler.manager.connect(websocket, "alerts")
    try:
        while True:
            data = await websocket.receive_text()
            # Handle incoming messages if needed
    except WebSocketDisconnect:
        handler.manager.disconnect(websocket, "alerts")

@router.websocket("/ws/ml-predictions")
async def websocket_ml_predictions(websocket: WebSocket):
    await handler.manager.connect(websocket, "ml-predictions")
    try:
        while True:
            data = await websocket.receive_text()
            # Handle incoming messages if needed
    except WebSocketDisconnect:
        handler.manager.disconnect(websocket, "ml-predictions")
```

## 🔒 **Authentication**

### **Authenticated WebSocket**
```javascript
// Connect with authentication
const token = localStorage.getItem('auth_token');
const ws = new WebSocket(`ws://localhost:5002/ws/climate-data?token=${token}`);

ws.onopen = function() {
    console.log('Authenticated WebSocket connected');
};
```

### **Server-Side Authentication**
```python
from fastapi import WebSocket, HTTPException
from jose import JWTError, jwt

async def authenticate_websocket(websocket: WebSocket, token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        await websocket.close(code=1008, reason="Authentication failed")
        return None

@router.websocket("/ws/climate-data")
async def websocket_climate_data(websocket: WebSocket, token: str = None):
    if not token:
        await websocket.close(code=1008, reason="Token required")
        return
    
    user = await authenticate_websocket(websocket, token)
    if not user:
        return
    
    await handler.manager.connect(websocket, "climate-data")
    # ... rest of the handler
```

## 📊 **Real-time Dashboard Example**

### **HTML Dashboard**
```html
<!DOCTYPE html>
<html>
<head>
    <title>Climaris Real-time Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body>
    <div id="dashboard">
        <h1>Real-time Climate Data</h1>
        <div id="current-data"></div>
        <canvas id="temperature-chart"></canvas>
        <div id="alerts"></div>
    </div>

    <script>
        const client = new ClimarisWebSocketClient();
        
        // Temperature chart
        const ctx = document.getElementById('temperature-chart').getContext('2d');
        const chart = new Chart(ctx, {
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
                    y: {
                        beginAtZero: false
                    }
                }
            }
        });
        
        // Handle climate data
        client.connect('climate-data', (data) => {
            // Update current data display
            document.getElementById('current-data').innerHTML = `
                <p>Temperature: ${data.data.temperature}°C</p>
                <p>Humidity: ${data.data.humidity}%</p>
                <p>Wind Speed: ${data.data.wind_speed} m/s</p>
            `;
            
            // Update chart
            chart.data.labels.push(new Date(data.timestamp).toLocaleTimeString());
            chart.data.datasets[0].data.push(data.data.temperature);
            
            // Keep only last 20 data points
            if (chart.data.labels.length > 20) {
                chart.data.labels.shift();
                chart.data.datasets[0].data.shift();
            }
            
            chart.update();
        });
        
        // Handle alerts
        client.connect('alerts', (alert) => {
            const alertsDiv = document.getElementById('alerts');
            const alertElement = document.createElement('div');
            alertElement.className = `alert alert-${alert.severity}`;
            alertElement.innerHTML = `
                <strong>${alert.category}:</strong> ${alert.message}
                <small>${new Date(alert.timestamp).toLocaleString()}</small>
            `;
            alertsDiv.appendChild(alertElement);
        });
    </script>
</body>
</html>
```

## 🚨 **Error Handling**

### **Connection Errors**
```javascript
const ws = new WebSocket('ws://localhost:5002/ws/climate-data');

ws.onerror = function(error) {
    console.error('WebSocket error:', error);
    // Implement reconnection logic
    setTimeout(() => {
        // Reconnect after 5 seconds
        location.reload();
    }, 5000);
};

ws.onclose = function(event) {
    console.log('WebSocket closed:', event.code, event.reason);
    // Handle different close codes
    if (event.code === 1006) {
        // Abnormal closure, try to reconnect
        setTimeout(() => {
            location.reload();
        }, 5000);
    }
};
```

### **Reconnection Logic**
```javascript
class ReconnectingWebSocket {
    constructor(url, options = {}) {
        this.url = url;
        this.options = options;
        this.reconnectInterval = options.reconnectInterval || 5000;
        this.maxReconnectAttempts = options.maxReconnectAttempts || 10;
        this.reconnectAttempts = 0;
        this.connect();
    }
    
    connect() {
        this.ws = new WebSocket(this.url);
        
        this.ws.onopen = () => {
            this.reconnectAttempts = 0;
            this.onopen && this.onopen();
        };
        
        this.ws.onmessage = (event) => {
            this.onmessage && this.onmessage(event);
        };
        
        this.ws.onclose = (event) => {
            this.onclose && this.onclose(event);
            this.reconnect();
        };
        
        this.ws.onerror = (error) => {
            this.onerror && this.onerror(error);
        };
    }
    
    reconnect() {
        if (this.reconnectAttempts < this.maxReconnectAttempts) {
            this.reconnectAttempts++;
            setTimeout(() => {
                console.log(`Reconnecting... (${this.reconnectAttempts}/${this.maxReconnectAttempts})`);
                this.connect();
            }, this.reconnectInterval);
        } else {
            console.error('Max reconnection attempts reached');
        }
    }
    
    send(data) {
        if (this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(data);
        }
    }
    
    close() {
        this.ws.close();
    }
}
```

## 📚 **Additional Resources**

- [API Documentation](API_DOCUMENTATION.md)
- [User Guide](USER_GUIDE.md)
- [Developer Guide](DEVELOPER_GUIDE.md)
- [Examples](EXAMPLES.md)

---

**Start streaming real-time data! ⚡📡📊**
