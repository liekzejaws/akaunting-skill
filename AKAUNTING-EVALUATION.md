# Akaunting Application Evaluation & Architecture Analysis

**Date:** February 14, 2026  
**Version:** 1.0.0 (Fresh Install, v23.01 Base)  
**Scope:** Core feature assessment, missing functionality, modification opportunities

---

## Executive Summary

Akaunting is a **modular, Laravel-based accounting platform** with:
- ✅ Functional core (contacts, items, documents, banking)
- ✅ Generic document system (supports any doc type)
- ⚠️ API permission system with bugs (workaround: database direct access)
- ❌ **Missing:** Receipts, Purchase Orders, Credit Notes
- ❌ **Limited:** Reporting, custom fields, workflows
- ✅ **Extensible:** Module system, event listeners, customizable views

---

## Architecture Overview

### Directory Structure

```
/var/www/html/
├── app/
│   ├── Http/Controllers/
│   │   ├── Sales/        (Estimates, Invoices, Customers, Recurring)
│   │   ├── Purchases/    (Vendors, Bills, Purchases)
│   │   ├── Banking/      (Accounts, Transactions)
│   │   ├── Common/       (Items, Categories, Currencies)
│   │   ├── Api/          (REST API endpoints)
│   │   └── Portal/       (Customer portal views)
│   ├── Models/
│   │   ├── Document/     (Document base model - generic)
│   │   ├── Document.php  (Type: estimate, invoice, bill, purchase_order, receipt, credit_note)
│   │   └── DocumentItem.php, DocumentTotal.php, etc.
│   ├── Events/           (Document lifecycle events)
│   ├── Listeners/        (Event handlers)
│   ├── Jobs/             (Background tasks)
│   └── Notifications/    (Email, webhooks)
├── Modules/              (Pluggable modules)
│   ├── OfflinePayments/
│   └── PaypalStandard/
├── resources/views/      (Blade templates)
│   ├── sales/estimates/
│   ├── sales/invoices/
│   ├── purchases/
│   └── modules/
└── routes/               (Web & API routes)
```

### Core Models

**Document.php** - Generic document type supporting:
- `type` field: 'estimate', 'invoice', 'bill', 'receipt', 'credit_note', 'purchase_order'
- `status` field: 'draft', 'sent', 'viewed', 'accepted', 'rejected', 'canceled', 'completed'
- `contact_id`, `contact_name`, `amount`, `notes`, `footer`
- `created_at`, `updated_at`, `deleted_at`

**DocumentItem.php** - Line items with:
- `quantity`, `price`, `tax`, `discount_rate`, `total`
- Links to items (products/services)

**DocumentTotal.php** - Running totals:
- Subtotal, tax total, discount total, grand total

---

## Current Features

### ✅ Implemented & Working

**Sales:**
- Estimates (CRUD + PDF, EMAIL)
- Invoices (CRUD + PDF, EMAIL, mark as sent/viewed)
- Recurring Invoices (auto-generate)
- Customers (contacts with email/phone/address)

**Purchases:**
- Bills (CRUD, similar to invoices)
- Vendors (contacts for suppliers)
- Recurring Bills

**Banking:**
- Accounts (checking, savings, credit cards)
- Transactions (manual entry, categorized)
- Reconciliation (match transactions to bank feeds)

**Common:**
- Items (products/services with pricing)
- Categories (organization)
- Currencies (multi-currency support)
- Companies (multi-company support via `company_id`)

**Admin:**
- User management
- Settings (company info, email, notifications)
- Permissions (role-based, but buggy API enforcement)

---

## ❌ Missing Features (Development Opportunities)

### 1. **Receipts** (⭐ HIGH PRIORITY)

**What:** Point-of-sale receipts, cash transactions
- POS-style document (short, to-the-point, no email)
- Quick entry from mobile/tablet
- Receipt printer integration (thermal print format)
- Cash drawer integration
- Receipt history & reprinting

**Why:** Construction/field work often involves quick cash jobs needing receipts

**Database:** Ready (type='receipt' support exists in cse_documents)

