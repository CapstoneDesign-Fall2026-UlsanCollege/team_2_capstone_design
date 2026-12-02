# Setup Guide — ShopCraft (Team 2)

**Project:** ShopCraft — Multi-Tenant E-Commerce Platform for Nepal's Craft Economy  
**Verified Revision:** [`d9fde40`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/d9fde40) (`main` · CI [Run #114](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46471978568))  
**Last Updated:** Monday, November 30, 2026

> **Documentation Rule:** Every step below starts from a fresh clone, names the required software versions, avoids secrets or private data, and states a **visible expected result** so a newcomer can verify setup without steward coaching.

---

## 1. What This Project Does

ShopCraft gives specialty craft producers in Nepal dedicated online storefronts (`/s/<storeSlug>`) with isolated shopping bags, Nepal 7-Province single-screen checkout, **Cash on Delivery (COD)** fallback, **Khalti Sandbox ePayment v2** digital wallet support, and a role-protected merchant operations console (`/merchant/<storeSlug>`) backed by PostgreSQL Row-Level Security (`FORCE ROW LEVEL SECURITY`).

---

## 2. Requirements & Exact Tested Versions

| Dependency | Required / Tested Version | Notes |
|---|---|---|
| **Git** | Any modern Git CLI | Tested on Windows 11 & Ubuntu CI |
| **Python** | **Python `3.13`** (`3.13.1` local, `3.13` in CI) | Required for `backend/` venv and Django `6.1.1` |
| **Node.js & npm** | **Node.js `22+`** (`v22` in CI, `v24.22.1` local) · **`npm 11+`** | Required for Next.js `16.3.5` & React `19.2.8` |
| **Local Database** | **Zero install required (SQLite default)** | `DJANGO_DEBUG=True` defaults to `backend/db.sqlite3`. Optional **PostgreSQL 16** is only needed if running `FORCE RLS` checks locally instead of relying on CI [Run #114](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46471978568). |
| **Secrets / Keys for Local Setup** | **None required** | Offline COD checkout and sample store seeding work with zero `.env` secrets. Real Email OTP delivery (`Resend` / `SMTP`) and live Khalti Sandbox redirect (`dev.khalti.com`) require optional test/deployment keys. |

---

## 3. How to Run the Project Locally (With Visible Checks)

### Step 1: Clone the Repository
```bash
git clone https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design.git
cd team_2_capstone_design
git checkout main
```
- **Expected result:** `git status` shows clean branch `main` with top-level `backend/`, `frontend/`, and `docs/` folders.

### Step 2: Set Up Backend & Seed Sample Stores (Django `6.1.1`)
```bash
cd backend
python -m venv venv

# Activate virtual environment:
# Windows PowerShell: .\venv\Scripts\activate
# macOS / Linux:      source venv/bin/activate

# Required on fresh clone (sets DJANGO_DEBUG=True for local SQLite; without .env, settings.py fails closed to DEBUG=False):
# Windows PowerShell: Copy-Item .env.example .env
# macOS / Linux:      cp .env.example .env

pip install -r requirements.txt
python manage.py check
python manage.py migrate
python manage.py seed_brewmellow
```
- **Expected visible results:**
  - `python manage.py check` -> **`System check identified no issues (0 silenced).`** *(Without `backend/.env`, this fails fast with `ImproperlyConfigured: DJANGO_SECRET_KEY must be set...` by design.)*
  - `python manage.py migrate` -> All migrations report **`OK`** *(note: on local SQLite, expect info message `Database is not PostgreSQL; skipping Postgres RLS application.` — this is normal outside Postgres)*.
  - `python manage.py seed_brewmellow` -> Prints **`BrewMellow Store #1 seeded successfully.`** (plus seeded sample tenants including `brewmellow` and `pahadi-honey`).

### Step 3: Start the Backend API Server
```bash
python manage.py runserver
```
- **Expected visible result:** Terminal prints `Starting development server at http://127.0.0.1:8000/`.
- **Health check (new terminal or browser):** Open `http://127.0.0.1:8000/api/health/` -> Expected **`{"status": "ok", "service": "shopcraft-api"}`** (`HTTP 200`).

### Step 4: Set Up & Start the Frontend (`Next.js 16.3.5`)
Open a second terminal at repo root:
```bash
cd frontend

# Required on fresh clone (sets NEXT_PUBLIC_API_BASE_URL & DJANGO_API_ORIGIN to http://127.0.0.1:8000):
# Windows PowerShell: Copy-Item .env.example .env.local
# macOS / Linux:      cp .env.example .env.local

npm install
npm run dev
```
- **Expected visible result:** Terminal prints `Ready` on `http://localhost:3000`. *(Without `frontend/.env.local`, Next.js SSR raises `Error: API origin is not configured`.)*
- **Verified Clean-Worktree Trial Log:** [`evidence/w13-clean-clone-trial.txt`](evidence/w13-clean-clone-trial.txt) records the full cold run from `migrate` -> `seed_brewmellow` -> `GET /api/health/` -> offline `COD` order (`HTTP 201`, `#BR-2026-0004`, `CONFIRMED`).

### Step 5: View One End-to-End Handoff Route (No Credentials Needed)
1. Open **`http://localhost:3000/s/brewmellow`** in your browser *(or test live production [`https://shopcraft.me/s/brewmellow`](https://shopcraft.me/s/brewmellow))*.
   - **Expected result:** BrewMellow storefront loads (`HTTP 200`) with single-origin coffee catalog (`Gulmi Reserve`, `Ilam Gold`, `Nuwakot Heritage`).
2. Add **Gulmi Reserve (`150g`, `Rs. 450`)** -> open checkout -> enter invalid mobile number **`98412345`** and submit.
   - **Expected result:** Checkout blocks submission client-side and shows inline validation error `"Enter a valid 10-digit Nepali mobile number starting with 98 or 97."`.
3. Correct phone to **`9841234567`**, enter a Bagmati/Kathmandu delivery address, keep **Cash on Delivery (`COD`)**, and click **Place Order**.
   - **Expected result:** Redirects to order confirmation (`CONFIRMED`, `Pay on delivery`, zero network/gateway keys needed).

---

## 4. Repeatable Automated Checks

Run these checks from a clean install (recorded proof on `d9fde40` in [`evidence/w13-verification-checks.json`](evidence/w13-verification-checks.json)):

```bash
# 1. Backend check & full suite (259 tests discovered)
cd backend
python manage.py test accounts catalog orders stores --verbosity 2
# Expected on local SQLite: "Ran 259 tests ... OK (skipped=10)"
# (The 10 skipped tests check PostgreSQL FORCE RLS and run in CI Run #114)

# 2. Cross-tenant HTTP 404 isolation suite specifically
python manage.py test stores.tests.test_isolation --verbosity 2

# 3. Frontend checks (all pass on d9fde40)
cd ../frontend
npm run typecheck      # Expected: exit 0 (0 TypeScript errors)
npm run check:surfaces # Expected: "SURFACE_ISOLATION_OK"
npm test               # Expected: "Test Files 16 passed (16) | Tests 163 passed (163)"
```

---

## 5. Where to Find Code Areas & Shared Support Paths

- **Single Canonical Area Map:** [`docs/week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map`](../week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map) *(stewardship boundaries kept in one place — no duplicate steward table)*.
- **First Check for a Newcomer or Maintainer:**
  1. Start with `python manage.py test stores.tests.test_isolation` (Area 1 security boundary) and `npm run check:surfaces && npm test` (Area 3 / Area 4 boundary).
  2. Follow [`architecture-sketch.md`](architecture-sketch.md) to trace how `/s/[storeSlug]` and `/merchant/[storeSlug]` call Django REST endpoints.
- **If a Main Steward Is Unavailable (Backup Support Route):**
  - *Area 1 (`@notyouradhee`) unavailable:* **Backup `@Rohit-coder201`** (CI, migrations, `api.py`, health checks) or **Area 2 `@Kushan2191`** (`README.md`, `seed_brewmellow`, QA suites).
  - *Area 2 (`@Kushan2191`) unavailable:* **Backup `@jaasly07`**.
  - *Area 3 (`@jaasly07`) unavailable:* **Backup `@Kushan2191`**.
  - *Area 4 (`@Rohit-coder201`) unavailable:* **Backup `@notyouradhee`**.

---

## 6. Known Limitations & Environment Boundaries

| Problem / Limitation | Severity | Workaround or Exact Plan |
|---|---|---|
| **Local SQLite skips `10` PostgreSQL `FORCE RLS` tests** | Minor (expected locally) | Intentional so newcomers need zero local Postgres install. Verify full `259`-test `FORCE RLS` execution in [CI Run #114](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46471978568) or configure local Postgres 16 per [`PRODUCTION_SETUP.md`](../../PRODUCTION_SETUP.md). |
| **Live Khalti Sandbox & Real Email OTP require external keys/credentials** | Minor (for full live flow) | Locally, **Cash on Delivery (`COD`)** requires zero keys. Official Khalti Sandbox test flows (`9800000000` / OTP `987654`) work live on [`https://shopcraft.me/s/brewmellow`](https://shopcraft.me/s/brewmellow) (`TEST` mode — zero real money). |
| **Physical iPhone Safari keyboard check remains pending (`#52`)** | Minor | Desktop/mobile `390x844` emulation passes (`w12-04`); physical hardware verification remains scheduled under [`Issue #52`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/52). |

---

## 7. Demo Links & Proofs

- **Live Deployed Storefront #1:** [`https://shopcraft.me/s/brewmellow`](https://shopcraft.me/s/brewmellow)
- **Live Store #2 (Tenant Isolation):** [`https://shopcraft.me/s/pahadi-honey`](https://shopcraft.me/s/pahadi-honey)
- **Architecture Sketch:** [`architecture-sketch.md`](architecture-sketch.md) · **Final Handoff:** [`final-handoff.md`](final-handoff.md) · **Week 13 Trial Notes:** [`peer-test-notes.md`](peer-test-notes.md)
