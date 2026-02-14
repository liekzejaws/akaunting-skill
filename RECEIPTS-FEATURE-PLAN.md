# Receipts Module - Detailed Implementation Plan for Claude Code

**Priority:** ⭐⭐⭐ (HIGH - Highest ROI for John Murphy Construction)  
**Timeline:** 3-4 hours  
**Difficulty:** Medium (copy invoice pattern, adapt for POS)  
**Status:** Ready for implementation

---

## Why Receipts?

Construction field work needs:
- Quick cash job documentation (e.g., "paid $150 cash for soil test")
- Receipt printing on thermal printer (receipt paper, not letter)
- POS-style workflow (fast, no email)
- Customer copy + business copy
- Record for accounting

---

## Database Schema

**Already ready in `cse_documents` table:**
```sql
-- Receipts use the same Document model
INSERT INTO cse_documents (
  company_id, type, document_number, status, 
  contact_id, contact_name, amount, 
  currency_code, currency_rate,
  notes, footer, issued_at, due_at,
  created_at, updated_at
) VALUES (
  1, 'receipt', 'REC-00001', 'completed',
  1, 'Customer Name', 150.00,
  'USD', 1,
  'Soil test - 3 samples', NULL, NOW(), NULL,
  NOW(), NOW()
);

-- Receipt items (same DocumentItem model)
INSERT INTO cse_document_items (
  company_id, type, document_id, item_id, name,
  quantity, price, tax, discount_type, discount_rate, total,
  created_at, updated_at
) VALUES (
  1, 'receipt', <doc_id>, <item_id>, 'Service Name',
  1, 150.00, 0, 'normal', 0, 150.00,
  NOW(), NOW()
);
```

**No new database tables needed.** Type='receipt' already supported.

---

## File Structure to Create

```
/var/www/html/
├── app/Http/Controllers/Sales/
│   └── Receipts.php                    (NEW - 180 lines)
├── resources/views/sales/receipts/
│   ├── index.blade.php                 (NEW - 80 lines, list receipts)
│   ├── create.blade.php                (NEW - 120 lines, quick entry form)
│   ├── edit.blade.php                  (NEW - 100 lines, edit draft)
│   ├── print.blade.php                 (NEW - 120 lines, thermal format)
│   └── show.blade.php                  (NEW - 60 lines, view receipt)
├── routes/
│   └── web.php                         (MODIFY - add receipt routes)
└── app/Jobs/
    └── PrintReceipt.php                (NEW OPTIONAL - async print job)
```

---

## Implementation Steps

### Step 1: Create Receipts Controller

**File:** `/var/www/html/app/Http/Controllers/Sales/Receipts.php`

