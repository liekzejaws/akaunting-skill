# Estimate Preferences & Customer Onboarding

**Status:** ✅ Production Ready  
**Updated:** February 14, 2026

---

## Overview

The new estimate system includes:
1. **Company defaults** - Standard notes & footer for all estimates
2. **Customer onboarding** - Save preferences when first creating estimate
3. **Smart creation** - Auto-apply saved preferences to future estimates
4. **Flexibility** - Override any preference per-estimate

---

## Company Defaults

Saved in `/root/clawd/skills/akaunting/estimate-templates.json`:

```json
{
  "companies": {
    "john_murphy_construction": {
      "standard_note": "All permits and inspections are included...",
      "standard_footer": "All work guaranteed for lifetime of structure...",
      "default_due_days": 30
    }
  }
}
```

**These automatically apply to ALL estimates** unless a customer has custom preferences.

---

## Customer Onboarding

### First Time: Onboard a Customer

```bash
python3 onboard-user.py onboard
```

Interactive prompts:
```
Customer name: Bob Smith
Email: bob@example.com
Phone: 555-1234
Address/Location: 123 Main St, Cleveland OH

Use standard company notes/footer? (y/n): y
Default days until due [30]: 30
Internal notes: Commercial building owner, prefers email communication
```

**Saves to:** `estimate-templates.json` under `users` section

### View Saved Preferences

```bash
# Show one customer
python3 onboard-user.py show "Bob Smith"

# List all customers
python3 onboard-user.py list
```

**Output:**
```
======================================================================
Customer: Bob Smith
======================================================================
Email: bob@example.com
Phone: 555-1234
Address: 123 Main St, Cleveland OH
Notes: Commercial building owner, prefers email communication

Preferences:
  Default Due Days: 30
  Custom Notes: NO (using company standard)
  Custom Footer: NO (using company standard)
```

---

## Creating Estimates

### Option 1: Smart Creation (Uses Preferences)

```bash
python3 estimate-from-template.py "Paul Bosch" \
  --item "Basement Waterproofing System" --qty 1 --price 2050 \
  --item "Foundation Repair & Sealing" --qty 1 --price 2500
```

**Auto-applies:**
- ✅ Paul's saved address (13 Tree Way Westlake, OH)
- ✅ Company standard note
- ✅ Company standard footer
- ✅ Default due days (30)

**Output:**
```
======================================================================
Creating Estimate for: Paul Bosch
======================================================================

Using preferences:
  Address: 13 Tree Way Westlake, OH
  Due Days: 30
  Custom Notes: No
  Custom Footer: No

✓ Estimate created: ID 8
  Document #: EST-00006
  Customer:   Paul Bosch
  Amount:     $4550.00
  Due:        2026-03-16
  URL:        http://209.97.146.66:8081/1/sales/estimates/8
```

### Option 2: Manual Creation (Full Control)

```bash
python3 estimate-database-cli.py create \
  --customer "John Doe" \
  --item "Waterproofing - Exterior Wall" --qty 1 --price 44000 \
  --notes "Custom notes for this estimate" \
  --footer "Custom warranty for this job" \
  --due-days 14
```

---

## Customizing Customer Preferences

### Scenario 1: Customer Wants Different Terms

```bash
python3 onboard-user.py onboard
# When prompted for "Use standard company notes/footer?", answer "n"
# Enter custom notes and footer specific to that customer
```

**Future estimates for that customer will use THEIR custom versions** instead of company defaults.

### Scenario 2: Override for Single Estimate

```bash
python3 estimate-from-template.py "Paul Bosch" \
  --item "South Wall Waterproofing (per linear ft)" --qty 25 --price 300 \
  --notes "OVERRIDE: Custom one-time note" \
  --footer "OVERRIDE: Custom one-time footer"
```

**This estimate only:** Uses override  
**Next estimates for Paul:** Back to saved preferences

### Scenario 3: Change Due Days for One Estimate

```bash
python3 estimate-from-template.py "Paul Bosch" \
  --item "Item Name" --qty 1 --price 1000 \
  --due-days 14
```

---

## Template File Structure

**Location:** `/root/clawd/skills/akaunting/estimate-templates.json`

