#!/usr/bin/env python3
"""
Akaunting Estimate Creator - Direct Database Access (Bypasses Broken API)
Uses database inserts to create estimates, avoiding API permission issues.
Management via Akaunting web UI or admin API calls.
"""

import subprocess
import json
from datetime import datetime, timedelta
import sys


def run_sql(sql: str, return_output=False) -> str:
    """Execute SQL query directly in Akaunting database"""
    cmd = f"""docker exec akaunting-test-db mysql -uakaunting -pAkauntingTest2026! akaunting -e "{sql}" """
    if return_output:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"✗ SQL Error: {result.stderr}")
            sys.exit(1)
        return result.stdout.strip()
    else:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"✗ SQL Error: {result.stderr}")
            sys.exit(1)


def customer_exists(name: str) -> tuple:
    """Check if customer exists, return (exists: bool, id: int|None)"""
    sql = f"SELECT id FROM cse_contacts WHERE name = '{name}' AND company_id = 1;"
    output = run_sql(sql, return_output=True)
    lines = output.strip().split('\n')
    
    if len(lines) > 1 and lines[-1] and lines[-1] != 'id':
        return (True, int(lines[-1]))
    return (False, None)


def get_or_create_contact(name: str, email: str = '', phone: str = '') -> tuple:
    """Get existing contact or create new one. Returns (id, is_new)"""
    # Check if exists in database
    exists, contact_id = customer_exists(name)
    
    if exists:
        return (contact_id, False)
    
    # Create new contact
    sql = f"""INSERT INTO cse_contacts (company_id, type, name, email, phone, tax_number, currency_code, created_at, updated_at)
       VALUES (1, 'customer', '{name}', '{email}', '{phone}', '', 'USD', NOW(), NOW());"""
    run_sql(sql)
    
    # Get the ID we just inserted
    sql = f"SELECT id FROM cse_contacts WHERE name = '{name}' AND company_id = 1;"
    output = run_sql(sql, return_output=True)
    lines = output.strip().split('\n')
    if len(lines) < 2:
        raise Exception(f"Failed to create contact {name}")
    return (int(lines[-1]), True)


def get_item(name: str) -> dict:
    """Get item by name"""
    sql = f"SELECT id, name, sale_price FROM cse_items WHERE company_id = 1 AND name LIKE '%{name}%' LIMIT 1;"
    output = run_sql(sql, return_output=True)
    
    lines = output.strip().split('\n')
    if len(lines) < 2:
        return None
    
    parts = lines[1].split('\t')
    return {
        'id': int(parts[0]),
        'name': parts[1],
        'sale_price': float(parts[2])
    }


def list_items():
    """List all items"""
    sql = "SELECT id, name, sale_price FROM cse_items WHERE company_id = 1 ORDER BY name;"
    output = run_sql(sql, return_output=True)
    
    lines = output.strip().split('\n')[1:]  # Skip header
    items = []
    for line in lines:
        if line.strip():
            parts = line.split('\t')
            items.append({
                'id': int(parts[0]),
                'name': parts[1],
                'price': f"${float(parts[2]):.2f}"
            })
    return items


def create_estimate(contact_id: int, contact_name: str, items: list, notes: str = '', footer: str = '', due_days: int = 14) -> int:
    """
    Create estimate directly in database.
    
    Args:
        contact_id: Customer ID
        contact_name: Customer name
        items: List of {'item_id': int, 'quantity': float, 'price': float}
        notes: Estimate notes
        due_days: Days until due date
    """
    # Calculate dates (date format only, no time)
    issued_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    due_at = (datetime.now() + timedelta(days=due_days)).strftime('%Y-%m-%d %H:%M:%S')
    
    # Calculate total
    total = sum(item['price'] * item['quantity'] for item in items)
    
    # Generate next estimate number
    output = run_sql("SELECT MAX(CAST(SUBSTRING(document_number, 5) AS UNSIGNED)) as max_num FROM cse_documents WHERE type='estimate';", return_output=True)
    lines = output.strip().split('\n')
    max_num = int(lines[-1]) if lines[-1] and lines[-1] != 'max_num' else 0
    next_num = max_num + 1
    doc_number = f"EST-{next_num:05d}"
    
    # Escape notes, footer, and contact name
    notes_escaped = notes.replace("'", "''")
    footer_escaped = footer.replace("'", "''")
    contact_name_escaped = contact_name.replace("'", "''")
    
    # Insert document
    sql = f"""INSERT INTO cse_documents (
        company_id, type, document_number, status, contact_id, contact_name,
        amount, currency_code, currency_rate, notes, footer, issued_at, due_at, 
        created_at, updated_at
    ) VALUES (1, 'estimate', '{doc_number}', 'draft', {contact_id}, '{contact_name_escaped}',
             {total}, 'USD', 1, '{notes_escaped}', '{footer_escaped}', '{issued_at}', '{due_at}', NOW(), NOW());"""
    run_sql(sql)
    
    # Get the document ID we just created
    sql = f"SELECT id FROM cse_documents WHERE document_number = '{doc_number}';"
    output = run_sql(sql, return_output=True)
    lines = output.strip().split('\n')
    if len(lines) < 2:
        raise Exception("Failed to get document ID after creation")
    doc_id = int(lines[-1])
    
    # Insert line items
    for idx, item in enumerate(items, 1):
        # Get item name for the line item
        item_name_sql = f"SELECT name FROM cse_items WHERE id = {item['item_id']};"
        item_name_output = run_sql(item_name_sql, return_output=True)
        item_name_lines = item_name_output.strip().split('\n')
        item_name = item_name_lines[-1] if len(item_name_lines) > 1 else f"Item {item['item_id']}"
        
        # Calculate total for line item
        line_total = item['price'] * item['quantity']
        
        sql = f"""INSERT INTO cse_document_items (
            company_id, type, document_id, item_id, name, quantity, price, 
            tax, discount_type, discount_rate, total,
            created_at, updated_at
        ) VALUES (1, 'estimate', {doc_id}, {item['item_id']}, '{item_name}', {item['quantity']}, {item['price']}, 
                  0, 'normal', 0, {line_total}, NOW(), NOW());"""
        run_sql(sql)
    
    return doc_id


