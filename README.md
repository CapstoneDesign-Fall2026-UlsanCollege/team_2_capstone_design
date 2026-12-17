# ShopCraft

**Multi-tenant e-commerce platform engineered for Nepal's independent craft economy** — NPR pricing, 7-province checkout, server-verified Khalti ePayment v2 + Cash on Delivery fallback, and 11-table PostgreSQL Row-Level Security.

**Team:** Team 2 (Capstone Design, Ulsan College — Fall 2026) · **Last updated:** December 17, 2026 · **Verified baseline:** [`0a9fc9c`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/0a9fc9c) ([CI Run #119](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46838380141))

[![Live Production](https://img.shields.io/badge/Production-shopcraft.me-16a34a?style=flat-square)](https://shopcraft.me)
[![CI Run #119](https://img.shields.io/badge/CI%20Run%20%23119-422%20checks%20passing-16a34a?style=flat-square)](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46838380141)
[![Backend](https://img.shields.io/badge/Django%206.1.1-259%20tests-092e20?style=flat-square)](backend/stores/tests/test_isolation.py)
[![Frontend](https://img.shields.io/badge/Next.js%2016.3.5-163%2F163%20Vitest%20%C2%B7%200%20TS%20errors-0284c7?style=flat-square)](frontend/package.json)
[![Payments](https://img.shields.io/badge/Payments-Khalti%20Sandbox%20v2%20%2B%20COD-6d28d9?style=flat-square)](docs/week-09/core-demo-evidence-matrix.md)

[Overview](#overview--target-users) · [Live Demo](#live-demo--visual-preview) · [Features](#what-works-now) · [Architecture](#system-architecture--repository-structure) · [Tech Stack](#tech-stack--verified-versions) · [Quick Start](#quick-start--local-development-clean-clone-zero-secrets) · [Deployment](#environment-configuration--production-deployment) · [Testing](#testing--verification) · [Known Limits](#known-limitations-honest-boundaries--post-beta-roadmap) · [Documentation](#documentation--capstone-deliverables) · [Team](#engineering-team--roles)

---

## Overview & Target Users

**ShopCraft** is a full-stack multi-tenant e-commerce SaaS engine built so independent craft producers across Nepal can launch branded online storefronts with localized Nepali delivery validation, native Khalti digital payments, Cash on Delivery (COD) support, and database-enforced tenant isolation.

Following our Midterm review (where Team 2 was rated **Exceeds**), we pivoted from a single standalone coffee shop (**BrewMellow**) to the **ShopCraft** multi-tenant engine—preserving BrewMellow (`/s/brewmellow`) as our flagship Tenant #1 while adding **Pahadi Honey** (`/s/pahadi-honey`) and multi-store provisioning to prove strict cross-tenant isolation.

### Target Users

- **Independent Nepali Craft Producers:** Specialty coffee roasters, wild honey harvesters, tea and botanical makers, apparel studios, and artisans who want their own direct-to-consumer storefront without marketplace clutter or Shopify's lack of native Khalti and Nepal 7-province addressing.
- **Nepali Online Shoppers:** Mobile-first buyers who want clean product configuration, localized province/municipality/ward checkout with `98`/`97` phone validation, and instant choice between Khalti wallet payments and Cash on Delivery.

---

## Live Demo & Visual Preview

| Surface | URL | Purpose |
|---|---|---|
| **Platform Home & Sandbox** | [`https://shopcraft.me`](https://shopcraft.me) | Storefront look selector, interactive preview, and store onboarding |
| **Flagship Store #1 (BrewMellow)** | [`https://shopcraft.me/s/brewmellow`](https://shopcraft.me/s/brewmellow) | Himalayan single-origin coffee storefront and checkout demo |
| **Isolation Store #2 (Pahadi Honey)** | [`https://shopcraft.me/s/pahadi-honey`](https://shopcraft.me/s/pahadi-honey) | Second tenant used to verify zero cart bleed and `HTTP 404` isolation |
| **Merchant Operations Console** | [`https://shopcraft.me/merchant/brewmellow/orders`](https://shopcraft.me/merchant/brewmellow/orders) | Fulfillment queue, order state machine, catalog, and settings |
| **API Health Probe** | `GET /api/health/` | Zero-DB-query probe returning `{"status": "ok", "service": "shopcraft-api"}` |

<table>
  <tr>
    <td width="40%" valign="top">
      <strong>Platform &amp; Interactive Builder</strong><br />
      <img src="docs/week-14/pitch-assets/slide-03-homepage-1280x800.png" alt="ShopCraft platform landing page and store builder preview" />
    </td>
    <td width="40%" valign="top">
      <strong>Merchant Operations Console</strong><br />
      <img src="docs/week-14/pitch-assets/slide-06-merchant-console-1280x800.png" alt="ShopCraft merchant operations console" />
    </td>
    <td width="20%" valign="top">
      <strong>Mobile Checkout</strong><br />
      <img src="docs/week-14/pitch-assets/slide-05-mobile-checkout-390x844.png" alt="Mobile 7-province Nepal checkout on 390x844 viewport" />
    </td>
  </tr>
</table>

---

## What Works Now

- **Multi-Tenant Security & Data Isolation:**
  - **11-Table PostgreSQL `FORCE ROW LEVEL SECURITY`:** Enforced under a restricted `NOSUPERUSER NOBYPASSRLS` database role (`shopcraft_app`) paired with Django `TenantDatabaseContext` and `StoreScopedManager`. Cross-tenant probes fail with `HTTP 404`.
  - **Access Control & Hardening:** `OWNER` vs. `STAFF` RBAC with sole-owner protection, tamper-evident `MerchantAuditLog`, unguessable UUID order tracking tokens, Fernet AES-256 encrypted per-store Khalti keys, DRF `NUM_PROXIES` IP handling, and database-backed rate limiting (`ActionRateLimit`).
- **Storefront Surface (`/s/[storeSlug]`):**
  - Four switchable storefront theme presets (`editorial-warm`, `pahadi-sage`, `ktm-bold`, `midnight-obsidian`) driven by `--sf-*` CSS tokens and guarded by `scripts/check-surfaces.mjs` (`SURFACE_ISOLATION_OK`).
  - Store-namespaced cart persistence (`sc:{storeSlug}:cart`), product/variant selection, promo code redemption, and a store-scoped customer portal (passwordless 6-digit Email OTP + Google OAuth, saved delivery addresses, order history & timeline).
  - Single-screen Nepal 7-Province checkout enforcing `^(98|97)\d{8}$` mobile validation prior to submission.
- **Dual-Rail Checkout (Khalti Sandbox v2 + COD):**
  - **Khalti ePayment v2:** Server-authoritative NPR paisa pricing, `epayment/initiate/`, and idempotent `epayment/lookup/` `pidx` verification — including clean recovery when a user cancels on Khalti (`HTTP 400 User canceled`) with promo count and inventory lock release.
  - **Cash on Delivery (COD):** Zero-external-dependency offline checkout (`CONFIRMED` / `COD_PENDING`).
- **Merchant Console (`/merchant/[storeSlug]`):**
  - Neutral Polaris-style workspace covering Overview KPIs, Orders queue + validated status transitions (`PAID` / `CONFIRMED` → `PROCESSING` → `SHIPPED` → `DELIVERED`) with 5-second undo toast and printable thermal/A4 courier packing slips, Products & Variant matrix, Inventory tracking, Discounts engine, Nepal 7-province Analytics & payment rail mix, Customers directory, Theme customizer (Cloudinary signed uploads with local dev fallback), Staff RBAC, and Audit Log.

> **Scope Boundary (Frozen Demo vs. Post-Freeze Hardening):** Our capstone demo promise remains frozen at the Week 11 Freeze Gate ([`mvp-freeze-record.md`](docs/week-11/mvp-freeze-record.md) / [`final-handoff.md`](docs/week-13/final-handoff.md)). Post-freeze UI/theme polish and security hardening (`PR #68`, `PR #82`, `#69`–`#86` → `0a9fc9c`) stay documented separately from the frozen 5-step demo path.

---

## System Architecture & Repository Structure

ShopCraft runs a Next.js App Router frontend communicating via same-origin `/api/*` rewrites with a Django REST backend backed by PostgreSQL 16 (Neon in production, SQLite locally by default).

```mermaid
flowchart TD
    U["Shopper or Merchant Browser"] --> FE["Next.js 16 App Router"]
    subgraph Surfaces[Three Isolated UI Surfaces]
        P["Platform: /, /login, /signup, /merchant/new"]
        S["Storefronts: /s/storeSlug, checkout, account"]
        M["Merchant Console: /merchant/storeSlug"]
    end
    FE --> P
    FE --> S
    FE --> M
    P -->|Same-origin REST API + CSRF| API["Django 6.1.1 + DRF API"]
    S -->|Same-origin REST API + CSRF| API
    M -->|Same-origin REST API + CSRF| API
    API -->|TenantDatabaseContext + StoreScopedManager| DB["PostgreSQL 16 FORCE RLS 11 tables / SQLite local"]
    API -->|epayment initiate + lookup| KH["Khalti Sandbox ePayment v2"]
    API -->|6-digit OTP email| EM["Resend HTTP API or SMTP"]
    API -->|Signed image uploads| CL["Cloudinary or local dev media"]
```

- **Architecture Sketch:** [`docs/week-13/architecture-sketch.md`](docs/week-13/architecture-sketch.md)
- **Design Document:** [`DESIGN.md`](DESIGN.md)
- **Canonical Codebase Area Map:** [`docs/week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map`](docs/week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map)

```text
team_2_capstone_design/
├── backend/
│   ├── accounts/          # Passwordless Email OTP, Google OAuth, DeliveryAddress
│   ├── catalog/           # Store-scoped Product, Variant, Discount models
│   ├── core/              # Settings, URLs (/api/health/), email transport, TenantDatabaseContext
│   ├── orders/            # Order, OrderItem, OrderEvent state machine
│   ├── stores/            # Store APIs, Khalti v2 integration, analytics/discounts, seed commands, tests
│   └── .env.example       # Zero-secret local SQLite dev defaults
├── frontend/
│   ├── scripts/           # check-surfaces.mjs (CSS & surface token isolation guard)
│   ├── src/app/
│   │   ├── (platform)/    # Platform marketing home, auth, /merchant/new onboarding
│   │   ├── s/[storeSlug]/ # Public storefronts, PDP, checkout, khalti-return, customer account
│   │   └── merchant/      # Merchant console (overview, orders, products, inventory, analytics, settings)
│   ├── src/components/    # platform/, storefront/, merchant/, account/, auth/, ui/
│   └── .env.example       # Zero-secret local API origin defaults
├── docs/                  # Weeks 01–16 capstone reports, evidence logs, receipts & demo scripts
├── DESIGN.md              # Architecture & multi-tenant schema specification
└── PRODUCTION_SETUP.md    # Vercel + Heroku + Neon PostgreSQL deployment runbook
```

---

## Tech Stack & Verified Versions

| Layer | Technology | Verified Version / Details |
|---|---|---|
| **Frontend** | Next.js (App Router), React, TypeScript, Tailwind CSS | **Next.js `16.3.5`** · **React `19.2.8`** · **TypeScript `5`** · **Tailwind CSS `v4`** · **Vitest `3.2.7`** |
| **Backend** | Django + Django REST Framework | **Python `3.13`** (`3.13.1` local / `3.13` CI) · **Django `6.1.1`** · **DRF `3.18.1`** · `cryptography 50.0.2` · `Pillow 12.3.0` |
| **Database** | PostgreSQL 16 (CI / Neon Prod) + SQLite (Local Dev) | **PostgreSQL `16`** (`postgres:16-alpine` CI) with `FORCE ROW LEVEL SECURITY` on 11 tables; zero-setup SQLite when `DJANGO_DEBUG=True` |
| **Payments** | Khalti ePayment v2 + Cash on Delivery | Official Sandbox (`test-pay.khalti.com`) server-side `pidx` lookup + offline COD fallback |
| **Surface Guard** | Custom Node.js static check | [`frontend/scripts/check-surfaces.mjs`](frontend/scripts/check-surfaces.mjs) (**Node.js `22+`**, **`npm 11+`**) |
| **Hosting & CI** | Vercel, Heroku, Neon, GitHub Actions | Vercel (`shopcraft.me`), Heroku (`api`), Neon Serverless Postgres, GitHub Actions |

---

## Quick Start — Local Development (Clean Clone, Zero Secrets)

**Prerequisites:** **Git**, **Python `3.13`**, and **Node.js `22+` (`npm 11+`)**. No PostgreSQL installation or third-party API keys are required locally—`DJANGO_DEBUG=True` defaults to SQLite, `KHALTI_MOCK_MODE=True` enables local Khalti simulation, and Cash on Delivery works completely offline.

### 1. Clone the Repository

```bash
git clone https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design.git
cd team_2_capstone_design
git checkout main
```

### 2. Backend Setup & Seed Sample Stores

```bash
cd backend
python -m venv venv
```

Activate the virtual environment and copy the zero-secret `.env.example` (required because `backend/core/settings.py` fails closed to `DEBUG=False` when `.env` is absent):

**Windows (PowerShell):**
```powershell
.\venv\Scripts\activate
Copy-Item .env.example .env
```

**macOS / Linux:**
```bash
source venv/bin/activate
cp .env.example .env
```

Install dependencies, initialize SQLite, seed BrewMellow & sample stores, and start Django:

```bash
pip install -r requirements.txt
python manage.py check            # Expected: System check identified no issues (0 silenced).
python manage.py migrate          # Expected: OK ("skipping Postgres RLS" info on SQLite is normal)
python manage.py seed_brewmellow  # Expected: BrewMellow Store #1 seeded successfully.
python manage.py runserver        # Expected: http://127.0.0.1:8000/
```

Verify the health endpoint in another terminal or browser: `http://127.0.0.1:8000/api/health/` → `{"status": "ok", "service": "shopcraft-api"}` (`HTTP 200`).

### 3. Frontend Setup

Open a second terminal at the repository root:

```bash
cd frontend
```

Copy the zero-secret frontend `.env.example` so Next.js SSR and browser helpers reach Django:

**Windows (PowerShell):**
```powershell
Copy-Item .env.example .env.local
```

**macOS / Linux:**
```bash
cp .env.example .env.local
```

Install packages and start the Next.js dev server:

```bash
npm install
npm run dev
# Expected: Ready on http://localhost:3000 -> open http://localhost:3000/s/brewmellow
```

> **Full Step-by-Step Guide & Verified Clean-Clone Log:** [`docs/week-13/setup-guide.md`](docs/week-13/setup-guide.md) · [`w13-clean-clone-trial.txt`](docs/week-13/evidence/w13-clean-clone-trial.txt)

---

## Environment Configuration & Production Deployment

For full production topology (**Vercel** + **Heroku** + **Neon Postgres `FORCE RLS`**), DNS setup, and rollback procedures, see [**PRODUCTION_SETUP.md**](PRODUCTION_SETUP.md).

### Key Environment Variables

| Variable | Local Default (`.env.example`) | Production / Notes |
|---|---|---|
| `DJANGO_DEBUG` | `True` | Must be `False` in production |
| `DATABASE_URL` | Unset (SQLite) | PostgreSQL 16 connection string with `shopcraft_app` role |
| `DJANGO_SECRET_KEY` | Auto dev fallback | Required (`>= 32` chars) when `DJANGO_DEBUG=False` |
| `FIELD_ENCRYPTION_KEY` | Auto dev fallback | Required Fernet base64 key for encrypting per-store Khalti keys |
| `KHALTI_MOCK_MODE` | `True` | Must be `False` when `DJANGO_DEBUG=False` |
| `EMAIL_TRANSPORT` | Console / unset | `resend_api` (default) or `smtp` in production |
| `NEXT_PUBLIC_API_BASE_URL` / `DJANGO_API_ORIGIN` | `http://127.0.0.1:8000` | Production API origin for Next.js SSR & browser requests |
| `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET` | Unset (local disk fallback) | Required in production for signed store/product image uploads |
| `GOOGLE_CLIENT_ID` | Unset | Optional; enables Google OAuth sign-in |

### Transactional Email OTP (`EMAIL_TRANSPORT`)

ShopCraft dispatches 6-digit login OTP emails asynchronously after `transaction.on_commit` using either **Resend HTTP API** (`resend_api`) or Django's **SMTP** backend (`smtp`):

```env
# Option A: Resend HTTP API (Default)
EMAIL_TRANSPORT=resend_api
DEFAULT_FROM_EMAIL=auth@send.<domain>
RESEND_API_KEY=<your-resend-api-key>
RESEND_TIMEOUT=4.5

# Option B: Standard SMTP Relay (e.g., Brevo)
EMAIL_TRANSPORT=smtp
DEFAULT_FROM_EMAIL=auth@send.<domain>
EMAIL_HOST=smtp-relay.brevo.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
EMAIL_HOST_USER=<smtp-login>
EMAIL_HOST_PASSWORD=<smtp-key>
EMAIL_TIMEOUT=10
```

Verify live email delivery synchronously with:

```bash
python manage.py send_test_email <recipient-address>
```

---

## Testing & Verification

All checks below pass cleanly on verified baseline [`0a9fc9c`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/0a9fc9c) ([CI Run #119](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46838380141), recorded in [`w14-verification-checks.json`](docs/week-14/evidence/w14-verification-checks.json)):

### Automated Test Suites

```bash
# 1. Full Django backend suite (259 tests discovered)
cd backend
python manage.py check
python manage.py test accounts catalog orders stores --verbosity 2
# Local SQLite: Ran 259 tests ... OK (249 passed, 10 Postgres-only FORCE RLS checks skipped)
# PostgreSQL 16 (CI Run #119): all 259 tests pass under NOSUPERUSER NOBYPASSRLS

# 2. Cross-tenant HTTP 404 isolation suite
python manage.py test stores.tests.test_isolation --verbosity 2

# 3. Frontend unit tests, TypeScript, CSS surface guard, and production build
cd ../frontend
npm test                 # Test Files 16 passed (16) · Tests 163 passed (163)
npm run typecheck        # 0 TypeScript errors
npm run check:surfaces   # SURFACE_ISOLATION_OK
npm run build            # Next.js production webpack build
```

### Health Probe & End-to-End Walkthrough

```bash
curl http://127.0.0.1:8000/api/health/
# Response: {"status": "ok", "service": "shopcraft-api"}
```

1. Open `http://localhost:3000/s/brewmellow` (or [`https://shopcraft.me/s/brewmellow`](https://shopcraft.me/s/brewmellow)).
2. Add **Gulmi Reserve** (`150g` for `Rs. 450`, or `250g` for `Rs. 650`) to the bag and reload to confirm cart persistence.
3. Proceed to Checkout, test invalid phone rejection (`98412345`), then enter a valid Nepali delivery address (e.g., Bagmati Province, Kathmandu, phone `9841234567`).
4. Complete either **Cash on Delivery (COD)** (instant offline `CONFIRMED`) or **Khalti Sandbox** (`9800000000` / OTP `987654` → `PAID`).
5. Inspect `/merchant/brewmellow/orders` to transition the order status, test the 5-second undo toast, and verify `/s/pahadi-honey` retains an isolated `0`-item bag.

---

## Known Limitations, Honest Boundaries & Post-Beta Roadmap

- **Current Beta & Payment Mode:** ShopCraft is free (`Rs. 0 / month`) during beta. Khalti runs strictly in official **Sandbox v2** test mode (**no real NPR fiat currency moves**). Any Starter/Growth/Pro tiers referenced in pitch slides are proposed post-beta pricing only.
- **Local SQLite vs. PostgreSQL Parity:** Local dev defaults to SQLite so new contributors need zero Postgres setup, which skips the `10` engine-level `FORCE RLS` tests. Full 259-test PostgreSQL 16 verification runs automatically in GitHub Actions CI.
- **Open Minor Items (`0` Blockers, `0` Major Bugs — [`bug-status.md`](docs/week-15/bug-status.md)):**
  - Physical iPhone Safari on-screen keyboard ergonomics remain an unverified hardware check ([Issue `#52`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/52); emulated `390x844` mobile passes).
  - Minor sticky-bar `scroll-margin` adjustment on `#checkout-province` (`w14-04`); keyboard tab focus works across all 12 checkout controls.
- **Deferred for Market Launch (Post-Capstone):** Transactional order/staff-invite emails (currently OTP emails only), SMS/WhatsApp order updates, custom `.com.np` domain routing middleware + SSL (UI placeholder in Settings), eSewa / standalone Fonepay gateways, merchant refund initiation API, live courier shipping label APIs, and multi-image product galleries.
- **Permanently Cut from Capstone MVP (`PR #45`):** Shopper recurring subscriptions, live courier GPS tracking, multi-currency FX, and AI recommender quizzes.

---

## Documentation & Capstone Deliverables

### Key Handoff & Final Gate Documents

| Milestone | Document | Summary |
|---|---|---|
| **Week 16 (Final)** | [**Final Presentation Slides (PDF / PPTX)**](docs/week-16/ShopCraft_Final_Presentation.pdf) | Final 13-slide pitch deck ([`PDF`](docs/week-16/ShopCraft_Final_Presentation.pdf) · [`PPTX`](docs/week-16/ShopCraft_Final_Presentation.pptx)) synced to the 3-speaker side-by-side demo |
| **Week 16 (Final)** | [**Week 16 Weekly Report**](docs/week-16/weekly-report.md) | Final demo & presentation evidence, speaker roles, honest boundaries, and handoff bridge |
| **Week 16 (Final)** | [**Contribution Audit & Receipts**](docs/week-16/contribution-receipt-audit.md) | Team contribution audit and individual receipts in [`docs/week-16/receipts/`](docs/week-16/receipts/) |
| **Week 15** | [**Final Readiness Report & Bug Status**](docs/week-15/final-readiness-report.md) | Readiness gate, [`final-readiness-checklist.md`](docs/week-15/final-readiness-checklist.md), and [`bug-status.md`](docs/week-15/bug-status.md) (`0` Blockers / `0` Major) |
| **Week 14** | [**Final Demo Script & Fallback Plan**](docs/week-14/final-demo-script.md) | 12-minute synced cue script, 3-tier fallback ladder, [`slides.html`](docs/week-14/slides.html), and [`pitch-assets/`](docs/week-14/pitch-assets/) |
| **Week 13** | [**Setup Guide & Clean-Clone Proof**](docs/week-13/setup-guide.md) | Clean-clone steps, visible checks, and [`w13-clean-clone-trial.txt`](docs/week-13/evidence/w13-clean-clone-trial.txt) |
| **Week 13** | [**Architecture Sketch & Final Handoff**](docs/week-13/architecture-sketch.md) | System boundaries and [`final-handoff.md`](docs/week-13/final-handoff.md) (frozen vs. post-freeze separation) |
| **Week 10** | [**Canonical Codebase Area Map & AI Audit**](docs/week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map) | Areas 1–4 stewards, backup partners, repeatable checks, and AI-use disclosures |
| **Ops & Design** | [**Production Setup**](PRODUCTION_SETUP.md) · [**Design Doc**](DESIGN.md) | Vercel + Heroku + Neon RLS runbook and architectural schema |

<details>
<summary>View full Week 9–16 deliverables &amp; evidence archive</summary>

| Week | Document | Summary |
|---|---|---|
| **Week 16** | [`docs/week-16/ShopCraft_Final_Presentation.pdf`](docs/week-16/ShopCraft_Final_Presentation.pdf) | Final 13-slide presentation deck ([`PPTX`](docs/week-16/ShopCraft_Final_Presentation.pptx) · [`PDF`](docs/week-16/ShopCraft_Final_Presentation.pdf)) |
| **Week 16** | [`docs/week-16/weekly-report.md`](docs/week-16/weekly-report.md) | Final Weekly Report |
| **Week 16** | [`docs/week-16/contribution-receipt-audit.md`](docs/week-16/contribution-receipt-audit.md) | Weeks 9–16 contribution receipt audit |
| **Week 16** | [`docs/week-16/receipts/`](docs/week-16/receipts/) | Individual Week 16 receipts (`receipt-aditya.md`, `receipt-kushan.md`, `receipt-rohit.md`, `receipt-aanchal.md`) |
| **Week 15** | [`docs/week-15/final-readiness-report.md`](docs/week-15/final-readiness-report.md) | Final Readiness Report |
| **Week 15** | [`docs/week-15/final-readiness-checklist.md`](docs/week-15/final-readiness-checklist.md) | Demo, project, and contribution readiness gate |
| **Week 15** | [`docs/week-15/bug-status.md`](docs/week-15/bug-status.md) | Blocker & Major bug register |
| **Week 15** | [`docs/week-15/contribution-receipt-audit.md`](docs/week-15/contribution-receipt-audit.md) | Week 15 contribution audit |
| **Week 15** | [`docs/week-15/sprint-quality-quick-checks.md`](docs/week-15/sprint-quality-quick-checks.md) | Sprint 4 quality quick checks |
| **Week 14** | [`docs/week-14/final-demo-script.md`](docs/week-14/final-demo-script.md) | Locked 12-minute demo script & 3-tier fallback |
| **Week 14** | [`docs/week-14/weekly-report.md`](docs/week-14/weekly-report.md) | Rehearsal report & exact-login entries |
| **Week 14** | [`docs/week-14/contribution-receipt-audit.md`](docs/week-14/contribution-receipt-audit.md) | Week 14 slice & stewardship audit |
| **Week 14** | [`docs/week-14/sprint-quality-quick-checks.md`](docs/week-14/sprint-quality-quick-checks.md) | Sprint 3 quick checks, [`final-readiness-checklist.md`](docs/week-14/final-readiness-checklist.md), [`w14-verification-checks.json`](docs/week-14/evidence/w14-verification-checks.json) |
| **Week 14** | [`docs/week-14/ai-use-and-code-ownership-audit.md`](docs/week-14/ai-use-and-code-ownership-audit.md) | Stage dependency & AI audit |
| **Week 13** | [`docs/week-13/weekly-report.md`](docs/week-13/weekly-report.md) | Week 13 Handoff report |
| **Week 13** | [`docs/week-13/peer-test-notes.md`](docs/week-13/peer-test-notes.md) | Clean-clone trial & reader notes |
| **Week 13** | [`docs/week-13/work-checklist.md`](docs/week-13/work-checklist.md) | Week 13 checklist · [`ai-use-and-code-ownership-audit.md`](docs/week-13/ai-use-and-code-ownership-audit.md) · [`w13-verification-checks.json`](docs/week-13/evidence/w13-verification-checks.json) |
| **Week 12** | [`docs/week-12/weekly-report.md`](docs/week-12/weekly-report.md) | Week 12 QA report & live Khalti fix |
| **Week 12** | [`docs/week-12/qa-checklist.md`](docs/week-12/qa-checklist.md) | QA checklist & CI verification |
| **Week 12** | [`docs/week-12/work-checklist.md`](docs/week-12/work-checklist.md) | Week 12 QA loop verification |
| **Week 12** | [`docs/week-12/bug-report.md`](docs/week-12/bug-report.md) | Live `brewmellow` Khalti config & `f2b4096` cancel fix |
| **Week 12** | [`docs/week-12/issue-priority-guide.md`](docs/week-12/issue-priority-guide.md) | Severity vs. `P0–P3` priority guide |
| **Week 12** | [`docs/week-12/peer-test-notes.md`](docs/week-12/peer-test-notes.md) | Live browser proof & peer confirmations |
| **Week 12** | [`docs/week-12/evidence-index.md`](docs/week-12/evidence-index.md) | [`w12-verification-checks.json`](docs/week-12/evidence/w12-verification-checks.json) & screenshots `w12-01`–`w12-11` |
| **Week 12** | [`docs/week-12/ai-use-and-code-ownership-audit.md`](docs/week-12/ai-use-and-code-ownership-audit.md) | Week 12 AI disclosures |
| **Week 11** | [`docs/week-11/mvp-freeze-record.md`](docs/week-11/mvp-freeze-record.md) | Official Week 11 Freeze Gate record |
| **Week 11** | [`docs/week-11/mvp-verification-checklist.md`](docs/week-11/mvp-verification-checklist.md) | 14 Expected/Actual verification checks |
| **Week 11** | [`docs/week-11/weekly-report.md`](docs/week-11/weekly-report.md) | Week 11 report & Issues `#49`–`#53` |
| **Week 11** | [`docs/week-11/tested-by-note.md`](docs/week-11/tested-by-note.md) | Cross-area non-author checks |
| **Week 11** | [`docs/week-11/issue-priority-guide.md`](docs/week-11/issue-priority-guide.md) | `P0–P3` priority register |
| **Week 11** | [`docs/week-11/sprint-quality-quick-checks.md`](docs/week-11/sprint-quality-quick-checks.md) | Sprint 0–2 quality quick checks |
| **Week 11** | [`docs/week-11/evidence/`](docs/week-11/evidence/) | Verification logs (`07f1aeb`) |
| **Week 11** | [`docs/week-11/receipts/`](docs/week-11/receipts/) | Week 11 individual receipts |
| **Week 10** | [`docs/week-10/ai-use-and-code-ownership-audit.md`](docs/week-10/ai-use-and-code-ownership-audit.md) | Canonical 4-area codebase map & AI audit |
| **Week 10** | [`docs/week-10/weekly-report.md`](docs/week-10/weekly-report.md) | Week 10 report & peer check matrix |
| **Week 10** | [`docs/week-10/work-checklist.md`](docs/week-10/work-checklist.md) | Week 10 work checklist |
| **Week 10** | [`docs/week-10/slices/`](docs/week-10/slices/) | 4 individual roadmap slices |
| **Week 10** | [`docs/week-10/receipts/`](docs/week-10/receipts/) | Week 10 individual receipts |
| **Week 10** | [`docs/week-10/evidence/`](docs/week-10/evidence/) | Area handoffs (Aditya, Kushan, Aanchal, Rohit) |
| **Week 09** | [`docs/week-09/weekly-report.md`](docs/week-09/weekly-report.md) | ShopCraft pivot & Week 9 report |
| **Week 09** | [`docs/week-09/mvp-contract.md`](docs/week-09/mvp-contract.md) | Scope cut & finish/cut lists |
| **Week 09** | [`docs/week-09/final-demo-roadmap.md`](docs/week-09/final-demo-roadmap.md) | Final demo promise, core journey & fallback link |
| **Week 09** | [`docs/week-09/core-demo-evidence-matrix.md`](docs/week-09/core-demo-evidence-matrix.md) | PASS / FAIL / NOT TESTED evidence matrix |
| **Week 09** | [`docs/week-09/sprint-quality-quick-checks.md`](docs/week-09/sprint-quality-quick-checks.md) | Week 9 quality quick checks |
| **Week 09** | [`docs/week-09/receipts/`](docs/week-09/receipts/) | Week 9 individual receipts |
| **Planning** | [`.planning/ROADMAP.md`](.planning/ROADMAP.md) | Milestone & vertical slice roadmap |

</details>

---

## Engineering Team & Roles

| Student | GitHub | Codebase Area | Core Responsibility |
|---|---|---|---|
| **Aditya Kumar Gupta** | [`@notyouradhee`](https://github.com/notyouradhee) | Area 1 (Backup: `@Rohit-coder201`) | Project Lead, Multi-Tenant Architecture, PostgreSQL `FORCE RLS`, Khalti Sandbox v2, Merchant Console |
| **Kushan Sunuwar** | [`@Kushan2191`](https://github.com/Kushan2191) | Area 2 (Backup: `@jaasly07`) | QA Lead, Non-Author Sandbox Verification, Clean-Clone Runbooks & Edge-Case Testing |
| **Aanchal Chand Thakuri** | [`@jaasly07`](https://github.com/jaasly07) | Area 3 (Backup: `@Kushan2191`) | Storefront UI/UX, Mobile Viewport Ergonomics (`360px`/`390px`), WCAG AA Contrast |
| **Rohit Chhantyal** | [`@Rohit-coder201`](https://github.com/Rohit-coder201) | Area 4 (Backup: `@notyouradhee`) | DevOps, `/api/health/` Probe, Order Lifecycle State Machine, CI `FORCE RLS` Checks |

---

Built in Nepal for the Ulsan College Capstone Design Course (Fall 2026).