```php
<?php

namespace App\Http\Controllers\Sales;

use App\Abstracts\Http\Controller;
use App\Models\Common\Item;
use App\Models\Document\Document;
use App\Models\Auth\Permission;
use App\Http\Requests\Common\Document as Request;
use Illuminate\Http\Request as HttpRequest;

class Receipts extends Controller
{
    /**
     * Display a listing of receipts.
     */
    public function index()
    {
        // Authorization
        $this->authorize('read-sales-estimates');  // Reuse estimate permission
        
        // Fetch receipts (type='receipt')
        $receipts = Document::where('type', 'receipt')
            ->where('company_id', auth()->user()->company_id)
            ->orderBy('created_at', 'desc')
            ->paginate();
        
        return view('sales.receipts.index', compact('receipts'));
    }

    /**
     * Show receipt create form.
     */
    public function create()
    {
        $this->authorize('create-sales-estimates');
        
        $customers = auth()->user()->company->contacts()
            ->where('type', 'customer')
            ->get();
        
        $items = Item::where('company_id', auth()->user()->company_id)
            ->where('enabled', 1)
            ->get();
        
        return view('sales.receipts.create', compact('customers', 'items'));
    }

    /**
     * Store receipt in database.
     */
    public function store(Request $request)
    {
        $this->authorize('create-sales-estimates');
        
        // Create document
        $document = Document::create([
            'company_id' => auth()->user()->company_id,
            'type' => 'receipt',
            'status' => 'completed',
            'document_number' => $this->getNextReceiptNumber(),
            'contact_id' => $request->contact_id,
            'contact_name' => $request->contact_name,
            'amount' => $request->total,
            'currency_code' => auth()->user()->company->currency_code,
            'currency_rate' => 1,
            'notes' => $request->notes,
            'issued_at' => now(),
        ]);
        
        // Add line items
        foreach ($request->items as $item_data) {
            $item = Item::find($item_data['item_id']);
            $total = $item_data['quantity'] * $item_data['price'];
            
            $document->items()->create([
                'company_id' => auth()->user()->company_id,
                'type' => 'receipt',
                'item_id' => $item->id,
                'name' => $item->name,
                'quantity' => $item_data['quantity'],
                'price' => $item_data['price'],
                'tax' => 0,
                'discount_type' => 'normal',
                'discount_rate' => 0,
                'total' => $total,
            ]);
        }
        
        return redirect()
            ->route('sales.receipts.show', $document->id)
            ->with('success', trans('messages.success.created', ['type' => 'Receipt']));
    }

    /**
     * Display receipt.
     */
    public function show(Document $document)
    {
        $this->authorize('read-sales-estimates');
        $this->verifyResourceBelongsToCompany($document);
        
        abort_if($document->type !== 'receipt', 404);
        
        return view('sales.receipts.show', compact('document'));
    }

    /**
     * Print receipt (thermal format).
     */
    public function print(Document $document)
    {
        $this->authorize('read-sales-estimates');
        $this->verifyResourceBelongsToCompany($document);
        
        abort_if($document->type !== 'receipt', 404);
        
        return view('sales.receipts.print', compact('document'))
            ->with('printing', true);
    }

    /**
     * Delete receipt.
     */
    public function destroy(Document $document)
    {
        $this->authorize('delete-sales-estimates');
        $this->verifyResourceBelongsToCompany($document);
        
        abort_if($document->type !== 'receipt', 404);
        
        $document->delete();
        
        return response()->json([
            'status' => 'success',
            'message' => trans('messages.success.deleted', ['type' => 'Receipt'])
        ]);
    }

    /**
     * Generate next receipt number.
     */
    private function getNextReceiptNumber()
    {
        $company_id = auth()->user()->company_id;
        
        $last = Document::where('type', 'receipt')
            ->where('company_id', $company_id)
            ->latest('id')
            ->first();
        
        $number = $last ? intval(substr($last->document_number, 4)) + 1 : 1;
        
        return 'REC-' . str_pad($number, 5, '0', STR_PAD_LEFT);
    }
}
```

### Step 2: Create Views

#### **2.1 Index View** - List receipts

**File:** `/var/www/html/resources/views/sales/receipts/index.blade.php`

```blade
<x-layouts.admin>
    <x-slot name="title">@lang('labels.receipt', ['count' => 2])</x-slot>

    <div class="container-xl">
        <div class="page-wrapper">
            <!-- Header -->
            <div class="page-header d-print-none">
                <div class="row align-items-center">
                    <div class="col">
                        <h2 class="page-title">@lang('labels.receipt', ['count' => 2])</h2>
                    </div>
                    <div class="col-auto ms-auto d-print-none">
                        <a href="{{ route('sales.receipts.create') }}" class="btn btn-primary">
                            <i class="icon icon-plus"></i>
                            @lang('buttons.new_receipt')
                        </a>
                    </div>
                </div>
            </div>
        </div>

        <!-- Content -->
        <div class="page-wrapper">
            <div class="row">
                <div class="col">
                    <table class="table table-vcenter table-bordered table-sm">
                        <thead>
                            <tr>
                                <th>@lang('labels.receipt_number')</th>
                                <th>@lang('labels.customer')</th>
                                <th>@lang('labels.date')</th>
                                <th class="text-right">@lang('labels.amount')</th>
                                <th>@lang('labels.actions')</th>
                            </tr>
                        </thead>
                        <tbody>
                            @forelse($receipts as $receipt)
                                <tr>
                                    <td><strong>{{ $receipt->document_number }}</strong></td>
                                    <td>{{ $receipt->contact_name }}</td>
                                    <td>{{ $receipt->issued_at->format('M d, Y') }}</td>
                                    <td class="text-right">{{ money($receipt->amount, $receipt->currency_code) }}</td>
                                    <td>
                                        <a href="{{ route('sales.receipts.print', $receipt->id) }}" class="btn btn-sm btn-icon" target="_blank">
                                            <i class="icon icon-printer"></i>
                                        </a>
                                        <form method="POST" action="{{ route('sales.receipts.destroy', $receipt->id) }}" style="display:inline;">
                                            @csrf
                                            @method('DELETE')
                                            <button type="submit" class="btn btn-sm btn-icon" onclick="return confirm('Delete?');">
                                                <i class="icon icon-trash"></i>
                                            </button>
                                        </form>
                                    </td>
                                </tr>
                            @empty
                                <tr>
                                    <td colspan="5" class="text-center py-4">@lang('messages.empty')</td>
                                </tr>
                            @endforelse
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>
</x-layouts.admin>
```

