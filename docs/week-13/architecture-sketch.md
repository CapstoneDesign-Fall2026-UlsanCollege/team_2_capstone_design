# Architecture Sketch — ShopCraft (Team 2)

**Team:** Team 2 — ShopCraft  
**Project:** Multi-Tenant E-Commerce SaaS Platform for Nepal's Craft Economy  
**Verified Revision:** [`d9fde40`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/d9fde40)  
**Last Updated:** Monday, November 30, 2026

---

## 1. One-Sentence Architecture

> **Frontend:** Next.js `16.3.5` + React `19.2.8` + Tailwind CSS `v4` (Vercel) / **Backend:** Django `6.1.1` + Django REST Framework `3.18.1` (Heroku) / **Data:** Neon PostgreSQL `16` (`FORCE ROW LEVEL SECURITY` on 11 tables; local dev SQLite default) / **External services:** Khalti ePayment v2 Sandbox (`dev.khalti.com`), Resend/SMTP Email OTP, Cloudinary media, Google OAuth.

---

## 2. System & Surface Boundary Diagram

```mermaid
flowchart TD
    U["Shopper / Merchant Browser"] --> FE["Next.js App Router (frontend/src/app)"]
    subgraph Surfaces ["Three Isolated UI Surfaces (enforced by check-surfaces.mjs)"]
        P["Platform Landing & Onboarding (/ , /login)"]
        S["Tenant Storefronts (/s/[storeSlug], checkout, khalti-return)"]
        M["Merchant Operations Console (/merchant/[storeSlug], orders, products)"]
    end
    FE --> Surfaces
    Surfaces -->|"REST JSON + CSRF / Session Cookie"| API["Django REST API (backend/stores, orders, catalog, accounts)"]
    API -->|"TenantDatabaseContext / StoreScopedManager"| DB["PostgreSQL 16 (Neon) — FORCE RLS (11 tables) / Local SQLite"]
    API -->|"epayment/initiate + epayment/lookup"| KH["Khalti Sandbox v2 (test-pay.khalti.com)"]
    API -->|"6-digit OTP email"| EM["Resend API / SMTP Transport"]
```

---

## 3. Main Parts, Checks & Handoff Boundaries

*(Area stewards and backups are defined once in the canonical [Codebase Area Map](../week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map); this sketch maps architecture interfaces and checks to those existing areas.)*

