#!/usr/bin/env python3
"""
User Onboarding & Preferences Manager
Saves customer preferences when creating first estimate
Allows customization of standard notes, footers, and defaults
"""

import json
import os
import sys
from pathlib import Path

TEMPLATES_FILE = '/root/clawd/skills/akaunting/estimate-templates.json'


def load_templates():
    """Load existing templates"""
    if os.path.exists(TEMPLATES_FILE):
        with open(TEMPLATES_FILE, 'r') as f:
            return json.load(f)
    return {'companies': {}, 'users': {}}


def save_templates(templates):
    """Save templates to file"""
    with open(TEMPLATES_FILE, 'w') as f:
        json.dump(templates, f, indent=2)


def get_input(prompt, default=None):
    """Get user input with optional default"""
    if default:
        display = f"{prompt} [{default}]: "
    else:
        display = f"{prompt}: "
    
    value = input(display).strip()
    return value if value else default


def multiline_input(prompt):
    """Get multi-line input (Ctrl+D to finish)"""
    print(f"{prompt} (Ctrl+D when done):")
    lines = []
    try:
        while True:
            line = input()
            lines.append(line)
    except EOFError:
        pass
    return '\n'.join(lines).strip()


def onboard_new_user():
    """Interactive onboarding for new customer"""
    templates = load_templates()
    
    print("\n" + "="*70)
    print("CUSTOMER ONBOARDING - First Estimate Setup")
    print("="*70 + "\n")
    
    # Get customer info
    customer_name = get_input("Customer name")
    if not customer_name:
        print("✗ Customer name required")
        sys.exit(1)
    
    # Check if already exists
    customer_key = customer_name.lower().replace(' ', '_')
    if customer_key in templates['users']:
        print(f"✓ Customer '{customer_name}' already exists (updating preferences)")
        user = templates['users'][customer_key]
    else:
        print(f"✓ New customer: {customer_name}")
        user = {
            'name': customer_name,
            'preferences': {
                'notes_override': None,
                'footer_override': None,
                'default_due_days': 30
            }
        }
    
    # Get optional contact info
    print("\nOptional contact info:")
    email = get_input("  Email", user.get('email', ''))
    phone = get_input("  Phone", user.get('phone', ''))
    address = get_input("  Address/Location", user.get('address', ''))
    
    # Ask about custom notes/footer
    print("\n" + "-"*70)
    print("Estimate Template Preferences")
    print("-"*70)
    
    use_standard = get_input("\nUse standard company notes/footer? (y/n)", "y").lower() == 'y'
    
    if not use_standard:
        print("\nEnter custom notes for this customer's estimates:")
        custom_notes = multiline_input("Custom notes")
        
        print("\nEnter custom footer (warranty, guarantee, etc.):")
        custom_footer = multiline_input("Custom footer")
        
        user['preferences']['notes_override'] = custom_notes if custom_notes else None
        user['preferences']['footer_override'] = custom_footer if custom_footer else None
    else:
        user['preferences']['notes_override'] = None
        user['preferences']['footer_override'] = None
    
    # Due days preference
    due_days = get_input("Default days until due", "30")
    try:
        user['preferences']['default_due_days'] = int(due_days)
    except ValueError:
        user['preferences']['default_due_days'] = 30
    
    # Notes field
    internal_notes = get_input("Internal notes (e.g., special handling, contact preferences)", "")
    if internal_notes:
        user['notes'] = internal_notes
    
    # Save to templates
    user['email'] = email
    user['phone'] = phone
    user['address'] = address
    user['first_onboarded'] = user.get('first_onboarded', Path.cwd().as_posix())
    
    templates['users'][customer_key] = user
    save_templates(templates)
    
    # Display confirmation
    print("\n" + "="*70)
    print(f"✓ Customer '{customer_name}' onboarded successfully!")
    print("="*70)
    print(f"\nCustomer Key: {customer_key}")
    print(f"Email: {email or 'Not provided'}")
    print(f"Phone: {phone or 'Not provided'}")
    print(f"Address: {address or 'Not provided'}")
    print(f"Default Due Days: {user['preferences']['default_due_days']}")
    print(f"Custom Notes: {'Yes' if user['preferences']['notes_override'] else 'No (using company standard)'}")
    print(f"Custom Footer: {'Yes' if user['preferences']['footer_override'] else 'No (using company standard)'}")
    print("\nWhen creating estimates for this customer, use:")
    print(f"  --customer \"{customer_name}\"")
    print()


def show_user(customer_name):
    """Display saved preferences for a customer"""
    templates = load_templates()
    customer_key = customer_name.lower().replace(' ', '_')
    
    if customer_key not in templates['users']:
        print(f"✗ Customer '{customer_name}' not found")
        sys.exit(1)
    
    user = templates['users'][customer_key]
    
    print(f"\n{'='*70}")
    print(f"Customer: {user['name']}")
    print(f"{'='*70}")
    print(f"Email: {user.get('email', 'Not provided')}")
    print(f"Phone: {user.get('phone', 'Not provided')}")
    print(f"Address: {user.get('address', 'Not provided')}")
    print(f"Notes: {user.get('notes', 'None')}")
    print(f"\nPreferences:")
    print(f"  Default Due Days: {user['preferences']['default_due_days']}")
    if user['preferences']['notes_override']:
        print(f"  Custom Notes: YES")
        print(f"    {user['preferences']['notes_override'][:60]}...")
    else:
        print(f"  Custom Notes: NO (using company standard)")
    
    if user['preferences']['footer_override']:
        print(f"  Custom Footer: YES")
        print(f"    {user['preferences']['footer_override'][:60]}...")
    else:
        print(f"  Custom Footer: NO (using company standard)")
    print()


def list_users():
    """List all onboarded customers"""
    templates = load_templates()
    users = templates.get('users', {})
    
    if not users:
        print("No customers onboarded yet")
        return
    
    print(f"\n{'='*70}")
    print(f"Onboarded Customers ({len(users)} total)")
    print(f"{'='*70}")
    for key, user in sorted(users.items()):
        email = user.get('email', 'N/A')
        location = user.get('address', 'N/A')
        print(f"  {user['name']:30s} | {email:25s} | {location}")
    print()


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Customer Onboarding & Preferences')
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Onboard command
    subparsers.add_parser('onboard', help='Onboard new customer')
    
    # Show command
    show_parser = subparsers.add_parser('show', help='Show customer preferences')
    show_parser.add_argument('customer', help='Customer name')
    
    # List command
    subparsers.add_parser('list', help='List all customers')
    
    args = parser.parse_args()
    
    if args.command == 'onboard':
        onboard_new_user()
    elif args.command == 'show':
        show_user(args.customer)
    elif args.command == 'list':
        list_users()
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
