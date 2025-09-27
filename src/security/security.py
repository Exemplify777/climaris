"""
Security Middleware and Utilities for Climaris

This module provides security utilities, rate limiting, and security headers
for the Climaris platform.
"""

import logging
import time
import hashlib
import ipaddress
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from functools import wraps
from flask import request, jsonify, current_app, g
from collections import defaultdict, deque
import re

logger = logging.getLogger(__name__)

class RateLimiter:
    """Rate limiter for API endpoints"""
    
    def __init__(self, max_requests: int = 100, window_seconds: int = 3600):
        """
        Initialize rate limiter
        
        Args:
            max_requests: Maximum requests per window
            window_seconds: Time window in seconds
        """
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = defaultdict(lambda: deque())
        logger.info("RateLimiter initialized")
    
    def is_allowed(self, identifier: str) -> Tuple[bool, Dict[str, Any]]:
        """
        Check if request is allowed
        
        Args:
            identifier: Unique identifier (IP, user, etc.)
            
        Returns:
            Tuple of (is_allowed, rate_limit_info)
        """
        now = time.time()
        window_start = now - self.window_seconds
        
        # Clean old requests
        while self.requests[identifier] and self.requests[identifier][0] < window_start:
            self.requests[identifier].popleft()
        
        # Check if under limit
        if len(self.requests[identifier]) >= self.max_requests:
            oldest_request = self.requests[identifier][0]
            reset_time = oldest_request + self.window_seconds
            
            return False, {
                'limit': self.max_requests,
                'remaining': 0,
                'reset_time': reset_time,
                'retry_after': int(reset_time - now)
            }
        
        # Add current request
        self.requests[identifier].append(now)
        
        return True, {
            'limit': self.max_requests,
            'remaining': self.max_requests - len(self.requests[identifier]),
            'reset_time': now + self.window_seconds
        }

class SecurityHeaders:
    """Security headers manager"""
    
    @staticmethod
    def get_security_headers() -> Dict[str, str]:
        """Get security headers for responses"""
        return {
            'X-Content-Type-Options': 'nosniff',
            'X-Frame-Options': 'DENY',
            'X-XSS-Protection': '1; mode=block',
            'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
            'Content-Security-Policy': "default-src 'self'; script-src 'self' 'unsafe-inline' cdn.jsdelivr.net; style-src 'self' 'unsafe-inline' cdn.jsdelivr.net; img-src 'self' data: https:; connect-src 'self'",
            'Referrer-Policy': 'strict-origin-when-cross-origin',
            'Permissions-Policy': 'geolocation=(), microphone=(), camera=()'
        }

class InputValidator:
    """Input validation utilities"""
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def validate_username(username: str) -> bool:
        """Validate username format"""
        pattern = r'^[a-zA-Z0-9_-]{3,20}$'
        return bool(re.match(pattern, username))
    
    @staticmethod
    def validate_password_strength(password: str) -> Tuple[bool, List[str]]:
        """
        Validate password strength
        
        Returns:
            Tuple of (is_valid, issues)
        """
        issues = []
        
        if len(password) < 8:
            issues.append("Password must be at least 8 characters long")
        
        if not re.search(r'[A-Z]', password):
            issues.append("Password must contain at least one uppercase letter")
        
        if not re.search(r'[a-z]', password):
            issues.append("Password must contain at least one lowercase letter")
        
        if not re.search(r'\d', password):
            issues.append("Password must contain at least one number")
        
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            issues.append("Password must contain at least one special character")
        
        return len(issues) == 0, issues
    
    @staticmethod
    def sanitize_input(input_str: str) -> str:
        """Sanitize user input"""
        if not isinstance(input_str, str):
            return str(input_str)
        
        # Remove potentially dangerous characters
        sanitized = re.sub(r'[<>"\']', '', input_str)
        
        # Limit length
        return sanitized[:1000]
    
    @staticmethod
    def validate_coordinates(latitude: float, longitude: float) -> bool:
        """Validate geographic coordinates"""
        return -90 <= latitude <= 90 and -180 <= longitude <= 180

class IPWhitelist:
    """IP whitelist manager"""
    
    def __init__(self, allowed_ips: List[str] = None):
        """
        Initialize IP whitelist
        
        Args:
            allowed_ips: List of allowed IP addresses or CIDR blocks
        """
        self.allowed_ips = allowed_ips or []
        self.networks = []
        
        for ip in self.allowed_ips:
            try:
                self.networks.append(ipaddress.ip_network(ip, strict=False))
            except ValueError:
                logger.warning(f"Invalid IP address or CIDR block: {ip}")
        
        logger.info(f"IP whitelist initialized with {len(self.networks)} networks")
    
    def is_allowed(self, ip: str) -> bool:
        """
        Check if IP is allowed
        
        Args:
            ip: IP address to check
            
        Returns:
            True if IP is allowed, False otherwise
        """
        if not self.networks:
            return True  # No restrictions if no networks defined
        
        try:
            ip_obj = ipaddress.ip_address(ip)
            return any(ip_obj in network for network in self.networks)
        except ValueError:
            logger.warning(f"Invalid IP address: {ip}")
            return False

