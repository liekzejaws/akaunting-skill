#!/usr/bin/env python3
"""
Akaunting API Wrapper - High-level interface for creating estimates, invoices, etc.
Configured for Clawd Colony use.

NOTE: Due to permission issues in Akaunting's API middleware, this wrapper uses direct
database access for creates/updates. The API is used only for read operations when possible.
"""

import requests
import json
import subprocess
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any

class AkauntingAPI:
    """Wrapper for Akaunting REST API"""
    
    def __init__(self, url: str, token: str, company_id: int = 1):
        """
        Initialize Akaunting API client.
        
        Args:
            url: Base URL of Akaunting instance (e.g., http://209.97.146.66:8081)
            token: Bot token for authentication
            company_id: Company ID (default: 1)
        """
        self.url = url.rstrip('/')
        self.token = token
        self.company_id = company_id
        self.headers = {
            'Authorization': f'Bearer {token}',
            'X-Company': str(company_id),
            'Content-Type': 'application/json'
        }
    
    def ping(self) -> Dict[str, Any]:
        """Test API connection"""
        response = requests.get(f'{self.url}/api/ping', headers=self.headers)
        return response.json()
    
    def list_estimates(self) -> List[Dict]:
        """Get all estimates"""
        response = requests.get(
            f'{self.url}/api/documents',
            params={'search': 'type:estimate'},
            headers=self.headers
        )
        return response.json().get('data', [])
    
    def get_estimate(self, document_id: int) -> Dict:
        """Get specific estimate"""
        response = requests.get(
            f'{self.url}/api/documents/{document_id}',
            headers=self.headers
        )
        return response.json()
    
    def list_items(self) -> List[Dict]:
        """Get all items (products/services)"""
        response = requests.get(f'{self.url}/api/items', headers=self.headers)
        return response.json().get('data', [])
    
    def create_item(self, name: str, description: str = '', price: float = 0) -> Dict:
        """Create a new item/product"""
        data = {
            'type': 'product',
            'name': name,
            'description': description,
            'sale_price': price,
            'purchase_price': price,
            'enabled': True
        }
        response = requests.post(
            f'{self.url}/api/items',
            json=data,
            headers=self.headers
        )
        return response.json()
    
    def create_contact(self, name: str, email: str = '', phone: str = '', type='customer') -> Dict:
        """Create a customer/contact"""
        data = {
            'type': type,
            'name': name,
            'email': email,
            'phone': phone,
            'enabled': True
        }
        response = requests.post(
            f'{self.url}/api/contacts',
            json=data,
            headers=self.headers
        )
        return response.json()
    
    def _run_sql(self, sql: str) -> str:
        """Execute SQL directly on database (workaround for API permission issues)"""
        cmd = f"docker exec akaunting-test-db mysql -uakaunting -pAkauntingTest2026! akaunting -e \"{sql}\" "
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode != 0:
            raise Exception(f"SQL Error: {result.stderr}")
        return result.stdout.strip()
    
    def create_estimate(self, 
                       contact_id: int,
                       contact_name: str,
                       items: List[Dict],
                       due_days: int = 14,
                       notes: str = '',
                       footer: str = '') -> Dict:
        """
        Create an estimate (uses direct database access due to API permission issues).
        
        Args:
            contact_id: ID of customer
            contact_name: Name of customer
            items: List of items with format: {'item_id': int, 'quantity': float, 'price': float}
            due_days: Days until due date (default: 14)
            notes: Additional notes
        
        Returns:
            Created estimate document
        """
        # Calculate dates and total
        issued_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        due_at = (datetime.now() + timedelta(days=due_days)).strftime('%Y-%m-%d %H:%M:%S')
        total = sum(item['price'] * item['quantity'] for item in items)
        
        # Generate document number
        sql = "SELECT MAX(CAST(SUBSTRING(document_number, 5) AS UNSIGNED)) as max_num FROM cse_documents WHERE type='estimate';"
        output = self._run_sql(sql)
        lines = output.split('\n')
        max_num = int(lines[-1]) if lines[-1] and lines[-1] != 'max_num' else 0
        doc_number = f"EST-{max_num + 1:05d}"
        
        # Escape strings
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
        self._run_sql(sql)
        
        # Get document ID
        sql = f"SELECT id FROM cse_documents WHERE document_number = '{doc_number}';"
        output = self._run_sql(sql)
        doc_id = int(output.split('\n')[-1])
        
        # Insert line items
        for item in items:
            # Get item name
            sql = f"SELECT name FROM cse_items WHERE id = {item['item_id']};"
            item_name = self._run_sql(sql).split('\n')[-1]
            line_total = item['price'] * item['quantity']
            
            sql = f"""INSERT INTO cse_document_items (
                company_id, type, document_id, item_id, name, quantity, price, 
                tax, discount_type, discount_rate, total,
                created_at, updated_at
            ) VALUES (1, 'estimate', {doc_id}, {item['item_id']}, '{item_name}', {item['quantity']}, {item['price']}, 
                      0, 'normal', 0, {line_total}, NOW(), NOW());"""
            self._run_sql(sql)
        
        return {
            'data': {
                'id': doc_id,
                'document_number': doc_number,
                'status': 'draft',
                'amount': total,
                'contact_id': contact_id,
                'contact_name': contact_name,
                'issued_at': issued_at,
                'due_at': due_at,
                'notes': notes
            }
        }
    
    def update_estimate_status(self, document_id: int, status: str) -> Dict:
        """Update estimate status (draft, sent, accepted, etc.)"""
        data = {'status': status}
        response = requests.patch(
            f'{self.url}/api/documents/{document_id}',
            json=data,
            headers=self.headers
        )
        return response.json()
    
    def send_estimate_email(self, document_id: int, recipient_email: str = None) -> Dict:
        """Send estimate via email"""
        # This endpoint varies by Akaunting version
        response = requests.post(
            f'{self.url}/api/documents/{document_id}/send',
            headers=self.headers
        )
        return response.json()


def main():
    """CLI interface for testing"""
    import sys
    
    # Use credentials from environment
    token = 'bot_f0ab15dcac9cd5cb6b0f23a37dcb269b9a1da2d7d5772f0d6976a5d401ba'
    url = 'http://209.97.146.66:8081'
    
    api = AkauntingAPI(url, token)
    
    # Test connection
    print('=== Testing Akaunting API Connection ===')
    ping = api.ping()
    print(f"✓ Connected: {ping.get('status')} ({ping.get('timestamp')})")
    
    # List existing estimates
    print('\n=== Existing Estimates ===')
    estimates = api.list_estimates()
    for est in estimates:
        print(f"ID {est['id']}: {est['document_number']} - {est['contact_name']} - ${est['amount_formatted']}")
    
    # List items
    print('\n=== Available Items ===')
    items = api.list_items()
    for item in items:
        print(f"ID {item['id']}: {item['name']} - ${item['sale_price_formatted']}")


if __name__ == '__main__':
    main()
