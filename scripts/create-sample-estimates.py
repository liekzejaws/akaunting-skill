#!/usr/bin/env python3
"""
Create sample estimates for John Murphy Construction (JMC).
Demonstrates Akaunting API usage for Clawd Colony.
"""

import requests
import json
from datetime import datetime, timedelta

# Akaunting API credentials
TOKEN = 'bot_f0ab15dcac9cd5cb6b0f23a37dcb269b9a1da2d7d5772f0d6976a5d401ba'
URL = 'http://209.97.146.66:8081'
COMPANY_ID = 1

HEADERS = {
    'Authorization': f'Bearer {TOKEN}',
    'X-Company': str(COMPANY_ID),
    'Content-Type': 'application/json'
}

# Sample customers (construction clients)
SAMPLE_CUSTOMERS = [
    {'name': 'Bob Smith', 'email': 'bob.smith@gmail.com', 'phone': '(555) 123-4567'},
    {'name': 'Sarah Johnson', 'email': 'sjohnson@example.com', 'phone': '(555) 234-5678'},
    {'name': 'Mike Chen', 'email': 'm.chen@business.com', 'phone': '(555) 345-6789'},
    {'name': 'Jennifer Lee', 'email': 'jen.lee@company.com', 'phone': '(555) 456-7890'},
]

# Sample services (construction work)
SAMPLE_SERVICES = [
    {'name': 'Waterproofing - Exterior Wall', 'description': 'Foundation & exterior wall waterproofing (per sq ft)', 'price': 25.00},
    {'name': 'Excavation Work', 'description': 'Excavation and site preparation (per cubic yard)', 'price': 45.00},
    {'name': 'Basement Sealing', 'description': 'Crack sealing and basement waterproofing', 'price': 1200.00},
    {'name': 'Drain Installation', 'description': 'French drain or sump pump installation', 'price': 850.00},
    {'name': 'Foundation Repair', 'description': 'Foundation crack repair and reinforcement', 'price': 2500.00},
    {'name': 'Concrete Patch', 'description': 'Concrete patching and resurfacing (per sq ft)', 'price': 15.00},
]

# Sample estimates (real jobs)
SAMPLE_ESTIMATES = [
    {
        'customer_index': 0,
        'job_description': 'Waterproofing 39ft x 8ft exterior wall',
        'lines': [
            {'item_id': 1, 'quantity': 312, 'price': 25.00},  # 39*8 sq ft * $25/sq ft
        ],
        'total': 7800.00,
        'notes': 'Includes epoxy coating and sealed joints. 30-year warranty.'
    },
    {
        'customer_index': 1,
        'job_description': 'Basement waterproofing with drain system',
        'lines': [
            {'item_id': 3, 'quantity': 1, 'price': 1200.00},  # Basement sealing
            {'item_id': 4, 'quantity': 1, 'price': 850.00},   # Drain installation
        ],
        'total': 2050.00,
        'notes': 'Full basement waterproofing package with sump pump installation.'
    },
    {
        'customer_index': 2,
        'job_description': 'Foundation crack repair - residential',
        'lines': [
            {'item_id': 5, 'quantity': 1, 'price': 2500.00},  # Foundation repair
        ],
        'total': 2500.00,
        'notes': '10-year structural warranty included.'
    },
    {
        'customer_index': 3,
        'job_description': 'Concrete driveway patching and sealing',
        'lines': [
            {'item_id': 6, 'quantity': 450, 'price': 15.00},  # 450 sq ft
        ],
        'total': 6750.00,
        'notes': 'High-durability polyurethane coating. 5-year warranty.'
    },
    {
        'customer_index': 0,
        'job_description': 'Site excavation - commercial',
        'lines': [
            {'item_id': 2, 'quantity': 150, 'price': 45.00},  # 150 cubic yards
        ],
        'total': 6750.00,
        'notes': 'Includes debris removal and site cleanup.'
    },
]

def api_call(method, endpoint, data=None):
    """Make API call to Akaunting"""
    url = f'{URL}/api/{endpoint}'
    try:
        if method == 'GET':
            response = requests.get(url, headers=HEADERS)
        elif method == 'POST':
            response = requests.post(url, json=data, headers=HEADERS)
        elif method == 'PATCH':
            response = requests.patch(url, json=data, headers=HEADERS)
        
        return response.json(), response.status_code
    except Exception as e:
        return {'error': str(e)}, 500