def get_estimate(doc_id: int) -> dict:
    """Get estimate details"""
    sql = f"""SELECT d.id, d.document_number, d.status, d.amount, 
          c.name as contact_name, d.issued_at, d.due_at
   FROM cse_documents d
   JOIN cse_contacts c ON d.contact_id = c.id
   WHERE d.id = {doc_id};"""
    
    output = run_sql(sql, return_output=True)
    lines = output.strip().split('\n')
    
    if len(lines) < 2:
        return None
    
    parts = lines[1].split('\t')
    return {
        'id': int(parts[0]),
        'document_number': parts[1],
        'status': parts[2],
        'amount': float(parts[3]),
        'contact_name': parts[4],
        'issued_at': parts[5],
        'due_at': parts[6]
    }


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Akaunting Estimate Manager (Database)')
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # List customers command
    list_customers = subparsers.add_parser('list-customers', help='List existing customers')
    
    # List items command
    list_parser = subparsers.add_parser('list-items', help='List available items')
    
    # Create command
    create_parser = subparsers.add_parser('create', help='Create estimate')
    create_parser.add_argument('--customer', required=True, help='Customer name')
    create_parser.add_argument('--email', help='Customer email')
    create_parser.add_argument('--phone', help='Customer phone')
    create_parser.add_argument('--item', action='append', help='Item name (repeat for multiple)')
    create_parser.add_argument('--qty', type=float, action='append', help='Quantity (parallel with --item)')
    create_parser.add_argument('--price', type=float, action='append', help='Price (parallel with --item)')
    create_parser.add_argument('--notes', help='Estimate notes')
    create_parser.add_argument('--footer', help='Estimate footer (warranty, guarantee, etc.)')
    create_parser.add_argument('--due-days', type=int, default=14, help='Days until due (default: 14)')
    
    # Get command
    get_parser = subparsers.add_parser('get', help='Get estimate')
    get_parser.add_argument('id', type=int, help='Estimate ID')
    
    args = parser.parse_args()
    
    if args.command == 'list-customers':
        print("\n=== Existing Customers ===\n")
        sql = "SELECT id, name, email, phone FROM cse_contacts WHERE company_id = 1 ORDER BY name;"
        output = run_sql(sql, return_output=True)
        lines = output.strip().split('\n')[1:]  # Skip header
        if not lines or (len(lines) == 1 and not lines[0]):
            print("  No customers found")
        else:
            for line in lines:
                if line.strip():
                    parts = line.split('\t')
                    cid = parts[0]
                    cname = parts[1] if len(parts) > 1 else 'N/A'
                    cemail = parts[2] if len(parts) > 2 else ''
                    cphone = parts[3] if len(parts) > 3 else ''
                    print(f"  ID {cid}: {cname:30s} | {cemail:25s} | {cphone}")
        print()
    
    elif args.command == 'list-items':
        print("\n=== Available Items ===\n")
        items = list_items()
        for item in items:
            print(f"  {item['name']:40s} {item['price']}")
        print()
    
    elif args.command == 'create':
        if not args.item or not args.qty or not args.price:
            print("Error: Specify --item, --qty, and --price (all parallel)")
            sys.exit(1)
        
        if len(args.item) != len(args.qty) or len(args.item) != len(args.price):
            print("Error: Number of items, quantities, and prices must match")
            sys.exit(1)
        
        # Get or create customer
        contact_id, is_new = get_or_create_contact(args.customer, args.email or '', args.phone or '')
        if is_new:
            print(f"✓ New customer: {args.customer} (ID: {contact_id})")
        else:
            print(f"✓ Customer: {args.customer} (ID: {contact_id}) [existing]")
        
        # Build items list
        items = []
        for item_name, qty, price in zip(args.item, args.qty, args.price):
            item = get_item(item_name)
            if not item:
                print(f"✗ Item not found: {item_name}")
                sys.exit(1)
            items.append({
                'item_id': item['id'],
                'quantity': qty,
                'price': price
            })
            print(f"  • {item_name:30s} x{qty:3.0f} @ ${price:7.2f}")
        
        # Create estimate
        doc_id = create_estimate(contact_id, args.customer, items, args.notes or '', args.footer or '', args.due_days)
        print(f"\n✓ Estimate created: ID {doc_id}")
        
        # Show details
        est = get_estimate(doc_id)
        if est:
            print(f"  Document #: {est['document_number']}")
            print(f"  Customer:   {est['contact_name']}")
            print(f"  Amount:     ${est['amount']:.2f}")
            print(f"  Due:        {est['due_at']}")
            print(f"  Status:     {est['status']}")
            print(f"  URL:        http://209.97.146.66:8081/1/sales/estimates/{doc_id}")
    
    elif args.command == 'get':
        est = get_estimate(args.id)
        if est:
            print(f"\nEstimate #{est['document_number']}")
            print(f"  Customer: {est['contact_name']}")
            print(f"  Amount: ${est['amount']:.2f}")
            print(f"  Status: {est['status']}")
            print(f"  Issued: {est['issued_at']}")
            print(f"  Due: {est['due_at']}")
        else:
            print(f"Estimate {args.id} not found")
    
    elif not args.command:
        parser.print_help()


if __name__ == '__main__':
    main()
