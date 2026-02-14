# Akaunting + Clawd Colony - Full Development Roadmap

**Date:** February 14, 2026  
**Status:** Scoped & Ready for Implementation  
**Owner:** Claude Code (implementation), Rupert (oversight)

---

## Overview

This document outlines the complete development plan for transforming Akaunting into a **fully-featured, AI-enhanced accounting system** for Clawd Colony (managed AI assistants for small businesses).

---

## Phase 1: Core Features (LIVE - In Progress)

### ✅ Estimates Module
- ✅ Create/edit/delete estimates
- ✅ Natural language parsing (CLI)
- ✅ Customer preferences + auto-templates
- ✅ PDF generation
- ✅ Email delivery

### 📋 Receipts Module (Ready for Build)
- ⏳ Create/edit/delete receipts
- ⏳ POS-style thermal printing
- ⏳ Quick cash job documentation
- ⏳ Receipt printer integration

**Timeline:** 3-4 hours  
**Owner:** Claude Code  
**Blocker:** None (database ready)  
**Documentation:** `RECEIPTS-FEATURE-PLAN.md`

### 🔧 Infrastructure
- ✅ Database direct access (API workaround)
- ✅ Customer management
- ✅ Item library
- ✅ Basic accounting (contacts, invoices, bills)
- ✅ Permission system (documented bugs)

---

## Phase 2: User Experience Enhancements (2-3 weeks)

### 2.1 Setup Wizard (4-6 hours)
- Company profile auto-configuration
- Pre-loaded item templates
- First estimate walkthrough
- Success metrics & quick-start

**Owner:** Claude Code (Backend + Frontend)

### 2.2 Mobile-Friendly Quick Entry (8-10 hours)
- One-field-at-a-time data entry
- Swipe navigation
- Voice input for quantities
- Auto-save + offline capability
- Optimized for phone/tablet

**Owner:** Claude Code (Frontend)

### 2.3 Telegram / Slack Bot Integration (12-16 hours)
- Natural language parsing
- Quick estimate creation: `/estimate John Smith waterproofing 300/ft x25`
- Receipt creation: `/receipt cash job soil test 150`
- Status: `status EST-00001` (view estimate)
- Simple NLP with regex + templates

**Owner:** Rupert (Python/Telegram), Claude Code (Backend hooks)

### Documentation
- `ONBOARDING-IMPROVEMENT-PLAN.md` (detailed specs coming per feature)

---

## Phase 3: Intelligence & Automation (3-4 weeks)

### 3.1 Smart Item Suggestions (6-8 hours)
- Historical item pattern recognition
- "You usually add waterproofing & drainage together, want both?"
- Smart defaults based on customer + job type

**Owner:** Claude Code (Backend) + Rupert (ML logic)

### 3.2 AI-Powered Photo Analysis (16-20 hours)
- Field worker takes photo
- Computer Vision extracts measurements
- Estimate auto-generates with suggested amounts
- "40 linear feet, $12,000 total, confirm?"

**Owner:** Claude Code (API integration), Rupert (CV pipeline)

**Dependency:** Google Cloud Vision or AWS Rekognition API key

### 3.3 Predictive Pricing (8-10 hours)
- Market rate comparisons
- Historical pricing data analysis
- "Similar jobs you charged $350/ft, want to use that?"
- Competitive intelligence

**Owner:** Claude Code (Backend) + Rupert (Data analysis)

---

## Phase 4: Enterprise Features (Longer-term)

### 4.1 Purchase Orders Module
- PO → Bill → Invoice workflow
- Vendor management
- PO status tracking

### 4.2 Credit Notes / Returns
- Partial invoice reversals
- Refund tracking
- Return workflows

### 4.3 Advanced Reporting
- Profit & Loss statements
- Balance sheets
- Cash flow forecasts
- Aging reports (receivables, payables)
- Tax reports
- Custom report builder

### 4.4 External Integrations
- **QuickBooks:** Invoice sync
- **Stripe/Square:** Payment capture
- **Google Calendar:** Job scheduling
- **SMS/MMS:** Receipt delivery
- **Email Templates:** HTML editor
- **Webhooks:** External apps

---

## Timeline