#### **2.2 Create View** - Quick receipt entry

**File:** `/var/www/html/resources/views/sales/receipts/create.blade.php`

```blade
<x-layouts.admin>
    <x-slot name="title">@lang('buttons.new_receipt')</x-slot>

    <div class="container-xl">
        <div class="page-wrapper">
            <form method="POST" action="{{ route('sales.receipts.store') }}" class="form">
                @csrf

                <div class="row">
                    <div class="col-md-6">
                        <!-- Customer -->
                        <div class="mb-3">
                            <label class="form-label">@lang('labels.customer')</label>
                            <select name="contact_id" class="form-control" required>
                                <option value="">-- Select Customer --</option>
                                @foreach($customers as $customer)
                                    <option value="{{ $customer->id }}">{{ $customer->name }}</option>
                                @endforeach
                            </select>
                        </div>

                        <!-- Customer Name (fallback) -->
                        <div class="mb-3">
                            <label class="form-label">@lang('labels.contact_name')</label>
                            <input type="text" name="contact_name" class="form-control" required>
                        </div>
                    </div>

                    <div class="col-md-6">
                        <!-- Notes -->
                        <div class="mb-3">
                            <label class="form-label">@lang('labels.notes')</label>
                            <textarea name="notes" class="form-control" rows="4"></textarea>
                        </div>
                    </div>
                </div>

                <!-- Line Items -->
                <div class="card">
                    <div class="card-header">
                        <h3 class="card-title">@lang('labels.items')</h3>
                    </div>
                    <div class="table-responsive">
                        <table class="table table-bordered table-sm" id="items-table">
                            <thead>
                                <tr>
                                    <th>@lang('labels.item')</th>
                                    <th style="width: 80px;">@lang('labels.quantity')</th>
                                    <th style="width: 100px;">@lang('labels.price')</th>
                                    <th style="width: 100px;">@lang('labels.total')</th>
                                    <th style="width: 50px;"></th>
                                </tr>
                            </thead>
                            <tbody>
                                <tr class="item-row">
                                    <td>
                                        <select name="items[0][item_id]" class="form-control item-select">
                                            <option value="">-- Select Item --</option>
                                            @foreach($items as $item)
                                                <option value="{{ $item->id }}" data-price="{{ $item->sale_price }}">
                                                    {{ $item->name }}
                                                </option>
                                            @endforeach
                                        </select>
                                    </td>
                                    <td><input type="number" name="items[0][quantity]" class="form-control qty" value="1" step="0.01"></td>
                                    <td><input type="number" name="items[0][price]" class="form-control price" step="0.01"></td>
                                    <td><span class="item-total">0.00</span></td>
                                    <td><button type="button" class="btn btn-sm btn-danger remove-row">✕</button></td>
                                </tr>
                            </tbody>
                        </table>
                    </div>
                    <div class="card-footer text-right">
                        <button type="button" class="btn btn-secondary" id="add-item">+ Add Item</button>
                        <div class="mt-3">
                            <strong>Total: $<span id="receipt-total">0.00</span></strong>
                        </div>
                    </div>
                </div>

                <!-- Submit -->
                <div class="form-footer">
                    <button type="submit" class="btn btn-primary">@lang('buttons.save_receipt')</button>
                    <input type="hidden" name="total" id="total-amount">
                </div>
            </form>
        </div>
    </div>

    <script>
        // Calculate totals dynamically
        $(document).on('change keyup', '.qty, .price', function() {
            updateLineTotal($(this).closest('.item-row'));
            updateReceiptTotal();
        });

        function updateLineTotal(row) {
            const qty = parseFloat(row.find('.qty').val()) || 0;
            const price = parseFloat(row.find('.price').val()) || 0;
            const total = (qty * price).toFixed(2);
            row.find('.item-total').text(total);
        }

        function updateReceiptTotal() {
            let total = 0;
            $('.item-row').each(function() {
                total += parseFloat($(this).find('.item-total').text()) || 0;
            });
            $('#receipt-total').text(total.toFixed(2));
            $('#total-amount').val(total);
        }

        // Item selection sets price
        $(document).on('change', '.item-select', function() {
            const price = $(this).find(':selected').data('price') || 0;
            $(this).closest('.item-row').find('.price').val(price);
            updateLineTotal($(this).closest('.item-row'));
            updateReceiptTotal();
        });

        // Add item row
        $('#add-item').click(function() {
            const idx = $('.item-row').length;
            const html = `<tr class="item-row">
                <td><select name="items[${idx}][item_id]" class="form-control item-select">
                    <option value="">-- Select Item --</option>
                    @foreach($items as $item)<option value="{{ $item->id }}" data-price="{{ $item->sale_price }}">{{ $item->name }}</option>@endforeach
                </select></td>
                <td><input type="number" name="items[${idx}][quantity]" class="form-control qty" value="1" step="0.01"></td>
                <td><input type="number" name="items[${idx}][price]" class="form-control price" step="0.01"></td>
                <td><span class="item-total">0.00</span></td>
                <td><button type="button" class="btn btn-sm btn-danger remove-row">✕</button></td>
            </tr>`;
            $('#items-table tbody').append(html);
        });

        // Remove item row
        $(document).on('click', '.remove-row', function() {
            $(this).closest('.item-row').remove();
            updateReceiptTotal();
        });
    </script>
</x-layouts.admin>
```

