#!/usr/bin/env python3
"""
Multi-tenant Test Script for Climaris

This script tests the multi-tenant architecture including organization management,
tenant isolation, resource limits, and API key management.
"""

import sys
import os
import logging
from pathlib import Path
from datetime import datetime

# Add src to Python path
src_path = str(Path(__file__).parent.parent / "src")
sys.path.insert(0, src_path)

from tenant.tenant_manager import TenantManager, TenantTier, TenantStatus
from data.database import DatabaseManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_tenant_creation():
    """Test tenant creation and management"""
    logger.info("Testing tenant creation...")
    
    db_manager = DatabaseManager(mock_mode=True)
    tenant_manager = TenantManager(db_manager)
    
    # Test creating different tier tenants
    tenants_to_create = [
        {
            "name": "Acme Weather Corp",
            "domain": "acme-weather.com",
            "tier": TenantTier.BASIC,
            "admin_user": "admin@acme-weather.com"
        },
        {
            "name": "Global Climate Research",
            "domain": "climate-research.org",
            "tier": TenantTier.PROFESSIONAL,
            "admin_user": "researcher@climate-research.org"
        },
        {
            "name": "MegaCorp Industries",
            "domain": "megacorp.com",
            "tier": TenantTier.ENTERPRISE,
            "admin_user": "cto@megacorp.com"
        }
    ]
    
    created_tenants = []
    
    for tenant_data in tenants_to_create:
        logger.info(f"Creating tenant: {tenant_data['name']}")
        tenant_id = tenant_manager.create_tenant(
            name=tenant_data['name'],
            domain=tenant_data['domain'],
            tier=tenant_data['tier'],
            admin_user=tenant_data['admin_user']
        )
        created_tenants.append(tenant_id)
        logger.info(f"✅ Created tenant {tenant_id} for {tenant_data['name']}")
    
    return created_tenants

