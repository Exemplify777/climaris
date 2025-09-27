#!/usr/bin/env python3
"""
Security Test Script for Climaris

This script tests the security features including rate limiting,
API key management, and access control.
"""

import sys
import os
import logging
import time
import requests
from pathlib import Path
from datetime import datetime

# Add src to Python path
src_path = str(Path(__file__).parent.parent / "src")
sys.path.insert(0, src_path)

from security.rate_limiting import SecurityManager, APIKeyManager, RateLimiter

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_rate_limiter():
    """Test rate limiting functionality"""
    logger.info("Testing rate limiter...")
    
    rate_limiter = RateLimiter()
    client_id = "test_client_123"
    
    # Test normal requests
    logger.info("Testing normal requests...")
    for i in range(5):
        result = rate_limiter.is_rate_limited(client_id)
        if result['is_limited']:
            logger.warning(f"Request {i+1} was rate limited: {result['violations']}")
        else:
            logger.info(f"Request {i+1} allowed")
        
        rate_limiter.record_request(client_id, 1024)  # 1KB request
    
    # Test rate limit exceeded
    logger.info("Testing rate limit exceeded...")
    for i in range(70):  # Exceed 60 requests per minute
        result = rate_limiter.is_rate_limited(client_id)
        if result['is_limited']:
            logger.info(f"Rate limit hit at request {i+1}: {result['violations']}")
            break
        rate_limiter.record_request(client_id, 1024)
    
    # Get client stats
    stats = rate_limiter.get_client_stats(client_id)
    logger.info(f"Client stats: {stats}")

def test_api_key_manager():
    """Test API key management"""
    logger.info("Testing API key manager...")
    
    api_manager = APIKeyManager()
    
    # Test existing keys
    logger.info("Testing existing API keys...")
    demo_key = api_manager.validate_api_key('demo_key_123')
    if demo_key:
        logger.info(f"✅ Demo key valid: {demo_key['name']}")
    else:
        logger.warning("❌ Demo key invalid")
    
    admin_key = api_manager.validate_api_key('admin_key_456')
    if admin_key:
        logger.info(f"✅ Admin key valid: {admin_key['name']}")
    else:
        logger.warning("❌ Admin key invalid")
    
    # Test invalid key
    invalid_key = api_manager.validate_api_key('invalid_key')
    if invalid_key:
        logger.warning("❌ Invalid key was accepted")
    else:
        logger.info("✅ Invalid key correctly rejected")
    
    # Create new API key
    logger.info("Creating new API key...")
    new_key = api_manager.create_api_key(
        name="Test API Key",
        permissions=['read', 'write'],
        rate_limits={
            'requests_per_minute': 30,
            'requests_per_hour': 500
        }
    )
    logger.info(f"✅ New API key created: {new_key}")
    
    # Test new key
    new_key_info = api_manager.validate_api_key(new_key)
    if new_key_info:
        logger.info(f"✅ New key valid: {new_key_info['name']}")
    else:
        logger.warning("❌ New key invalid")
    
    # List all keys
    all_keys = api_manager.list_api_keys()
    logger.info(f"Total API keys: {len(all_keys)}")
    
    # Revoke the new key
    revoked = api_manager.revoke_api_key(new_key)
    if revoked:
        logger.info("✅ API key revoked successfully")
    else:
        logger.warning("❌ Failed to revoke API key")
    
    # Test revoked key
    revoked_key_info = api_manager.validate_api_key(new_key)
    if revoked_key_info:
        logger.warning("❌ Revoked key still valid")
    else:
        logger.info("✅ Revoked key correctly rejected")