#### **2.3 Print View** - Thermal receipt format

**File:** `/var/www/html/resources/views/sales/receipts/print.blade.php`

```blade
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Receipt {{ $document->document_number }}</title>
    <style>
        * { margin: 0; padding: 0; }
        body {
            font-family: monospace;
            font-size: 11px;
            width: 80mm;
            padding: 5mm;
        }
        .receipt {
            text-align: center;
            line-height: 1.3;
        }
        .header { font-weight: bold; font-size: 12px; margin-bottom: 10px; }
        .divider { border-top: 1px dashed #000; margin: 5px 0; }
        .items { text-align: left; margin: 10px 0; }
        .item-row { display: flex; justify-content: space-between; }
        .total-row { font-weight: bold; border-top: 1px solid #000; padding-top: 5px; margin-top: 5px; }
        .footer { margin-top: 10px; font-size: 10px; }
        @media print {
            body { margin: 0; padding: 0; width: 80mm; }
        }
    </style>
</head>
<body>
    <div class="receipt">
        <div class="header">{{ config('app.name') }}</div>
        <div class="divider"></div>
        
        <div>Receipt #{{ $document->document_number }}</div>
        <div>{{ $document->issued_at->format('M d, Y H:i') }}</div>
        
        <div class="divider"></div>
        
        <div class="header">{{ $document->contact_name }}</div>
        
        <div class="divider"></div>
        
        <div class="items">
            @foreach($document->items as $item)
                <div class="item-row">
                    <span>{{ $item->name }}</span>
                    <span>{{ money($item->total, $document->currency_code) }}</span>
                </div>
                <div style="font-size: 10px; color: #666;">
                    {{ $item->quantity }} x {{ money($item->price, $document->currency_code) }}
                </div>
            @endforeach
        </div>
        
        <div class="divider"></div>
        
        <div class="total-row">
            <span>TOTAL</span>
            <span>{{ money($document->amount, $document->currency_code) }}</span>
        </div>
        
        @if($document->notes)
            <div class="divider"></div>
            <div style="text-align: left; font-size: 10px;">{{ $document->notes }}</div>
        @endif
        
        <div class="footer">
            <div style="margin-top: 10px;">Thank you for your business!</div>
        </div>
    </div>
</body>
</html>
```

### Step 3: Update Routes

**File:** `/var/www/html/routes/web.php` (add to Sales routes section)

```php
Route::group(['prefix' => 'sales', 'as' => 'sales.'], function () {
    // ... existing routes ...
    
    // Receipts
    Route::resource('receipts', 'Sales\Receipts');
    Route::get('receipts/{receipt}/print', 'Sales\Receipts@print')->name('receipts.print');
});
```

### Step 4: Create CLI Tool (Optional but Recommended)

**File:** `/root/clawd/skills/akaunting/scripts/receipt-cli.py`

