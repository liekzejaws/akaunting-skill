#!/usr/bin/env python3
"""
Smart Estimate Creator - Uses saved customer preferences
Automatically applies notes, footer, and other preferences when creating estimates
"""

import subprocess
import json
import sys
import os
from pathlib import Path

TEMPLATES_FILE = '/root/clawd/skills/akaunting/estimate-templates.json'


def load_templates():
    """Load saved templates"""
    if os.path.exists(TEMPLATES_FILE):
        with open(TEMPLATES_FILE, 'r') as f:
            return json.load(f)
    return {'companies': {}, 'users': {}}


def get_company_defaults():
    """Get company (John Murphy Construction) defaults"""
    templates = load_templates()
    company = templates['companies'].get('john_murphy_construction', {})
    return {
        'standard_note': company.get('standard_note', ''),
        'standard_footer': company.get('standard_footer', ''),
        'default_due_days': company.get('default_due_days', 30)
    }


def get_customer_prefs(customer_name):
    """Get saved preferences for a customer"""
    templates = load_templates()
    customer_key = customer_name.lower().replace(' ', '_')
    
    if customer_key in templates['users']:
        user = templates['users'][customer_key]
        prefs = user.get('preferences', {})
        
        # Merge with company defaults
        defaults = get_company_defaults()
        
        return {
            'notes': prefs.get('notes_override') or defaults['standard_note'],
            'footer': prefs.get('footer_override') or defaults['standard_footer'],
            'due_days': prefs.get('default_due_days', defaults['default_due_days']),
            'address': user.get('address', '')
        }
    else:
        # First time - return company defaults
        defaults = get_company_defaults()
        return {
            'notes': defaults['standard_note'],
            'footer': defaults['standard_footer'],
            'due_days': defaults['default_due_days'],
            'address': ''
        }


def build_estimate_command(customer_name, items, prefs, custom_notes=None, custom_footer=None, due_days=None):
    """Build the estimate-database-cli.py command with preferences"""
    
    # Use provided values or fall back to preferences
    notes = custom_notes if custom_notes else prefs['notes']
    footer = custom_footer if custom_footer else prefs['footer']
    due = due_days if due_days else prefs['due_days']
    
    # Build base command
    cmd = [
        'python3',
        '/root/clawd/skills/akaunting/scripts/estimate-database-cli.py',
        'create',
        '--customer', customer_name,
    ]
    
    # Add items (repeating --item, --qty, --price groups)
    for item in items:
        cmd.extend(['--item', item['name']])
        cmd.extend(['--qty', str(item['qty'])])
        cmd.extend(['--price', str(item['price'])])
    
    # Add notes and footer
    if notes:
        cmd.extend(['--notes', notes])
    if footer:
        cmd.extend(['--footer', footer])
    
    # Add due days
    cmd.extend(['--due-days', str(due)])
    
    return cmd


def create_estimate(customer_name, items, custom_notes=None, custom_footer=None, due_days=None):
    """
    Create estimate with smart preferences
    
    Args:
        customer_name: Name of customer
        items: List of {'name': str, 'qty': float, 'price': float}
        custom_notes: Override saved notes (optional)
        custom_footer: Override saved footer (optional)
        due_days: Override due days (optional)
    """
    print(f"\n{'='*70}")
    print(f"Creating Estimate for: {customer_name}")
    print(f"{'='*70}\n")
    
    # Get customer preferences
    prefs = get_customer_prefs(customer_name)
    
    print(f"Using preferences:")
    print(f"  Address: {prefs['address'] or 'None'}")
    print(f"  Due Days: {prefs['due_days']}")
    print(f"  Custom Notes: {'Yes' if custom_notes else 'No'}")
    print(f"  Custom Footer: {'Yes' if custom_footer else 'No'}")
    print()
    
    # Build and run command
    cmd = build_estimate_command(customer_name, items, prefs, custom_notes, custom_footer, due_days)
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"✗ Error: {result.stderr}")
        sys.exit(1)
    
    print(result.stdout)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Smart Estimate Creator with Preferences')
    parser.add_argument('customer', help='Customer name')
    parser.add_argument('--item', action='append', help='Item name (repeat for multiple)')
    parser.add_argument('--qty', type=float, action='append', help='Quantity')
    parser.add_argument('--price', type=float, action='append', help='Price')
    parser.add_argument('--notes', help='Override saved notes')
    parser.add_argument('--footer', help='Override saved footer')
    parser.add_argument('--due-days', type=int, help='Override due days')
    
    args = parser.parse_args()
    
    if not args.item or not args.qty or not args.price:
        print("Error: Specify --item, --qty, and --price (all parallel)")
        sys.exit(1)
    
    if len(args.item) != len(args.qty) or len(args.item) != len(args.price):
        print("Error: Number of items, quantities, and prices must match")
        sys.exit(1)
    
    # Build items list
    items = []
    for name, qty, price in zip(args.item, args.qty, args.price):
        items.append({'name': name, 'qty': qty, 'price': price})
    
    # Create estimate
    create_estimate(args.customer, items, args.notes, args.footer, args.due_days)


if __name__ == '__main__':
    main()
