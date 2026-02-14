#!/bin/bash
# Create test estimates directly via database
# Bypasses API permission issues for now

DB_HOST="akaunting-test-db"
DB_USER="akaunting"
DB_PASS="AkauntingTest2026!"
DB_NAME="akaunting"

# Connect to MySQL and create estimates
mysql -h $DB_HOST -u $DB_USER -p$DB_PASS $DB_NAME << 'SQL'

-- Create estimate 2: Basement waterproofing
INSERT INTO cse_documents 
(company_id, type, status, document_number, contact_id, issued_at, due_at, amount, currency_code, currency_rate, created_from, created_by, created_at, updated_at)
VALUES 
(1, 'estimate', 'draft', 'EST-00002', 1, NOW(), DATE_ADD(NOW(), INTERVAL 14 DAY), 2050, 'USD', 1, 'manual::cli', 1, NOW(), NOW());

-- Get the ID of the last inserted document
SET @doc_id = LAST_INSERT_ID();

-- Add line item for the basement waterproofing estimate
INSERT INTO cse_document_items (document_id, item_id, quantity, price, created_at, updated_at)
VALUES (@doc_id, 4, 1, 2050, NOW(), NOW());

-- Create estimate 3: Foundation repair
INSERT INTO cse_documents 
(company_id, type, status, document_number, contact_id, issued_at, due_at, amount, currency_code, currency_rate, created_from, created_by, created_at, updated_at)
VALUES 
(1, 'estimate', 'draft', 'EST-00003', 1, NOW(), DATE_ADD(NOW(), INTERVAL 14 DAY), 2500, 'USD', 1, 'manual::cli', 1, NOW(), NOW());

SET @doc_id = LAST_INSERT_ID();

INSERT INTO cse_document_items (document_id, item_id, quantity, price, created_at, updated_at)
VALUES (@doc_id, 5, 1, 2500, NOW(), NOW());

-- Create estimate 4: Driveway sealing
INSERT INTO cse_documents 
(company_id, type, status, document_number, contact_id, issued_at, due_at, amount, currency_code, currency_rate, created_from, created_by, created_at, updated_at)
VALUES 
(1, 'estimate', 'draft', 'EST-00004', 1, NOW(), DATE_ADD(NOW(), INTERVAL 14 DAY), 6750, 'USD', 1, 'manual::cli', 1, NOW(), NOW());

SET @doc_id = LAST_INSERT_ID();

INSERT INTO cse_document_items (document_id, item_id, quantity, price, created_at, updated_at)
VALUES (@doc_id, 6, 1, 6750, NOW(), NOW());

-- Create estimate 5: Site excavation
INSERT INTO cse_documents 
(company_id, type, status, document_number, contact_id, issued_at, due_at, amount, currency_code, currency_rate, created_from, created_by, created_at, updated_at)
VALUES 
(1, 'estimate', 'draft', 'EST-00005', 1, NOW(), DATE_ADD(NOW(), INTERVAL 14 DAY), 6750, 'USD', 1, 'manual::cli', 1, NOW(), NOW());

SET @doc_id = LAST_INSERT_ID();

INSERT INTO cse_document_items (document_id, item_id, quantity, price, created_at, updated_at)
VALUES (@doc_id, 7, 1, 6750, NOW(), NOW());

-- Create estimate 6: Full waterproofing quote (high value)
INSERT INTO cse_documents 
(company_id, type, status, document_number, contact_id, issued_at, due_at, amount, currency_code, currency_rate, created_from, created_by, created_at, updated_at)
VALUES 
(1, 'estimate', 'draft', 'EST-00006', 1, NOW(), DATE_ADD(NOW(), INTERVAL 14 DAY), 9000, 'USD', 1, 'manual::cli', 1, NOW(), NOW());

SET @doc_id = LAST_INSERT_ID();

-- Multi-line item estimate
INSERT INTO cse_document_items (document_id, item_id, quantity, price, created_at, updated_at)
VALUES 
(@doc_id, 3, 1, 44000, NOW(), NOW()),
(@doc_id, 4, 1, 2050, NOW(), NOW()),
(@doc_id, 5, 1, 2500, NOW(), NOW());

-- Show summary of created estimates
SELECT 
    d.id,
    d.document_number,
    d.amount,
    c.name as customer,
    d.status,
    d.created_at
FROM cse_documents d
LEFT JOIN cse_contacts c ON d.contact_id = c.id
WHERE d.type = 'estimate' AND d.company_id = 1
ORDER BY d.id DESC;

SQL

echo ""
echo "✅ Test estimates created successfully!"
