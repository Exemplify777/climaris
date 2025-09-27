# Climaris API Documentation

## Overview

The Climaris API provides comprehensive access to climate data, risk indicators, and platform monitoring capabilities. This RESTful API is designed for developers, data scientists, and climate researchers.

## Base URL

- **Development**: `http://localhost:5001`
- **Production**: `https://api.climaris.com`

## Authentication

The API uses JWT (JSON Web Token) authentication. Include the token in the Authorization header:

```
Authorization: Bearer <your-jwt-token>
```

### Getting Started

1. **Register/Login**: Use the authentication endpoints to get your JWT token
2. **Include Token**: Add the token to all API requests
3. **Refresh Token**: Use the refresh token endpoint when your access token expires

## Rate Limiting

- **Rate Limit**: 100 requests per hour per IP
- **Headers**: Rate limit information is included in response headers
- **Exceeded**: Returns HTTP 429 when rate limit is exceeded

## Error Handling

All errors follow a consistent format:

```json
{
  "success": false,
  "error": "Error message",
  "code": "ERROR_CODE",
  "details": {}
}
```

## Endpoints

### Authentication

#### POST /api/auth/login
Authenticate user and get JWT tokens.

**Request Body:**
```json
{
  "username": "string",
  "password": "string"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "access_token": "string",
    "refresh_token": "string",
    "token_type": "Bearer",
    "expires_in": 86400
  }
}
```

#### POST /api/auth/refresh
Refresh access token using refresh token.

**Request Body:**
```json
{
  "refresh_token": "string"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "access_token": "string",
    "refresh_token": "string",
    "token_type": "Bearer",
    "expires_in": 86400
  }
}
```

### Health Check

#### GET /api/health
Check API health status.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-09-06T10:00:00Z",
  "service": "climaris-climate-api"
}
```

### Climate Data

#### GET /api/climate/stations
Get list of climate monitoring stations.

**Query Parameters:**
- `limit` (optional): Number of stations to return (default: 100)
- `country` (optional): Filter by country
- `climate_zone` (optional): Filter by climate zone

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "station_id": "CLIM001",
      "station_name": "Tropical Research Station",
      "latitude": 0.0,
      "longitude": 0.0,
      "elevation": 100.5,
      "country": "Ecuador",
      "climate_zone": "Tropical"
    }
  ],
  "count": 1
}
```

#### GET /api/climate/measurements
Get climate measurements with filtering options.

**Query Parameters:**
- `station_id` (optional): Filter by station ID
- `start_date` (optional): Start date (ISO 8601 format)
- `end_date` (optional): End date (ISO 8601 format)
- `type` (optional): Measurement type (temperature, humidity, pressure, etc.)
- `limit` (optional): Number of measurements to return (default: 100)

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "measurement_id": "MEAS001",
      "location_id": "CLIM001",
      "measurement_type": "temperature",
      "value": 25.5,
      "unit": "celsius",
      "timestamp": "2025-09-06T10:00:00Z",
      "latitude": 0.0,
      "longitude": 0.0,
      "elevation": 100.5,
      "source_system": "ground_station",
      "quality_score": 0.95,
      "validation_status": "valid"
    }
  ],
  "count": 1,
  "filters": {
    "station_id": null,
    "start_date": null,
    "end_date": null,
    "type": null,
    "limit": 100
  }
}
```

#### GET /api/climate/risk-indicators
Get climate risk indicators.

**Query Parameters:**
- `location_id` (optional): Filter by location ID
- `risk_type` (optional): Filter by risk type
- `start_date` (optional): Start date (ISO 8601 format)
- `end_date` (optional): End date (ISO 8601 format)
- `limit` (optional): Number of indicators to return (default: 100)

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "indicator_id": "RISK001",
      "location_id": "CLIM001",
      "risk_type": "Heat Stress",
      "risk_score": 0.75,
      "risk_category": "High",
      "confidence_level": 0.85,
      "calculation_date": "2025-09-06T10:00:00Z",
      "geometry": "{\"type\":\"Point\",\"coordinates\":[0.0,0.0]}",
      "metadata": {
        "temperature_threshold": 35.0,
        "humidity_threshold": 80.0
      }
    }
  ],
  "count": 1,
  "filters": {
    "location_id": null,
    "risk_type": null,
    "start_date": null,
    "end_date": null,
    "limit": 100
  }
}
```

#### GET /api/climate/statistics
Get climate statistics summary.