def create_customers():
    """Create customer contacts"""
    print('\n=== Creating Customers ===')
    customer_ids = {}
    
    for i, customer in enumerate(SAMPLE_CUSTOMERS):
        result, status = api_call('POST', 'contacts', {
            'type': 'customer',
            'name': customer['name'],
            'email': customer['email'],
            'phone': customer['phone'],
            'enabled': True
        })
        
        if status == 200 and 'id' in result:
            customer_ids[i] = result['id']
            print(f"✓ Created: {customer['name']} (ID: {result['id']})")
        else:
            print(f"✗ Failed: {customer['name']} - {result}")
    
    return customer_ids

def create_services():
    """Create service items"""
    print('\n=== Creating Service Items ===')
    service_ids = {}
    
    for i, service in enumerate(SAMPLE_SERVICES):
        result, status = api_call('POST', 'items', {
            'type': 'product',
            'name': service['name'],
            'description': service['description'],
            'sale_price': service['price'],
            'purchase_price': service['price'],
            'enabled': True
        })
        
        if status == 200 and 'id' in result:
            service_ids[i] = result['id']
            print(f"✓ Created: {service['name']} (${service['price']:.2f})")
        else:
            print(f"✗ Failed: {service['name']} - {result}")
    
    return service_ids

def create_estimates(customer_ids, service_ids):
    """Create sample estimates"""
    print('\n=== Creating Estimates ===')
    estimate_count = 0
    
    for est in SAMPLE_ESTIMATES:
        customer_id = customer_ids.get(est['customer_index'])
        if not customer_id:
            print(f"✗ Skipping: No customer for {est['job_description']}")
            continue
        
        # Map lines with service IDs
        lines = []
        for line in est['lines']:
            service_id = service_ids.get(line['item_id'] - 1)
            if service_id:
                lines.append({
                    'item_id': service_id,
                    'quantity': line['quantity'],
                    'price': line['price']
                })
        
        # Create estimate
        due_date = (datetime.now() + timedelta(days=14)).isoformat()
        
        result, status = api_call('POST', 'documents', {
            'type': 'estimate',
            'status': 'draft',
            'contact_id': customer_id,
            'issued_at': datetime.now().isoformat(),
            'due_at': due_date,
            'lines': lines,
            'notes': est['notes']
        })
        
        if status == 200 and 'id' in result:
            print(f"✓ Created: {est['job_description']}")
            print(f"  Document ID: {result['id']}, Number: {result.get('document_number')}")
            print(f"  Amount: ${est['total']:.2f}")
            estimate_count += 1
        else:
            print(f"✗ Failed: {est['job_description']} - {result}")
    
    return estimate_count

def show_summary():
    """Show all estimates"""
    print('\n=== Estimate Summary ===')
    result, _ = api_call('GET', 'documents?search=type:estimate', None)
    
    if 'data' in result:
        estimates = result['data']
        print(f'Total estimates: {len(estimates)}\n')
        
        total_value = 0
        for est in estimates:
            amount = est['amount']
            total_value += amount
            print(f"ID {est['id']}: {est['document_number']}")
            print(f"  Customer: {est['contact_name']}")
            print(f"  Amount: ${est['amount_formatted']}")
            print(f"  Status: {est['status']}")
            print(f"  Due: {est['due_at'][:10]}")
            print()
        
        print(f"Total value of estimates: ${total_value:,.2f}")
    else:
        print('Error getting estimates:', result)

def main():
    print('='*60)
    print('Akaunting - Sample Estimates for John Murphy Construction')
    print('='*60)
    
    # Test connection
    print('\nTesting API connection...')
    result, status = api_call('GET', 'ping', None)
    if status == 200 and result.get('status') == 'ok':
        print(f"✓ Connected to Akaunting ({result.get('timestamp')})")
    else:
        print(f"✗ Failed to connect: {result}")
        return
    
    # Create customers
    customer_ids = create_customers()
    if not customer_ids:
        print("✗ No customers created, aborting")
        return
    
    # Create services
    service_ids = create_services()
    if not service_ids:
        print("✗ No services created, aborting")
        return
    
    # Create estimates
    count = create_estimates(customer_ids, service_ids)
    print(f'\n✓ Created {count} estimates')
    
    # Show summary
    show_summary()
    
    print('\n' + '='*60)
    print('Setup complete! Estimates ready for review and sending.')
    print('='*60)

if __name__ == '__main__':
    main()
