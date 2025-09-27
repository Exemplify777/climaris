"""
Rate Limiting and Security Module for Climaris

This module provides API rate limiting, security features, and access control
for the Climaris platform.
"""

import time
import hashlib
import logging
from datetime import datetime, timedelta
from typing import Dict, Optional, Any, List
from collections import defaultdict, deque
from dataclasses import dataclass
from enum import Enum
import json

logger = logging.getLogger(__name__)

class RateLimitType(Enum):
    """Types of rate limiting"""
    REQUESTS_PER_MINUTE = "requests_per_minute"
    REQUESTS_PER_HOUR = "requests_per_hour"
    REQUESTS_PER_DAY = "requests_per_day"
    DATA_TRANSFER_MB = "data_transfer_mb"

@dataclass
class RateLimit:
    """Rate limit configuration"""
    limit_type: RateLimitType
    limit_value: int
    window_seconds: int
    description: str

class RateLimiter:
    """Rate limiter implementation using sliding window algorithm"""
    
    def __init__(self):
        # Store request timestamps for each client
        self.client_requests: Dict[str, deque] = defaultdict(deque)
        # Store data transfer for each client
        self.client_data_transfer: Dict[str, int] = defaultdict(int)
        # Rate limit configurations
        self.rate_limits: Dict[RateLimitType, RateLimit] = {
            RateLimitType.REQUESTS_PER_MINUTE: RateLimit(
                limit_type=RateLimitType.REQUESTS_PER_MINUTE,
                limit_value=60,
                window_seconds=60,
                description="60 requests per minute"
            ),
            RateLimitType.REQUESTS_PER_HOUR: RateLimit(
                limit_type=RateLimitType.REQUESTS_PER_HOUR,
                limit_value=1000,
                window_seconds=3600,
                description="1000 requests per hour"
            ),
            RateLimitType.REQUESTS_PER_DAY: RateLimit(
                limit_type=RateLimitType.REQUESTS_PER_DAY,
                limit_value=10000,
                window_seconds=86400,
                description="10000 requests per day"
            ),
            RateLimitType.DATA_TRANSFER_MB: RateLimit(
                limit_type=RateLimitType.DATA_TRANSFER_MB,
                limit_value=100,  # 100 MB per hour
                window_seconds=3600,
                description="100 MB per hour"
            )
        }
    
    def get_client_id(self, request) -> str:
        """Extract client identifier from request"""
        # Try to get API key first
        api_key = getattr(request, 'headers', {}).get('X-API-Key')
        if api_key:
            return f"api_key:{api_key}"
        
        # Fall back to IP address
        client_ip = getattr(request, 'client', {}).get('host', 'unknown')
        return f"ip:{client_ip}"
    
    def is_rate_limited(self, client_id: str, request_size: int = 0) -> Dict[str, Any]:
        """Check if client is rate limited"""
        current_time = time.time()
        
        # Clean up old requests
        self._cleanup_old_requests(client_id, current_time)
        
        # Check each rate limit
        violations = []
        
        # Check request-based limits
        for limit_type in [RateLimitType.REQUESTS_PER_MINUTE, 
                          RateLimitType.REQUESTS_PER_HOUR, 
                          RateLimitType.REQUESTS_PER_DAY]:
            limit = self.rate_limits[limit_type]
            request_count = len(self.client_requests[client_id])
            
            if request_count >= limit.limit_value:
                violations.append({
                    'type': limit_type.value,
                    'limit': limit.limit_value,
                    'current': request_count,
                    'description': limit.description
                })
        
        # Check data transfer limit
        data_limit = self.rate_limits[RateLimitType.DATA_TRANSFER_MB]
        current_transfer = self.client_data_transfer[client_id]
        transfer_mb = request_size / (1024 * 1024)  # Convert to MB
        
        if current_transfer + transfer_mb > data_limit.limit_value:
            violations.append({
                'type': RateLimitType.DATA_TRANSFER_MB.value,
                'limit': data_limit.limit_value,
                'current': current_transfer,
                'request_size': transfer_mb,
                'description': data_limit.description
            })
        
        return {
            'is_limited': len(violations) > 0,
            'violations': violations,
            'client_id': client_id,
            'timestamp': current_time
        }
    
    def record_request(self, client_id: str, request_size: int = 0):
        """Record a request for rate limiting"""
        current_time = time.time()
        
        # Record request timestamp
        self.client_requests[client_id].append(current_time)
        
        # Record data transfer
        self.client_data_transfer[client_id] += request_size
        
        # Clean up old data
        self._cleanup_old_requests(client_id, current_time)
    
    def _cleanup_old_requests(self, client_id: str, current_time: float):
        """Remove old requests outside the time windows"""
        # Keep only requests within the longest window (1 day)
        max_window = max(limit.window_seconds for limit in self.rate_limits.values())
        cutoff_time = current_time - max_window
        
        # Clean up request timestamps
        while (self.client_requests[client_id] and 
               self.client_requests[client_id][0] < cutoff_time):
            self.client_requests[client_id].popleft()
        
        # Reset data transfer if outside window
        if (self.client_data_transfer[client_id] > 0 and 
            current_time - self._get_last_reset_time(client_id) > 3600):  # 1 hour
            self.client_data_transfer[client_id] = 0
    
    def _get_last_reset_time(self, client_id: str) -> float:
        """Get the last reset time for data transfer (simplified)"""
        # In a real implementation, you'd store this in a database
        return time.time() - 1800  # Assume 30 minutes ago
    
    def get_client_stats(self, client_id: str) -> Dict[str, Any]:
        """Get statistics for a client"""
        current_time = time.time()
        self._cleanup_old_requests(client_id, current_time)
        
        return {
            'client_id': client_id,
            'requests_per_minute': len([t for t in self.client_requests[client_id] 
                                      if current_time - t < 60]),
            'requests_per_hour': len([t for t in self.client_requests[client_id] 
                                    if current_time - t < 3600]),
            'requests_per_day': len(self.client_requests[client_id]),
            'data_transfer_mb': self.client_data_transfer[client_id] / (1024 * 1024),
            'timestamp': current_time
        }