**Query Parameters:**
- `location_id` (optional): Filter by location ID
- `type` (optional): Statistic type

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "stat_id": "STAT001",
      "location_id": "CLIM001",
      "stat_type": "monthly_average",
      "time_period": "2025-09",
      "start_date": "2025-09-01T00:00:00Z",
      "end_date": "2025-09-30T23:59:59Z",
      "mean_value": 25.2,
      "min_value": 18.5,
      "max_value": 32.1,
      "std_deviation": 3.2,
      "geometry": "{\"type\":\"Point\",\"coordinates\":[0.0,0.0]}"
    }
  ],
  "count": 1
}
```

#### GET /api/climate/geospatial
Get geospatial climate data for map visualization.

**Query Parameters:**
- `bounds` (optional): Bounding box (min_lat,min_lon,max_lat,max_lon)
- `zoom_level` (optional): Map zoom level (default: 10)

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "location_id": "CLIM001",
      "latitude": 0.0,
      "longitude": 0.0,
      "measurement_type": "temperature",
      "value": 25.5,
      "unit": "celsius",
      "timestamp": "2025-09-06T10:00:00Z",
      "geometry": "{\"type\":\"Point\",\"coordinates\":[0.0,0.0]}"
    }
  ],
  "count": 1,
  "bounds": null,
  "zoom_level": 10
}
```

#### POST /api/climate/ingest
Ingest new climate data.

**Request Body:**
```json
{
  "source_system": "ground_station",
  "raw_data": {
    "temperature": 25.5,
    "humidity": 60.0,
    "pressure": 1013.25,
    "latitude": 0.0,
    "longitude": 0.0
  },
  "file_path": "/data/ground/sample_001.json",
  "checksum": "hash123",
  "metadata": {
    "station_id": "CLIM001",
    "sensor_type": "weather_station"
  }
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "ingestion_id": "ingest_20250906_100000",
    "source_system": "ground_station",
    "records_processed": 1,
    "status": "success",
    "timestamp": "2025-09-06T10:00:00Z"
  }
}
```

### Dashboard

#### GET /api/dashboard/overview
Get dashboard overview data.

**Response:**
```json
{
  "system_health": {
    "cpu_usage": 45.2,
    "memory_usage": 67.8,
    "disk_usage": 23.1
  },
  "alerts": {
    "total_alerts": 5,
    "critical_alerts": 1,
    "high_alerts": 2
  },
  "data_statistics": {
    "total_measurements": 125000,
    "active_stations": 45,
    "data_quality_score": 0.87,
    "last_update": "2025-09-06T10:00:00Z"
  },
  "timestamp": "2025-09-06T10:00:00Z"
}
```

#### GET /api/dashboard/climate-data
Get climate data for visualization.

**Query Parameters:**
- `hours` (optional): Number of hours of data (default: 24)
- `station_id` (optional): Filter by station ID

**Response:**
```json
{
  "time_series": {
    "timestamps": ["2025-09-06T00:00:00Z", "2025-09-06T01:00:00Z"],
    "temperature": [25.1, 24.8],
    "humidity": [65.2, 67.1],
    "pressure": [1013.2, 1012.8]
  },
  "summary": {
    "avg_temperature": 24.95,
    "max_temperature": 25.1,
    "min_temperature": 24.8,
    "avg_humidity": 66.15,
    "avg_pressure": 1013.0
  },
  "station_id": null,
  "time_range": {
    "start": "2025-09-06T00:00:00Z",
    "end": "2025-09-06T10:00:00Z",
    "hours": 24
  }
}
```

#### GET /api/dashboard/risk-indicators
Get risk indicators for dashboard.

**Response:**
```json
{
  "risk_indicators": [
    {
      "location": "Tropical Station 1",
      "risk_type": "Heat Stress",
      "risk_score": 0.75,
      "category": "High",
      "latitude": 0.0,
      "longitude": 0.0,
      "timestamp": "2025-09-06T10:00:00Z"
    }
  ],
  "total_indicators": 1,
  "high_risk_count": 1,
  "medium_risk_count": 0,
  "low_risk_count": 0
}
```

#### GET /api/dashboard/performance
Get performance metrics.

**Response:**
```json
{
  "current_metrics": {
    "cpu_usage": 45.2,
    "memory_usage": 67.8,
    "disk_usage": 23.1
  },
  "summary": {
    "cpu_usage": {
      "count": 60,
      "min": 20.1,
      "max": 75.3,
      "avg": 45.2
    }
  },
  "recent_trends": {
    "cpu_usage": [45.1, 45.3, 45.0],
    "memory_usage": [67.5, 67.8, 68.1],
    "timestamps": ["2025-09-06T09:58:00Z", "2025-09-06T09:59:00Z", "2025-09-06T10:00:00Z"]
  }
}
```

