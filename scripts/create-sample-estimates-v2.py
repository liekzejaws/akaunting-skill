#!/usr/bin/env python3
"""
Create sample estimates for John Murphy Construction (JMC).
Uses existing customers and creates service items + estimates.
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

# Sample services (construction work) - will be created or use existing
SAMPLE_SERVICES = [
    {'name': 'Waterproofing - Exterior Wall', 'description': '30ft x 8ft waterproofing work', 'price': 44000.00},
    {'name': 'Basement Waterproofing System', 'description': 'Full basement sealing with drainage', 'price': 2050.00},
    {'name': 'Foundation Repair & Sealing', 'description': 'Structural foundation crack repair', 'price': 2500.00},
    {'name': 'Concrete Driveway Sealing', 'description': '450 sq ft concrete restoration', 'price': 6750.00},
    {'name': 'Site Excavation & Grading', 'description': 'Commercial lot excavation', 'price': 6750.00},
]

# Sample estimates using existing customer ID 1 (Bob Smith)
SAMPLE_ESTIMATES = [
    {
        'job': 'Waterproofing - 39ft exterior wall',
        'items': [0],  # Service index
        'notes': 'Premium waterproofing with epoxy coating and sealed joints. 30-year warranty.'
    },
    {
        'job': 'Basement waterproofing with drain system',
        'items': [1],
        'notes': 'Full basement waterproofing package including sump pump installation.'
    },
    {
        'job': 'Foundation crack repair - residential home',
        'items': [2],
        'notes': '10-year structural warranty included in price.'
    },
    {
        'job': 'Concrete driveway restoration project',
        'items': [3],
        'notes': 'High-durability polyurethane coating with 5-year warranty.'
    },
    {
        'job': 'Commercial site excavation & grading',
        'items': [4],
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

def get_or_create_items():
    """Get existing items or create new ones"""
    print('\n=== Service Items ===')
    
    # Get existing items
    result, _ = api_call('GET', 'items', None)
    existing_items = result.get('data', [])
    
    item_ids = {}
    
    # Check which items exist
    for i, service in enumerate(SAMPLE_SERVICES):
        # Find if item already exists
        existing = next((item for item in existing_items if item['name'] == service['name']), None)
        
        if existing:
            item_ids[i] = existing['id']
            print(f"✓ Found: {service['name']} (ID: {existing['id']}) - ${existing['sale_price']:.2f}")
        else:
            # Create new item
            result, status = api_call('POST', 'items', {
                'type': 'product',
                'name': service['name'],
                'description': service['description'],
                'sale_price': service['price'],
                'purchase_price': service['price'],
                'enabled': True
            })
            
            # Check for both direct id and nested data.id
            item_id = result.get('id') or result.get('data', {}).get('id')
            if status in [200, 201] and item_id:
                item_ids[i] = item_id
                print(f"✓ Created: {service['name']} (ID: {item_id}) - ${service['price']:.2f}")
            else:
                print(f"✗ Failed to create: {service['name']} - {result.get('message', result)}")
    
    return item_ids

def create_estimates(item_ids):
    """Create sample estimates"""
    print('\n=== Creating Estimates ===')
    
    # Using existing customer ID 1 (Bob Smith)
    customer_id = 1
    estimate_ids = []
    
    for i, est in enumerate(SAMPLE_ESTIMATES):
        # Get item IDs for this estimate
        lines = []
        total = 0
        
        for service_idx in est['items']:
            item_id = item_ids.get(service_idx)
            if item_id:
                service = SAMPLE_SERVICES[service_idx]
                lines.append({
                    'item_id': item_id,
                    'quantity': 1,
                    'price': service['price']
                })
                total += service['price']
        
        if not lines:
            print(f"✗ Skipping: {est['job']} (no items)")
            continue
        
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
        
        # Check for both direct id and nested data.id
        est_id = result.get('id') or result.get('data', {}).get('id')
        doc_num = result.get('document_number') or result.get('data', {}).get('document_number')
        amount = result.get('amount') or result.get('data', {}).get('amount', total)
        
        if status in [200, 201] and est_id:
            estimate_ids.append(est_id)
            print(f"✓ Created: {est['job']}")
            print(f"  ID: {est_id}, Number: {doc_num}")
            print(f"  Amount: ${amount:,.2f}")
        else:
            print(f"✗ Failed: {est['job']} - {result.get('message', result)}")
    
    return estimate_ids

def show_summary():
    """Show all estimates"""
    print('\n' + '='*70)
    print('=== ESTIMATE SUMMARY ===')
    print('='*70)
    
    result, _ = api_call('GET', 'documents?search=type:estimate', None)
    
    if 'data' in result:
        estimates = result['data']
        print(f'\nTotal estimates: {len(estimates)}\n')
        
        total_value = 0
        for est in estimates:
            amount = est['amount']
            total_value += amount
            print(f"ID {est['id']:3d} | {est['document_number']}")
            print(f"    Client: {est['contact_name']}")
            print(f"    Amount: ${est['amount_formatted']:>12s}")
            print(f"    Status: {est['status'].upper():>10s}")
            print(f"    Due: {est['due_at'][:10]}")
            print(f"    Created: {est['created_at'][:10]}")
            print()
        
        print('='*70)
        print(f"Total portfolio value: ${total_value:>40,.2f}")
        print('='*70)
    else:
        print('Error getting estimates:', result)

def main():
    print('='*70)
    print('John Murphy Construction - Akaunting Estimate Portfolio')
    print('='*70)
    
    # Test connection
    print('\nTesting API connection...')
    result, status = api_call('GET', 'ping', None)
    if status == 200 and result.get('status') == 'ok':
        print(f"✓ Connected to Akaunting ({result.get('timestamp')})")
    else:
        print(f"✗ Failed to connect: {result}")
        return
    
    # Get or create service items
    item_ids = get_or_create_items()
    if not item_ids:
        print("✗ No items available, aborting")
        return
    
    # Create estimates
    estimate_ids = create_estimates(item_ids)
    print(f'\n✓ Created {len(estimate_ids)} new estimates')
    
    # Show summary
    show_summary()

if __name__ == '__main__':
    main()
