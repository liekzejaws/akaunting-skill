# Onboarding Experience - Next Phase Improvements

**Status:** Planning Phase  
**Timeline:** Phases 2-3 (After core features)  
**Goal:** Make Akaunting + Clawd Colony seamless for first-time users

---

## Current State

✅ **What Works:**
- CLI tools for estimate/receipt creation
- Customer preferences auto-apply
- Standard notes/footer template
- Item library pre-configured

❌ **What's Missing:**
- Zero-configuration setup wizard
- Mobile-friendly quick entry
- Telegram/Slack integration for natural language
- Guided first workflow (create sample estimate)
- Pre-populated templates/branding

---

## Phase 2: Enhanced Onboarding (2-3 weeks)

### 2.1 Setup Wizard for New Company

**Goal:** Get from "fresh install" to "first estimate" in <5 minutes

**Screens:**
1. **Company Info** - Name, address, tax ID, currency
2. **Contact Info** - Email, phone for communications
3. **Item Templates** - Pre-load common items (waterproofing, excavation, etc.)
4. **Customer Templates** - Sample customers (can delete later)
5. **First Estimate** - Walk user through creating a real estimate
6. **Success** - "You're ready to go! Here's your first estimate..."

**Implementation:**
- Create `CompanySetupWizard` controller
- 5 Blade views (one per step)
- Session-based progress tracking
- Allows skipping/completing later

**Time:** 4-6 hours

---

### 2.2 Mobile-Friendly Estimate Entry

**Goal:** Fast data entry on phone/tablet (construction site)

**Design:**
- Full-screen input (one field per screen)
- Swipe between fields
- Auto-save to draft
- Offline capability (local storage)
- Voice input for quantity/price

**Screens:**
- Customer name (typeahead from existing)
- Item (search + select)
- Quantity (voice or manual)
- Price (auto-filled or manual)
- Notes (optional)
- Submit → Print/Email

**Implementation:**
- Mobile-optimized Blade view
- JavaScript for swipe navigation
- Vue.js or Alpine.js for interactivity
- Offline data sync when online

**Time:** 8-10 hours

---

### 2.3 Telegram / Slack Bot Integration

**Goal:** Create estimates by typing, not clicking

**Natural Language Examples:**
```
/estimate John Smith
  25ft south wall waterproofing @ 300 each
  sewer drainage test 400
  yard regrading 450
  
/receipt cash job
  soil test 150
  
/invoice EST-00001
  (converts estimate to invoice)
```

**Implementation:**
- Telegram bot with slash commands
- NLP parser for items/amounts
- Webhook integration
- Response with preview + confirm button

**Time:** 12-16 hours (includes NLP)

---

## Phase 3: Intelligence & Automation (3-4 weeks)

### 3.1 Smart Item Suggestions

**Goal:** Reduce data entry by predicting what user wants

**Logic:**
- "Last time you quoted X for this customer, use that?"
- "Similar jobs usually include Y and Z, want to add?"
- "You quoted waterproofing 3 times this month, template?"

**Implementation:**
- Database query for historical patterns
- Machine learning model (simple - freq analysis)
- Show 3 suggestions with one-click add

**Time:** 6-8 hours

---

### 3.2 Auto-Population from Site Visit

**Goal:** Field worker takes photo → Estimate creates itself

**Workflow:**
1. Worker: "Take photo of house needing waterproofing"
2. AI: Analyzes photo, extracts measurements
3. AI: "Looks like ~40 linear feet, ~$12k total, right?"
4. Worker: "Yes, send to owner"
5. System: Creates estimate, sends to customer email

**Implementation:**
- Computer Vision API (Google Cloud Vision, AWS Rekognition)
- Photo upload endpoint
- AI measurement extraction
- Estimate auto-generation

**Time:** 16-20 hours (blocking on AI/vision setup)

---

### 3.3 Predictive Pricing

**Goal:** Suggest competitive prices based on market data

**Logic:**
- "Market rate for waterproofing is $300-400/ft"
- "You typically charge $350, want to use that?"
- "This job is 10% larger than last, suggest 10% higher?"

