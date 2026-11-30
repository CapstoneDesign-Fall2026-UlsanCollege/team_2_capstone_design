# Final Handoff & Confirmed Feature List — ShopCraft (Team 2)

**Team:** Team 2 — **ShopCraft**  
**Project:** Multi-Tenant E-Commerce SaaS Platform for Nepal's Craft Economy  
**Evaluated Revision:** [`d9fde40`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/d9fde40) (Frozen Baseline: [`w11-mvp-freeze-2026-11-18`](../week-11/mvp-freeze-record.md))  
**Date:** Monday, November 30, 2026 (Week 13 Handoff Checkpoint)

> **Scope Rule Protected:** Closed implementation PRs (`#68`, `#82`) and post-freeze hardening commits (`#69`–`#86` -> `d9fde40`) are documented strictly as reliability/theme support and are **never claimed as handoff proof or new demo scope promises**.

---

## 1. Confirmed Final Feature List (Frozen Promise vs. Hardening vs. Cut)

### A. Frozen Core Demo Promise — Ready to Demonstrate
| Promised Capability ([`final-demo-roadmap.md`](../week-09/final-demo-roadmap.md)) | Current Status | Verification Proof & Direct Link |
|---|---|---|
| **1. Multi-Tenant Storefront & Cart Isolation** (`/s/brewmellow`, `/s/pahadi-honey`) | **Ready** | Verified live on `https://shopcraft.me` ([`w12-01`](../week-12/evidence/screenshots/w12-01-brewmellow-template-cart-persistence.png), [`w12-03`](../week-12/evidence/screenshots/w12-03-pahadi-honey-template-bag-isolation.png)); zero bag bleed across store slugs. |
| **2. Single-Screen Nepal Checkout & Validation** (7 Provinces, 10-digit `^(98\|97)\d{8}$`) | **Ready** *(Emulated Mobile; Hardware Open)* | Live `390x844` pre-POST validation rejects invalid numbers (`98412345`, [`w12-04`](../week-12/evidence/screenshots/w12-04-mobile-390-checkout-validation.png)); desktop/CI Vitest `16/16` pass (`d9fde40`). *Boundary:* physical iOS hardware keyboard test open in [`Issue #52`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/52). |
| **3. Khalti Sandbox ePayment v2 + HTTP `400` Cancel Recovery + COD Fallback** | **Ready** *(Sandbox Only; Zero Real Fiat)* | Live Sandbox `#BR-2026-0005` `PAID` ([`w12-08`](../week-12/evidence/screenshots/w12-08-khalti-sandbox-order-br-2026-0005-paid.png)); live cancel `#BR-2026-0007` fixed in [`f2b4096`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/f2b4096) ([`w12-11`](../week-12/evidence/screenshots/w12-11-live-khalti-cancel-recovered.png)); confirmed by `@Kushan2191` in [`#67`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/67#issuecomment-7154959427); zero-network `COD` fallback verified. |
| **4. Merchant Fulfillment Console & RBAC Guard** (`/merchant/brewmellow/orders`) | **Ready** | State transitions (`PAID -> PROCESSING -> SHIPPED -> DELIVERED`), 5s undo, unpaid Khalti vs COD packing slip (`PR #65`), `OWNER`/`STAFF` RBAC (`test_rbac.py`, `merchant-rbac.test.ts`), confirmed outside Area 4 by `@jaasly07` ([`#67`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/67#issuecomment-7154989940)). |
| **5. 11-Table PostgreSQL `FORCE RLS` Tenant Isolation** (`HTTP 404` guard) | **Ready** *(CI Postgres Verified; SQLite Skips Engine RLS)* | `test_isolation.py`, `test_rls_concurrency.py`, and all `259` backend tests pass under `postgres:16-alpine` `NOSUPERUSER NOBYPASSRLS` in [CI Run #114 (`46471978568`)](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46471978568). |

### B. Post-Freeze Reliability, Security Hardening & Demo Showcase (Not Core Promise Expansion)
- **Kept Separate from Frozen Promise:** Storefront template polish & flagship look cards ([`PR #68`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/pull/68), [`PR #82`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/pull/82)), `seed_aayushman_shops` multi-store seed, variant stock deduction (`e8f8f91`), and security audit commits (`#69`–`#86` -> `d9fde40` covering CSP, CSRF, `NUM_PROXIES`, redacted staff PII, and `Khalti` lock release).
- **Consequence for Demo & Handoff:** Automated CI covers all `259` backend + `163` Vitest checks at `d9fde40`, while the **live/local demo presentation script** continues to rely strictly on the 5 frozen paths in Table A (`#BR` checkout + COD fallback + Merchant Orders + Isolation). No unverified polish feature is promoted as a required gate.

### C. Limited / Not Demonstrated / Explicitly Cut
- **Cut Permanently (`PR #45` & `mvp-contract.md`):** Recurring shopper subscriptions, live courier GPS tracking, multi-currency FX, AI recommender quiz, public marketplace directory.
- **Not Yet Hardware-Verified:** Physical iPhone Safari keyboard focus/scroll check ([`Issue #52`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/52)).
- **Pending Non-Author Handoff Trial Evidence (`Week 13 Goal`):** Clean first-time reader setup trial & README verification under teammate/cross-team execution (see [`peer-test-notes.md`](peer-test-notes.md) and [`weekly-report.md`](weekly-report.md)).

---

## 2. Final Demo Path (5-Step Live Route)
1. **Storefront Discovery (`/s/brewmellow`):** Add `Gulmi Reserve` (`150g`, `Rs. 450`) -> confirm bag persists across reload.
2. **Checkout Validation & Khalti Sandbox:** Reject `98412345` client-side -> complete Khalti Sandbox test pay (`9800000000` / OTP `987654`, zero real money) -> land on verified invoice (`PAID`).
3. **COD Resilient Fallback:** Complete a second checkout using **Cash on Delivery (`COD`)** with zero external gateway latency.
4. **Merchant Operations (`/merchant/brewmellow/orders`):** Inspect paid Khalti vs COD order cards, test state transition + 5s undo toast.
5. **Cross-Tenant Boundary Guard:** Switch to `/s/pahadi-honey` (`0`-item cart isolation) and verify backend `test_isolation.py` cross-store `HTTP 404` proof.

---

## 3. Important Links
- **Repository:** [team_2_capstone_design](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design) (`main` at `d9fde40`)
- **Production App:** [`https://shopcraft.me`](https://shopcraft.me)
- **README (Reader Starting Point):** [`README.md`](../../README.md)
- **Setup Guide:** [`setup-guide.md`](setup-guide.md)
- **Deployment Notes (Stretch):** [`PRODUCTION_SETUP.md`](../../PRODUCTION_SETUP.md)
- **Architecture Sketch:** [`architecture-sketch.md`](architecture-sketch.md)
- **Canonical Codebase Area Map / Ownership Audit:** [`docs/week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map`](../week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map) · [`ai-use-and-code-ownership-audit.md`](ai-use-and-code-ownership-audit.md)
- **Week 13 Weekly Report & Trial Notes:** [`weekly-report.md`](weekly-report.md) · [`peer-test-notes.md`](peer-test-notes.md)

---

## 4. Contribution Summary

| Student | Roadmap Slice & Core Contribution (Weeks 9–13) | Area Stewardship / Week 13 Handoff Role | Evidence Links |
|---|---|---|---|
| **Aditya Kumar Gupta** ([`@notyouradhee`](https://github.com/notyouradhee)) | Multi-tenant RLS (`tenant_context.py`), Khalti Sandbox v2 + HTTP `400` cancel fix (`f2b4096`), security hardening (`d9fde40`), and Week 13 setup/architecture/handoff docs. | Area 1 Primary Steward (Backup: `@Rohit-coder201`); authored Week 13 written route & baseline verification. | [`setup-guide.md`](setup-guide.md) · [`w13-verification-checks.json`](evidence/w13-verification-checks.json) · [CI Run #114](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46471978568) |
| **Kushan Sunuwar** ([`@Kushan2191`](https://github.com/Kushan2191)) | Clean-clone runbooks, independent Khalti cancellation verification (`#51` / `#67`), and Week 12 live cancel confirmation. | Area 2 Primary Steward (Backup: `@jaasly07`); assigned uncoached Week 13 `setup-guide.md` Step 1–5 walkthrough (Pending run in `#91`). | [`Issue #51`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/51) · [`Issue #67` (`@Kushan2191`)](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/67#issuecomment-7154959427) · [`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91) |
| **Aanchal Chand Thakuri** ([`@jaasly07`](https://github.com/jaasly07)) | Localized 7-Province Nepal mobile checkout (`CheckoutForm.tsx`), surface isolation & non-Area-4 merchant console check (`#67`). | Area 3 Primary Steward (Backup: `@Kushan2191`); assigned cold `README.md` first-time reader audit in `#91` (plus `#52` hardware keyboard check). | [`Issue #52` (`@jaasly07`)](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/52#issuecomment-7154971949) · [`Issue #67` (`@jaasly07`)](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/67#issuecomment-7154989940) · [`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91) |
| **Rohit Chhantyal** ([`@Rohit-coder201`](https://github.com/Rohit-coder201)) | Order state machine & 5s undo (`OrderDetailSheet.tsx`), `/api/health/`, `PR #66` integration, CI `FORCE RLS` checks (`#67`). | Area 4 Primary Steward (Backup: `@notyouradhee`); assigned Week 13 setup version & expected-output check audit in `#91`. | [`Issue #67` (`@Rohit-coder201`)](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/67#issuecomment-7155006562) · [`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91) |

---

## 5. If Someone Continues This Project (Successor Checklist)
1. Follow [`setup-guide.md`](setup-guide.md) Steps 1–5 (`Python 3.13`, `Node 22+`, SQLite default + `seed_brewmellow`) and verify `GET http://127.0.0.1:8000/api/health/` returns `{"status": "ok"}`.
2. Run `python manage.py test stores.tests.test_isolation` (backend isolation) and `npm run check:surfaces && npm test` (frontend isolation & `163` Vitest checks).
3. Consult the single [Codebase Area Map](../week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map) for steward & backup routing before editing payment (`backend/stores/khalti.py`) or RLS (`backend/core/tenant_context.py`) files.
