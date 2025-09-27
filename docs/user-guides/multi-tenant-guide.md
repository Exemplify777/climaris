# Multi-tenant Guide

Complete guide to using Climaris multi-tenant features for organization management and data isolation.

## 📋 **Table of Contents**

1. [Multi-tenant Overview](#multi-tenant-overview)
2. [Organization Management](#organization-management)
3. [User Management](#user-management)
4. [Resource Limits](#resource-limits)
5. [API Key Management](#api-key-management)
6. [Data Isolation](#data-isolation)
7. [Usage Tracking](#usage-tracking)
8. [API Usage](#api-usage)
9. [Examples](#examples)

---

## 🏢 **Multi-tenant Overview**

### **What is Multi-tenancy?**

Climaris multi-tenancy allows multiple organizations to use the same platform instance while maintaining:
- **Data Isolation**: Each organization's data is completely separate
- **Resource Limits**: Configurable limits per organization
- **User Management**: Organization-specific user accounts
- **API Access**: Secure API keys per organization
- **Customization**: Organization-specific settings and preferences

### **Key Concepts**

#### **Organizations (Tenants)**
- **Primary Entity**: Each organization is a separate tenant
- **Isolation**: Complete data and user isolation
- **Customization**: Organization-specific configurations
- **Billing**: Separate usage tracking and billing

#### **Users**
- **Organization Members**: Users belong to specific organizations
- **Role-based Access**: Different permission levels
- **Cross-organization**: Users can belong to multiple organizations
- **API Access**: Organization-specific API keys

#### **Resources**
- **Data Storage**: Isolated data storage per organization
- **API Calls**: Rate limiting per organization
- **Compute**: Resource allocation per organization
- **Features**: Feature access based on subscription tier

---

## 🏢 **Organization Management**

### **Creating Organizations**

#### **Via API**
```python
import requests

# Create new organization
org_data = {
    "name": "Acme Weather Corp",
    "domain": "acme-weather.com",
    "tier": "professional",
    "settings": {
        "timezone": "America/New_York",
        "temperature_unit": "F",
        "precipitation_unit": "in"
    }
}

response = requests.post(
    "http://localhost:5002/api/tenants",
    json=org_data,
    headers={"X-API-Key": "admin-api-key"}
)

organization = response.json()
print(f"Created organization: {organization['id']}")
```

#### **Via Admin Interface**
```bash
# Use admin script
python scripts/create_organization.py \
  --name "Acme Weather Corp" \
  --domain "acme-weather.com" \
  --tier "professional" \
  --admin "admin@acme-weather.com"
```

### **Organization Configuration**

#### **Basic Settings**
```json
{
    "organization": {
        "name": "Acme Weather Corp",
        "domain": "acme-weather.com",
        "tier": "professional",
        "status": "active",
        "created_at": "2024-09-11T10:00:00Z",
        "settings": {
            "timezone": "America/New_York",
            "date_format": "MM/DD/YYYY",
            "temperature_unit": "F",
            "precipitation_unit": "in",
            "wind_speed_unit": "mph",
            "pressure_unit": "inHg"
        }
    }
}
```

#### **Advanced Settings**
```json
{
    "advanced_settings": {
        "data_retention_days": 365,
        "backup_frequency": "daily",
        "alert_notifications": true,
        "api_rate_limiting": true,
        "custom_domain": "weather.acme.com",
        "branding": {
            "logo_url": "https://acme.com/logo.png",
            "primary_color": "#007bff",
            "secondary_color": "#6c757d"
        }
    }
}
```

### **Organization Tiers**

#### **Free Tier**
```json
{
    "tier": "free",
    "limits": {
        "max_stations": 5,
        "max_data_points": 10000,
        "max_api_calls_per_hour": 100,
        "max_storage_mb": 100,
        "max_users": 2,
        "data_retention_days": 30
    },
    "features": [
        "basic_analytics",
        "standard_support"
    ]
}
```

#### **Professional Tier**
```json
{
    "tier": "professional",
    "limits": {
        "max_stations": 100,
        "max_data_points": 1000000,
        "max_api_calls_per_hour": 10000,
        "max_storage_mb": 10000,
        "max_users": 50,
        "data_retention_days": 365
    },
    "features": [
        "advanced_analytics",
        "custom_dashboards",
        "api_access",
        "priority_support"
    ]
}
```

#### **Enterprise Tier**
```json
{
    "tier": "enterprise",
    "limits": {
        "max_stations": 1000,
        "max_data_points": 10000000,
        "max_api_calls_per_hour": 100000,
        "max_storage_mb": 100000,
        "max_users": 1000,
        "data_retention_days": 2555
    },
    "features": [
        "premium_analytics",
        "custom_integrations",
        "dedicated_support",
        "sla_guarantee"
    ]
}
```

---

## 👥 **User Management**

### **Creating Users**

#### **Via API**
```python
# Create user in organization
user_data = {
    "email": "analyst@acme-weather.com",
    "password": "secure_password",
    "first_name": "John",
    "last_name": "Doe",
    "role": "analyst",
    "organization_id": "org_123"
}

response = requests.post(
    "http://localhost:5002/api/users",
    json=user_data,
    headers={"X-API-Key": "org-api-key"}
)
```

#### **Via Admin Script**
```bash
# Create user
python scripts/create_user.py \
  --email "analyst@acme-weather.com" \
  --password "secure_password" \
  --role "analyst" \
  --organization "acme-weather.com"
```

### **User Roles**

#### **Role Definitions**
```yaml
roles:
  super_admin:
    description: "Full system access"
    permissions:
      - "system:all"
      - "organizations:all"
      - "users:all"
      - "data:all"
  
  admin:
    description: "Organization administrator"
    permissions:
      - "users:manage"
      - "settings:manage"
      - "data:manage"
      - "analytics:all"
  
  analyst:
    description: "Data analyst"
    permissions:
      - "data:read"
      - "analytics:all"
      - "reports:create"
      - "dashboards:manage"
  
  viewer:
    description: "Read-only access"
    permissions:
      - "data:read"
      - "analytics:read"
      - "reports:read"
      - "dashboards:read"
  
  api_user:
    description: "API-only access"
    permissions:
      - "api:all"
      - "data:read"
```

### **User Management Operations**

#### **List Users**
```python
# Get all users in organization
response = requests.get(
    "http://localhost:5002/api/users",
    headers={"X-API-Key": "org-api-key"}
)

users = response.json()
for user in users:
    print(f"{user['email']} - {user['role']}")
```

#### **Update User Role**
```python
# Update user role
user_id = "user_123"
role_data = {"role": "admin"}

response = requests.put(
    f"http://localhost:5002/api/users/{user_id}",
    json=role_data,
    headers={"X-API-Key": "org-api-key"}
)
```

#### **Deactivate User**
```python
# Deactivate user
response = requests.delete(
    f"http://localhost:5002/api/users/{user_id}",
    headers={"X-API-Key": "org-api-key"}
)
```

---

## 📊 **Resource Limits**

### **Monitoring Usage**

#### **Get Current Usage**
```python
# Get organization usage statistics
response = requests.get(
    "http://localhost:5002/api/tenants/current/usage",
    headers={"X-API-Key": "org-api-key"}
)

usage = response.json()
print(f"API calls this hour: {usage['api_calls_current_hour']}")
print(f"Data points stored: {usage['data_points_count']}")
print(f"Storage used: {usage['storage_used_mb']} MB")
```

#### **Usage Statistics**
```json
{
    "organization_id": "org_123",
    "period": "current_month",
    "usage": {
        "api_calls_current_hour": 150,
        "api_calls_current_day": 2500,
        "api_calls_current_month": 75000,
        "data_points_count": 50000,
        "storage_used_mb": 2500,
        "active_users": 12,
        "stations_count": 25
    },
    "limits": {
        "max_api_calls_per_hour": 1000,
        "max_data_points": 100000,
        "max_storage_mb": 10000,
        "max_users": 50,
        "max_stations": 100
    },
    "utilization": {
        "api_calls_percent": 15.0,
        "data_points_percent": 50.0,
        "storage_percent": 25.0,
        "users_percent": 24.0,
        "stations_percent": 25.0
    }
}
```

### **Setting Limits**

#### **Update Resource Limits**
```python
# Update organization limits
limits_data = {
    "max_api_calls_per_hour": 2000,
    "max_data_points": 200000,
    "max_storage_mb": 20000
}

response = requests.put(
    "http://localhost:5002/api/tenants/current/limits",
    json=limits_data,
    headers={"X-API-Key": "admin-api-key"}
)
```

### **Usage Alerts**

#### **Configure Usage Alerts**
```python
# Set up usage alerts
alert_config = {
    "api_calls_threshold": 0.8,  # 80% of limit
    "storage_threshold": 0.9,    # 90% of limit
    "notification_email": "admin@acme-weather.com",
    "alert_frequency": "daily"
}

response = requests.post(
    "http://localhost:5002/api/tenants/current/alerts",
    json=alert_config,
    headers={"X-API-Key": "org-api-key"}
)
```

---

## 🔑 **API Key Management**

### **Creating API Keys**

#### **Generate API Key**
```python
# Create new API key
api_key_data = {
    "name": "Production API Key",
    "description": "API key for production application",
    "permissions": ["data:read", "analytics:all"],
    "expires_at": "2025-09-11T00:00:00Z"
}

response = requests.post(
    "http://localhost:5002/api/tenants/current/api-keys",
    json=api_key_data,
    headers={"X-API-Key": "org-api-key"}
)

api_key = response.json()
print(f"API Key: {api_key['key']}")
print(f"Secret: {api_key['secret']}")
```

#### **API Key Response**
```json
{
    "id": "key_123",
    "name": "Production API Key",
    "key": "climaris_abc123_xyz789",
    "secret": "sk_1234567890abcdef",
    "permissions": ["data:read", "analytics:all"],
    "created_at": "2024-09-11T10:00:00Z",
    "expires_at": "2025-09-11T00:00:00Z",
    "last_used": null,
    "status": "active"
}
```

### **Managing API Keys**

#### **List API Keys**
```python
# Get all API keys for organization
response = requests.get(
    "http://localhost:5002/api/tenants/current/api-keys",
    headers={"X-API-Key": "org-api-key"}
)

api_keys = response.json()
for key in api_keys:
    print(f"{key['name']} - {key['status']} - Last used: {key['last_used']}")
```

#### **Revoke API Key**
```python
# Revoke API key
key_id = "key_123"
response = requests.delete(
    f"http://localhost:5002/api/tenants/current/api-keys/{key_id}",
    headers={"X-API-Key": "org-api-key"}
)
```

#### **Update API Key**
```python
# Update API key permissions
key_id = "key_123"
update_data = {
    "permissions": ["data:read", "analytics:all", "reports:create"],
    "expires_at": "2026-09-11T00:00:00Z"
}

response = requests.put(
    f"http://localhost:5002/api/tenants/current/api-keys/{key_id}",
    json=update_data,
    headers={"X-API-Key": "org-api-key"}
)
```

### **API Key Usage**

#### **Using API Keys**
```python
# Make authenticated API request
headers = {
    "X-API-Key": "climaris_abc123_xyz789",
    "Content-Type": "application/json"
}

response = requests.get(
    "http://localhost:5002/api/climate-data",
    headers=headers
)
```

---

## 🔒 **Data Isolation**

### **Tenant Data Separation**

#### **Database Schema Isolation**
```sql
-- Each organization has its own schema
CREATE SCHEMA org_123;
CREATE SCHEMA org_456;

-- Tables are created per organization
CREATE TABLE org_123.climate_measurements (
    id SERIAL PRIMARY KEY,
    station_id VARCHAR(50),
    measurement_type VARCHAR(50),
    value DECIMAL(10,2),
    timestamp TIMESTAMP
);

CREATE TABLE org_456.climate_measurements (
    id SERIAL PRIMARY KEY,
    station_id VARCHAR(50),
    measurement_type VARCHAR(50),
    value DECIMAL(10,2),
    timestamp TIMESTAMP
);
```

#### **API Data Filtering**
```python
# API automatically filters data by organization
@app.get("/api/climate-data")
async def get_climate_data(
    current_tenant: str = Depends(get_current_tenant)
):
    # Data is automatically filtered by tenant
    query = f"SELECT * FROM {current_tenant}.climate_measurements"
    return db_manager.execute_query(query)
```

### **Cross-tenant Security**

#### **Data Access Validation**
```python
def validate_tenant_access(user_tenant: str, resource_tenant: str):
    """Ensure user can only access their organization's data"""
    if user_tenant != resource_tenant:
        raise HTTPException(
            status_code=403,
            detail="Access denied: Cross-tenant data access not allowed"
        )
```

#### **API Endpoint Protection**
```python
@app.get("/api/tenants/{tenant_id}/data")
async def get_tenant_data(
    tenant_id: str,
    current_user: dict = Depends(get_current_user)
):
    # Validate user belongs to organization
    if current_user["organization_id"] != tenant_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Return tenant-specific data
    return get_tenant_data(tenant_id)
```

---

## 📈 **Usage Tracking**

### **API Usage Monitoring**

#### **Track API Calls**
```python
# Middleware to track API usage
@app.middleware("http")
async def track_api_usage(request: Request, call_next):
    start_time = time.time()
    
    # Extract tenant from API key
    api_key = request.headers.get("X-API-Key")
    tenant_id = get_tenant_from_api_key(api_key)
    
    # Process request
    response = await call_next(request)
    
    # Track usage
    duration = time.time() - start_time
    track_api_call(tenant_id, request.url.path, duration, response.status_code)
    
    return response
```

#### **Usage Analytics**
```python
# Get usage analytics for organization
response = requests.get(
    "http://localhost:5002/api/tenants/current/analytics",
    headers={"X-API-Key": "org-api-key"}
)

analytics = response.json()
print(f"Total API calls: {analytics['total_api_calls']}")
print(f"Average response time: {analytics['avg_response_time']}ms")
print(f"Error rate: {analytics['error_rate']}%")
```

### **Billing and Quotas**

#### **Usage-based Billing**
```python
# Calculate usage costs
def calculate_monthly_cost(usage_data, pricing_tiers):
    """Calculate monthly cost based on usage"""
    cost = 0
    
    # Base cost for tier
    cost += pricing_tiers[usage_data["tier"]]["base_cost"]
    
    # Overage costs
    if usage_data["api_calls"] > usage_data["included_api_calls"]:
        overage = usage_data["api_calls"] - usage_data["included_api_calls"]
        cost += overage * pricing_tiers[usage_data["tier"]]["api_call_cost"]
    
    if usage_data["storage_mb"] > usage_data["included_storage_mb"]:
        overage = usage_data["storage_mb"] - usage_data["included_storage_mb"]
        cost += overage * pricing_tiers[usage_data["tier"]]["storage_cost"]
    
    return cost
```

---

## 🔌 **API Usage**

### **Multi-tenant Endpoints**

#### **Organization Management**
```bash
# Organization CRUD
GET    /api/tenants                    # List organizations
POST   /api/tenants                    # Create organization
GET    /api/tenants/{id}               # Get organization
PUT    /api/tenants/{id}               # Update organization
DELETE /api/tenants/{id}               # Delete organization

# Current organization
GET    /api/tenants/current            # Get current organization
PUT    /api/tenants/current            # Update current organization
```

#### **User Management**
```bash
# User CRUD
GET    /api/users                      # List users
POST   /api/users                      # Create user
GET    /api/users/{id}                 # Get user
PUT    /api/users/{id}                 # Update user
DELETE /api/users/{id}                 # Delete user
```

#### **API Key Management**
```bash
# API Keys
GET    /api/tenants/current/api-keys   # List API keys
POST   /api/tenants/current/api-keys   # Create API key
GET    /api/tenants/current/api-keys/{id}  # Get API key
PUT    /api/tenants/current/api-keys/{id}  # Update API key
DELETE /api/tenants/current/api-keys/{id}  # Revoke API key
```

#### **Usage and Analytics**
```bash
# Usage tracking
GET    /api/tenants/current/usage      # Get usage statistics
GET    /api/tenants/current/analytics # Get usage analytics
GET    /api/tenants/current/limits     # Get resource limits
PUT    /api/tenants/current/limits     # Update resource limits
```

### **Authentication Headers**

#### **API Key Authentication**
```bash
# Using API key
curl -H "X-API-Key: climaris_abc123_xyz789" \
     http://localhost:5002/api/tenants/current
```

#### **JWT Authentication**
```bash
# Using JWT token
curl -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..." \
     http://localhost:5002/api/tenants/current
```

---

## 💡 **Examples**

### **Complete Multi-tenant Setup**

#### **Python Example**
```python
import requests

class ClimarisMultiTenant:
    def __init__(self, admin_api_key, base_url="http://localhost:5002"):
        self.admin_api_key = admin_api_key
        self.base_url = base_url
        self.headers = {"X-API-Key": admin_api_key}
    
    def create_organization(self, name, domain, tier="professional"):
        """Create new organization"""
        org_data = {
            "name": name,
            "domain": domain,
            "tier": tier
        }
        
        response = requests.post(
            f"{self.base_url}/api/tenants",
            json=org_data,
            headers=self.headers
        )
        return response.json()
    
    def create_user(self, email, password, role, org_id):
        """Create user in organization"""
        user_data = {
            "email": email,
            "password": password,
            "role": role,
            "organization_id": org_id
        }
        
        response = requests.post(
            f"{self.base_url}/api/users",
            json=user_data,
            headers=self.headers
        )
        return response.json()
    
    def create_api_key(self, org_api_key, name, permissions):
        """Create API key for organization"""
        key_data = {
            "name": name,
            "permissions": permissions
        }
        
        headers = {"X-API-Key": org_api_key}
        response = requests.post(
            f"{self.base_url}/api/tenants/current/api-keys",
            json=key_data,
            headers=headers
        )
        return response.json()
    
    def get_usage_stats(self, org_api_key):
        """Get organization usage statistics"""
        headers = {"X-API-Key": org_api_key}
        response = requests.get(
            f"{self.base_url}/api/tenants/current/usage",
            headers=headers
        )
        return response.json()

# Usage
climaris = ClimarisMultiTenant("admin-api-key")

# Create organization
org = climaris.create_organization("Acme Weather", "acme-weather.com", "professional")
print(f"Created organization: {org['id']}")

# Create user
user = climaris.create_user(
    "admin@acme-weather.com",
    "secure_password",
    "admin",
    org["id"]
)
print(f"Created user: {user['email']}")

# Create API key
api_key = climaris.create_api_key(
    org["api_key"],
    "Production Key",
    ["data:read", "analytics:all"]
)
print(f"Created API key: {api_key['key']}")
```

#### **JavaScript Example**
```javascript
class ClimarisMultiTenant {
    constructor(adminApiKey, baseUrl = 'http://localhost:5002') {
        this.adminApiKey = adminApiKey;
        this.baseUrl = baseUrl;
    }
    
    async createOrganization(name, domain, tier = 'professional') {
        const response = await fetch(`${this.baseUrl}/api/tenants`, {
            method: 'POST',
            headers: {
                'X-API-Key': this.adminApiKey,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ name, domain, tier })
        });
        return await response.json();
    }
    
    async createUser(email, password, role, orgId) {
        const response = await fetch(`${this.baseUrl}/api/users`, {
            method: 'POST',
            headers: {
                'X-API-Key': this.adminApiKey,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ email, password, role, organization_id: orgId })
        });
        return await response.json();
    }
    
    async getUsageStats(orgApiKey) {
        const response = await fetch(`${this.baseUrl}/api/tenants/current/usage`, {
            headers: { 'X-API-Key': orgApiKey }
        });
        return await response.json();
    }
}

// Usage
const climaris = new ClimarisMultiTenant('admin-api-key');

// Create organization
const org = await climaris.createOrganization('Acme Weather', 'acme-weather.com');
console.log(`Created organization: ${org.id}`);

// Create user
const user = await climaris.createUser(
    'admin@acme-weather.com',
    'secure_password',
    'admin',
    org.id
);
console.log(`Created user: ${user.email}`);
```

---

## 📚 **Additional Resources**

- [API Documentation](API_DOCUMENTATION.md)
- [User Guide](USER_GUIDE.md)
- [Admin Guide](ADMIN_GUIDE.md)
- [Security Guide](SECURITY_GUIDE.md)

---

**Start managing multiple organizations! 🏢👥🔑**

*This multi-tenant guide provides comprehensive information for using Climaris multi-tenant features. For additional help, check the API documentation or reach out to the community.*
