# AI Use, Code Ownership & Single-Person Demo Dependency Audit — Week 14 (ShopCraft)

**Course:** Capstone Design — Fall 2026  
**Team:** Team 2 — **ShopCraft**  
**Week:** 14 (`Final Demo Lock and Contribution Audit` · Dec 3–9, 2026)  
**Canonical Codebase Area Map Reference:** [`docs/week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map`](../week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map)

> **Purpose:** Preserve one single canonical Area Map (Week 10), disclose Week 14 rehearsal documentation tooling, and **explicitly identify every part of the demo path that depends on one person to navigate or verify** alongside its concrete backup path.

---

## 1. Week 14 Single-Person Demo Dependency & Non-Steward Backup Audit

| Demo Step / Check | Single-Person Dependency Today? | What Happens If That Person Is Unavailable? | Concrete Backup / Non-Steward Verification Path |
|---|---|---|---|
| **Steps 1 & 2 (`/s/brewmellow` Add-to-Bag, Reload, Mobile Validation `98412345`)** | **No** *(Public storefront)* | Any teammate (`@Kushan2191`, `@jaasly07`, `@Rohit-coder201`) can run steps cleanly in any browser. | Public URL [`https://shopcraft.me/s/brewmellow`](https://shopcraft.me/s/brewmellow) or local `setup-guide.md` `:3000`. Automated verify: `cd frontend && npm test`. |
| **Step 2B (Live Khalti Sandbox Checkout `9800000000` / OTP `987654`)** | **Low** *(Gateway uptime external; merchant config already saved)* | Public sandbox keys use Khalti's documented test credentials (no personal login needed); `@notyouradhee` holds live merchant settings access if rotated. | **Fallback (`Tier 1`):** Any operator switches seamlessly to **Cash on Delivery (`COD`)** (`w14-02`) and points to pre-verified `#BR-2026-0005` in [`w12-08`](../week-12/evidence/screenshots/w12-08-khalti-sandbox-order-br-2026-0005-paid.png). Code verify: `python manage.py test stores.tests.test_khalti`. |
| **Step 4 (Merchant Console `/merchant/brewmellow/orders` & 5s Undo Toast)** | **YES — Email OTP & Prod Credentials** (`aayushman1234511@gmail.com` inbox belongs to `@notyouradhee`; Heroku/Vercel admin under `@notyouradhee`) | If `@notyouradhee` is absent *and* browser session expires before stage demo, another teammate cannot fetch a fresh prod Email OTP unless pre-authenticated in browser Tab 3 or using local Tier-2 DB. | **Two Mitigation Paths:** (1) Pre-authenticate Tab 3 during 5-minute pre-flight **OR** assign Area 4 backup `@Rohit-coder201` / Operator `@Kushan2191` to run **Tier 2 Localhost (`setup-guide.md` + SQLite `console.EmailBackend` prints OTP right in terminal stdout)** so any teammate can log in independently without Gmail access! |
| **Step 5 (`/s/pahadi-honey` Isolation + `HTTP 404` RLS Proof)** | **No** *(Public route + CI)* | Any teammate can show `Bag (0)` on `/s/pahadi-honey` and point to automated `FORCE RLS` CI output. | Any teammate runs `python manage.py test stores.tests.test_isolation` locally or opens [CI Run #119](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46838380141). |
| **Laptop Stage Operation (`final-demo-script.md`)** | **Partially (`@Kushan2191` primary operator)** | If Kushan steps out (Act 6) or is absent, slides/demo need another driver. | Script already defines **Act 6 Handoff (`@Rohit-coder201` covers slides)**; pre-flight checklist + [`setup-guide.md`](../week-13/setup-guide.md) allow Rohit or Aanchal to operate all 4 browser tabs cleanly. |

---

## 2. Responsible AI Use Disclosures (Week 14 Rehearsal & Readiness Docs)

| Deliverable / Run | AI Assisted? | What AI Helped With | What Team Personally Executed, Audited, & Corrected | Verification Proof |
|---|---|---|---|---|
| **Week 14 Demo Script Audit & Rehearsal Package (`docs/week-14/*`)**<br>`final-demo-script.md`, `weekly-report.md`, `contribution-receipt-audit.md`, `sprint-quality-quick-checks.md`, `final-readiness-checklist.md` | **Yes** (AI coding assistant) | Audited draft timing/scripts, ran headless Chromium timed partial rehearsal, structured template tables, and generated `w14-verification-checks.json` SHA-256 log. | **Team Audited & Corrected Attribution:** Removed self-rating language from `final-demo-script.md`, corrected `#67` bug-discovery credit (`@notyouradhee` found/fixed HTTP `400` in `f2b4096`; `@Kushan2191` confirmed live recovery), logged `#checkout-province` focus overlap + `/s/pahadi-honey` empty catalog state cleanly, and kept missing `#91` / `#52` teammate proofs honestly flagged in `contribution-receipt-audit.md`. | [`w14-verification-checks.json`](evidence/w14-verification-checks.json) · [`w14-01`](evidence/screenshots/w14-01-rehearsal-brewmellow-bag-reload.png)–[`w14-04`](evidence/screenshots/w14-04-checkout-keyboard-focus-audit.png) |

---

## 3. Canonical Area Map Link
- **Single Source of Truth:** [`docs/week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map`](../week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map) *(stewards and backups unchanged across Areas 1–4)*.
