# Peer Test Notes and Handoff Trial — Week 13

**Project Tested:** ShopCraft ([`https://shopcraft.me`](https://shopcraft.me) · Revision [`d9fde40`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/d9fde40))  
**Date:** Monday, November 30, 2026 *(Updated ahead of Wednesday, December 2, 2026 EOD Deadline)*  
**Trial Status:** Baseline Automated & Written Route Verified (`@notyouradhee`) · **First-Time Reader & Non-Author Setup Trials Assigned / Pending Human Run (`@Kushan2191`, `@jaasly07`, `@Rohit-coder201`)**

> **Honesty Rule (`Week 13 Evidence Standard`):** A plan to run a handoff check is **not** a completed trial. Steps verified directly on `d9fde40` below are separated cleanly from non-author reader trials that remain **Open / Pending** until posted by the named non-author teammate or external student before Wed Dec 2 EOD.

---

## 1. Baseline Route Check Completed on `d9fde40` (Instruction Author Sanity Verification)

Before handing the written route to non-author readers, `@notyouradhee` re-verified the current `main` head ([`d9fde40`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/d9fde40)):

1. **GitHub Actions Postgres 16 CI (`d9fde40`):** [CI Run #114 (`46471978568`)](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46471978568) passed **Success** on both `Backend (Django + Postgres FORCE RLS)` and `Frontend (Next.js)`.
2. **Local Setup & Test Suite Verification (`d9fde40` on Windows 11, Python `3.13.1`, Node `v24.22.1`, npm `11.19.1`):**
   - `python manage.py check` -> `System check identified no issues (0 silenced).`
   - `python manage.py test accounts catalog orders stores --verbosity 2` -> **`Ran 259 tests in 21.881s — OK (skipped=10)`** (`249` SQLite pass + `10` Postgres-only `FORCE RLS` checks executed cleanly in CI Run `#114`).
   - `npm run typecheck` (`0` errors) · `npm run check:surfaces` (`SURFACE_ISOLATION_OK`) · scoped ESLint (`0` errors, `22` warnings) · **`npm test` (`16` Vitest files / `163` passed in `4.18s`)** — recorded in [`evidence/w13-verification-checks.json`](evidence/w13-verification-checks.json).
3. **Clean-Worktree Setup Trial Found & Fixed Real Clean-Clone Blockers (`Dec 2`, [`evidence/w13-clean-clone-trial.txt`](evidence/w13-clean-clone-trial.txt)):**
   - **Friction Discovered Before Fix (`exit 1`):** Running the written setup steps in an isolated detached worktree (`1eeca37`) with stripped developer env vars immediately failed on two undocumented prerequisites: (a) `python manage.py check` raised `ImproperlyConfigured: DJANGO_SECRET_KEY must be set...` because `DJANGO_DEBUG` fails closed to `False` when `backend/.env` is missing; (b) `frontend/src/lib/env.ts` `getServerApiOrigin()` had empty `DJANGO_API_ORIGIN`/`NEXT_PUBLIC_API_BASE_URL` when `frontend/.env.local` is missing — and neither `.env.example` existed in Git.
   - **Documentation & Template Fix Shipped:** Committed zero-secret [`backend/.env.example`](../../backend/.env.example) (`DJANGO_DEBUG=True`, `KHALTI_MOCK_MODE=True`) and [`frontend/.env.example`](../../frontend/.env.example) (`http://127.0.0.1:8000`) and added explicit `cp .env.example` steps to [`README.md`](../../README.md) & [`setup-guide.md`](setup-guide.md).
   - **Clean Re-Verification After Fix (`exit 0`):** Re-running on a fresh SQLite DB in the isolated worktree succeeded end-to-end: `manage.py check` (`0` issues) -> `manage.py migrate` (`OK` through `0014_search_trigram_indexes`) -> `seed_brewmellow` (`BrewMellow Store #1 seeded successfully.`) -> `GET /api/health/` (`200 ok`) -> `GET /api/stores/brewmellow/catalog/` (`200`, `products=3`) -> offline `POST /api/stores/brewmellow/checkout/place/` (`COD` **`201 Created`**, `#BR-2026-0004`, `CONFIRMED`, `55000` paisa). *(Verified under `@notyouradhee` clean-worktree run; non-author human repeats stay listed separately below.)*

---

## 2. Area Map & Handoff Path Evaluated

- **Single Canonical Area Map Link:** [`docs/week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map`](../week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map).
- **Written Route Chain:** [`README.md`](../../README.md) -> [`docs/week-13/setup-guide.md`](setup-guide.md) -> [`docs/week-13/architecture-sketch.md`](architecture-sketch.md) -> [`docs/week-13/final-handoff.md`](final-handoff.md).
- **Cross-Area Handoff Highlighted for Trial Testers:**
  - Checkout & Gateway (`Area 3` UI <-> `Area 1` API + `Area 2` QA verification)
  - Database Migration & RLS (`Area 1` SQL policies <-> `Area 4` Postgres CI pipeline)

---

## 3. Handoff Trial Matrix (Required in Week 13 — Open Until Teammates Run Without Coaching)

| Tester (`GitHub Login`) | Role in Handoff Trial | Written Route to Try (No Steward Walkthrough First) | Current Status | Where Result Will Be Linked |
|---|---|---|---|---|
| **External Student / Other Team** *(Optional Stretch)* or **`@Kushan2191`** | Clean-Clone Setup Execution (Did not write Week 13 `setup-guide.md`) | Follow [`setup-guide.md`](setup-guide.md) from Step 1 (Clone -> venv -> `migrate` -> `seed_brewmellow` -> `runserver` -> `/api/health/` -> `/s/brewmellow` COD checkout); pause & record first unclear prerequisite or missing expected result. | **Open / Pending Human Trial** *(target before Wed Dec 2 EOD)* | Weekly Report `@Kushan2191` row & [`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91) |
| **`@jaasly07`** *(Area 3 — did not write updated `README.md`)* | First-Time Reader `README.md` Inspection | Read [`README.md`](../../README.md) cold as a new user: list (1) project purpose, (2) starting link (`https://shopcraft.me/s/brewmellow` or local `:3000`), (3) first check you can find, and (4) anything unclear or missing. | **Open / Pending Human Trial** *(target before Wed Dec 2 EOD)* | Weekly Report `@jaasly07` row & [`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91) |
| **`@Rohit-coder201`** *(Area 4)* | Setup Version & Expected Output Audit + Clean Check | Verify [`setup-guide.md`](setup-guide.md) & [`README.md`](../../README.md) state exact versions (`Python 3.13`, `Django 6.1.1`, `Node 22+`, `Next 16.3.5`) and run one named check (`npm run check:surfaces && npm test` or `manage.py check`) recording actual output. | **Open / Pending Human Trial** *(target before Wed Dec 2 EOD)* | Weekly Report `@Rohit-coder201` row & [`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91) |

---

## 4. Known Friction & Negative Boundaries Kept Explicit

- **No Self-Claimed External Acceptance:** Author verification on `d9fde40` (`w13-verification-checks.json`) proves tests pass on the developer's environment; it does **not** prove an uncoached newcomer can follow `README.md` cleanly until Section 3 trials are executed and logged.
- **SQLite vs PostgreSQL Parity:** Local default uses SQLite (skipping `10` engine-level RLS tests) to eliminate local Postgres setup friction; full `FORCE RLS` requires CI or local Postgres 16.
- **Closed Implementation PRs (`#68`, `#82`):** Excluded strictly from handoff evidence — documentation and handoff trials are tracked separately in Week 13.