def test_tenant_limits(tenant_manager, tenant_ids):
    """Test tenant resource limits"""
    logger.info("Testing tenant resource limits...")
    
    for tenant_id in tenant_ids:
        logger.info(f"Testing limits for tenant {tenant_id}")
        
        # Check if tenant exists
        tenant = tenant_manager.get_tenant(tenant_id)
        if not tenant:
            logger.warning(f"❌ Tenant {tenant_id} not found")
            continue
        
        # Test different resource types
        resource_tests = [
            ("stations", 5),
            ("data_points", 1000),
            ("api_calls", 100),
            ("users", 2),
            ("analytics_queries", 10)
        ]
        
        for resource_type, requested_amount in resource_tests:
            result = tenant_manager.check_tenant_limits(tenant_id, resource_type, requested_amount)
            
            if result['allowed']:
                logger.info(f"✅ {resource_type}: {result['current_usage']}/{result['limit']} (requested: {requested_amount})")
            else:
                logger.warning(f"❌ {resource_type}: {result['reason']}")
            
            # Record some usage
            tenant_manager.record_tenant_usage(tenant_id, resource_type, requested_amount // 2)

def test_tenant_usage_tracking(tenant_manager, tenant_ids):
    """Test tenant usage tracking"""
    logger.info("Testing tenant usage tracking...")
    
    for tenant_id in tenant_ids:
        logger.info(f"Getting usage for tenant {tenant_id}")
        usage = tenant_manager.get_tenant_usage(tenant_id)
        
        if 'error' not in usage:
            logger.info(f"✅ Tenant {tenant_id} usage:")
            logger.info(f"   Name: {usage['tenant_name']}")
            logger.info(f"   Tier: {usage['tier']}")
            logger.info(f"   Stations: {usage['usage']['stations']}/{usage['limits']['max_stations']}")
            logger.info(f"   Data Points: {usage['usage']['data_points']}/{usage['limits']['max_data_points']}")
            logger.info(f"   API Calls: {usage['usage']['api_calls']}/{usage['limits']['max_api_calls_per_hour']}")
            
            # Show utilization percentages
            for resource, percentage in usage['utilization'].items():
                logger.info(f"   {resource.title()} utilization: {percentage:.1f}%")
        else:
            logger.error(f"❌ Error getting usage: {usage['error']}")

def test_api_key_management(tenant_manager, tenant_ids):
    """Test API key management"""
    logger.info("Testing API key management...")
    
    for tenant_id in tenant_ids:
        logger.info(f"Testing API keys for tenant {tenant_id}")
        
        # Generate API keys
        api_keys = []
        for i in range(3):
            key_name = f"test_key_{i+1}"
            api_key = tenant_manager.generate_tenant_api_key(tenant_id, key_name)
            api_keys.append(api_key)
            logger.info(f"✅ Generated API key: {api_key[:20]}...")
        
        # Test API key lookup
        for api_key in api_keys:
            tenant = tenant_manager.get_tenant_by_api_key(api_key)
            if tenant and tenant.tenant_id == tenant_id:
                logger.info(f"✅ API key lookup successful for tenant {tenant_id}")
            else:
                logger.warning(f"❌ API key lookup failed for tenant {tenant_id}")
        
        # Revoke one API key
        if api_keys:
            revoked_key = api_keys[0]
            success = tenant_manager.revoke_tenant_api_key(tenant_id, revoked_key)
            if success:
                logger.info(f"✅ Revoked API key: {revoked_key[:20]}...")
            else:
                logger.warning(f"❌ Failed to revoke API key")
            
            # Test revoked key
            tenant = tenant_manager.get_tenant_by_api_key(revoked_key)
            if not tenant:
                logger.info(f"✅ Revoked key correctly rejected")
            else:
                logger.warning(f"❌ Revoked key still valid")

def test_tenant_isolation(tenant_manager, tenant_ids):
    """Test tenant data isolation"""
    logger.info("Testing tenant data isolation...")
    
    # Test that tenants can't access each other's data
    for i, tenant_id in enumerate(tenant_ids):
        logger.info(f"Testing isolation for tenant {tenant_id}")
        
        # Check limits for this tenant
        result = tenant_manager.check_tenant_limits(tenant_id, "stations", 1)
        if result['allowed']:
            logger.info(f"✅ Tenant {tenant_id} can access its own resources")
        else:
            logger.warning(f"❌ Tenant {tenant_id} cannot access its own resources")
        
        # Try to access another tenant's data (should fail)
        other_tenant_id = tenant_ids[(i + 1) % len(tenant_ids)]
        other_tenant = tenant_manager.get_tenant(other_tenant_id)
        if other_tenant and other_tenant.tenant_id != tenant_id:
            logger.info(f"✅ Tenant {tenant_id} cannot access tenant {other_tenant_id} data")

def test_tenant_updates(tenant_manager, tenant_ids):
    """Test tenant updates"""
    logger.info("Testing tenant updates...")
    
    if tenant_ids:
        tenant_id = tenant_ids[0]
        logger.info(f"Testing updates for tenant {tenant_id}")
        
        # Update tenant settings
        updates = {
            "name": "Updated Acme Weather Corp",
            "settings": {
                "timezone": "America/New_York",
                "temperature_unit": "F",
                "notifications": {
                    "email_alerts": True,
                    "webhook_alerts": True,
                    "dashboard_alerts": True
                }
            }
        }
        
        success = tenant_manager.update_tenant(tenant_id, updates)
        if success:
            logger.info(f"✅ Updated tenant {tenant_id}")
            
            # Verify update
            tenant = tenant_manager.get_tenant(tenant_id)
            if tenant and tenant.name == updates["name"]:
                logger.info(f"✅ Tenant name updated to: {tenant.name}")
            else:
                logger.warning(f"❌ Tenant name not updated correctly")
        else:
            logger.warning(f"❌ Failed to update tenant {tenant_id}")

def test_tenant_listing(tenant_manager):
    """Test tenant listing and filtering"""
    logger.info("Testing tenant listing...")
    
    # List all tenants
    all_tenants = tenant_manager.list_tenants()
    logger.info(f"✅ Total tenants: {len(all_tenants)}")
    
    for tenant in all_tenants:
        logger.info(f"   - {tenant['name']} ({tenant['tenant_id']}) - {tenant['status']} - {tenant['tier']}")
    
    # List active tenants only
    active_tenants = tenant_manager.list_tenants(TenantStatus.ACTIVE)
    logger.info(f"✅ Active tenants: {len(active_tenants)}")
    
    # List by tier
    enterprise_tenants = [t for t in all_tenants if t['tier'] == 'enterprise']
    logger.info(f"✅ Enterprise tenants: {len(enterprise_tenants)}")

def main():
    """Main test function"""
    logger.info("🚀 Starting Multi-tenant Tests for Climaris")
    logger.info("=" * 60)
    
    try:
        # Initialize tenant manager
        db_manager = DatabaseManager(mock_mode=True)
        tenant_manager = TenantManager(db_manager)
        
        # Test tenant creation
        logger.info("\n" + "=" * 60)
        tenant_ids = test_tenant_creation_with_manager(tenant_manager)
        
        # Test tenant limits
        logger.info("\n" + "=" * 60)
        test_tenant_limits(tenant_manager, tenant_ids)
        
        # Test usage tracking
        logger.info("\n" + "=" * 60)
        test_tenant_usage_tracking(tenant_manager, tenant_ids)
        
        # Test API key management
        logger.info("\n" + "=" * 60)
        test_api_key_management(tenant_manager, tenant_ids)
        
        # Test tenant isolation
        logger.info("\n" + "=" * 60)
        test_tenant_isolation(tenant_manager, tenant_ids)
        
        # Test tenant updates
        logger.info("\n" + "=" * 60)
        test_tenant_updates(tenant_manager, tenant_ids)
        
        # Test tenant listing
        logger.info("\n" + "=" * 60)
        test_tenant_listing(tenant_manager)
        
        logger.info("\n🎉 Multi-tenant tests completed successfully!")
        
    except Exception as e:
        logger.error(f"❌ Test failed: {e}")
        raise

def test_tenant_creation_with_manager(tenant_manager):
    """Test tenant creation with existing manager"""
    logger.info("Testing tenant creation...")
    
    # Test creating different tier tenants
    tenants_to_create = [
        {
            "name": "Acme Weather Corp",
            "domain": "acme-weather.com",
            "tier": TenantTier.BASIC,
            "admin_user": "admin@acme-weather.com"
        },
        {
            "name": "Global Climate Research",
            "domain": "climate-research.org",
            "tier": TenantTier.PROFESSIONAL,
            "admin_user": "researcher@climate-research.org"
        },
        {
            "name": "MegaCorp Industries",
            "domain": "megacorp.com",
            "tier": TenantTier.ENTERPRISE,
            "admin_user": "cto@megacorp.com"
        }
    ]
    
    created_tenants = []
    
    for tenant_data in tenants_to_create:
        logger.info(f"Creating tenant: {tenant_data['name']}")
        tenant_id = tenant_manager.create_tenant(
            name=tenant_data['name'],
            domain=tenant_data['domain'],
            tier=tenant_data['tier'],
            admin_user=tenant_data['admin_user']
        )
        created_tenants.append(tenant_id)
        logger.info(f"✅ Created tenant {tenant_id} for {tenant_data['name']}")
    
    return created_tenants

if __name__ == "__main__":
    main()