**Implementation:**
- Historical pricing database
- Market rate API (construction industry data)
- Recommendation engine
- A/B test pricing suggestions

**Time:** 8-10 hours

---

## Phase 4: Advanced Features (Longer term)

### 4.1 Automated Follow-ups

- "Send payment reminder 3 days after estimate"
- "Ask customer if they have questions after 2 days"
- "Re-quote if estimate expires (30 days)"

### 4.2 Integration with Other Systems

- **QuickBooks:** Auto-sync invoices
- **Stripe/Square:** Auto-capture payments
- **Google Calendar:** Link to job schedule
- **SMS/MMS:** Send receipt via text

### 4.3 AI-Powered Invoicing

- "Generate invoice from photo of completed work"
- "Add markup automatically based on invoice type"
- "Suggest payment terms based on customer history"

---

## User Personas & Their Needs

### Persona 1: John (Owner, 40s)
- **Skill Level:** Low-tech
- **Time:** Busy in field
- **Needs:** Fast, simple, no training
- **Solution:** Mobile quick-entry + voice

### Persona 2: Sarah (Office Manager, 30s)
- **Skill Level:** Medium
- **Time:** Office-based, many tasks
- **Needs:** Efficiency, automation, reporting
- **Solution:** Desktop app + Telegram bot + auto-follow-ups

### Persona 3: Junior (Field Worker, 20s)
- **Skill Level:** High (tech-native)
- **Time:** On-site
- **Needs:** Mobile, voice, social
- **Solution:** App + voice commands + photo

---

## Recommended Phase 2 Priority

**Do FIRST (Highest ROI):**
1. ✅ Setup Wizard (quick wins)
2. ✅ Mobile Estimate Entry (field use)
3. ✅ Telegram Bot (replaces typing)

**Do SECOND (Nice to have):**
4. Smart Item Suggestions
5. Auto-Population from Site Visit
6. Predictive Pricing

**Do LATER (Nice to have):**
7. Advanced integrations (QB, Stripe)
8. AI invoice generation

---

## Implementation Roadmap

### Week 1: Setup Wizard
- Monday: Design screens
- Tuesday-Wed: Implement wizard controller + views
- Thursday: Test full flow
- Friday: Polish, deploy

### Week 2: Mobile Entry
- Monday: Design mobile UI
- Tuesday-Wed: Implement views + JavaScript
- Thursday: Offline sync logic
- Friday: Mobile testing (iOS/Android)

### Week 3: Telegram Bot
- Monday: Design NLP parser
- Tuesday-Wed: Bot webhook + command handlers
- Thursday: Integration testing
- Friday: Deploy to production

---

## Success Metrics

After Phase 2:
- ✅ Time to first estimate: < 2 minutes (vs. 10+ now)
- ✅ Mobile usage: > 30% of estimates
- ✅ Bot usage: > 50% of commands via Telegram
- ✅ User satisfaction: > 8/10

---

## Current Blockers for Phase 2

None! Everything is ready to build:
- ✅ Database schema ready
- ✅ API endpoints ready
- ✅ Base controllers ready (copy from estimates)
- ✅ Templates ready (can adapt)

**Can start Phase 2 immediately after Phase 1 (Receipts) is complete.**

---

## Team Allocation (When Ready)

- **Backend:** Claude Code (Laravel, API)
- **Frontend:** Claude Code (Blade, JavaScript, Mobile)
- **Bot/NLP:** Rupert (Python, Telegram library)
- **Testing:** Manual + automation

---

## Next: Create Detailed Specs for Each Feature

When Phase 2 starts, will create:
- `SETUP-WIZARD-SPEC.md` - Screen designs, logic flow
- `MOBILE-ENTRY-SPEC.md` - UI mockups, interaction flow
- `TELEGRAM-BOT-SPEC.md` - NLP grammar, command syntax

---

**Status:** Ready to plan Phase 2 in detail  
**Start Date:** After Phase 1 (Receipts) complete  
**Owner:** Rupert + Claude Code

