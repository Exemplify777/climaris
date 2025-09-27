"""
Tenant API for Climaris

This module provides REST API endpoints for multi-tenant management including
organization creation, tenant isolation, and resource management.
"""

from fastapi import APIRouter, HTTPException, Depends, Header, Request
from typing import Dict, List, Optional, Any
import logging
from datetime import datetime

from ..tenant.tenant_manager import TenantManager, TenantTier, TenantStatus
from ..data.database import DatabaseManager

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/tenants", tags=["tenants"])

# Global tenant manager
tenant_manager = None

def get_tenant_manager() -> TenantManager:
    """Get tenant manager instance"""
    global tenant_manager
    if tenant_manager is None:
        db_manager = DatabaseManager(mock_mode=True)
        tenant_manager = TenantManager(db_manager)
    return tenant_manager

def get_tenant_from_request(request: Request, tenant_mgr: TenantManager) -> str:
    """Extract tenant ID from request headers or use default"""
    # Try to get tenant from header
    tenant_id = request.headers.get('X-Tenant-ID')
    if tenant_id:
        tenant = tenant_mgr.get_tenant(tenant_id)
        if tenant and tenant.status == TenantStatus.ACTIVE:
            return tenant_id
    
    # Try to get tenant from API key
    api_key = request.headers.get('X-API-Key')
    if api_key:
        tenant = tenant_mgr.get_tenant_by_api_key(api_key)
        if tenant and tenant.status == TenantStatus.ACTIVE:
            return tenant.tenant_id
    
    # Fall back to default tenant
    return "default"

@router.get("/health")
async def tenant_health_check():
    """Health check for tenant service"""
    return {
        "status": "healthy",
        "service": "tenant_management",
        "timestamp": datetime.now().isoformat(),
        "features": [
            "multi_tenant_isolation",
            "resource_limits",
            "api_key_management",
            "usage_tracking"
        ]
    }

@router.post("/")
async def create_tenant(
    name: str,
    domain: str,
    tier: str = "basic",
    admin_user: Optional[str] = None,
    settings: Optional[Dict[str, Any]] = None,
    tenant_mgr = Depends(get_tenant_manager)
):
    """Create a new tenant organization"""
    try:
        # Validate tier
        try:
            tenant_tier = TenantTier(tier.lower())
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid tier. Must be: free, basic, professional, enterprise")
        
        # Create tenant
        tenant_id = tenant_mgr.create_tenant(
            name=name,
            domain=domain,
            tier=tenant_tier,
            admin_user=admin_user,
            settings=settings
        )
        
        return {
            "success": True,
            "tenant_id": tenant_id,
            "message": f"Tenant '{name}' created successfully"
        }
        
    except Exception as e:
        logger.error(f"Error creating tenant: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create tenant: {str(e)}")

@router.get("/")
async def list_tenants(
    status: Optional[str] = None,
    tenant_mgr = Depends(get_tenant_manager)
):
    """List all tenants"""
    try:
        status_filter = None
        if status:
            try:
                status_filter = TenantStatus(status.lower())
            except ValueError:
                raise HTTPException(status_code=400, detail="Invalid status")
        
        tenants = tenant_mgr.list_tenants(status_filter)
        
        return {
            "success": True,
            "tenants": tenants,
            "total_count": len(tenants)
        }
        
    except Exception as e:
        logger.error(f"Error listing tenants: {e}")
        raise HTTPException(status_code=500, detail="Failed to list tenants")

@router.get("/{tenant_id}")
async def get_tenant(
    tenant_id: str,
    tenant_mgr = Depends(get_tenant_manager)
):
    """Get tenant information"""
    try:
        tenant = tenant_mgr.get_tenant(tenant_id)
        if not tenant:
            raise HTTPException(status_code=404, detail="Tenant not found")
        
        return {
            "success": True,
            "tenant": {
                "tenant_id": tenant.tenant_id,
                "name": tenant.name,
                "domain": tenant.domain,
                "status": tenant.status.value,
                "tier": tenant.tier.value,
                "created_at": tenant.created_at.isoformat(),
                "updated_at": tenant.updated_at.isoformat(),
                "settings": tenant.settings,
                "admin_users": tenant.admin_users,
                "data_retention_days": tenant.data_retention_days
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting tenant: {e}")
        raise HTTPException(status_code=500, detail="Failed to get tenant")

@router.put("/{tenant_id}")
async def update_tenant(
    tenant_id: str,
    updates: Dict[str, Any],
    tenant_mgr = Depends(get_tenant_manager)
):
    """Update tenant information"""
    try:
        success = tenant_mgr.update_tenant(tenant_id, updates)
        if not success:
            raise HTTPException(status_code=404, detail="Tenant not found")
        
        return {
            "success": True,
            "message": "Tenant updated successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating tenant: {e}")
        raise HTTPException(status_code=500, detail="Failed to update tenant")

@router.delete("/{tenant_id}")
async def delete_tenant(
    tenant_id: str,
    tenant_mgr = Depends(get_tenant_manager)
):
    """Delete a tenant (mark as inactive)"""
    try:
        success = tenant_mgr.delete_tenant(tenant_id)
        if not success:
            raise HTTPException(status_code=404, detail="Tenant not found")
        
        return {
            "success": True,
            "message": "Tenant marked as inactive"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting tenant: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete tenant")

@router.get("/{tenant_id}/usage")
async def get_tenant_usage(
    tenant_id: str,
    tenant_mgr = Depends(get_tenant_manager)
):
    """Get tenant usage statistics"""
    try:
        usage = tenant_mgr.get_tenant_usage(tenant_id)
        if 'error' in usage:
            raise HTTPException(status_code=404, detail=usage['error'])
        
        return {
            "success": True,
            "usage": usage
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting tenant usage: {e}")
        raise HTTPException(status_code=500, detail="Failed to get tenant usage")

@router.post("/{tenant_id}/api-keys")
async def create_tenant_api_key(
    tenant_id: str,
    key_name: str,
    tenant_mgr = Depends(get_tenant_manager)
):
    """Create a new API key for a tenant"""
    try:
        api_key = tenant_mgr.generate_tenant_api_key(tenant_id, key_name)
        
        return {
            "success": True,
            "api_key": api_key,
            "message": "API key created successfully"
        }
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating API key: {e}")
        raise HTTPException(status_code=500, detail="Failed to create API key")

@router.delete("/{tenant_id}/api-keys/{api_key}")
async def revoke_tenant_api_key(
    tenant_id: str,
    api_key: str,
    tenant_mgr = Depends(get_tenant_manager)
):
    """Revoke an API key for a tenant"""
    try:
        success = tenant_mgr.revoke_tenant_api_key(tenant_id, api_key)
        if not success:
            raise HTTPException(status_code=404, detail="API key not found")
        
        return {
            "success": True,
            "message": "API key revoked successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error revoking API key: {e}")
        raise HTTPException(status_code=500, detail="Failed to revoke API key")

@router.get("/{tenant_id}/limits")
async def check_tenant_limits(
    tenant_id: str,
    resource_type: str,
    requested_amount: int = 1,
    tenant_mgr = Depends(get_tenant_manager)
):
    """Check tenant resource limits"""
    try:
        result = tenant_mgr.check_tenant_limits(tenant_id, resource_type, requested_amount)
        
        return {
            "success": True,
            "limit_check": result
        }
        
    except Exception as e:
        logger.error(f"Error checking tenant limits: {e}")
        raise HTTPException(status_code=500, detail="Failed to check tenant limits")

@router.post("/{tenant_id}/usage")
async def record_tenant_usage(
    tenant_id: str,
    resource_type: str,
    amount: int = 1,
    tenant_mgr = Depends(get_tenant_manager)
):
    """Record resource usage for a tenant"""
    try:
        tenant_mgr.record_tenant_usage(tenant_id, resource_type, amount)
        
        return {
            "success": True,
            "message": "Usage recorded successfully"
        }
        
    except Exception as e:
        logger.error(f"Error recording tenant usage: {e}")
        raise HTTPException(status_code=500, detail="Failed to record usage")

@router.get("/current")
async def get_current_tenant(
    request: Request,
    tenant_mgr = Depends(get_tenant_manager)
):
    """Get current tenant information from request"""
    try:
        tenant_id = get_tenant_from_request(request, tenant_mgr)
        tenant = tenant_mgr.get_tenant(tenant_id)
        
        if not tenant:
            raise HTTPException(status_code=404, detail="Tenant not found")
        
        return {
            "success": True,
            "tenant_id": tenant_id,
            "tenant": {
                "tenant_id": tenant.tenant_id,
                "name": tenant.name,
                "domain": tenant.domain,
                "status": tenant.status.value,
                "tier": tenant.tier.value,
                "settings": tenant.settings
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting current tenant: {e}")
        raise HTTPException(status_code=500, detail="Failed to get current tenant")

@router.get("/tiers")
async def get_tenant_tiers():
    """Get available tenant tiers and their limits"""
    return {
        "success": True,
        "tiers": {
            "free": {
                "name": "Free",
                "max_stations": 5,
                "max_data_points": 10000,
                "max_api_calls_per_hour": 100,
                "max_storage_mb": 100,
                "max_users": 2,
                "max_analytics_queries": 10,
                "max_export_requests": 5,
                "data_retention_days": 365
            },
            "basic": {
                "name": "Basic",
                "max_stations": 25,
                "max_data_points": 100000,
                "max_api_calls_per_hour": 1000,
                "max_storage_mb": 1000,
                "max_users": 10,
                "max_analytics_queries": 100,
                "max_export_requests": 50,
                "data_retention_days": 365
            },
            "professional": {
                "name": "Professional",
                "max_stations": 100,
                "max_data_points": 1000000,
                "max_api_calls_per_hour": 10000,
                "max_storage_mb": 10000,
                "max_users": 50,
                "max_analytics_queries": 1000,
                "max_export_requests": 500,
                "data_retention_days": 1095
            },
            "enterprise": {
                "name": "Enterprise",
                "max_stations": 1000,
                "max_data_points": 10000000,
                "max_api_calls_per_hour": 100000,
                "max_storage_mb": 100000,
                "max_users": 1000,
                "max_analytics_queries": 10000,
                "max_export_requests": 1000,
                "data_retention_days": 3650
            }
        }
    }