class SecurityAudit:
    """Security audit logger"""
    
    def __init__(self):
        """Initialize security audit"""
        self.audit_log = []
        logger.info("SecurityAudit initialized")
    
    def log_security_event(self, event_type: str, details: Dict[str, Any], 
                          severity: str = 'medium') -> None:
        """
        Log a security event
        
        Args:
            event_type: Type of security event
            details: Event details
            severity: Event severity (low, medium, high, critical)
        """
        event = {
            'timestamp': datetime.now().isoformat(),
            'event_type': event_type,
            'severity': severity,
            'ip_address': request.remote_addr if request else 'unknown',
            'user_agent': request.headers.get('User-Agent', 'unknown') if request else 'unknown',
            'details': details
        }
        
        self.audit_log.append(event)
        
        # Log to application logger
        log_message = f"Security event: {event_type} - {details}"
        if severity == 'critical':
            logger.critical(log_message)
        elif severity == 'high':
            logger.error(log_message)
        elif severity == 'medium':
            logger.warning(log_message)
        else:
            logger.info(log_message)
    
    def get_audit_log(self, hours: int = 24) -> List[Dict[str, Any]]:
        """
        Get audit log for specified time period
        
        Args:
            hours: Number of hours to look back
            
        Returns:
            List of audit events
        """
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        return [
            event for event in self.audit_log
            if datetime.fromisoformat(event['timestamp']) > cutoff_time
        ]

# Global instances
rate_limiter = RateLimiter()
security_audit = SecurityAudit()
ip_whitelist = IPWhitelist()

def rate_limit(max_requests: int = 100, window_seconds: int = 3600, 
               per: str = 'ip'):
    """
    Rate limiting decorator
    
    Args:
        max_requests: Maximum requests per window
        window_seconds: Time window in seconds
        per: Rate limit per 'ip' or 'user'
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Get identifier
            if per == 'user' and hasattr(g, 'current_user'):
                identifier = g.current_user.get('username', request.remote_addr)
            else:
                identifier = request.remote_addr
            
            # Check rate limit
            limiter = RateLimiter(max_requests, window_seconds)
            is_allowed, rate_info = limiter.is_allowed(identifier)
            
            if not is_allowed:
                security_audit.log_security_event(
                    'rate_limit_exceeded',
                    {'identifier': identifier, 'rate_info': rate_info},
                    'medium'
                )
                
                return jsonify({
                    'error': 'Rate limit exceeded',
                    'rate_limit': rate_info
                }), 429
            
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator

def validate_input(required_fields: List[str] = None, 
                  optional_fields: List[str] = None):
    """
    Input validation decorator
    
    Args:
        required_fields: List of required fields
        optional_fields: List of optional fields
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            data = request.get_json() or {}
            
            # Check required fields
            if required_fields:
                missing_fields = [field for field in required_fields if field not in data]
                if missing_fields:
                    return jsonify({
                        'error': 'Missing required fields',
                        'missing_fields': missing_fields
                    }), 400
            
            # Validate field types and values
            for field, value in data.items():
                if field in (required_fields or []) + (optional_fields or []):
                    # Sanitize input
                    if isinstance(value, str):
                        data[field] = InputValidator.sanitize_input(value)
                    
                    # Validate specific fields
                    if field == 'email' and not InputValidator.validate_email(value):
                        return jsonify({
                            'error': 'Invalid email format',
                            'field': field
                        }), 400
                    
                    if field == 'username' and not InputValidator.validate_username(value):
                        return jsonify({
                            'error': 'Invalid username format',
                            'field': field
                        }), 400
            
            # Add validated data to request context
            request.validated_data = data
            
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator

def check_ip_whitelist():
    """Check if request IP is whitelisted"""
    if not ip_whitelist.is_allowed(request.remote_addr):
        security_audit.log_security_event(
            'ip_not_whitelisted',
            {'ip_address': request.remote_addr},
            'high'
        )
        
        return jsonify({
            'error': 'Access denied',
            'message': 'Your IP address is not authorized'
        }), 403
    
    return None

def add_security_headers(response):
    """Add security headers to response"""
    headers = SecurityHeaders.get_security_headers()
    
    for header, value in headers.items():
        response.headers[header] = value
    
    return response

def log_security_event(event_type: str, details: Dict[str, Any], 
                      severity: str = 'medium'):
    """Log a security event"""
    security_audit.log_security_event(event_type, details, severity)