**Implementation:** Add controller, views, print template

---

### 2. **Purchase Orders** (MEDIUM PRIORITY)

**What:** PO → Bill workflow
- Create PO from estimate/quote
- Track PO status (pending, received, invoiced)
- Link to vendor bills
- PO-to-invoice automation

**Why:** B2B businesses need procurement workflow

**Database:** Ready (type='purchase_order')

---

### 3. **Credit Notes / Returns** (MEDIUM PRIORITY)

**What:** Partial/full invoice reversals
- Create credit note from invoice
- Apply to future invoices
- Refund tracking

**Why:** Handling returns and corrections

**Database:** Ready (type='credit_note')

---

### 4. **Advanced Reporting** (LOW PRIORITY)

Currently missing:
- Profit & loss statement (by period)
- Balance sheet
- Cash flow forecast
- Aging reports (aged receivables, payables)
- Tax reports
- Custom report builder

---

### 5. **Customization Features**

- Custom fields (document, item, customer)
- Custom document templates (per-customer branding)
- Workflow automation (auto-send after payment, etc.)
- Webhooks (HTTP callbacks for events)
- Email templates (HTML editor)

---

## 🔧 Paywalled / Limited Features

### Current Limitations (Not Officially Paywalled, But Restricted)

1. **API Permission System** (BUGGY)
   - Middleware doesn't properly validate permissions
   - Workaround: Database direct access (implemented ✅)

2. **Module System** (Limited ecosystem)
   - Only 2 modules installed (payment gateways)
   - No receipt, PO, or reporting modules available
   - Possibility to build custom modules

3. **Customer Portal** (Exists but basic)
   - Customers can view/accept estimates
   - Cannot edit or provide feedback

4. **Export Formats** (CSV, JSON only)
   - No Excel/XLSX export
   - No scheduled exports
   - No API-driven data dumps

5. **Payment Gateway Integration** (Only 2 included)
   - PayPal Standard
   - Offline Payments (manual)
   - Missing: Stripe, Square, etc.

---

## Code Quality Assessment

### Strengths

✅ **Clean Architecture:**
- Separation of concerns (Models, Controllers, Views)
- Event-driven (DocumentCreated, DocumentSent, etc.)
- Service providers for dependency injection
- Blade templating (Laravel standard)

✅ **Database Design:**
- Normalized schemas with proper relationships
- Soft deletes (`deleted_at` field)
- Timestamps on all tables
- Generic document system (extensible to new types)

✅ **API Structure:**
- RESTful endpoints (`/api/documents`, `/api/contacts`, etc.)
- Consistent response format
- Error handling with meaningful status codes

### Weaknesses

❌ **Permission Middleware:**
- `ApiTokenAuthMiddleware` doesn't properly check permissions
- Role-based access not inherited correctly
- Workaround required (database direct access)

❌ **Incomplete Features:**
- No scheduled jobs for recurring operations (only models)
- Limited email templates (hardcoded layouts)
- No webhook system
- No custom field support

❌ **Limited Extensibility (for now):**
- Module system exists but not used much
- No plugin API for third-party developers
- Event listeners hardcoded to specific listeners

---

## Modification Points (For Claude Code)

### Easy (2-3 hours)

1. **Add Receipts:**
   - New controller: `SalesController@createReceipt`
   - New views: `sales/receipts/*`
   - New print template
   - Total: ~150 lines of code

2. **Add Receipt Printer Integration:**
   - ESC/POS format generator
   - Thermal printer API

3. **Fix API Permission Middleware:**
   - Check user roles + permissions table
   - Implement proper inheritance

### Medium (4-8 hours)

4. **Add Purchase Orders:**
   - Controller, views, models
   - PO-to-Bill conversion workflow
   - ~400 lines of code

5. **Add Credit Notes:**
   - Reverse invoice functionality
   - Link to original invoice
   - Refund tracking

6. **Add Advanced Reporting:**
   - Profit & Loss
   - Balance Sheet
   - Aging reports
   - ~600 lines of code + DB queries