| Phase | Duration | Start | End | Status |
|-------|----------|-------|-----|--------|
| 1: Core (Receipts) | 1 week | Feb 14 | Feb 21 | Ready to build |
| 2: UX Enhancements | 3 weeks | Feb 21 | Mar 14 | Detailed specs TBD |
| 3: Intelligence | 4 weeks | Mar 14 | Apr 11 | Scoped, not started |
| 4: Enterprise | Ongoing | Apr 11+ | - | Backlog |

---

## Success Metrics (End of Phase 2)

- ✅ Time to first estimate: < 2 minutes (vs 10+ currently)
- ✅ Mobile usage: > 30% of all operations
- ✅ Bot usage: > 50% of new estimates created via Telegram
- ✅ User satisfaction: > 8/10
- ✅ Operational efficiency: -60% data entry time

---

## Key Documents

### For Understanding
- `AKAUNTING-EVALUATION.md` - Architecture + current capabilities
- `ONBOARDING-IMPROVEMENT-PLAN.md` - User experience strategy

### For Building
- `RECEIPTS-FEATURE-PLAN.md` - Complete implementation guide (Phase 1)
- *(To be created per Phase 2 feature)*

### For Reference
- `ESTIMATE-PREFERENCES.md` - Customer templates system (live)
- `AKAUNTING-API-WORKAROUND.md` - API permission issue + fix
- `SKILL.md` - General Akaunting CLI usage

---

## Development Standards

### Code
- **Language:** PHP (Laravel), Python (Telegram), JavaScript (Frontend)
- **Testing:** Unit tests + integration tests required
- **Documentation:** Docblocks + inline comments for complex logic
- **Code Review:** Rupert reviews before merge to main

### Database
- **Migrations:** For any schema changes
- **Seeds:** Pre-load test data
- **Backups:** Before major changes

### Git
- **Branches:** `feature/receipts`, `feature/mobile-entry`, etc.
- **Commits:** Atomic, descriptive messages
- **Tags:** v0.1.0-receipts, v0.2.0-mobile, etc.

---

## Roles & Responsibilities

### Claude Code
- **Primary:** Backend + Frontend implementation
- **Secondary:** Database design, API integration
- **Expertise:** Laravel, PHP, JavaScript, Vue/Alpine

### Rupert
- **Primary:** Oversight, integration, bot development
- **Secondary:** Testing, documentation, deployment
- **Expertise:** Python, NLP, System architecture

### Mike (Product Owner)
- **Primary:** Requirements, acceptance testing
- **Secondary:** User feedback, feature priority
- **Expertise:** Construction business, user needs

---

## Communication

**Daily:** Git commits show progress  
**Weekly:** Feature demos (Friday)  
**Blockers:** Slack/email immediately  
**Reviews:** Before merging to main  

---

## Risk Mitigation

| Risk | Impact | Likelihood | Mitigation |
|------|--------|------------|------------|
| API permission bugs | Blocks development | Medium | Database workaround (done) |
| Laravel version conflicts | Breaks code | Low | Docker container locked |
| Telegram API changes | Bot fails | Low | Monitor API docs, version pin |
| AI/Vision API costs | Budget overrun | Medium | Estimate usage before starting |

---

## Next Immediate Steps

1. ✅ **Evaluate Akaunting** → `AKAUNTING-EVALUATION.md` (DONE)
2. ✅ **Plan Receipts** → `RECEIPTS-FEATURE-PLAN.md` (DONE)
3. ✅ **Plan Onboarding** → `ONBOARDING-IMPROVEMENT-PLAN.md` (DONE)
4. → **Build Receipts Module** (Claude Code, 3-4 hours)
5. → **Test + Deploy Receipts** (Rupert, 1-2 hours)
6. → **Detailed specs for Phase 2.1** (Wizard) → Plan document
7. → **Build Setup Wizard** (Claude Code, 4-6 hours)
8. → Continue with Phase 2.2, 2.3...

---

## Success Definition

✅ **Phase 1 Done:** Receipts module live, all estimate templates working  
✅ **Phase 2 Done:** Mobile app + Telegram bot reducing data entry by 60%  
✅ **Phase 3 Done:** AI-powered workflow (photo → estimate in seconds)  
✅ **Phase 4 Done:** Enterprise-grade accounting system

---

## Contact

- **Questions:** Post in #akaunting on Discord
- **Bugs:** Create GitHub issue with [BUG] tag
- **Features:** Discuss in #feature-requests

---

**Last Updated:** February 14, 2026  
**Next Review:** After Phase 1 complete (Feb 21)

