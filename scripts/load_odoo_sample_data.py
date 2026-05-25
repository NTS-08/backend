#!/usr/bin/env python3
"""
Load Sample Data into Odoo CRM
Creates sample contacts, opportunities, and pipeline data
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import xmlrpc.client
from datetime import datetime, timedelta

# Odoo Configuration
ODOO_URL = "https://gainhub.odoo.com"
ODOO_DB = "gainhub"
ODOO_USERNAME = "sri@semozhix.in"
ODOO_PASSWORD = "admin123"

def authenticate():
    """Authenticate with Odoo"""
    common = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/common')
    uid = common.authenticate(ODOO_DB, ODOO_USERNAME, ODOO_PASSWORD, {})
    
    if not uid:
        print("❌ Authentication failed!")
        sys.exit(1)
    
    models = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/object')
    return uid, models

def create_contacts(uid, models):
    """Create sample contacts/partners"""
    print("\n📇 Creating Sample Contacts...")
    
    contacts = [
        {
            'name': 'Acme Corporation',
            'email': 'contact@acmecorp.com',
            'phone': '+1-555-0101',
            'city': 'New York',
            'street': '123 Business Ave',
            'is_company': True
        },
        {
            'name': 'John Smith',
            'email': 'john.smith@techstart.com',
            'phone': '+1-555-0102',
            'city': 'San Francisco',
            'function': 'CEO'
        },
        {
            'name': 'Sarah Johnson',
            'email': 'sarah.j@innovate.io',
            'phone': '+1-555-0103',
            'city': 'Boston',
            'function': 'CTO'
        },
        {
            'name': 'Global Solutions Ltd',
            'email': 'info@globalsolutions.com',
            'phone': '+44-20-7123-4567',
            'city': 'London',
            'street': '456 Enterprise Road',
            'is_company': True
        },
        {
            'name': 'Maria Garcia',
            'email': 'maria.garcia@startup.com',
            'phone': '+1-555-0104',
            'city': 'Austin',
            'function': 'VP Sales'
        },
        {
            'name': 'Tech Innovations Inc',
            'email': 'hello@techinnovations.com',
            'phone': '+1-555-0105',
            'city': 'Seattle',
            'street': '789 Innovation Drive',
            'is_company': True
        },
        {
            'name': 'David Chen',
            'email': 'david.chen@enterprise.com',
            'phone': '+1-555-0106',
            'city': 'Los Angeles',
            'function': 'Director'
        },
        {
            'name': 'Emma Wilson',
            'email': 'emma.w@consulting.com',
            'phone': '+1-555-0107',
            'city': 'Chicago',
            'function': 'Partner'
        }
    ]
    
    created_ids = []
    for contact in contacts:
        try:
            contact_id = models.execute_kw(
                ODOO_DB, uid, ODOO_PASSWORD,
                'res.partner', 'create',
                [contact]
            )
            created_ids.append(contact_id)
            print(f"  ✅ Created: {contact['name']}")
        except Exception as e:
            print(f"  ⚠️ Error creating {contact['name']}: {e}")
    
    print(f"\n✅ Created {len(created_ids)} contacts")
    return created_ids

def create_opportunities(uid, models, contact_ids):
    """Create sample CRM opportunities"""
    print("\n💼 Creating Sample Opportunities...")
    
    # Get the first stage (usually "New" or "Qualified")
    try:
        stage_ids = models.execute_kw(
            ODOO_DB, uid, ODOO_PASSWORD,
            'crm.stage', 'search',
            [[]],
            {'limit': 4, 'order': 'sequence'}
        )
    except:
        print("  ⚠️ CRM stages not found - CRM module may not be installed")
        stage_ids = []
    
    opportunities = [
        {
            'name': 'Enterprise Software License',
            'partner_id': contact_ids[0] if len(contact_ids) > 0 else False,
            'expected_revenue': 50000,
            'probability': 60,
            'priority': '2',  # High
            'type': 'opportunity',
            'description': 'Interested in enterprise software solution for 100+ users',
            'date_deadline': (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')
        },
        {
            'name': 'Cloud Migration Project',
            'partner_id': contact_ids[1] if len(contact_ids) > 1 else False,
            'expected_revenue': 75000,
            'probability': 40,
            'priority': '3',  # Very High
            'type': 'opportunity',
            'description': 'Looking to migrate infrastructure to cloud',
            'date_deadline': (datetime.now() + timedelta(days=45)).strftime('%Y-%m-%d')
        },
        {
            'name': 'Consulting Services',
            'partner_id': contact_ids[2] if len(contact_ids) > 2 else False,
            'expected_revenue': 25000,
            'probability': 80,
            'priority': '1',  # Medium
            'type': 'opportunity',
            'description': '6-month consulting engagement',
            'date_deadline': (datetime.now() + timedelta(days=15)).strftime('%Y-%m-%d')
        },
        {
            'name': 'Annual Support Contract',
            'partner_id': contact_ids[3] if len(contact_ids) > 3 else False,
            'expected_revenue': 30000,
            'probability': 90,
            'priority': '2',  # High
            'type': 'opportunity',
            'description': 'Renewal of annual support and maintenance',
            'date_deadline': (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
        },
        {
            'name': 'Custom Development',
            'partner_id': contact_ids[4] if len(contact_ids) > 4 else False,
            'expected_revenue': 100000,
            'probability': 30,
            'priority': '3',  # Very High
            'type': 'opportunity',
            'description': 'Custom application development project',
            'date_deadline': (datetime.now() + timedelta(days=60)).strftime('%Y-%m-%d')
        },
        {
            'name': 'Training Program',
            'partner_id': contact_ids[5] if len(contact_ids) > 5 else False,
            'expected_revenue': 15000,
            'probability': 70,
            'priority': '1',  # Medium
            'type': 'opportunity',
            'description': 'Employee training for new system',
            'date_deadline': (datetime.now() + timedelta(days=20)).strftime('%Y-%m-%d')
        },
        {
            'name': 'Integration Services',
            'partner_id': contact_ids[6] if len(contact_ids) > 6 else False,
            'expected_revenue': 40000,
            'probability': 50,
            'priority': '2',  # High
            'type': 'opportunity',
            'description': 'API integration with existing systems',
            'date_deadline': (datetime.now() + timedelta(days=35)).strftime('%Y-%m-%d')
        },
        {
            'name': 'Security Audit',
            'partner_id': contact_ids[7] if len(contact_ids) > 7 else False,
            'expected_revenue': 20000,
            'probability': 85,
            'priority': '2',  # High
            'type': 'opportunity',
            'description': 'Comprehensive security assessment',
            'date_deadline': (datetime.now() + timedelta(days=25)).strftime('%Y-%m-%d')
        }
    ]
    
    # Distribute opportunities across stages
    created_ids = []
    for i, opp in enumerate(opportunities):
        try:
            # Assign to different stages if available
            if stage_ids and len(stage_ids) > 0:
                opp['stage_id'] = stage_ids[i % len(stage_ids)]
            
            opp_id = models.execute_kw(
                ODOO_DB, uid, ODOO_PASSWORD,
                'crm.lead', 'create',
                [opp]
            )
            created_ids.append(opp_id)
            print(f"  ✅ Created: {opp['name']} (${opp['expected_revenue']:,})")
        except Exception as e:
            print(f"  ⚠️ Error creating {opp['name']}: {e}")
    
    print(f"\n✅ Created {len(created_ids)} opportunities")
    return created_ids

def create_products(uid, models):
    """Create sample products"""
    print("\n🛍️ Creating Sample Products...")
    
    products = [
        {
            'name': 'Enterprise Software License',
            'list_price': 999.00,
            'type': 'service',
            'description': 'Annual enterprise software license'
        },
        {
            'name': 'Professional Services - Hourly',
            'list_price': 150.00,
            'type': 'service',
            'description': 'Professional consulting services per hour'
        },
        {
            'name': 'Cloud Hosting - Monthly',
            'list_price': 299.00,
            'type': 'service',
            'description': 'Monthly cloud hosting subscription'
        },
        {
            'name': 'Training Session',
            'list_price': 500.00,
            'type': 'service',
            'description': 'Half-day training session'
        },
        {
            'name': 'Support Package - Premium',
            'list_price': 2500.00,
            'type': 'service',
            'description': 'Premium support package with 24/7 coverage'
        }
    ]
    
    created_ids = []
    for product in products:
        try:
            product_id = models.execute_kw(
                ODOO_DB, uid, ODOO_PASSWORD,
                'product.product', 'create',
                [product]
            )
            created_ids.append(product_id)
            print(f"  ✅ Created: {product['name']} (${product['list_price']})")
        except Exception as e:
            print(f"  ⚠️ Error creating {product['name']}: {e}")
    
    if created_ids:
        print(f"\n✅ Created {len(created_ids)} products")
    else:
        print("\n⚠️ Products module may not be installed")
    
    return created_ids

def main():
    print("=" * 60)
    print("  🚀 Loading Sample Data into Odoo CRM")
    print("=" * 60)
    print(f"\nOdoo URL: {ODOO_URL}")
    print(f"Database: {ODOO_DB}")
    print(f"User: {ODOO_USERNAME}")
    
    # Authenticate
    print("\n🔐 Authenticating...")
    uid, models = authenticate()
    print(f"✅ Authenticated! User ID: {uid}")
    
    # Create sample data
    contact_ids = create_contacts(uid, models)
    opp_ids = create_opportunities(uid, models, contact_ids)
    product_ids = create_products(uid, models)
    
    # Summary
    print("\n" + "=" * 60)
    print("  ✅ SAMPLE DATA LOADED SUCCESSFULLY")
    print("=" * 60)
    print(f"\n📊 Summary:")
    print(f"  - Contacts: {len(contact_ids)}")
    print(f"  - Opportunities: {len(opp_ids)}")
    print(f"  - Products: {len(product_ids)}")
    
    total_revenue = 0
    if opp_ids:
        print(f"\n💰 Pipeline Value:")
        print(f"  - Total Expected Revenue: Check your Odoo CRM dashboard")
    
    print("\n📋 Next Steps:")
    print("  1. Login to Odoo: https://gainhub.odoo.com")
    print("  2. Go to CRM app to see opportunities")
    print("  3. Go to Contacts to see customers")
    print("  4. Test chatbot with: 'Show me pipeline' or 'List opportunities'")
    
    print("\n🤖 Test Chatbot Queries:")
    print("  - 'Show me the CRM pipeline'")
    print("  - 'List all opportunities'")
    print("  - 'What deals are in progress?'")
    print("  - 'Show me contacts'")
    print("  - 'List products'")
    
    print("\n✅ Done!")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ Cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