class APIKeyManager:
    """Manages API keys and authentication"""
    
    def __init__(self):
        # In production, store this in a secure database
        self.api_keys: Dict[str, Dict[str, Any]] = {
            'demo_key_123': {
                'name': 'Demo API Key',
                'permissions': ['read'],
                'rate_limits': {
                    'requests_per_minute': 30,
                    'requests_per_hour': 500,
                    'requests_per_day': 5000
                },
                'created_at': datetime.now().isoformat(),
                'last_used': None,
                'is_active': True
            },
            'admin_key_456': {
                'name': 'Admin API Key',
                'permissions': ['read', 'write', 'admin'],
                'rate_limits': {
                    'requests_per_minute': 100,
                    'requests_per_hour': 2000,
                    'requests_per_day': 20000
                },
                'created_at': datetime.now().isoformat(),
                'last_used': None,
                'is_active': True
            }
        }
    
    def validate_api_key(self, api_key: str) -> Optional[Dict[str, Any]]:
        """Validate an API key"""
        if api_key in self.api_keys and self.api_keys[api_key]['is_active']:
            # Update last used timestamp
            self.api_keys[api_key]['last_used'] = datetime.now().isoformat()
            return self.api_keys[api_key]
        return None
    
    def create_api_key(self, name: str, permissions: List[str], 
                      rate_limits: Dict[str, int]) -> str:
        """Create a new API key"""
        api_key = hashlib.sha256(f"{name}{time.time()}".encode()).hexdigest()[:16]
        
        self.api_keys[api_key] = {
            'name': name,
            'permissions': permissions,
            'rate_limits': rate_limits,
            'created_at': datetime.now().isoformat(),
            'last_used': None,
            'is_active': True
        }
        
        return api_key
    
    def revoke_api_key(self, api_key: str) -> bool:
        """Revoke an API key"""
        if api_key in self.api_keys:
            self.api_keys[api_key]['is_active'] = False
            return True
        return False
    
    def list_api_keys(self) -> List[Dict[str, Any]]:
        """List all API keys (without the actual keys)"""
        return [
            {
                'name': key_data['name'],
                'permissions': key_data['permissions'],
                'rate_limits': key_data['rate_limits'],
                'created_at': key_data['created_at'],
                'last_used': key_data['last_used'],
                'is_active': key_data['is_active']
            }
            for key, key_data in self.api_keys.items()
        ]