#### GET /api/dashboard/alerts
Get alerts data.

**Response:**
```json
{
  "recent_alerts": [
    {
      "type": "data_quality",
      "severity": "high",
      "title": "Data Quality Alert",
      "message": "Data quality score 0.45 is below threshold 0.7",
      "details": {
        "quality_score": 0.45,
        "threshold": 0.7,
        "measurement_count": 100
      },
      "sent_at": "2025-09-06T09:30:00Z"
    }
  ],
  "summary": {
    "total_alerts": 5,
    "by_type": {
      "data_quality": 2,
      "system_health": 3
    },
    "by_severity": {
      "high": 2,
      "medium": 3
    }
  },
  "alert_trends": {
    "by_type": {
      "data_quality": 2,
      "system_health": 3
    },
    "by_severity": {
      "high": 2,
      "medium": 3
    }
  }
}
```

#### GET /api/dashboard/geospatial
Get geospatial data for map.

**Response:**
```json
{
  "stations": [
    {
      "id": "CLIM001",
      "name": "Tropical Research Station",
      "latitude": 0.0,
      "longitude": 0.0,
      "temperature": 28.5,
      "humidity": 85.2,
      "pressure": 1013.25,
      "status": "active"
    }
  ],
  "total_stations": 1,
  "active_stations": 1,
  "warning_stations": 0
}
```

## Data Models

### Climate Measurement
```json
{
  "measurement_id": "string",
  "location_id": "string",
  "measurement_type": "string",
  "value": "number",
  "unit": "string",
  "timestamp": "string (ISO 8601)",
  "latitude": "number",
  "longitude": "number",
  "elevation": "number",
  "source_system": "string",
  "quality_score": "number (0-1)",
  "validation_status": "string"
}
```

### Risk Indicator
```json
{
  "indicator_id": "string",
  "location_id": "string",
  "risk_type": "string",
  "risk_score": "number (0-1)",
  "risk_category": "string",
  "confidence_level": "number (0-1)",
  "calculation_date": "string (ISO 8601)",
  "geometry": "string (GeoJSON)",
  "metadata": "object"
}
```

### Climate Station
```json
{
  "station_id": "string",
  "station_name": "string",
  "latitude": "number",
  "longitude": "number",
  "elevation": "number",
  "country": "string",
  "climate_zone": "string"
}
```

## Error Codes

| Code | Description |
|------|-------------|
| `AUTH_REQUIRED` | Authentication required |
| `INVALID_TOKEN` | Invalid or expired token |
| `INSUFFICIENT_PERMISSIONS` | Insufficient permissions |
| `RATE_LIMIT_EXCEEDED` | Rate limit exceeded |
| `INVALID_INPUT` | Invalid input data |
| `RESOURCE_NOT_FOUND` | Resource not found |
| `INTERNAL_ERROR` | Internal server error |

## SDKs and Examples

### Python Example
```python
import requests

# Set up API client
base_url = "http://localhost:5001"
headers = {"Authorization": "Bearer your-jwt-token"}

# Get climate stations
response = requests.get(f"{base_url}/api/climate/stations", headers=headers)
stations = response.json()

# Get measurements
response = requests.get(
    f"{base_url}/api/climate/measurements",
    headers=headers,
    params={"station_id": "CLIM001", "limit": 10}
)
measurements = response.json()
```

### JavaScript Example
```javascript
// Set up API client
const baseUrl = 'http://localhost:5001';
const headers = {
  'Authorization': 'Bearer your-jwt-token',
  'Content-Type': 'application/json'
};

// Get climate stations
fetch(`${baseUrl}/api/climate/stations`, { headers })
  .then(response => response.json())
  .then(data => console.log(data));

// Get measurements
fetch(`${baseUrl}/api/climate/measurements?station_id=CLIM001&limit=10`, { headers })
  .then(response => response.json())
  .then(data => console.log(data));
```

### cURL Examples
```bash
# Get climate stations
curl -H "Authorization: Bearer your-jwt-token" \
     "http://localhost:5001/api/climate/stations"

# Get measurements
curl -H "Authorization: Bearer your-jwt-token" \
     "http://localhost:5001/api/climate/measurements?station_id=CLIM001&limit=10"

# Ingest data
curl -X POST \
     -H "Authorization: Bearer your-jwt-token" \
     -H "Content-Type: application/json" \
     -d '{"source_system":"ground_station","raw_data":{"temperature":25.5}}' \
     "http://localhost:5001/api/climate/ingest"
```

## Support

For API support and questions:
- **Email**: api-support@climaris.com
- **Documentation**: https://docs.climaris.com
- **Status Page**: https://status.climaris.com