def test_security_manager():
    """Test security manager"""
    logger.info("Testing security manager...")
    
    security_manager = SecurityManager()
    
    # Create mock request object
    class MockRequest:
        def __init__(self, client_ip="192.168.1.100", api_key=None, content_length=1024):
            self.client = {'host': client_ip}
            self.headers = {'X-API-Key': api_key} if api_key else {}
            self.content_length = content_length
    
    # Test normal request
    logger.info("Testing normal request...")
    request = MockRequest()
    result = security_manager.check_request_security(request)
    if result['allowed']:
        logger.info("✅ Normal request allowed")
    else:
        logger.warning(f"❌ Normal request blocked: {result['reason']}")
    
    # Test API key request
    logger.info("Testing API key request...")
    request_with_key = MockRequest(api_key='demo_key_123')
    result = security_manager.check_request_security(request_with_key)
    if result['allowed']:
        logger.info("✅ API key request allowed")
    else:
        logger.warning(f"❌ API key request blocked: {result['reason']}")
    
    # Test rate limiting
    logger.info("Testing rate limiting...")
    for i in range(65):  # Exceed rate limit
        request = MockRequest(client_ip=f"192.168.1.{i % 255}")
        result = security_manager.check_request_security(request)
        if not result['allowed']:
            logger.info(f"✅ Rate limit hit at request {i+1}: {result['reason']}")
            break
        time.sleep(0.01)  # Small delay
    
    # Test IP blocking
    logger.info("Testing IP blocking...")
    test_ip = "192.168.1.200"
    security_manager.block_ip(test_ip, "Test block")
    
    blocked_request = MockRequest(client_ip=test_ip)
    result = security_manager.check_request_security(blocked_request)
    if not result['allowed']:
        logger.info("✅ Blocked IP correctly rejected")
    else:
        logger.warning("❌ Blocked IP was allowed")
    
    # Unblock IP
    security_manager.unblock_ip(test_ip)
    result = security_manager.check_request_security(blocked_request)
    if result['allowed']:
        logger.info("✅ Unblocked IP correctly allowed")
    else:
        logger.warning("❌ Unblocked IP still blocked")
    
    # Get security stats
    stats = security_manager.get_security_stats()
    logger.info(f"Security stats: {stats}")

def test_security_api():
    """Test security API endpoints (if server is running)"""
    logger.info("Testing security API endpoints...")
    
    base_url = "http://localhost:5002"
    
    try:
        # Test health check
        response = requests.get(f"{base_url}/api/security/health")
        if response.status_code == 200:
            logger.info("✅ Security API health check passed")
        else:
            logger.warning(f"❌ Security API health check failed: {response.status_code}")
        
        # Test rate limit info
        response = requests.get(f"{base_url}/api/security/rate-limits")
        if response.status_code == 200:
            logger.info("✅ Rate limits endpoint working")
        else:
            logger.warning(f"❌ Rate limits endpoint failed: {response.status_code}")
        
        # Test rate limit test endpoint
        for i in range(5):
            response = requests.post(f"{base_url}/api/security/test-rate-limit")
            if response.status_code == 200:
                logger.info(f"✅ Rate limit test {i+1} passed")
            else:
                logger.warning(f"❌ Rate limit test {i+1} failed: {response.status_code}")
        
        # Test with API key
        headers = {'X-API-Key': 'demo_key_123'}
        response = requests.get(f"{base_url}/api/security/stats", headers=headers)
        if response.status_code == 200:
            logger.info("✅ API key authentication working")
        else:
            logger.warning(f"❌ API key authentication failed: {response.status_code}")
        
    except requests.exceptions.ConnectionError:
        logger.warning("❌ Security API server not running (this is expected if server is not started)")
    except Exception as e:
        logger.error(f"❌ Security API test error: {e}")

def main():
    """Main test function"""
    logger.info("🚀 Starting Security Tests for Climaris")
    logger.info("=" * 60)
    
    try:
        # Test individual components
        logger.info("\n" + "=" * 60)
        test_rate_limiter()
        
        logger.info("\n" + "=" * 60)
        test_api_key_manager()
        
        logger.info("\n" + "=" * 60)
        test_security_manager()
        
        logger.info("\n" + "=" * 60)
        test_security_api()
        
        logger.info("\n🎉 Security tests completed successfully!")
        
    except Exception as e:
        logger.error(f"❌ Test failed: {e}")
        raise

if __name__ == "__main__":
    main()