class SecurityManager:
    """Main security manager for the Climaris platform"""
    
    def __init__(self):
        self.rate_limiter = RateLimiter()
        self.api_key_manager = APIKeyManager()
        self.blocked_ips: Dict[str, datetime] = {}
        self.suspicious_activity: Dict[str, List[Dict]] = defaultdict(list)
    
    def check_request_security(self, request) -> Dict[str, Any]:
        """Check if a request is allowed"""
        client_id = self.rate_limiter.get_client_id(request)
        
        # Check if IP is blocked
        if self._is_ip_blocked(client_id):
            return {
                'allowed': False,
                'reason': 'IP address is blocked',
                'client_id': client_id
            }
        
        # Check rate limits
        request_size = getattr(request, 'content_length', 0) or 0
        rate_limit_result = self.rate_limiter.is_rate_limited(client_id, request_size)
        
        if rate_limit_result['is_limited']:
            # Record suspicious activity
            self._record_suspicious_activity(client_id, 'rate_limit_exceeded', rate_limit_result)
            return {
                'allowed': False,
                'reason': 'Rate limit exceeded',
                'rate_limit_result': rate_limit_result,
                'client_id': client_id
            }
        
        # Record the request
        self.rate_limiter.record_request(client_id, request_size)
        
        return {
            'allowed': True,
            'client_id': client_id,
            'rate_limit_result': rate_limit_result
        }
    
    def _is_ip_blocked(self, client_id: str) -> bool:
        """Check if an IP is blocked"""
        if client_id.startswith('ip:'):
            ip = client_id[3:]  # Remove 'ip:' prefix
            if ip in self.blocked_ips:
                # Check if block has expired (24 hours)
                if datetime.now() - self.blocked_ips[ip] < timedelta(hours=24):
                    return True
                else:
                    # Remove expired block
                    del self.blocked_ips[ip]
        return False
    
    def _record_suspicious_activity(self, client_id: str, activity_type: str, details: Dict):
        """Record suspicious activity"""
        self.suspicious_activity[client_id].append({
            'timestamp': datetime.now().isoformat(),
            'activity_type': activity_type,
            'details': details
        })
        
        # Keep only last 100 activities per client
        if len(self.suspicious_activity[client_id]) > 100:
            self.suspicious_activity[client_id] = self.suspicious_activity[client_id][-100:]
    
    def block_ip(self, ip: str, reason: str = "Manual block"):
        """Block an IP address"""
        self.blocked_ips[ip] = datetime.now()
        logger.warning(f"Blocked IP {ip}: {reason}")
    
    def unblock_ip(self, ip: str):
        """Unblock an IP address"""
        if ip in self.blocked_ips:
            del self.blocked_ips[ip]
            logger.info(f"Unblocked IP {ip}")
    
    def get_security_stats(self) -> Dict[str, Any]:
        """Get security statistics"""
        return {
            'blocked_ips': len(self.blocked_ips),
            'suspicious_activities': sum(len(activities) for activities in self.suspicious_activity.values()),
            'active_clients': len(self.rate_limiter.client_requests),
            'api_keys': len(self.api_key_manager.api_keys),
            'timestamp': datetime.now().isoformat()
        }
    
    def get_client_security_info(self, client_id: str) -> Dict[str, Any]:
        """Get security information for a specific client"""
        return {
            'client_id': client_id,
            'is_blocked': self._is_ip_blocked(client_id),
            'rate_limit_stats': self.rate_limiter.get_client_stats(client_id),
            'suspicious_activities': self.suspicious_activity.get(client_id, [])[-10:],  # Last 10
            'timestamp': datetime.now().isoformat()
        }
