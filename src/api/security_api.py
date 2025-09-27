"""
Security API for Climaris

This module provides REST API endpoints for security features including
rate limiting, API key management, and access control.
"""

from fastapi import APIRouter, HTTPException, Depends, Header, Request
from fastapi.responses import JSONResponse
from typing import Dict, List, Optional, Any
import logging
from datetime import datetime

from ..security.rate_limiting import SecurityManager, APIKeyManager

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/security", tags=["security"])

# Global security manager
security_manager = SecurityManager()

def get_security_manager() -> SecurityManager:
    """Get security manager instance"""
    return security_manager

def check_api_key(x_api_key: Optional[str] = Header(None)) -> Optional[Dict[str, Any]]:
    """Check API key authentication"""
    if not x_api_key:
        return None
    
    api_key_info = security_manager.api_key_manager.validate_api_key(x_api_key)
    if not api_key_info:
        raise HTTPException(status_code=401, detail="Invalid API key")
    
    return api_key_info

def check_rate_limits(request: Request) -> Dict[str, Any]:
    """Check rate limits for a request"""
    security_result = security_manager.check_request_security(request)
    
    if not security_result['allowed']:
        raise HTTPException(
            status_code=429, 
            detail={
                "error": "Rate limit exceeded",
                "reason": security_result['reason'],
                "rate_limit_result": security_result.get('rate_limit_result', {})
            }
        )
    
    return security_result

@router.get("/health")
async def security_health_check():
    """Health check for security service"""
    return {
        "status": "healthy",
        "service": "security",
        "timestamp": datetime.now().isoformat(),
        "features": [
            "rate_limiting",
            "api_key_management",
            "ip_blocking",
            "suspicious_activity_monitoring"
        ]
    }

@router.get("/stats")
async def get_security_stats(security_mgr = Depends(get_security_manager)):
    """Get security statistics"""
    try:
        stats = security_mgr.get_security_stats()
        return {
            "success": True,
            "stats": stats
        }
    except Exception as e:
        logger.error(f"Error getting security stats: {e}")
        raise HTTPException(status_code=500, detail="Failed to get security stats")

@router.get("/client/{client_id}")
async def get_client_security_info(
    client_id: str,
    security_mgr = Depends(get_security_manager)
):
    """Get security information for a specific client"""
    try:
        info = security_mgr.get_client_security_info(client_id)
        return {
            "success": True,
            "client_info": info
        }
    except Exception as e:
        logger.error(f"Error getting client security info: {e}")
        raise HTTPException(status_code=500, detail="Failed to get client security info")

@router.post("/block-ip")
async def block_ip(
    ip: str,
    reason: str = "Manual block",
    api_key_info: Optional[Dict] = Depends(check_api_key),
    security_mgr = Depends(get_security_manager)
):
    """Block an IP address"""
    if not api_key_info or 'admin' not in api_key_info.get('permissions', []):
        raise HTTPException(status_code=403, detail="Admin permissions required")
    
    try:
        security_mgr.block_ip(ip, reason)
        return {
            "success": True,
            "message": f"IP {ip} blocked successfully",
            "reason": reason
        }
    except Exception as e:
        logger.error(f"Error blocking IP: {e}")
        raise HTTPException(status_code=500, detail="Failed to block IP")

@router.post("/unblock-ip")
async def unblock_ip(
    ip: str,
    api_key_info: Optional[Dict] = Depends(check_api_key),
    security_mgr = Depends(get_security_manager)
):
    """Unblock an IP address"""
    if not api_key_info or 'admin' not in api_key_info.get('permissions', []):
        raise HTTPException(status_code=403, detail="Admin permissions required")
    
    try:
        security_mgr.unblock_ip(ip)
        return {
            "success": True,
            "message": f"IP {ip} unblocked successfully"
        }
    except Exception as e:
        logger.error(f"Error unblocking IP: {e}")
        raise HTTPException(status_code=500, detail="Failed to unblock IP")

@router.get("/api-keys")
async def list_api_keys(
    api_key_info: Optional[Dict] = Depends(check_api_key),
    security_mgr = Depends(get_security_manager)
):
    """List all API keys"""
    if not api_key_info or 'admin' not in api_key_info.get('permissions', []):
        raise HTTPException(status_code=403, detail="Admin permissions required")
    
    try:
        keys = security_mgr.api_key_manager.list_api_keys()
        return {
            "success": True,
            "api_keys": keys
        }
    except Exception as e:
        logger.error(f"Error listing API keys: {e}")
        raise HTTPException(status_code=500, detail="Failed to list API keys")

