"""
Authentication and Security Module for Climaris

This module provides authentication, authorization, and security features
for the Climaris platform.
"""

import logging
import jwt
import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from functools import wraps
from flask import request, jsonify, current_app
import bcrypt

logger = logging.getLogger(__name__)

class AuthManager:
    """Manager for authentication and authorization"""
    
    def __init__(self, secret_key: str = None):
        """
        Initialize authentication manager
        
        Args:
            secret_key: Secret key for JWT tokens
        """
        self.secret_key = secret_key or secrets.token_urlsafe(32)
        self.token_expiry = timedelta(hours=24)
        self.refresh_token_expiry = timedelta(days=30)
        
        # In-memory user store (replace with database in production)
        self.users = {
            'admin': {
                'username': 'admin',
                'password_hash': self._hash_password('admin123'),
                'email': 'admin@climaris.com',
                'role': 'admin',
                'permissions': ['read', 'write', 'admin', 'delete'],
                'created_at': datetime.now(),
                'last_login': None,
                'is_active': True
            },
            'analyst': {
                'username': 'analyst',
                'password_hash': self._hash_password('analyst123'),
                'email': 'analyst@climaris.com',
                'role': 'analyst',
                'permissions': ['read', 'write'],
                'created_at': datetime.now(),
                'last_login': None,
                'is_active': True
            },
            'viewer': {
                'username': 'viewer',
                'password_hash': self._hash_password('viewer123'),
                'email': 'viewer@climaris.com',
                'role': 'viewer',
                'permissions': ['read'],
                'created_at': datetime.now(),
                'last_login': None,
                'is_active': True
            }
        }
        
        logger.info("AuthManager initialized")
    
    def _hash_password(self, password: str) -> str:
        """Hash a password using bcrypt"""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    def _verify_password(self, password: str, password_hash: str) -> bool:
        """Verify a password against its hash"""
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """
        Authenticate a user with username and password
        
        Args:
            username: Username
            password: Password
            
        Returns:
            User dictionary if authentication successful, None otherwise
        """
        if username not in self.users:
            logger.warning(f"Authentication failed: user '{username}' not found")
            return None
        
        user = self.users[username]
        
        if not user['is_active']:
            logger.warning(f"Authentication failed: user '{username}' is inactive")
            return None
        
        if not self._verify_password(password, user['password_hash']):
            logger.warning(f"Authentication failed: invalid password for user '{username}'")
            return None
        
        # Update last login
        user['last_login'] = datetime.now()
        
        logger.info(f"User '{username}' authenticated successfully")
        return {
            'username': user['username'],
            'email': user['email'],
            'role': user['role'],
            'permissions': user['permissions'],
            'last_login': user['last_login']
        }
    
    def generate_tokens(self, user: Dict[str, Any]) -> Dict[str, str]:
        """
        Generate access and refresh tokens for a user
        
        Args:
            user: User dictionary
            
        Returns:
            Dictionary containing access and refresh tokens
        """
        now = datetime.utcnow()
        
        # Access token payload
        access_payload = {
            'username': user['username'],
            'role': user['role'],
            'permissions': user['permissions'],
            'type': 'access',
            'iat': now,
            'exp': now + self.token_expiry
        }
        
        # Refresh token payload
        refresh_payload = {
            'username': user['username'],
            'type': 'refresh',
            'iat': now,
            'exp': now + self.refresh_token_expiry
        }
        
        access_token = jwt.encode(access_payload, self.secret_key, algorithm='HS256')
        refresh_token = jwt.encode(refresh_payload, self.secret_key, algorithm='HS256')
        
        return {
            'access_token': access_token,
            'refresh_token': refresh_token,
            'token_type': 'Bearer',
            'expires_in': int(self.token_expiry.total_seconds())
        }
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Verify and decode a JWT token
        
        Args:
            token: JWT token
            
        Returns:
            Token payload if valid, None otherwise
        """
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=['HS256'])
            
            if payload.get('type') != 'access':
                logger.warning("Invalid token type")
                return None
            
            return payload
            
        except jwt.ExpiredSignatureError:
            logger.warning("Token has expired")
            return None
        except jwt.InvalidTokenError:
            logger.warning("Invalid token")
            return None
    
    def refresh_access_token(self, refresh_token: str) -> Optional[Dict[str, str]]:
        """
        Generate a new access token using a refresh token
        
        Args:
            refresh_token: Refresh token
            
        Returns:
            New access token if refresh token is valid, None otherwise
        """
        try:
            payload = jwt.decode(refresh_token, self.secret_key, algorithms=['HS256'])
            
            if payload.get('type') != 'refresh':
                logger.warning("Invalid refresh token type")
                return None
            
            username = payload['username']
            if username not in self.users:
                logger.warning(f"User '{username}' not found for token refresh")
                return None
            
            user = self.users[username]
            if not user['is_active']:
                logger.warning(f"User '{username}' is inactive")
                return None
            
            # Generate new access token
            user_data = {
                'username': user['username'],
                'role': user['role'],
                'permissions': user['permissions']
            }
            
            return self.generate_tokens(user_data)
            
        except jwt.ExpiredSignatureError:
            logger.warning("Refresh token has expired")
            return None
        except jwt.InvalidTokenError:
            logger.warning("Invalid refresh token")
            return None
    
    def check_permission(self, user_permissions: List[str], required_permission: str) -> bool:
        """
        Check if user has required permission
        
        Args:
            user_permissions: List of user permissions
            required_permission: Required permission
            
        Returns:
            True if user has permission, False otherwise
        """
        return required_permission in user_permissions or 'admin' in user_permissions
    
    def create_user(self, username: str, password: str, email: str, 
                   role: str = 'viewer', permissions: List[str] = None) -> bool:
        """
        Create a new user
        
        Args:
            username: Username
            password: Password
            email: Email address
            role: User role
            permissions: List of permissions
            
        Returns:
            True if user created successfully, False otherwise
        """
        if username in self.users:
            logger.warning(f"User '{username}' already exists")
            return False
        
        if permissions is None:
            permissions = ['read'] if role == 'viewer' else ['read', 'write']
        
        self.users[username] = {
            'username': username,
            'password_hash': self._hash_password(password),
            'email': email,
            'role': role,
            'permissions': permissions,
            'created_at': datetime.now(),
            'last_login': None,
            'is_active': True
        }
        
        logger.info(f"User '{username}' created successfully")
        return True
    
    def update_user(self, username: str, **kwargs) -> bool:
        """
        Update user information
        
        Args:
            username: Username
            **kwargs: Fields to update
            
        Returns:
            True if user updated successfully, False otherwise
        """
        if username not in self.users:
            logger.warning(f"User '{username}' not found")
            return False
        
        user = self.users[username]
        
        # Update allowed fields
        allowed_fields = ['email', 'role', 'permissions', 'is_active']
        for field, value in kwargs.items():
            if field in allowed_fields:
                user[field] = value
            elif field == 'password':
                user['password_hash'] = self._hash_password(value)
        
        logger.info(f"User '{username}' updated successfully")
        return True
    
    def delete_user(self, username: str) -> bool:
        """
        Delete a user
        
        Args:
            username: Username
            
        Returns:
            True if user deleted successfully, False otherwise
        """
        if username not in self.users:
            logger.warning(f"User '{username}' not found")
            return False
        
        del self.users[username]
        logger.info(f"User '{username}' deleted successfully")
        return True
    
    def get_user(self, username: str) -> Optional[Dict[str, Any]]:
        """
        Get user information
        
        Args:
            username: Username
            
        Returns:
            User dictionary if found, None otherwise
        """
        if username not in self.users:
            return None
        
        user = self.users[username].copy()
        del user['password_hash']  # Don't return password hash
        return user
    
    def list_users(self) -> List[Dict[str, Any]]:
        """
        List all users
        
        Returns:
            List of user dictionaries
        """
        users = []
        for username, user in self.users.items():
            user_info = user.copy()
            del user_info['password_hash']  # Don't return password hashes
            users.append(user_info)
        
        return users

def require_auth(f):
    """Decorator to require authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = None
        
        # Get token from Authorization header
        auth_header = request.headers.get('Authorization')
        if auth_header and auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
        
        if not token:
            return jsonify({'error': 'Authentication required'}), 401
        
        # Verify token
        auth_manager = current_app.auth_manager
        payload = auth_manager.verify_token(token)
        
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        # Add user info to request context
        request.current_user = payload
        
        return f(*args, **kwargs)
    
    return decorated_function

def require_permission(permission: str):
    """Decorator to require specific permission"""
    def decorator(f):
        @wraps(f)
        @require_auth
        def decorated_function(*args, **kwargs):
            user_permissions = request.current_user.get('permissions', [])
            auth_manager = current_app.auth_manager
            
            if not auth_manager.check_permission(user_permissions, permission):
                return jsonify({'error': f'Permission required: {permission}'}), 403
            
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator

def require_role(role: str):
    """Decorator to require specific role"""
    def decorator(f):
        @wraps(f)
        @require_auth
        def decorated_function(*args, **kwargs):
            user_role = request.current_user.get('role')
            
            if user_role != role and user_role != 'admin':
                return jsonify({'error': f'Role required: {role}'}), 403
            
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator
