# Weekly Report — Week 13 (Documentation, Setup, and Handoff Proof)

**Team:** Team 2 — **ShopCraft** (Multi-Tenant E-Commerce Platform for Nepal's Craft Economy)  
**Week:** Week 13 (Sprint 3: QA and Handoff · Class Thu, Nov 26, 2026 · Homework Due Wed, Dec 2, 2026 EOD KST)  
**Evaluated Revision:** [`d9fde40`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/d9fde40) (Green CI [Run #114](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46471978568))  
**Date:** Monday, November 30, 2026

---

## 1. This Week's Goal

Keep the MVP demo scope **strictly frozen** (`w11-mvp-freeze-2026-11-18` / [`mvp-freeze-record.md`](../week-11/mvp-freeze-record.md)), separate post-freeze hardening & template work ([`PR #68`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/pull/68), [`PR #82`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/pull/82), `#69`–`#86`) from the frozen core promise, refresh the reader's documentation route (`README.md`, `setup-guide.md`, `architecture-sketch.md`, `final-handoff.md`) with exact versions and visible success checks, and run fair non-author handoff trials ahead of Wednesday, December 2 EOD.

---

## 2. What We Committed to Do

- [x] **Audit & Fix Stale Setup / Version Documentation (`README.md` & `setup-guide.md`):** Updated runtime specs from stale `Python 3.12 / Django 5.1 / Next 15 / 154 tests` to verified `Python 3.13 / Django 6.1.1 / Node 22+ / Next.js 16.3.5`, added step-by-step visible checks (`manage.py check`, `seed_brewmellow`, `/api/health/`, `/s/brewmellow` offline COD path), and documented SQLite-vs-Postgres RLS bounds.
- [x] **Write Architecture Handoff & Final Feature Confirmation (`architecture-sketch.md` & `final-handoff.md`):** Connected UI/API/RLS components to the canonical [Codebase Area Map](../week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map) + backup steward routes, and separated Frozen Demo Promise behavior from post-freeze PRs (`#68`, `#82`, `#69`–`#86`) and cut scope (`PR #45`).
- [x] **Verify Current Automated Baseline (`d9fde40`):** Confirmed `manage.py check`, `259` Django backend tests (`249` local SQLite pass, `10` Postgres CI-only), `16/16` Vitest files (`163` tests), `tsc --noEmit` (`0`), and `SURFACE_ISOLATION_OK` in [`w13-verification-checks.json`](evidence/w13-verification-checks.json) & CI [Run #114](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46471978568).
- [x] **Execute Clean-Worktree Trial, Fix Undocumented `.env.example` Blockers & Re-Verify (`Dec 2`, [`w13-clean-clone-trial.txt`](evidence/w13-clean-clone-trial.txt)):** Proved an uncoached clean clone previously crashed on missing `backend/.env` (`ImproperlyConfigured`) and `frontend/.env.local` (`API origin is not configured`), shipped zero-secret [`backend/.env.example`](../../backend/.env.example) + [`frontend/.env.example`](../../frontend/.env.example), updated `README.md` / `setup-guide.md`, and re-verified `migrate` -> `seed_brewmellow` -> `/api/health/` -> offline `COD` order (`HTTP 201`, `#BR-2026-0004`).
- [ ] **Complete Non-Author Handoff Trials (Due Wed Dec 2 EOD):** Execute uncoached setup, cold `README.md` read, and version/check verification across `@Kushan2191` (plus cross-team peer if available), `@jaasly07`, and `@Rohit-coder201`, log actual observations in [`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91), and fix any uncovered doc friction.

---

## 3. Evidence Links

| Evidence | Link |
|---|---|
| **Week 13 Handoff Issue** | [`Issue #91` ([Week 13 Handoff] Setup Route, Architecture Sketch, Feature Freeze Separation & Peer Trials)](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91) |
| **Project README (Starting Route)** | [`README.md`](../../README.md) |
| **Setup Guide (With Prerequisites & Checks)** | [`setup-guide.md`](setup-guide.md) · **Deployment Notes (Stretch):** [`PRODUCTION_SETUP.md`](../../PRODUCTION_SETUP.md) |
| **Architecture Sketch & Component Boundaries** | [`architecture-sketch.md`](architecture-sketch.md) |
| **Final Handoff & Confirmed Feature List** | [`final-handoff.md`](final-handoff.md) |
| **Canonical Codebase Area Map / Ownership Audit** | [`docs/week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map`](../week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map) · [`ai-use-and-code-ownership-audit.md`](ai-use-and-code-ownership-audit.md) |
| **Week 13 Handoff Trial Notes & Checklist** | [`peer-test-notes.md`](peer-test-notes.md) · [`work-checklist.md`](work-checklist.md) |
| **Frozen Roadmap & Week 12 Baseline** | [`final-demo-roadmap.md`](../week-09/final-demo-roadmap.md) · [`mvp-freeze-record.md`](../week-11/mvp-freeze-record.md) · [`Week 12 Report`](../week-12/weekly-report.md) |
| **Machine-Readable Verification Receipt (`d9fde40`)** | [`w13-verification-checks.json`](evidence/w13-verification-checks.json) · [`w13-clean-clone-trial.txt`](evidence/w13-clean-clone-trial.txt) · [`w13-backend-tests.txt`](evidence/w13-backend-tests.txt) · [`w13-frontend-checks.txt`](evidence/w13-frontend-checks.txt) · [CI Run #114 (`46471978568`)](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46471978568) |

---

## 4. Individual Contribution Entries — One Row Per Student

| Student | What They Did in Week 13 | Evidence Link |
|---|---|---|
| **Aditya Kumar Gupta**<br>([`@notyouradhee`](https://github.com/notyouradhee)) | Created Week 13 handoff package (`setup-guide.md`, `architecture-sketch.md`, `final-handoff.md`, `peer-test-notes.md`, `work-checklist.md`, `ai-use-and-code-ownership-audit.md`), updated [`README.md`](../../README.md) with accurate runtime versions (`Python 3.13`, `Django 6.1.1`, `Node 22+`, `Next 16.3.5`), executed clean-worktree setup trial catching missing `.env` startup crashes (`w13-clean-clone-trial.txt`), shipped zero-secret [`backend/.env.example`](../../backend/.env.example) + [`frontend/.env.example`](../../frontend/.env.example) & re-verified offline `COD` (`HTTP 201`), opened [`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91), and verified `259` backend + `163` Vitest checks at [`d9fde40`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/d9fde40). | [`setup-guide.md`](setup-guide.md) · [`w13-clean-clone-trial.txt`](evidence/w13-clean-clone-trial.txt) · [`final-handoff.md`](final-handoff.md) · [`w13-verification-checks.json`](evidence/w13-verification-checks.json) |
| **Kushan Sunuwar**<br>([`@Kushan2191`](https://github.com/Kushan2191)) | **Assigned Week 13 Handoff Check (Pending Execution Before Wed Dec 2 EOD):** Follow [`setup-guide.md`](setup-guide.md) from Step 1 (clone, venv, `migrate`, `seed_brewmellow`, `/api/health/`, offline COD order on `/s/brewmellow`) without author coaching — and coordinate an external cross-team reader if available — recording the first unclear prerequisite or missing expected result in [`peer-test-notes.md`](peer-test-notes.md) & GitHub. *(Not marked passed until executed.)* | [`peer-test-notes.md`](peer-test-notes.md) · [`setup-guide.md`](setup-guide.md) |
| **Aanchal Chand Thakuri**<br>([`@jaasly07`](https://github.com/jaasly07)) | **Assigned Week 13 Handoff Check (Pending Execution Before Wed Dec 2 EOD):** Read updated [`README.md`](../../README.md) cold as a first-time user, record (1) the project purpose, (2) the starting demo/setup link, (3) the first verifiable test located, and (4) any section that was hard to find — linking her actual observation on GitHub and in [`peer-test-notes.md`](peer-test-notes.md). *(Not marked passed until executed; `#52` hardware check also remains open.)* | [`README.md`](../../README.md) · [`peer-test-notes.md`](peer-test-notes.md) |
| **Rohit Chhantyal**<br>([`@Rohit-coder201`](https://github.com/Rohit-coder201)) | **Assigned Week 13 Handoff Check (Pending Execution Before Wed Dec 2 EOD):** Verify whether [`README.md`](../../README.md) and [`setup-guide.md`](setup-guide.md) name required software versions (`Python 3.13`, `Django 6.1.1`, `Node 22+`, `Next 16.3.5`) and execute one repeatable check (`npm run check:surfaces && npm test` or `manage.py check`) recording the actual result without marking unrun steps as passed. | [`setup-guide.md`](setup-guide.md) · [`peer-test-notes.md`](peer-test-notes.md) |

---

## 5. Blockers, Handoff Risks & Explicit Next Checks

| Risk / Gap Exposed | Owner | Fallback / Mitigation | Next Check Before Wed Dec 2 EOD |
|---|---|---|---|
| **1. Non-Author Human Handoff Trials Not Yet Executed** | `@Kushan2191`, `@jaasly07`, `@Rohit-coder201` | Written step-by-step route (`README.md` -> `setup-guide.md`) and guest `COD` path require zero secrets or steward accounts. | Each teammate runs their bounded handoff check, logs observations in [`peer-test-notes.md`](peer-test-notes.md) + GitHub Issue, and triggers any doc fixes. |
| **2. Local SQLite Skips `10` PostgreSQL `FORCE RLS` Tests** | `@notyouradhee` / `@Rohit-coder201` | PostgreSQL 16 CI [Run #114](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46471978568) runs the complete `259`-test suite (`NOSUPERUSER NOBYPASSRLS`) automatically on every `main` push. | Documented visibly in `setup-guide.md` & `architecture-sketch.md` so first-time SQLite readers know why `skipped=10` occurs. |
| **3. Physical iOS Safari Keyboard Ergonomics Unverified (`#52`)** | `@jaasly07` | Desktop & emulated `390x844` pre-POST validation (`w12-04`) pass cleanly. | Complete physical iPhone check on `/s/brewmellow/checkout` or retain explicit limitation in [`final-handoff.md`](final-handoff.md). |

---

## 6. Decision Record

| Decision | Why We Chose It | Owner | Evidence Link |
|---|---|---|---|
| **Separate Post-Freeze `PR #68` / `PR #82` & Hardening (`#69`–`#86`) from Frozen Demo Promise** | Per Week 13 instructor feedback, closed feature/UI PRs (`#82`) are not handoff proof and must not alter the frozen demo promise. | `@notyouradhee` | [`final-handoff.md`](final-handoff.md) · [`mvp-freeze-record.md`](../week-11/mvp-freeze-record.md) |
| **Keep Local Setup Defaulting to SQLite (`seed_brewmellow`) With Explicit Visible Checks** | Requiring first-time evaluators or non-authors to install PostgreSQL 16 + Resend + Khalti secrets blocks clean setup trials (`README.md` + `setup-guide.md`). | `@notyouradhee` | [`setup-guide.md`](setup-guide.md) · [`architecture-sketch.md`](architecture-sketch.md) |