@router.post("/api-keys")
async def create_api_key(
    name: str,
    permissions: List[str],
    rate_limits: Dict[str, int],
    api_key_info: Optional[Dict] = Depends(check_api_key),
    security_mgr = Depends(get_security_manager)
):
    """Create a new API key"""
    if not api_key_info or 'admin' not in api_key_info.get('permissions', []):
        raise HTTPException(status_code=403, detail="Admin permissions required")
    
    try:
        new_key = security_mgr.api_key_manager.create_api_key(name, permissions, rate_limits)
        return {
            "success": True,
            "api_key": new_key,
            "message": "API key created successfully"
        }
    except Exception as e:
        logger.error(f"Error creating API key: {e}")
        raise HTTPException(status_code=500, detail="Failed to create API key")

@router.delete("/api-keys/{api_key}")
async def revoke_api_key(
    api_key: str,
    api_key_info: Optional[Dict] = Depends(check_api_key),
    security_mgr = Depends(get_security_manager)
):
    """Revoke an API key"""
    if not api_key_info or 'admin' not in api_key_info.get('permissions', []):
        raise HTTPException(status_code=403, detail="Admin permissions required")
    
    try:
        success = security_mgr.api_key_manager.revoke_api_key(api_key)
        if success:
            return {
                "success": True,
                "message": "API key revoked successfully"
            }
        else:
            raise HTTPException(status_code=404, detail="API key not found")
    except Exception as e:
        logger.error(f"Error revoking API key: {e}")
        raise HTTPException(status_code=500, detail="Failed to revoke API key")

@router.get("/rate-limits")
async def get_rate_limit_info(
    request: Request,
    security_mgr = Depends(get_security_manager)
):
    """Get current rate limit information for the requesting client"""
    try:
        client_id = security_mgr.rate_limiter.get_client_id(request)
        stats = security_mgr.rate_limiter.get_client_stats(client_id)
        
        return {
            "success": True,
            "client_id": client_id,
            "rate_limits": {
                "requests_per_minute": {
                    "current": stats['requests_per_minute'],
                    "limit": 60,
                    "remaining": max(0, 60 - stats['requests_per_minute'])
                },
                "requests_per_hour": {
                    "current": stats['requests_per_hour'],
                    "limit": 1000,
                    "remaining": max(0, 1000 - stats['requests_per_hour'])
                },
                "requests_per_day": {
                    "current": stats['requests_per_day'],
                    "limit": 10000,
                    "remaining": max(0, 10000 - stats['requests_per_day'])
                },
                "data_transfer_mb": {
                    "current": round(stats['data_transfer_mb'], 2),
                    "limit": 100,
                    "remaining": max(0, 100 - stats['data_transfer_mb'])
                }
            }
        }
    except Exception as e:
        logger.error(f"Error getting rate limit info: {e}")
        raise HTTPException(status_code=500, detail="Failed to get rate limit info")

@router.get("/suspicious-activity")
async def get_suspicious_activity(
    client_id: Optional[str] = None,
    api_key_info: Optional[Dict] = Depends(check_api_key),
    security_mgr = Depends(get_security_manager)
):
    """Get suspicious activity reports"""
    if not api_key_info or 'admin' not in api_key_info.get('permissions', []):
        raise HTTPException(status_code=403, detail="Admin permissions required")
    
    try:
        if client_id:
            activities = security_mgr.suspicious_activity.get(client_id, [])
        else:
            # Get all suspicious activities
            activities = []
            for client, client_activities in security_mgr.suspicious_activity.items():
                for activity in client_activities:
                    activity['client_id'] = client
                    activities.append(activity)
            
            # Sort by timestamp (most recent first)
            activities.sort(key=lambda x: x['timestamp'], reverse=True)
        
        return {
            "success": True,
            "suspicious_activities": activities[:100],  # Limit to 100 most recent
            "total_count": len(activities)
        }
    except Exception as e:
        logger.error(f"Error getting suspicious activity: {e}")
        raise HTTPException(status_code=500, detail="Failed to get suspicious activity")

@router.post("/test-rate-limit")
async def test_rate_limit(
    request: Request,
    security_mgr = Depends(get_security_manager)
):
    """Test endpoint to demonstrate rate limiting"""
    try:
        # This will trigger rate limiting checks
        security_result = security_mgr.check_request_security(request)
        
        return {
            "success": True,
            "message": "Rate limit test successful",
            "client_id": security_result['client_id'],
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error in rate limit test: {e}")
        raise HTTPException(status_code=500, detail="Rate limit test failed")
