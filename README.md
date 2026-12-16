# 🛍️ ShopCraft: Multi-Tenant E-Commerce Platform for Nepal's Craft Economy

[![Live Deployed App](https://img.shields.io/badge/Production-Live%20at%20shopcraft.me-success?style=for-the-badge&logo=vercel)](https://shopcraft.me)
[![Backend Tests](https://img.shields.io/badge/Django%20Tests-259%20Tests%20OK-brightgreen?style=for-the-badge&logo=django)](backend/stores/tests/test_isolation.py)
[![Frontend Tests](https://img.shields.io/badge/Vitest-163%2F163%20Passing-blue?style=for-the-badge&logo=vitest)](frontend/)
[![TypeScript](https://img.shields.io/badge/TypeScript-0%20Errors-blue?style=for-the-badge&logo=typescript)](frontend/)
[![Payment Gateway](https://img.shields.io/badge/Khalti-Sandbox%20v2%20Verified-purple?style=for-the-badge)](docs/week-09/core-demo-evidence-matrix.md)
[![Course](https://img.shields.io/badge/Capstone%20Design-Fall%202026-orange?style=for-the-badge)](https://github.com/CapstoneDesign-Fall2026-UlsanCollege)

Welcome to the official repository of **ShopCraft** (Team 2 Capstone Design, Ulsan College — Fall 2026).

---

## 📌 Executive Summary & Post-Midterm Architectural Pivot

### From Single-Store (BrewMellow) to Multi-Tenant Platform (ShopCraft)
During our Midterm review (where Team 2 was the only team rated **Exceeds** in `Week 8/grades.md`), classroom feedback challenged our team:
> *“Building a bespoke website for a single coffee shop limits senior engineering depth and scalability. Independent craft producers across Nepal (specialty coffee roasters, wild cliff honey harvesters, handloom weavers) lack an accessible, localized e-commerce engine with native digital wallets (Khalti), localized provincial addresses (Provinces 1–7), and enterprise-grade tenant data isolation.”*

In response, we executed a deliberate post-midterm architectural pivot:
1. **Platform Identity:** Renamed the project to **ShopCraft** — a multi-tenant e-commerce SaaS engine built specifically for Nepal's craft economy.
2. **Flagship Store #1 (BrewMellow):** Preserved all coffee research by hosting **BrewMellow** (`/s/brewmellow`) as our flagship pilot tenant, featuring single-origin Himalayan coffees from Gulmi, Ilam, and Nuwakot.
3. **Store #2 (Pahadi Honey):** Seeded **Pahadi Honey** (`/s/pahadi-honey`) to rigorously verify multi-tenant isolation and cross-store data security.
4. **Verified Localized Payments:** Implemented server-side **Khalti Sandbox ePayment v2** (`epayment/lookup/` with `pidx` verification) alongside an instant **Cash on Delivery (COD)** fallback.
5. **Rigorous Data Isolation:** Enforced PostgreSQL Row-Level Security (RLS) and Django `TenantDatabaseContext`, backed by automated backend isolation tests proving that Store Owner A receives HTTP 404 on Store B's endpoints.

> **Out of scope: subscriptions/recurring billing for shoppers.** All purchases are handled as direct one-time orders (Khalti + Cash on Delivery). Merchant SaaS tiers (Growth/Pro) manage merchant platform access.

---

## 🏗️ System Architecture & Tenant Hierarchy

ShopCraft operates a unified Next.js + Django full-stack architecture divided into three strictly isolated surfaces:

```
                                  ┌────────────────────────────────────────────────────────┐
                                  │                  SHOPCRAFT PLATFORM                    │
                                  │                   https://shopcraft.me                 │
                                  └───────────────────────────┬────────────────────────────┘
                                                              │
                    ┌─────────────────────────────────────────┴─────────────────────────────────────────┐
                    ▼                                                                                   ▼
   ┌─────────────────────────────────┐                                                 ┌─────────────────────────────────┐
   │       STOREFRONT SURFACE        │                                                 │    MERCHANT CONSOLE SURFACE     │
   │    Route: /s/[storeSlug]        │                                                 │   Route: /merchant/[storeSlug]  │
   ├─────────────────────────────────┤                                                 ├─────────────────────────────────┤
   │ • Tenant #1: /s/brewmellow      │                                                 │ • Polaris-style operations UI   │
   │   (Himalayan Specialty Coffee)  │                                                 │ • Product & Variant management  │
   │ • Tenant #2: /s/pahadi-honey    │                                                 │ • Real-time order fulfillment   │
   │   (Wild Cliff Honey)            │                                                 │ • 5-second undo transition toast│
   │ • Single-screen localized       │                                                 │ • Encrypted per-store gateway   │
   │   checkout (Provinces 1–7)      │                                                 │   credentials (Khalti keys)     │
   │ • Khalti Sandbox v2 & COD       │                                                 │ • Customer directory & history  │
   └────────────────┬────────────────┘                                                 └────────────────┬────────────────┘
                    │                                                                                   │
                    └─────────────────────────────────────────┬─────────────────────────────────────────┘
                                                              │ REST API + JSON
                                                              ▼
                                  ┌────────────────────────────────────────────────────────┐
                                  │                 DJANGO REST BACKEND                    │
                                  │  • TenantDatabaseContext & StoreScopedManager          │
                                  │  • Server-authoritative price & order totals in paisa  │
                                  │  • Idempotent Khalti callback verification with pidx   │
                                  │  • Status state machine (PAID → PROCESSING → SHIPPED)  │
                                  └───────────────────────────┬────────────────────────────┘
                                                              │
                                                              ▼
                                  ┌────────────────────────────────────────────────────────┐
                                  │             POSTGRESQL / NEON DATABASE                 │
                                  │  • Row-Level Security (RLS) Policies on 11 tables      │
                                  │  • Restricted database role: shopcraft_app             │
                                  │  • Cross-tenant queries blocked at SQL engine level    │
                                  └────────────────────────────────────────────────────────┘
```

---

## 🚀 Key Platform Features

- **Multi-Tenant PostgreSQL Row-Level Security (RLS):** 11 tenant-owned database tables enforce strict isolation via `tenant_isolation_policy`. Cross-store API queries return `HTTP 404 Not Found`.
- **Dual-Rail Checkout (Khalti Sandbox v2 + Cash on Delivery):**
  - **Khalti ePayment v2:** Official sandbox redirect flow using test phone `9800000000` / OTP `987654`; verified server-side via `epayment/lookup/`.
  - **Cash on Delivery (COD):** Zero-network instant offline checkout providing an unbreakable demo fallback.
- **Localized Nepali Address Validation:** Enforces Nepal's 7 Provinces (Bagmati, Gandaki, Koshi, Lumbini, Madhesh, Karnali, Sudurpashchim) with 10-digit mobile number validation.
- **Merchant Operations Console (`/merchant/[storeSlug]`):** Real-time order fulfillment queue, product variant editor, and delivery packing slip generation with 5-second undo toast actions.
- **Automated Test Quality (`d9fde40` / [CI Run #114](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46471978568)):** `259` Django backend tests (`249` pass on local SQLite with `10` Postgres-only RLS tests executed in PostgreSQL 16 CI), `163/163` Vitest unit tests across `16` suites, `0` TypeScript compilation errors, and zero cross-surface state leakage (`SURFACE_ISOLATION_OK`).

> **Scope Boundary (Frozen Demo Promise vs. Post-Freeze Work):** Our live demo scope remains frozen at Week 11 ([`mvp-freeze-record.md`](docs/week-11/mvp-freeze-record.md)) and is tracked explicitly in [**`docs/week-13/final-handoff.md`**](docs/week-13/final-handoff.md). Post-freeze UI/template polish and security hardening (`PR #68`, `PR #82`, `#69`–`#86` -> `d9fde40`) stay cleanly separated from the frozen core demo path.

---

## 🛠️ Tech Stack & Verified Versions

| Layer | Technology | Tested Version / Details |
|---|---|---|
| **Frontend** | [Next.js](https://nextjs.org/) (App Router), React, TypeScript, Tailwind CSS `v4` | **Next.js `16.3.5`** · **React `19.2.8`** · Deployed on Vercel (`https://shopcraft.me`) |
| **Backend** | [Django](https://www.djangoproject.com/) + Django REST Framework | **Python `3.13`** (`3.13.1` local / `3.13` CI) · **Django `6.1.1`** · **DRF `3.18.1`** |
| **Database** | [PostgreSQL 16](https://www.postgresql.org/) (`postgres:16-alpine` CI / Neon Prod) + **SQLite default locally** | Enforced PostgreSQL `FORCE ROW LEVEL SECURITY` on 11 tables (CI & prod); local dev defaults to SQLite with zero external DB setup |
| **Payment Gateway** | [Khalti Sandbox ePayment v2](https://docs.khalti.com/) | Server-side initiate & lookup verification (official test mode only; zero real fiat currency) |
| **Surface Isolation** | Node.js Custom Guard (`scripts/check-surfaces.mjs`) | **Node.js `22+`** (`v22` CI / `v24.22.1` local) · **`npm 11+`** |

---

## 💻 Local Development Setup (Clean Clone With Visible Checks)

> **Full Step-by-Step Handoff Guide:** [`docs/week-13/setup-guide.md`](docs/week-13/setup-guide.md) · **Architecture Sketch:** [`docs/week-13/architecture-sketch.md`](docs/week-13/architecture-sketch.md)

**Required Prerequisites:** **Git**, **Python `3.13`**, and **Node.js `22+` (`npm 11+`)**. Zero external secrets or local PostgreSQL installation are needed once you copy the zero-secret local `.env.example` files below (`DJANGO_DEBUG=True` defaults to SQLite and Cash on Delivery works completely offline).

### 1. Clone the Repository
```bash
git clone https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design.git
cd team_2_capstone_design
git checkout main
```

### 2. Backend Setup & Seed Sample Stores (`Django 6.1.1`)
```bash
cd backend
python -m venv venv
.\venv\Scripts\activate   # Windows PowerShell
# source venv/bin/activate # macOS / Linux

# Required on fresh clone (sets DJANGO_DEBUG=True for local SQLite; zero secrets needed):
Copy-Item .env.example .env   # Windows PowerShell
# cp .env.example .env        # macOS / Linux

pip install -r requirements.txt
python manage.py check     # Expected: "System check identified no issues (0 silenced)."
python manage.py migrate   # Expected: migrations print OK ("skipping Postgres RLS" info on SQLite is normal)
python manage.py seed_brewmellow  # Expected: "BrewMellow Store #1 seeded successfully."

python manage.py runserver
# Expected: server runs at http://127.0.0.1:8000/
# Visible health check: open http://127.0.0.1:8000/api/health/ -> {"status": "ok"} (HTTP 200)
```

### 3. Frontend Setup (`Next.js 16.3.5`)
```bash
cd ../frontend

# Required on fresh clone so SSR & browser reach http://127.0.0.1:8000:
Copy-Item .env.example .env.local   # Windows PowerShell
# cp .env.example .env.local        # macOS / Linux

npm install
npm run dev
# Expected: Ready on http://localhost:3000 -> open http://localhost:3000/s/brewmellow
```

---

## 🚢 Production Deployment & Email Transport Configuration

For the complete production runbook (**Vercel** `shop.<domain>` + **Heroku Basic** `api.<domain>` + **Neon Postgres** `FORCE ROW LEVEL SECURITY`, DNS records, iPhone Safari smoke tests, and rollback procedures), see [**PRODUCTION_SETUP.md**](PRODUCTION_SETUP.md).

### Transactional Email OTP (`EMAIL_TRANSPORT`)

ShopCraft dispatches store-branded 6-digit OTP emails asynchronously after `transaction.on_commit` via either **Resend HTTP API** (`resend_api`, default) or Django's standard **SMTP** backend (`smtp`):

#### Option A: Resend HTTP API (Default)
```env
EMAIL_TRANSPORT=resend_api
DEFAULT_FROM_EMAIL=auth@send.<domain>
RESEND_API_KEY=<your-resend-api-key>
RESEND_TIMEOUT=4.5
```

#### Option B: Alternate SMTP Relay (e.g., Brevo SMTP)
No provider-specific code changes are needed—set `EMAIL_TRANSPORT=smtp` with standard Django SMTP variables:
```env
EMAIL_TRANSPORT=smtp
DEFAULT_FROM_EMAIL=auth@send.<domain>
EMAIL_HOST=smtp-relay.brevo.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
EMAIL_HOST_USER=<brevo-smtp-login>
EMAIL_HOST_PASSWORD=<brevo-smtp-key>
EMAIL_TIMEOUT=10
```

Verify live delivery synchronously at any time with:
```bash
python manage.py send_test_email <recipient-address>
```

---

## 🧪 Verification & Repeatable Smoke Tests

Any evaluator or teammate can independently verify the core system by executing the following commands:

### Test 1: Full Backend Test Suite (`259` Tests)
```bash
cd backend
python manage.py test accounts catalog orders stores --verbosity 2
# Output on main (d9fde40): Ran 259 tests in 21.88s — OK (skipped=10 Postgres-only FORCE RLS tests on SQLite; all 259 execute under Postgres 16 in CI Run #114)
```

### Test 2: Multi-Tenant Data Isolation Test (HTTP 404 Security Guards)
```bash
cd backend
python manage.py test stores.tests.test_isolation
# Proves Store Owner A probing Store B endpoints receives HTTP 404 on all routes.
```

### Test 3: Frontend Unit Tests, TypeScript & Surface Isolation Audit
```bash
cd frontend
npm test
npm run typecheck
npm run check:surfaces
# Output on main (d9fde40): Test Files 16 passed (16) · Tests 163 passed (163), 0 type errors, SURFACE_ISOLATION_OK
```

### Test 4: System Health Probe
```bash
curl http://localhost:8000/api/health/
# Response: {"status": "ok"} (lightweight zero-DB-query probe)
```

### Test 5: End-to-End User Checkout Journey
1. Open `http://localhost:3000/s/brewmellow` (or the [Live Production App](https://shopcraft.me/s/brewmellow)).
2. Add *Gulmi Bourbon 250g Whole Bean* to the cart.
3. Proceed to Checkout, enter a Nepali delivery address (Bagmati Province, Kathmandu, Phone: `9841234567`).
4. Select **Khalti Digital Wallet** and submit.
5. In the Khalti Sandbox portal, use test phone `9800000000` and OTP `987654`.
6. Confirm payment; verify instant redirection to the order confirmation invoice with status `PAID`.
7. Open `/merchant/brewmellow/orders` to view the new order in the roaster's fulfillment queue.

---

## 📂 Project Documentation & Deliverables

All deliverables and evidence packages are maintained in the repository:

| Week / Milestone | Document | Summary |
|---|---|---|
| **Week 16 (Final)** | [**Week 16 Weekly Report (Final Demo & Handoff)**](docs/week-16/weekly-report.md) | Final presentation evidence links, 3-speaker side-by-side sync, honest boundaries & handoff bridge |
| **Week 16 (Final)** | [**Week 16 Contribution Receipt Audit**](docs/week-16/contribution-receipt-audit.md) | Honest Weeks 9–16 receipt completeness & remaining pre-class sign-offs across all 4 members |
| **Week 16 (Final)** | [**Individual Evidence Receipts (Week 16)**](docs/week-16/receipts/) | Individual Week 16 receipts (`receipt-aditya.md`, `receipt-rohit.md`, `receipt-kushan.md`, `receipt-aanchal.md`) |
| **Week 15** | [**Final Readiness Report**](docs/week-15/final-readiness-report.md) | Week 15 readiness status, roles/fallback, remaining pre-Week-16 actions & links |
| **Week 15** | [**Final Readiness Checklist**](docs/week-15/final-readiness-checklist.md) | Demo, project & contribution readiness gate + last hardening tasks |
| **Week 15** | [**Bug & Blocker Status**](docs/week-15/bug-status.md) | Blocker (`0`) & Major (`0`) bug register on frozen path + bounded `#52` / `w14-04` |
| **Week 15** | [**Week 15 Contribution Audit**](docs/week-15/contribution-receipt-audit.md) | Updated 4-student readiness & receipt matrix + Week 16 stage roles |
| **Week 15** | [**Sprint 4 Quality Quick Checks**](docs/week-15/sprint-quality-quick-checks.md) | Sprint 4 Final Readiness checks carried forward from Sprints 0–3 |
| **Week 14** | [**Final Demo Script & 3-Tier Fallback**](docs/week-14/final-demo-script.md) | Locked 12-min cue script synced to finalized 13-slide deck (`pitch-assets/`), `72.9s` rehearsal & fallback |
| **Week 14** | [**Weekly Report (Demo Lock)**](docs/week-14/weekly-report.md) | Week 14 rehearsal report, exact-login entries, & roadmap fallback link |
| **Week 14** | [**Contribution Receipt Audit**](docs/week-14/contribution-receipt-audit.md) | 4-student slice & stewardship audit across Weeks 9–14 with explicit pending notes |
| **Week 14** | [**Sprint 3 Quality Checks & Hardening**](docs/week-14/sprint-quality-quick-checks.md) | Sprint 3 quick checks, [`final-readiness-checklist.md`](docs/week-14/final-readiness-checklist.md), & [`w14-verification-checks.json`](docs/week-14/evidence/w14-verification-checks.json) |
| **Week 14** | [**Single-Person Dependency & AI Audit**](docs/week-14/ai-use-and-code-ownership-audit.md) | Identifies OTP/console stage dependencies + backup non-steward recovery paths |
| **Week 13** | [**Weekly Report**](docs/week-13/weekly-report.md) | Shared Week 13 Handoff report, individual login entries, & frozen-vs-post-freeze separation |
| **Week 13 (Current)** | [**Setup Guide**](docs/week-13/setup-guide.md) | Clean-clone prerequisites (`Python 3.13`, `Node 22+`), SQLite setup, visible checks & backup paths |
| **Week 13 (Current)** | [**Architecture Sketch**](docs/week-13/architecture-sketch.md) | System boundaries, cross-area interfaces, single [Area Map](docs/week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map) link & risks |
| **Week 13 (Current)** | [**Final Handoff & Feature List**](docs/week-13/final-handoff.md) | Confirmed Ready / Post-Freeze Support / Cut feature list + successor checklist |
| **Week 13 (Current)** | [**Peer Test Notes & Trial**](docs/week-13/peer-test-notes.md) | Baseline `d9fde40` checks + non-author / newcomer handoff trial tracker |
| **Week 13 (Current)** | [**Week 13 Work Checklist & AI Audit**](docs/week-13/work-checklist.md) | 6-section handoff checklist · [`ai-use-and-code-ownership-audit.md`](docs/week-13/ai-use-and-code-ownership-audit.md) · [`w13-verification-checks.json`](docs/week-13/evidence/w13-verification-checks.json) |
| **Week 13 (Stretch)** | [**Production Deployment Notes**](PRODUCTION_SETUP.md) | Vercel + Heroku + Neon Postgres `FORCE RLS` topology, env names, and rollback guide |
| **Week 12** | [**Weekly Report**](docs/week-12/weekly-report.md) | Shared Week 12 report with all 4 exact-login student entries, `#67`/`#51`/`#52` links & live Khalti fix |
| **Week 12 (Current)** | [**QA Checklist**](docs/week-12/qa-checklist.md) | Carried `#51` -> `#67` checks, live regression table, & `200`-test CI Run `#89`/`#91` results |
| **Week 12 (Current)** | [**Work Checklist**](docs/week-12/work-checklist.md) | Complete 6-section Week 12 QA loop verification & peer attribution status |
| **Week 12 (Current)** | [**Bug Report (`#51` / `#67`)**](docs/week-12/bug-report.md) | Live `brewmellow` Khalti config fix, `f2b4096` HTTP `400` cancel crash fix, & `#60`–`#65` triage |
| **Week 12 (Current)** | [**Issue Priority Guide**](docs/week-12/issue-priority-guide.md) | Separate Severity vs `P0–P3` work priority & Nov 22–25 reassessment |
| **Week 12 (Current)** | [**Peer Test Notes**](docs/week-12/peer-test-notes.md) | Live browser proof, local vs CI boundaries, & teammate issue confirmations |
| **Week 12 (Current)** | [**Evidence Index & Receipts**](docs/week-12/evidence-index.md) | Index of [`w12-verification-checks.json`](docs/week-12/evidence/w12-verification-checks.json), logs & `w12-01`–`w12-11` screenshots |
| **Week 12 (Current)** | [**AI Use & Ownership Audit**](docs/week-12/ai-use-and-code-ownership-audit.md) | Week 12 AI disclosures & Area 1–4 ownership boundary updates |
| **Week 11** | [**MVP Verification Checklist**](docs/week-11/mvp-verification-checklist.md) | Official Week 11 Freeze Gate: 14 Expected/Actual checks, scope freeze, and negative boundaries |
| **Week 11** | [**Weekly Report**](docs/week-11/weekly-report.md) | Shared report with all 4 student rows, real GitHub Issues (`#49`–`#53`), and peer checks |
| **Week 11** | [**Tested-By Note**](docs/week-11/tested-by-note.md) | Cross-area non-author reproduction logs & what automated checks do NOT establish |
| **Week 11** | [**Issue Priority Guide**](docs/week-11/issue-priority-guide.md) | P0–P3 work priority register strictly separated from bug severity |
| **Week 11** | [**Sprint Quality Quick Checks**](docs/week-11/sprint-quality-quick-checks.md) | Completed Sprint 0, Sprint 1, and Sprint 2 exit checks |
| **Week 11** | [**Verification Logs (`07f1aeb`)**](docs/week-11/evidence/) | Saved backend (`154` tests) & frontend (`63/63` Vitest, `0` TS errors, `SURFACE_ISOLATION_OK`) outputs |
| **Week 11** | [**Individual Receipts**](docs/week-11/receipts/) | Week 11 evidence receipts for all 4 enrolled students |
| **Week 10** | [**Code Ownership & AI Audit**](docs/week-10/ai-use-and-code-ownership-audit.md) | Official 4-area codebase map, AI-use notes, and non-author peer verification |
| **Week 10** | [**Weekly Report**](docs/week-10/weekly-report.md) | Shared report with individual rows for all 4 students and peer check matrix |
| **Week 10** | [**Work Checklist**](docs/week-10/work-checklist.md) | Official Week 10 checklist mapping codebase areas, slices, and checks |
| **Week 10** | [**Delivery Slices**](docs/week-10/slices/) | 4 individual roadmap slices with transparent AI use disclosures |
| **Week 10** | [**Individual Receipts**](docs/week-10/receipts/) | Official individual evidence receipts for all 4 enrolled students |
| **Week 10** | [**Aditya Backend Handoff**](docs/week-10/evidence/aditya-backend-rls-handoff.md) | Core multi-tenant backend, RLS policies, and Khalti Sandbox gateway |
| **Week 10** | [**Kushan QA Handoff**](docs/week-10/evidence/kushan-independent-qa-handoff.md) | Non-author independent checkout testing & gateway cancellation recovery |
| **Week 10** | [**Aanchal UI Handoff**](docs/week-10/evidence/aanchal-storefront-a11y-handoff.md) | Localized Nepali mobile checkout, touch ergonomics, and WCAG AA contrast |
| **Week 10** | [**Rohit Resilience Handoff**](docs/week-10/evidence/rohit-resilience-health-handoff.md) | Order state machine, 5s undo toast, and /api/health/ uptime probe |
| **Week 9** | [**Weekly Report**](docs/week-09/weekly-report.md) | Shared report with ShopCraft pivot, Look Back quadrants, and individual student rows |
| **Week 9** | [**MVP Contract**](docs/week-09/mvp-contract.md) | Official scope cut contract, finish list, cut list, and Week 11 freeze gates |
| **Week 9** | [**Final Demo Roadmap**](docs/week-09/final-demo-roadmap.md) | Core journey, tenant hierarchy, and boundaries |
| **Week 9** | [**Core Evidence Matrix**](docs/week-09/core-demo-evidence-matrix.md) | Granular PASS / FAIL / NOT TESTED matrix |
| **Week 9** | [**Sprint Quality Checks**](docs/week-09/sprint-quality-quick-checks.md) | 51 passing tests, clean typecheck, and surface checks |
| **Week 9** | [**Aditya Kumar Gupta Receipt**](docs/week-09/receipts/receipt-aditya.md) | Full-stack, Khalti Sandbox v2, and tenant models |
| **Week 9** | [**Kushan Sunuwar Receipt**](docs/week-09/receipts/receipt-kushan.md) | Independent non-author sandbox testing & edge cases |
| **Week 9** | [**Aanchal Chand Thakuri Receipt**](docs/week-09/receipts/receipt-aanchal.md) | Mobile viewports (360px/390px) & WCAG AA accessibility |
| **Week 9** | [**Rohit Chhantyal Receipt**](docs/week-09/receipts/receipt-rohit.md) | Identity confirmation, backend health probe, and resilience |
| **Sprint Planning** | [**Sprint 2 Roadmap**](.planning/ROADMAP.md) | Updated GSD milestone roadmap with accurate dates |
| **Architecture** | [**Design Document**](DESIGN.md) | Architectural specification and multi-tenant schema |

---

## 👥 Engineering Team & Roles

| Student Name | GitHub Login | Core Responsibility |
|---|---|---|
| **Aditya Kumar Gupta** | [`@notyouradhee`](https://github.com/notyouradhee) | Project Lead, Full-Stack Architecture, Khalti Sandbox ePayment v2, Merchant Queue |
| **Kushan Sunuwar** | [`@Kushan2191`](https://github.com/Kushan2191) | QA Lead, Independent Non-Author Sandbox Testing, Clean Clone Runbook |
| **Aanchal Chand Thakuri** | [`@jaasly07`](https://github.com/jaasly07) | Storefront UI/UX, Mobile Viewport Ergonomics (360px/390px), WCAG AA Contrast |
| **Rohit Chhantyal** | [`@Rohit-coder201`](https://github.com/Rohit-coder201) | DevOps, Backend Health Probe (`/api/health/`), Order Lifecycle State Machine |

---

## ⚖️ Transparent Boundaries & Non-Claims
To maintain absolute engineering integrity:
- **Sandbox Currency:** Khalti transactions run in the official sandbox environment; **no real fiat currency moves**.
- **Scope Cuts:** Recurring card auto-debit, live courier GPS APIs, and AI recommender questionnaires have been formally cut to protect our delivery schedule for the Week 11 MVP Freeze Gate (November 12, 2026).

---
*Built with ❤️ in Nepal for the Ulsan College Capstone Design Course (Fall 2026).*
