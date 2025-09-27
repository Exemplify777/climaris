"""
Multi-tenant Architecture for Climaris

This module provides multi-tenant capabilities including organization management,
tenant isolation, and tenant-specific data access for enterprise deployments.
"""

import logging
import hashlib
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Set
from dataclasses import dataclass
from enum import Enum
import json

logger = logging.getLogger(__name__)

class TenantStatus(Enum):
    """Tenant status enumeration"""
    ACTIVE = "active"
    SUSPENDED = "suspended"
    PENDING = "pending"
    INACTIVE = "inactive"

class TenantTier(Enum):
    """Tenant subscription tier"""
    FREE = "free"
    BASIC = "basic"
    PROFESSIONAL = "professional"
    ENTERPRISE = "enterprise"

@dataclass
class TenantLimits:
    """Tenant resource limits"""
    max_stations: int = 10
    max_data_points: int = 100000
    max_api_calls_per_hour: int = 1000
    max_storage_mb: int = 1000
    max_users: int = 5
    max_analytics_queries: int = 100
    max_export_requests: int = 50

@dataclass
class Tenant:
    """Tenant organization data structure"""
    tenant_id: str
    name: str
    domain: str
    status: TenantStatus
    tier: TenantTier
    limits: TenantLimits
    created_at: datetime
    updated_at: datetime
    settings: Dict[str, Any]
    api_keys: List[str]
    admin_users: List[str]
    data_retention_days: int = 365