| Part | What It Does | Canonical Area & First Repeatable Check | Risk / Uncertainty |
|---|---|---|---|
| **UI (Storefront & Merchant Surfaces)** | Renders tenant-themed storefronts (`/s/[storeSlug]`), single-screen Nepal 7-Province checkout, and neutral slate merchant console (`/merchant/[storeSlug]`). | **Area 3 & Area 4** (`frontend/src/components/`). Run `cd frontend && npm run check:surfaces && npm run typecheck && npm test` (`16/16` Vitest files, `163` tests pass). | Storefront and merchant themes must never leak CSS tokens; physical iOS Safari virtual keyboard scroll remains open in [`Issue #52`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/52). |
| **Logic / API (Payments, RBAC, State Machine)** | Enforces server-authoritative totals in paisa, `OWNER`/`STAFF` store permissions (`test_rbac.py`), `Order.transition_status()`, and Khalti ePayment v2 `epayment/lookup/` (incl. HTTP `400 User canceled` handling `f2b4096`). | **Area 1 & Area 4** (`backend/stores/`, `backend/orders/`). Run `cd backend && python manage.py test stores.tests.test_khalti stores.tests.test_rbac` (`0` external network calls via mocked HTTP). | Live Khalti Sandbox uptime (`Issue #31`); mitigated cleanly by offline **Cash on Delivery (COD)** fallback. |
| **Data & Multi-Tenant Isolation** | Scopes every tenant record via `StoreScopedManager` + 11-table PostgreSQL `FORCE ROW LEVEL SECURITY` (`NOSUPERUSER NOBYPASSRLS`) returning `HTTP 404` on cross-store access. | **Area 1** (`backend/core/tenant_context.py`, `stores/migrations/`). Run `python manage.py test stores.tests.test_isolation` locally, and verify all `259` checks in Postgres 16 CI ([Run #114](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46471978568)). | Local Windows/macOS runs default to SQLite and skip the `10` Postgres-only RLS engine assertions; true RLS verification happens in CI or local Postgres 16. |
| **Setup / Docs / Runbooks** | Guides a newcomer from clean clone to local demo (`/s/brewmellow` + `/api/health/`) and repeatable CI smoke tests. | **Area 2** (`README.md`, [`setup-guide.md`](setup-guide.md)). Follow Steps 1–5 of [`setup-guide.md`](setup-guide.md) and confirm `HTTP 200` on `/api/health/` + `seed_brewmellow`. | Fresh-machine assumptions (Python `3.13`, Node `22+`, optional env vars) fail silently if a reader skips prerequisite checks — tested via Week 13 handoff trial. |

---

## 4. Cross-Area Interfaces & First Check for Newcomers

1. **Current Area Map Link:** [`docs/week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map`](../week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map).
2. **Primary Cross-Area Boundaries:**
   - **Checkout & Khalti Recovery (`Area 3` UI <-> `Area 1` API):** `CheckoutForm.tsx` and `/checkout/khalti-return/page.tsx` depend on `StoreCheckoutQuoteView`, `StoreCheckoutPlaceView`, and `StoreKhaltiVerifyView` (`backend/stores/api.py`, `khalti.py`).
   - **Merchant Fulfillment & RBAC (`Area 4` UI <-> `Area 1` Permissions):** `MerchantStoreGuard.tsx` consumes `StoreMembership(role='OWNER'|'STAFF')` responses verified in `test_rbac.py` and `merchant-rbac.test.ts`.
   - **Database Isolation & Migrations (`Area 1` <-> `Area 4`):** `backend/core/tenant_context.py` pairs with Heroku/Neon `migrate` + `collectstatic` checked in GitHub Actions `backend` job.
3. **What Someone Outside the Team Should Check First:**
   - Clone -> follow [`setup-guide.md`](setup-guide.md) Steps 1–3 -> hit `GET /api/health/` -> load `/s/brewmellow` and place a **COD** order without needing gateway keys -> run `manage.py test stores.tests.test_isolation` and `frontend` `npm test`.

---

## 5. Key Architectural Decisions & Risks

| Decision | Why We Chose It | Risk / Boundary |
|---|---|---|
| **Server-Authoritative Khalti Verification + Offline COD Fallback** | Prevents client-side amount/status spoofing and prevents demo crashes if external Khalti Sandbox is slow (`Issue #31`). | Live Khalti requires per-store encrypted key (`Fernet`); `COD` stays zero-dependency. |
| **PostgreSQL `FORCE RLS` + App-Layer `StoreScopedManager`** | Defense-in-depth guarantees Store A cannot read Store B even on query mistakes. | SQLite local dev skips Postgres RLS SQL policies (`10` skipped tests locally; verified in Postgres 16 CI [Run #114](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46471978568)). |
| **Strict Surface Separation (`check-surfaces.mjs`)** | Prevents merchant Polaris/slate tokens from mixing with customer storefront theme tokens. | Violating token imports fails `npm run check:surfaces` immediately in CI. |

### What Could Break?
- Running `next build` or live frontend against a missing `NEXT_PUBLIC_API_BASE_URL` (frontend falls back or misroutes SSR fetches).
- Attempting live Khalti or real Email OTP locally without configuring test credentials (`COD` + `KHALTI_MOCK_MODE=True` debug mode cover offline verification safely).
- Deploying migrations affecting tenant tables without verifying under non-superuser `NOSUPERUSER NOBYPASSRLS` Postgres role (protected by CI job `Backend (Django + Postgres FORCE RLS)`).