```python
#!/usr/bin/env python3
"""
Quick receipt creation from CLI
Used by Telegram bot and field workers
"""

import subprocess
import json
import sys
from datetime import datetime

def run_sql(sql):
    cmd = f"docker exec akaunting-test-db mysql -uakaunting -pAkauntingTest2026! akaunting -e \"{sql}\""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.stdout.strip()

def create_receipt(customer_name, items, notes=''):
    """Create receipt from CLI"""
    # Generate receipt number
    sql = "SELECT MAX(CAST(SUBSTRING(document_number, 5) AS UNSIGNED)) FROM cse_documents WHERE type='receipt';"
    output = run_sql(sql)
    number = int(output.split('\n')[-1] or 0) + 1
    receipt_number = f"REC-{number:05d}"
    
    # Create document
    total = sum(item['price'] * item['qty'] for item in items)
    customer_name_esc = customer_name.replace("'", "''")
    notes_esc = notes.replace("'", "''")
    
    sql = f"""INSERT INTO cse_documents (company_id, type, document_number, status, contact_id, contact_name, amount, currency_code, currency_rate, notes, issued_at, created_at, updated_at)
    VALUES (1, 'receipt', '{receipt_number}', 'completed', NULL, '{customer_name_esc}', {total}, 'USD', 1, '{notes_esc}', NOW(), NOW(), NOW());"""
    
    run_sql(sql)
    
    # Get document ID
    sql = f"SELECT id FROM cse_documents WHERE document_number = '{receipt_number}';"
    doc_id = int(run_sql(sql).split('\n')[-1])
    
    # Add items
    for item in items:
        sql = f"""INSERT INTO cse_document_items (company_id, type, document_id, item_id, name, quantity, price, tax, discount_type, discount_rate, total, created_at, updated_at)
        VALUES (1, 'receipt', {doc_id}, {item['item_id']}, '{item['name']}', {item['qty']}, {item['price']}, 0, 'normal', 0, {item['price'] * item['qty']}, NOW(), NOW());"""
        run_sql(sql)
    
    print(f"✓ Receipt created: {receipt_number}")
    print(f"  Customer: {customer_name}")
    print(f"  Amount: ${total:.2f}")
    print(f"  URL: http://209.97.146.66:8081/1/sales/receipts/{doc_id}")
    
    return doc_id

if __name__ == '__main__':
    # Example usage
    items = [
        {'item_id': 1, 'name': 'Soil Test', 'qty': 1, 'price': 150.00},
    ]
    create_receipt('John Smith', items, 'Paid cash')
```

---

## Testing Checklist

- [ ] Create receipt via web form
- [ ] Create receipt via CLI tool
- [ ] View receipt in list
- [ ] Print receipt (check thermal format)
- [ ] Delete receipt
- [ ] Verify document in database (type='receipt')
- [ ] Verify totals calculate correctly
- [ ] Verify items save correctly

---

## Integration with CLI Tools

Update `/root/clawd/skills/akaunting/scripts/estimate-database-cli.py`:

```bash
python3 estimate-database-cli.py create-receipt \
  --customer "John Smith" \
  --item "Waterproofing Service" --qty 1 --price 150 \
  --notes "Paid in cash"
```

---

## Integration with Telegram Bot (Phase 2)

Telegram command:
```
/receipt John Smith
soil test $150
yard cleanup $100
```

Bot creates receipt automatically using CLI.

---

## Files Summary

| File | Lines | Purpose |
|------|-------|---------|
| Receipts.php controller | 180 | CRUD operations |
| index.blade.php | 80 | List receipts |
| create.blade.php | 120 | Quick entry form |
| print.blade.php | 120 | Thermal print format |
| receipt-cli.py | 80 | CLI creation tool |

**Total code to write:** ~580 lines (easy copy-paste from invoices)

---

## Success Criteria

✅ Can create receipt via web form  
✅ Can print receipt in thermal format  
✅ Receipt shows in list  
✅ All receipts linked to company_id  
✅ Totals calculate correctly  
✅ Can delete receipt  

---

## Next: After Receipts Are Live

1. **CLI Integration** - Add receipt-cli.py for field use
2. **Telegram Integration** - Natural language receipt creation
3. **Receipt Printer** - ESC/POS thermal printer support
4. **POS Terminal** - Tablet-optimized quick entry UI

---

**Ready for Claude Code to build!** 🚀