### Hard (16+ hours)

7. **Custom Fields System:**
   - Dynamic field creation
   - Field validation rules
   - UI for adding fields
   - ~1000+ lines of code

8. **Webhook System:**
   - Event dispatch
   - HTTP callbacks
   - Retry logic
   - ~800 lines of code

---

## Database Readiness

The database **already supports** new document types:

```sql
-- Add receipt support (no migration needed)
INSERT INTO cse_documents (type, status, contact_id, contact_name, amount, issued_at, created_at, updated_at) 
VALUES ('receipt', 'completed', 1, 'Customer Name', 150.00, NOW(), NOW(), NOW());

-- Add PO support
INSERT INTO cse_documents (type, status, contact_id, contact_name, amount, issued_at, created_at, updated_at) 
VALUES ('purchase_order', 'pending', 1, 'Vendor Name', 500.00, NOW(), NOW(), NOW());

-- Add credit note support
INSERT INTO cse_documents (type, status, contact_id, contact_name, amount, issued_at, created_at, updated_at) 
VALUES ('credit_note', 'completed', 1, 'Customer Name', -100.00, NOW(), NOW(), NOW());
```

---

## API Endpoints (Current)

### Documents
- `GET /api/documents` - List all documents
- `GET /api/documents/{id}` - Get one document
- `POST /api/documents` - Create (✅ Working with database workaround)
- `PATCH /api/documents/{id}` - Update
- `DELETE /api/documents/{id}` - Delete

### Contacts
- `GET /api/contacts` - List customers/vendors
- `POST /api/contacts` - Create (⚠️ API broken, use database)
- `PATCH /api/contacts/{id}` - Update
- `DELETE /api/contacts/{id}` - Delete

### Items
- `GET /api/items` - List products/services (✅ Working)
- `POST /api/items` - Create products
- `PATCH /api/items/{id}` - Update
- `DELETE /api/items/{id}` - Delete

---

## Recommendations for Claude Code

### Phase 1: Quick Wins (This Sprint)

1. ✅ **Receipts Module** - Highest ROI for construction business
   - Add `SalesReceiptsController`
   - Create receipt views (thermal print format)
   - Add natural language creation: "receipt for $150 from John Smith"

2. ✅ **Fix API Permissions** - Unlock full API usage
   - Patch middleware to check roles + permissions
   - Verify permission inheritance works

3. ✅ **Receipt Printer Integration** - ESC/POS thermal format
   - Add receipt template engine
   - Support Bluetooth/USB thermal printers

### Phase 2: Business Features (Next Sprint)

4. **Purchase Orders** - Complete procurement workflow
5. **Credit Notes** - Handle returns and adjustments
6. **Advanced Reporting** - Profit & Loss, Cash Flow

### Phase 3: Long-term (Future)

7. **Custom Fields** - Allow customers to add own fields
8. **Webhook System** - External integrations
9. **Payment Gateway Integration** - Stripe, Square, etc.

---

## Files to Review

**For Understanding the Codebase:**
- `/var/www/html/app/Http/Controllers/Sales/Invoices.php` - Template for new controllers
- `/var/www/html/app/Models/Document/Document.php` - Generic document model
- `/var/www/html/resources/views/sales/invoices/` - Blade templates

**For Implementation:**
- Copy `Invoices.php` → `Receipts.php` (rename classes)
- Copy invoice views → receipt views
- Add receipt routes to `/routes/web.php`
- Add print template: `resources/views/sales/receipts/print.blade.php`

---

## Next Steps

1. **Claude Code:** Review this doc
2. **Review:** `/var/www/html/app/Http/Controllers/Sales/Invoices.php` as template
3. **Implement:** Receipts module (2-3 hour sprint)
4. **Test:** Create receipt via CLI, verify in database, print layout
5. **Document:** Update `RECEIPTS-FEATURE-PLAN.md` with implementation details

---

**Status:** Ready for Claude Code to build  
**Blocker:** None (database ready, architecture ready)  
**Timeline:** Receipts can be live in 3-4 hours