class TenantManager:
    """Manages multi-tenant operations for Climaris"""
    
    def __init__(self, db_manager=None):
        self.db_manager = db_manager
        self.tenants: Dict[str, Tenant] = {}
        self.tenant_data_cache: Dict[str, Dict[str, Any]] = {}
        self.tenant_usage: Dict[str, Dict[str, int]] = {}
        
        # Initialize with default tenant
        self._create_default_tenant()
    
    def _create_default_tenant(self):
        """Create a default tenant for single-tenant deployments"""
        default_tenant = Tenant(
            tenant_id="default",
            name="Default Organization",
            domain="localhost",
            status=TenantStatus.ACTIVE,
            tier=TenantTier.ENTERPRISE,
            limits=TenantLimits(
                max_stations=1000,
                max_data_points=10000000,
                max_api_calls_per_hour=100000,
                max_storage_mb=100000,
                max_users=1000,
                max_analytics_queries=10000,
                max_export_requests=1000
            ),
            created_at=datetime.now(),
            updated_at=datetime.now(),
            settings={
                "timezone": "UTC",
                "date_format": "YYYY-MM-DD",
                "temperature_unit": "C",
                "precipitation_unit": "mm",
                "wind_speed_unit": "km/h"
            },
            api_keys=[],
            admin_users=["admin"],
            data_retention_days=3650
        )
        self.tenants["default"] = default_tenant
        self.tenant_usage["default"] = {
            "stations": 0,
            "data_points": 0,
            "api_calls": 0,
            "storage_mb": 0,
            "users": 1,
            "analytics_queries": 0,
            "export_requests": 0
        }
    
    def create_tenant(self, name: str, domain: str, tier: TenantTier = TenantTier.BASIC,
                     admin_user: str = None, settings: Dict[str, Any] = None) -> str:
        """Create a new tenant organization"""
        try:
            # Generate unique tenant ID
            tenant_id = str(uuid.uuid4())[:8]
            
            # Set limits based on tier
            limits = self._get_limits_for_tier(tier)
            
            # Create tenant
            tenant = Tenant(
                tenant_id=tenant_id,
                name=name,
                domain=domain,
                status=TenantStatus.PENDING,
                tier=tier,
                limits=limits,
                created_at=datetime.now(),
                updated_at=datetime.now(),
                settings=settings or self._get_default_settings(),
                api_keys=[],
                admin_users=[admin_user] if admin_user else [],
                data_retention_days=365 if tier == TenantTier.FREE else 1095
            )
            
            # Store tenant
            self.tenants[tenant_id] = tenant
            self.tenant_usage[tenant_id] = {
                "stations": 0,
                "data_points": 0,
                "api_calls": 0,
                "storage_mb": 0,
                "users": 1 if admin_user else 0,
                "analytics_queries": 0,
                "export_requests": 0
            }
            
            # Create tenant-specific database schema
            self._create_tenant_schema(tenant_id)
            
            logger.info(f"Created tenant {tenant_id} for organization {name}")
            return tenant_id
            
        except Exception as e:
            logger.error(f"Error creating tenant: {e}")
            raise
    
    def _get_limits_for_tier(self, tier: TenantTier) -> TenantLimits:
        """Get resource limits based on subscription tier"""
        limits_map = {
            TenantTier.FREE: TenantLimits(
                max_stations=5,
                max_data_points=10000,
                max_api_calls_per_hour=100,
                max_storage_mb=100,
                max_users=2,
                max_analytics_queries=10,
                max_export_requests=5
            ),
            TenantTier.BASIC: TenantLimits(
                max_stations=25,
                max_data_points=100000,
                max_api_calls_per_hour=1000,
                max_storage_mb=1000,
                max_users=10,
                max_analytics_queries=100,
                max_export_requests=50
            ),
            TenantTier.PROFESSIONAL: TenantLimits(
                max_stations=100,
                max_data_points=1000000,
                max_api_calls_per_hour=10000,
                max_storage_mb=10000,
                max_users=50,
                max_analytics_queries=1000,
                max_export_requests=500
            ),
            TenantTier.ENTERPRISE: TenantLimits(
                max_stations=1000,
                max_data_points=10000000,
                max_api_calls_per_hour=100000,
                max_storage_mb=100000,
                max_users=1000,
                max_analytics_queries=10000,
                max_export_requests=1000
            )
        }
        return limits_map.get(tier, limits_map[TenantTier.BASIC])
    
    def _get_default_settings(self) -> Dict[str, Any]:
        """Get default tenant settings"""
        return {
            "timezone": "UTC",
            "date_format": "YYYY-MM-DD",
            "temperature_unit": "C",
            "precipitation_unit": "mm",
            "wind_speed_unit": "km/h",
            "notifications": {
                "email_alerts": True,
                "webhook_alerts": False,
                "dashboard_alerts": True
            },
            "data_retention": {
                "raw_data_days": 90,
                "processed_data_days": 365,
                "analytics_data_days": 1095
            }
        }
    
    def _create_tenant_schema(self, tenant_id: str):
        """Create tenant-specific database schema"""
        try:
            if self.db_manager:
                # Create tenant-specific tables
                schema_queries = [
                    f"""
                    CREATE TABLE IF NOT EXISTS {tenant_id}_weather_stations (
                        station_id VARCHAR(50) PRIMARY KEY,
                        tenant_id VARCHAR(50) NOT NULL,
                        station_name VARCHAR(255) NOT NULL,
                        latitude DECIMAL(10, 8) NOT NULL,
                        longitude DECIMAL(11, 8) NOT NULL,
                        elevation DECIMAL(8, 2),
                        country VARCHAR(100),
                        climate_zone VARCHAR(50),
                        station_type VARCHAR(50),
                        status VARCHAR(20) DEFAULT 'active',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                    """,
                    f"""
                    CREATE TABLE IF NOT EXISTS {tenant_id}_climate_measurements (
                        id SERIAL PRIMARY KEY,
                        tenant_id VARCHAR(50) NOT NULL,
                        station_id VARCHAR(50) NOT NULL,
                        measurement_type VARCHAR(50) NOT NULL,
                        value DECIMAL(10, 4) NOT NULL,
                        unit VARCHAR(20) NOT NULL,
                        latitude DECIMAL(10, 8),
                        longitude DECIMAL(11, 8),
                        timestamp TIMESTAMP NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        INDEX idx_tenant_station (tenant_id, station_id),
                        INDEX idx_tenant_timestamp (tenant_id, timestamp),
                        INDEX idx_tenant_type (tenant_id, measurement_type)
                    )
                    """,
                    f"""
                    CREATE TABLE IF NOT EXISTS {tenant_id}_climate_risk_indicators (
                        id SERIAL PRIMARY KEY,
                        tenant_id VARCHAR(50) NOT NULL,
                        station_id VARCHAR(50) NOT NULL,
                        indicator_type VARCHAR(100) NOT NULL,
                        value DECIMAL(10, 4) NOT NULL,
                        risk_level VARCHAR(20) NOT NULL,
                        confidence_score DECIMAL(3, 2),
                        latitude DECIMAL(10, 8),
                        longitude DECIMAL(11, 8),
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        INDEX idx_tenant_station (tenant_id, station_id),
                        INDEX idx_tenant_risk (tenant_id, risk_level)
                    )
                    """
                ]
                
                for query in schema_queries:
                    self.db_manager.execute_query(query)
                
                logger.info(f"Created database schema for tenant {tenant_id}")
                
        except Exception as e:
            logger.error(f"Error creating tenant schema: {e}")
    
    def get_tenant(self, tenant_id: str) -> Optional[Tenant]:
        """Get tenant by ID"""
        return self.tenants.get(tenant_id)
    
    def get_tenant_by_domain(self, domain: str) -> Optional[Tenant]:
        """Get tenant by domain"""
        for tenant in self.tenants.values():
            if tenant.domain == domain:
                return tenant
        return None
    
    def update_tenant(self, tenant_id: str, updates: Dict[str, Any]) -> bool:
        """Update tenant information"""
        try:
            if tenant_id not in self.tenants:
                return False
            
            tenant = self.tenants[tenant_id]
            
            # Update allowed fields
            if 'name' in updates:
                tenant.name = updates['name']
            if 'domain' in updates:
                tenant.domain = updates['domain']
            if 'status' in updates:
                tenant.status = TenantStatus(updates['status'])
            if 'tier' in updates:
                tenant.tier = TenantTier(updates['tier'])
                tenant.limits = self._get_limits_for_tier(tenant.tier)
            if 'settings' in updates:
                tenant.settings.update(updates['settings'])
            if 'data_retention_days' in updates:
                tenant.data_retention_days = updates['data_retention_days']
            
            tenant.updated_at = datetime.now()
            
            logger.info(f"Updated tenant {tenant_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating tenant: {e}")
            return False
    
    def delete_tenant(self, tenant_id: str) -> bool:
        """Delete a tenant and all associated data"""
        try:
            if tenant_id == "default":
                logger.warning("Cannot delete default tenant")
                return False
            
            if tenant_id not in self.tenants:
                return False
            
            # Mark tenant as inactive instead of deleting
            tenant = self.tenants[tenant_id]
            tenant.status = TenantStatus.INACTIVE
            tenant.updated_at = datetime.now()
            
            # Clean up tenant data after retention period
            self._schedule_tenant_cleanup(tenant_id)
            
            logger.info(f"Marked tenant {tenant_id} as inactive")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting tenant: {e}")
            return False
    
    def _schedule_tenant_cleanup(self, tenant_id: str):
        """Schedule cleanup of tenant data after retention period"""
        # In a real implementation, this would be handled by a background job
        logger.info(f"Scheduled cleanup for tenant {tenant_id}")
    
    def check_tenant_limits(self, tenant_id: str, resource_type: str, 
                           requested_amount: int = 1) -> Dict[str, Any]:
        """Check if tenant is within resource limits"""
        try:
            if tenant_id not in self.tenants:
                return {'allowed': False, 'reason': 'Tenant not found'}
            
            tenant = self.tenants[tenant_id]
            usage = self.tenant_usage.get(tenant_id, {})
            
            # Map resource types to limits
            limit_mapping = {
                'stations': ('max_stations', 'stations'),
                'data_points': ('max_data_points', 'data_points'),
                'api_calls': ('max_api_calls_per_hour', 'api_calls'),
                'storage': ('max_storage_mb', 'storage_mb'),
                'users': ('max_users', 'users'),
                'analytics_queries': ('max_analytics_queries', 'analytics_queries'),
                'export_requests': ('max_export_requests', 'export_requests')
            }
            
            if resource_type not in limit_mapping:
                return {'allowed': False, 'reason': 'Unknown resource type'}
            
            limit_attr, usage_attr = limit_mapping[resource_type]
            limit_value = getattr(tenant.limits, limit_attr)
            current_usage = usage.get(usage_attr, 0)
            
            if current_usage + requested_amount > limit_value:
                return {
                    'allowed': False,
                    'reason': f'Resource limit exceeded for {resource_type}',
                    'current_usage': current_usage,
                    'limit': limit_value,
                    'requested': requested_amount
                }
            
            return {
                'allowed': True,
                'current_usage': current_usage,
                'limit': limit_value,
                'remaining': limit_value - current_usage
            }
            
        except Exception as e:
            logger.error(f"Error checking tenant limits: {e}")
            return {'allowed': False, 'reason': 'Error checking limits'}
    
    def record_tenant_usage(self, tenant_id: str, resource_type: str, amount: int = 1):
        """Record resource usage for a tenant"""
        try:
            if tenant_id not in self.tenant_usage:
                self.tenant_usage[tenant_id] = {
                    "stations": 0,
                    "data_points": 0,
                    "api_calls": 0,
                    "storage_mb": 0,
                    "users": 0,
                    "analytics_queries": 0,
                    "export_requests": 0
                }
            
            usage_mapping = {
                'stations': 'stations',
                'data_points': 'data_points',
                'api_calls': 'api_calls',
                'storage': 'storage_mb',
                'users': 'users',
                'analytics_queries': 'analytics_queries',
                'export_requests': 'export_requests'
            }
            
            if resource_type in usage_mapping:
                self.tenant_usage[tenant_id][usage_mapping[resource_type]] += amount
                
        except Exception as e:
            logger.error(f"Error recording tenant usage: {e}")
    
    def get_tenant_usage(self, tenant_id: str) -> Dict[str, Any]:
        """Get current usage statistics for a tenant"""
        if tenant_id not in self.tenants:
            return {'error': 'Tenant not found'}
        
        tenant = self.tenants[tenant_id]
        usage = self.tenant_usage.get(tenant_id, {})
        
        return {
            'tenant_id': tenant_id,
            'tenant_name': tenant.name,
            'tier': tenant.tier.value,
            'usage': usage,
            'limits': {
                'max_stations': tenant.limits.max_stations,
                'max_data_points': tenant.limits.max_data_points,
                'max_api_calls_per_hour': tenant.limits.max_api_calls_per_hour,
                'max_storage_mb': tenant.limits.max_storage_mb,
                'max_users': tenant.limits.max_users,
                'max_analytics_queries': tenant.limits.max_analytics_queries,
                'max_export_requests': tenant.limits.max_export_requests
            },
            'utilization': {
                'stations': (usage.get('stations', 0) / tenant.limits.max_stations) * 100,
                'data_points': (usage.get('data_points', 0) / tenant.limits.max_data_points) * 100,
                'api_calls': (usage.get('api_calls', 0) / tenant.limits.max_api_calls_per_hour) * 100,
                'storage': (usage.get('storage_mb', 0) / tenant.limits.max_storage_mb) * 100,
                'users': (usage.get('users', 0) / tenant.limits.max_users) * 100,
                'analytics_queries': (usage.get('analytics_queries', 0) / tenant.limits.max_analytics_queries) * 100,
                'export_requests': (usage.get('export_requests', 0) / tenant.limits.max_export_requests) * 100
            }
        }
    
    def list_tenants(self, status: Optional[TenantStatus] = None) -> List[Dict[str, Any]]:
        """List all tenants with optional status filter"""
        tenants = []
        
        for tenant in self.tenants.values():
            if status is None or tenant.status == status:
                tenants.append({
                    'tenant_id': tenant.tenant_id,
                    'name': tenant.name,
                    'domain': tenant.domain,
                    'status': tenant.status.value,
                    'tier': tenant.tier.value,
                    'created_at': tenant.created_at.isoformat(),
                    'updated_at': tenant.updated_at.isoformat(),
                    'admin_users': tenant.admin_users
                })
        
        return tenants
    
    def generate_tenant_api_key(self, tenant_id: str, key_name: str) -> str:
        """Generate a new API key for a tenant"""
        try:
            if tenant_id not in self.tenants:
                raise ValueError("Tenant not found")
            
            # Generate API key
            api_key = f"climaris_{tenant_id}_{hashlib.sha256(f'{key_name}{datetime.now()}'.encode()).hexdigest()[:16]}"
            
            # Add to tenant
            tenant = self.tenants[tenant_id]
            tenant.api_keys.append(api_key)
            tenant.updated_at = datetime.now()
            
            logger.info(f"Generated API key for tenant {tenant_id}")
            return api_key
            
        except Exception as e:
            logger.error(f"Error generating API key: {e}")
            raise
    
    def revoke_tenant_api_key(self, tenant_id: str, api_key: str) -> bool:
        """Revoke an API key for a tenant"""
        try:
            if tenant_id not in self.tenants:
                return False
            
            tenant = self.tenants[tenant_id]
            if api_key in tenant.api_keys:
                tenant.api_keys.remove(api_key)
                tenant.updated_at = datetime.now()
                logger.info(f"Revoked API key for tenant {tenant_id}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error revoking API key: {e}")
            return False
    
    def get_tenant_by_api_key(self, api_key: str) -> Optional[Tenant]:
        """Get tenant by API key"""
        for tenant in self.tenants.values():
            if api_key in tenant.api_keys:
                return tenant
        return None
