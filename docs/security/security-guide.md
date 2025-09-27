# Security Guide

Comprehensive security guide for Climaris platform administration and best practices.

## 📋 **Table of Contents**

1. [Security Overview](#security-overview)
2. [Authentication & Authorization](#authentication--authorization)
3. [API Security](#api-security)
4. [Data Protection](#data-protection)
5. [Network Security](#network-security)
6. [Monitoring & Auditing](#monitoring--auditing)
7. [Incident Response](#incident-response)
8. [Compliance](#compliance)

---

## 🔒 **Security Overview**

### **Security Principles**

Climaris follows industry-standard security principles:
- **Defense in Depth**: Multiple layers of security controls
- **Least Privilege**: Minimal necessary access permissions
- **Zero Trust**: Verify every request and transaction
- **Data Encryption**: Encrypt data at rest and in transit
- **Regular Audits**: Continuous security monitoring

### **Security Architecture**

#### **Authentication Layer**
- JWT-based authentication
- Multi-factor authentication support
- API key management
- Session management

#### **Authorization Layer**
- Role-based access control (RBAC)
- Resource-level permissions
- Multi-tenant isolation
- API rate limiting

#### **Data Protection Layer**
- Encryption at rest (AES-256)
- Encryption in transit (TLS 1.3)
- Data masking and anonymization
- Secure key management

---

## 🔐 **Authentication & Authorization**

### **JWT Authentication**

#### **JWT Configuration**
```yaml
# config/jwt.yml
jwt:
  secret_key: "your-super-secret-jwt-key-256-bits"
  algorithm: "HS256"
  access_token_expire_minutes: 30
  refresh_token_expire_days: 7
  issuer: "climaris"
  audience: "climaris-users"
  leeway: 30  # seconds
```

#### **Token Generation**
```python
from jose import JWTError, jwt
from datetime import datetime, timedelta

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    
    to_encode.update({"exp": expire, "iat": datetime.utcnow()})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None
```

### **Password Security**

#### **Password Policy**
```yaml
# config/password_policy.yml
password_policy:
  min_length: 12
  require_uppercase: true
  require_lowercase: true
  require_numbers: true
  require_special_chars: true
  max_age_days: 90
  history_count: 5
  lockout_attempts: 5
  lockout_duration_minutes: 30
```

#### **Password Hashing**
```python
from passlib.context import CryptContext
import secrets

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    """Hash password using bcrypt"""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    return pwd_context.verify(plain_password, hashed_password)

def generate_secure_password(length: int = 16) -> str:
    """Generate secure random password"""
    alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*"
    return ''.join(secrets.choice(alphabet) for _ in range(length))
```

### **Multi-Factor Authentication**

#### **TOTP Implementation**
```python
import pyotp
import qrcode
from io import BytesIO
import base64

class MFA:
    def __init__(self):
        self.issuer_name = "Climaris"
    
    def generate_secret(self, user_email: str) -> str:
        """Generate TOTP secret for user"""
        secret = pyotp.random_base32()
        return secret
    
    def generate_qr_code(self, user_email: str, secret: str) -> str:
        """Generate QR code for MFA setup"""
        totp_uri = pyotp.totp.TOTP(secret).provisioning_uri(
            name=user_email,
            issuer_name=self.issuer_name
        )
        
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(totp_uri)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        img_str = base64.b64encode(buffer.getvalue()).decode()
        
        return f"data:image/png;base64,{img_str}"
    
    def verify_totp(self, secret: str, token: str) -> bool:
        """Verify TOTP token"""
        totp = pyotp.TOTP(secret)
        return totp.verify(token, valid_window=1)
```

### **Role-Based Access Control**

#### **Permission System**
```python
from enum import Enum
from typing import List, Set

class Permission(Enum):
    # System permissions
    SYSTEM_ALL = "system:all"
    SYSTEM_READ = "system:read"
    SYSTEM_WRITE = "system:write"
    
    # User permissions
    USERS_READ = "users:read"
    USERS_WRITE = "users:write"
    USERS_DELETE = "users:delete"
    
    # Data permissions
    DATA_READ = "data:read"
    DATA_WRITE = "data:write"
    DATA_DELETE = "data:delete"
    
    # Analytics permissions
    ANALYTICS_READ = "analytics:read"
    ANALYTICS_WRITE = "analytics:write"
    
    # API permissions
    API_READ = "api:read"
    API_WRITE = "api:write"

class Role:
    def __init__(self, name: str, permissions: Set[Permission]):
        self.name = name
        self.permissions = permissions
    
    def has_permission(self, permission: Permission) -> bool:
        return permission in self.permissions

# Define roles
ROLES = {
    "super_admin": Role("super_admin", {
        Permission.SYSTEM_ALL,
        Permission.USERS_READ, Permission.USERS_WRITE, Permission.USERS_DELETE,
        Permission.DATA_READ, Permission.DATA_WRITE, Permission.DATA_DELETE,
        Permission.ANALYTICS_READ, Permission.ANALYTICS_WRITE,
        Permission.API_READ, Permission.API_WRITE
    }),
    "admin": Role("admin", {
        Permission.USERS_READ, Permission.USERS_WRITE,
        Permission.DATA_READ, Permission.DATA_WRITE,
        Permission.ANALYTICS_READ, Permission.ANALYTICS_WRITE,
        Permission.API_READ, Permission.API_WRITE
    }),
    "analyst": Role("analyst", {
        Permission.DATA_READ,
        Permission.ANALYTICS_READ, Permission.ANALYTICS_WRITE,
        Permission.API_READ
    }),
    "viewer": Role("viewer", {
        Permission.DATA_READ,
        Permission.ANALYTICS_READ,
        Permission.API_READ
    })
}

def check_permission(user_role: str, required_permission: Permission) -> bool:
    """Check if user role has required permission"""
    if user_role not in ROLES:
        return False
    
    role = ROLES[user_role]
    return role.has_permission(required_permission)
```

---

## 🔌 **API Security**

### **Rate Limiting**

#### **Sliding Window Rate Limiter**
```python
import time
from collections import defaultdict, deque
from typing import Dict, Deque

class SlidingWindowRateLimiter:
    def __init__(self, max_requests: int, window_seconds: int):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: Dict[str, Deque[float]] = defaultdict(deque)
    
    def is_allowed(self, key: str) -> bool:
        """Check if request is allowed for given key"""
        now = time.time()
        window_start = now - self.window_seconds
        
        # Clean old requests
        while self.requests[key] and self.requests[key][0] < window_start:
            self.requests[key].popleft()
        
        # Check if under limit
        if len(self.requests[key]) < self.max_requests:
            self.requests[key].append(now)
            return True
        
        return False
    
    def get_remaining_requests(self, key: str) -> int:
        """Get remaining requests for key"""
        now = time.time()
        window_start = now - self.window_seconds
        
        # Clean old requests
        while self.requests[key] and self.requests[key][0] < window_start:
            self.requests[key].popleft()
        
        return max(0, self.max_requests - len(self.requests[key]))

# Usage
rate_limiter = SlidingWindowRateLimiter(max_requests=100, window_seconds=3600)  # 100 requests per hour
```

#### **API Rate Limiting Middleware**
```python
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse

async def rate_limit_middleware(request: Request, call_next):
    """Rate limiting middleware"""
    # Extract client identifier
    client_id = request.headers.get("X-API-Key") or request.client.host
    
    # Check rate limit
    if not rate_limiter.is_allowed(client_id):
        remaining = rate_limiter.get_remaining_requests(client_id)
        return JSONResponse(
            status_code=429,
            content={
                "error": "Rate limit exceeded",
                "retry_after": 3600,
                "remaining_requests": remaining
            },
            headers={
                "X-RateLimit-Limit": str(rate_limiter.max_requests),
                "X-RateLimit-Remaining": str(remaining),
                "X-RateLimit-Reset": str(int(time.time() + 3600))
            }
        )
    
    response = await call_next(request)
    return response
```

### **API Key Security**

#### **Secure API Key Generation**
```python
import secrets
import hashlib
from datetime import datetime, timedelta

class APIKeyManager:
    def __init__(self):
        self.key_prefix = "climaris"
        self.secret_length = 32
    
    def generate_api_key(self) -> tuple[str, str]:
        """Generate secure API key pair"""
        # Generate random secret
        secret = secrets.token_urlsafe(self.secret_length)
        
        # Create key identifier
        key_id = secrets.token_urlsafe(16)
        
        # Create full key
        full_key = f"{self.key_prefix}_{key_id}_{secret}"
        
        # Hash secret for storage
        hashed_secret = hashlib.sha256(secret.encode()).hexdigest()
        
        return full_key, hashed_secret
    
    def verify_api_key(self, api_key: str, stored_hash: str) -> bool:
        """Verify API key against stored hash"""
        try:
            # Extract secret from API key
            parts = api_key.split("_")
            if len(parts) != 3 or parts[0] != self.key_prefix:
                return False
            
            secret = parts[2]
            
            # Hash and compare
            hashed_secret = hashlib.sha256(secret.encode()).hexdigest()
            return hashed_secret == stored_hash
            
        except Exception:
            return False
```

### **Input Validation**

#### **Request Validation**
```python
from pydantic import BaseModel, validator, Field
from typing import Optional
import re

class ClimateDataRequest(BaseModel):
    station_id: str = Field(..., min_length=1, max_length=50)
    measurement_type: str = Field(..., regex="^(temperature|humidity|precipitation|wind_speed|pressure)$")
    value: float = Field(..., ge=-100, le=1000)
    unit: str = Field(..., min_length=1, max_length=10)
    timestamp: str = Field(..., regex="^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    
    @validator('station_id')
    def validate_station_id(cls, v):
        if not re.match(r'^[A-Z0-9_]+$', v):
            raise ValueError('Station ID must contain only uppercase letters, numbers, and underscores')
        return v
    
    @validator('value')
    def validate_value_range(cls, v, values):
        measurement_type = values.get('measurement_type')
        if measurement_type == 'temperature' and (v < -50 or v > 60):
            raise ValueError('Temperature must be between -50°C and 60°C')
        elif measurement_type == 'humidity' and (v < 0 or v > 100):
            raise ValueError('Humidity must be between 0% and 100%')
        return v
```

---

## 🛡️ **Data Protection**

### **Encryption at Rest**

#### **Database Encryption**
```python
from cryptography.fernet import Fernet
import base64
import os

class DataEncryption:
    def __init__(self, key: bytes = None):
        if key is None:
            key = Fernet.generate_key()
        self.cipher = Fernet(key)
    
    def encrypt_field(self, data: str) -> str:
        """Encrypt sensitive field"""
        if data is None:
            return None
        
        encrypted_data = self.cipher.encrypt(data.encode())
        return base64.b64encode(encrypted_data).decode()
    
    def decrypt_field(self, encrypted_data: str) -> str:
        """Decrypt sensitive field"""
        if encrypted_data is None:
            return None
        
        try:
            decoded_data = base64.b64decode(encrypted_data.encode())
            decrypted_data = self.cipher.decrypt(decoded_data)
            return decrypted_data.decode()
        except Exception:
            return None

# Usage
encryption = DataEncryption()
encrypted_password = encryption.encrypt_field("user_password")
decrypted_password = encryption.decrypt_field(encrypted_password)
```

#### **File Encryption**
```python
import os
from cryptography.fernet import Fernet

class FileEncryption:
    def __init__(self, key_file: str = "encryption.key"):
        self.key_file = key_file
        self.key = self._load_or_generate_key()
        self.cipher = Fernet(self.key)
    
    def _load_or_generate_key(self) -> bytes:
        """Load existing key or generate new one"""
        if os.path.exists(self.key_file):
            with open(self.key_file, 'rb') as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            with open(self.key_file, 'wb') as f:
                f.write(key)
            return key
    
    def encrypt_file(self, input_file: str, output_file: str):
        """Encrypt file"""
        with open(input_file, 'rb') as f:
            data = f.read()
        
        encrypted_data = self.cipher.encrypt(data)
        
        with open(output_file, 'wb') as f:
            f.write(encrypted_data)
    
    def decrypt_file(self, input_file: str, output_file: str):
        """Decrypt file"""
        with open(input_file, 'rb') as f:
            encrypted_data = f.read()
        
        decrypted_data = self.cipher.decrypt(encrypted_data)
        
        with open(output_file, 'wb') as f:
            f.write(decrypted_data)
```

### **Data Masking**

#### **PII Data Masking**
```python
import re
from typing import Dict, Any

class DataMasking:
    def __init__(self):
        self.masking_rules = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone': r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
            'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
            'credit_card': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b'
        }
    
    def mask_email(self, email: str) -> str:
        """Mask email address"""
        if '@' not in email:
            return email
        
        local, domain = email.split('@', 1)
        masked_local = local[0] + '*' * (len(local) - 2) + local[-1] if len(local) > 2 else local[0] + '*'
        return f"{masked_local}@{domain}"
    
    def mask_phone(self, phone: str) -> str:
        """Mask phone number"""
        if len(phone) < 4:
            return phone
        
        return phone[:3] + '*' * (len(phone) - 6) + phone[-3:]
    
    def mask_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Mask sensitive data in dictionary"""
        masked_data = data.copy()
        
        for key, value in masked_data.items():
            if isinstance(value, str):
                if 'email' in key.lower():
                    masked_data[key] = self.mask_email(value)
                elif 'phone' in key.lower():
                    masked_data[key] = self.mask_phone(value)
                elif 'password' in key.lower() or 'secret' in key.lower():
                    masked_data[key] = '***MASKED***'
        
        return masked_data
```

---

## 🌐 **Network Security**

### **TLS Configuration**

#### **SSL/TLS Setup**
```python
import ssl
from fastapi import FastAPI
import uvicorn

def create_ssl_context():
    """Create SSL context for HTTPS"""
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain("cert.pem", "key.pem")
    context.set_ciphers("ECDHE+AESGCM:ECDHE+CHACHA20:DHE+AESGCM:DHE+CHACHA20:!aNULL:!MD5:!DSS")
    context.options |= ssl.OP_NO_SSLv2
    context.options |= ssl.OP_NO_SSLv3
    context.options |= ssl.OP_NO_TLSv1
    context.options |= ssl.OP_NO_TLSv1_1
    return context

# Run with SSL
if __name__ == "__main__":
    ssl_context = create_ssl_context()
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=5002,
        ssl_context=ssl_context
    )
```

### **CORS Configuration**

#### **Secure CORS Setup**
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://climaris.example.com",
        "https://app.climaris.example.com"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=[
        "Authorization",
        "Content-Type",
        "X-API-Key",
        "X-Requested-With"
    ],
    max_age=3600
)
```

### **Firewall Rules**

#### **iptables Configuration**
```bash
#!/bin/bash
# Firewall configuration for Climaris

# Clear existing rules
iptables -F
iptables -X
iptables -t nat -F
iptables -t nat -X

# Default policies
iptables -P INPUT DROP
iptables -P FORWARD DROP
iptables -P OUTPUT ACCEPT

# Allow loopback
iptables -A INPUT -i lo -j ACCEPT
iptables -A OUTPUT -o lo -j ACCEPT

# Allow established connections
iptables -A INPUT -m state --state ESTABLISHED,RELATED -j ACCEPT

# Allow SSH (port 22)
iptables -A INPUT -p tcp --dport 22 -j ACCEPT

# Allow HTTP (port 80)
iptables -A INPUT -p tcp --dport 80 -j ACCEPT

# Allow HTTPS (port 443)
iptables -A INPUT -p tcp --dport 443 -j ACCEPT

# Allow Climaris API (port 5002)
iptables -A INPUT -p tcp --dport 5002 -j ACCEPT

# Allow PostgreSQL (port 5432) - restrict to localhost
iptables -A INPUT -p tcp -s 127.0.0.1 --dport 5432 -j ACCEPT

# Allow Redis (port 6379) - restrict to localhost
iptables -A INPUT -p tcp -s 127.0.0.1 --dport 6379 -j ACCEPT

# Rate limiting for SSH
iptables -A INPUT -p tcp --dport 22 -m state --state NEW -m recent --set
iptables -A INPUT -p tcp --dport 22 -m state --state NEW -m recent --update --seconds 60 --hitcount 4 -j DROP

# Save rules
iptables-save > /etc/iptables/rules.v4
```

---

## 📊 **Monitoring & Auditing**

### **Security Event Logging**

#### **Audit Logger**
```python
import logging
import json
from datetime import datetime
from typing import Dict, Any

class SecurityAuditLogger:
    def __init__(self, log_file: str = "security_audit.log"):
        self.logger = logging.getLogger("security_audit")
        self.logger.setLevel(logging.INFO)
        
        handler = logging.FileHandler(log_file)
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
    
    def log_login_attempt(self, user_id: str, ip_address: str, success: bool):
        """Log login attempt"""
        event = {
            "event_type": "login_attempt",
            "user_id": user_id,
            "ip_address": ip_address,
            "success": success,
            "timestamp": datetime.utcnow().isoformat()
        }
        self.logger.info(json.dumps(event))
    
    def log_api_access(self, api_key: str, endpoint: str, ip_address: str, status_code: int):
        """Log API access"""
        event = {
            "event_type": "api_access",
            "api_key": api_key[:8] + "...",  # Mask API key
            "endpoint": endpoint,
            "ip_address": ip_address,
            "status_code": status_code,
            "timestamp": datetime.utcnow().isoformat()
        }
        self.logger.info(json.dumps(event))
    
    def log_data_access(self, user_id: str, resource: str, action: str, ip_address: str):
        """Log data access"""
        event = {
            "event_type": "data_access",
            "user_id": user_id,
            "resource": resource,
            "action": action,
            "ip_address": ip_address,
            "timestamp": datetime.utcnow().isoformat()
        }
        self.logger.info(json.dumps(event))
    
    def log_security_violation(self, violation_type: str, details: Dict[str, Any], ip_address: str):
        """Log security violation"""
        event = {
            "event_type": "security_violation",
            "violation_type": violation_type,
            "details": details,
            "ip_address": ip_address,
            "timestamp": datetime.utcnow().isoformat()
        }
        self.logger.warning(json.dumps(event))

# Usage
audit_logger = SecurityAuditLogger()
```

### **Security Monitoring**

#### **Intrusion Detection**
```python
import time
from collections import defaultdict, deque
from typing import Set

class IntrusionDetection:
    def __init__(self):
        self.failed_logins: Dict[str, deque] = defaultdict(lambda: deque(maxlen=10))
        self.blocked_ips: Set[str] = set()
        self.block_duration = 3600  # 1 hour
    
    def check_login_attempt(self, ip_address: str, success: bool) -> bool:
        """Check if login attempt is suspicious"""
        now = time.time()
        
        if not success:
            self.failed_logins[ip_address].append(now)
            
            # Check for brute force
            recent_failures = [
                t for t in self.failed_logins[ip_address] 
                if now - t < 300  # 5 minutes
            ]
            
            if len(recent_failures) >= 5:
                self.block_ip(ip_address)
                return False
        
        return True
    
    def block_ip(self, ip_address: str):
        """Block IP address"""
        self.blocked_ips.add(ip_address)
        # In production, update firewall rules
    
    def is_ip_blocked(self, ip_address: str) -> bool:
        """Check if IP is blocked"""
        return ip_address in self.blocked_ips
```

---

## 🚨 **Incident Response**

### **Security Incident Response Plan**

#### **Incident Classification**
```python
from enum import Enum
from typing import List, Dict

class IncidentSeverity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class IncidentType(Enum):
    DATA_BREACH = "data_breach"
    UNAUTHORIZED_ACCESS = "unauthorized_access"
    MALWARE = "malware"
    DDOS = "ddos"
    INSIDER_THREAT = "insider_threat"

class SecurityIncident:
    def __init__(self, incident_id: str, incident_type: IncidentType, severity: IncidentSeverity):
        self.incident_id = incident_id
        self.incident_type = incident_type
        self.severity = severity
        self.status = "open"
        self.created_at = datetime.utcnow()
        self.actions_taken = []
    
    def add_action(self, action: str, timestamp: datetime = None):
        """Add action taken for incident"""
        if timestamp is None:
            timestamp = datetime.utcnow()
        
        self.actions_taken.append({
            "action": action,
            "timestamp": timestamp
        })
    
    def escalate(self, new_severity: IncidentSeverity):
        """Escalate incident severity"""
        self.severity = new_severity
        self.add_action(f"Incident escalated to {new_severity.value}")
```

#### **Automated Response**
```python
class AutomatedResponse:
    def __init__(self):
        self.response_rules = {
            IncidentType.UNAUTHORIZED_ACCESS: self._handle_unauthorized_access,
            IncidentType.DDOS: self._handle_ddos,
            IncidentType.MALWARE: self._handle_malware
        }
    
    def handle_incident(self, incident: SecurityIncident):
        """Handle security incident"""
        if incident.incident_type in self.response_rules:
            self.response_rules[incident.incident_type](incident)
    
    def _handle_unauthorized_access(self, incident: SecurityIncident):
        """Handle unauthorized access incident"""
        # Block suspicious IP
        # Disable compromised accounts
        # Send alerts
        incident.add_action("Blocked suspicious IP addresses")
        incident.add_action("Disabled compromised user accounts")
        incident.add_action("Sent security alerts to administrators")
    
    def _handle_ddos(self, incident: SecurityIncident):
        """Handle DDoS incident"""
        # Enable rate limiting
        # Block malicious IPs
        # Scale resources
        incident.add_action("Enabled aggressive rate limiting")
        incident.add_action("Blocked malicious IP addresses")
        incident.add_action("Scaled up resources")
    
    def _handle_malware(self, incident: SecurityIncident):
        """Handle malware incident"""
        # Isolate affected systems
        # Scan for malware
        # Update security signatures
        incident.add_action("Isolated affected systems")
        incident.add_action("Initiated malware scan")
        incident.add_action("Updated security signatures")
```

---

## 📋 **Compliance**

### **GDPR Compliance**

#### **Data Subject Rights**
```python
class GDPRCompliance:
    def __init__(self, db_manager):
        self.db_manager = db_manager
    
    def get_user_data(self, user_id: str) -> Dict[str, Any]:
        """Get all data for a user (Right to Access)"""
        query = """
            SELECT * FROM users WHERE id = %s
            UNION ALL
            SELECT * FROM user_sessions WHERE user_id = %s
            UNION ALL
            SELECT * FROM api_usage WHERE user_id = %s
        """
        return self.db_manager.execute_query(query, (user_id, user_id, user_id), fetch=True)
    
    def delete_user_data(self, user_id: str) -> bool:
        """Delete all user data (Right to Erasure)"""
        try:
            # Delete user data from all tables
            tables = ["users", "user_sessions", "api_usage", "climate_data"]
            for table in tables:
                self.db_manager.execute_query(f"DELETE FROM {table} WHERE user_id = %s", (user_id,))
            
            return True
        except Exception as e:
            print(f"Error deleting user data: {e}")
            return False
    
    def anonymize_user_data(self, user_id: str) -> bool:
        """Anonymize user data (Right to Erasure with anonymization)"""
        try:
            # Anonymize user data instead of deleting
            anonymized_email = f"user_{user_id}@anonymized.com"
            self.db_manager.execute_query(
                "UPDATE users SET email = %s, first_name = 'Anonymized', last_name = 'User' WHERE id = %s",
                (anonymized_email, user_id)
            )
            return True
        except Exception as e:
            print(f"Error anonymizing user data: {e}")
            return False
```

### **SOC 2 Compliance**

#### **Access Control Monitoring**
```python
class SOC2Compliance:
    def __init__(self):
        self.access_logs = []
    
    def log_access_attempt(self, user_id: str, resource: str, action: str, success: bool):
        """Log access attempt for SOC 2 compliance"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "user_id": user_id,
            "resource": resource,
            "action": action,
            "success": success,
            "compliance_standard": "SOC2"
        }
        self.access_logs.append(log_entry)
    
    def generate_access_report(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Generate access report for SOC 2 audit"""
        filtered_logs = [
            log for log in self.access_logs
            if start_date <= datetime.fromisoformat(log["timestamp"]) <= end_date
        ]
        return filtered_logs
```

---

## 📚 **Additional Resources**

- [Admin Guide](ADMIN_GUIDE.md)
- [API Documentation](API_DOCUMENTATION.md)
- [Multi-tenant Guide](MULTI_TENANT_GUIDE.md)
- [Troubleshooting](troubleshooting.md)

---

**Secure your Climaris deployment! 🔒🛡️🔐**

*This security guide provides comprehensive information for securing the Climaris platform. For additional help, check the admin guide or reach out to the security team.*