```json
{
  "companies": {
    "john_murphy_construction": {
      "id": 1,
      "company_name": "John Murphy Construction Co.",
      "standard_note": "All permits...",
      "standard_footer": "All work guaranteed...",
      "default_due_days": 30
    }
  },
  "users": {
    "paul_bosch": {
      "id": 9,
      "name": "Paul Bosch",
      "email": "paul@example.com",
      "phone": "555-1234",
      "address": "13 Tree Way Westlake, OH",
      "first_onboarded": "2026-02-14",
      "notes": "Residential customer",
      "preferences": {
        "notes_override": null,
        "footer_override": "Custom warranty if they have one",
        "default_due_days": 30
      }
    }
  }
}
```

**Key Fields:**
- `notes_override`: null = use company standard, string = customer custom
- `footer_override`: null = use company standard, string = customer custom
- `default_due_days`: Number of days until payment due

---

## Current Saved Customers

**Paul Bosch** (2026-02-14)
- Address: 13 Tree Way Westlake, OH
- Status: Using company standard notes + footer
- Due Days: 30

**Estimates created:**
- EST-00005: $8,350 (South wall, drainage, landscaping)
- EST-00006: $4,550 (Basement waterproofing, foundation repair)

---

## Telegram Integration (Next Phase)

When Telegram integration is ready:

```
send estimate to Paul Bosch
25ft south wall waterproofing @ $300 each
sewer drainage test $400
yard regrading $450
```

**Bot automatically:**
1. ✅ Finds Paul in preferences
2. ✅ Applies his address to estimate heading
3. ✅ Adds company standard note + footer
4. ✅ Sets 30-day due date
5. ✅ Creates EST-00007
6. ✅ Returns: "✓ Estimate EST-00007 created, ready to send"

---

## Files

| File | Purpose |
|------|---------|
| `estimate-templates.json` | Saved preferences (company + customers) |
| `onboard-user.py` | Interactive onboarding + preference management |
| `estimate-from-template.py` | Smart estimate creation with preferences |
| `estimate-database-cli.py` | Low-level estimate creator (used by template script) |
| `akaunting-api.py` | API wrapper (same footprint, uses DB) |

---

## Workflow Summary

**First Estimate for New Customer:**
```
1. onboard-user.py onboard
   → Asks for customer details
   → Saves to estimate-templates.json
```

**Follow-up Estimates:**
```
2. estimate-from-template.py "Customer Name" --item X --qty Y --price Z
   → Pulls saved preferences
   → Applies address, notes, footer, due days
   → Creates estimate automatically
```

**Telegram Bot (MVP):**
```
3. Telegram: "send estimate to Paul Bosch..."
   → Parses customer name
   → Looks up preferences
   → Creates estimate via estimate-from-template.py
   → Sends confirmation + link
```

---

## Edge Cases

### New Customer (Never Onboarded)
- Uses company default notes + footer
- Due date: 30 days
- Suggestion: Onboard them after first estimate

### Customer Changed Phone/Address
```bash
python3 onboard-user.py onboard
# Re-enter their name, update details
# Preferences merge (overwrites existing)
```

### Customer Wants Company Defaults Back
Edit `estimate-templates.json`:
```json
{
  "notes_override": null,
  "footer_override": null
}
```

Or use CLI to recreate preferences:
```bash
python3 onboard-user.py onboard
# (Re-enter customer, select "use standard")
```

---

## Testing

**Current saved estimates:**
- ✅ EST-00001: Test Customer, $1,500 (original)
- ✅ EST-00002: Mike Johnson, $44,000
- ✅ EST-00003: Sarah Chen, $4,550 (multi-item)
- ✅ EST-00004: Bob Smith, $6,750 (API wrapper)
- ✅ EST-00005: Paul Bosch, $8,350 (with footer)
- ✅ EST-00006: Paul Bosch, $4,550 (template auto-apply)

All show correct notes and footer in Akaunting web UI at:
http://209.97.146.66:8081/1/sales/estimates/

---

## Future Enhancements

- [ ] Email templates per customer
- [ ] Item discounts per customer
- [ ] Multi-company support
- [ ] Customer logo/branding
- [ ] Signature workflows
- [ ] Bulk estimate upload

---

**Ready for Clawd Colony MVP!** 🚀
