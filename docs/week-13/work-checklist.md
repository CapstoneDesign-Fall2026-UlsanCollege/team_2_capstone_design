# Week 13 Work Checklist — Prove the Handoff

**Class:** Thursday, November 26, 2026  
**Homework Due:** Wednesday, December 2, 2026, end of day (Korea time)  
**Team:** Team 2 — **ShopCraft**  
**Revision Audited:** [`d9fde40`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/d9fde40) (CI [Run #114](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46471978568))

> Keep the final demo promise fixed; improve the written route and let a new reader try it.

---

## 1. Bring the Current Project State

- [x] Open current [`final-demo-roadmap.md`](../week-09/final-demo-roadmap.md) and its Week 12 checkpoint ([`weekly-report.md`](../week-12/weekly-report.md)).
- [x] Bring Week 12 QA results, remaining issues (`#49`, `#51`, `#52`, `#67`), and verified `COD` / Sandbox fallbacks.
- [x] Audit and refresh [`README.md`](../../README.md), [`setup-guide.md`](setup-guide.md), [`architecture-sketch.md`](architecture-sketch.md), [`PRODUCTION_SETUP.md`](../../PRODUCTION_SETUP.md), and [`ai-use-and-code-ownership-audit.md`](ai-use-and-code-ownership-audit.md).
- [x] Confirm documents match the actual `d9fde40` runtime (`Python 3.13`, `Django 6.1.1`, `Node 22+`, `Next.js 16.3.5`, `259` backend tests, `163` Vitest tests).
- [x] Keep new product features out of scope (`PR #68` / `PR #82` explicitly separated from frozen promise in [`final-handoff.md`](final-handoff.md)).

## 2. Update the Reader's Route

- [x] [`README.md`](../../README.md) clearly states project purpose, target craft producers/shoppers, current frozen working behavior, demo links, and key limits.
- [x] [`setup-guide.md`](setup-guide.md) lists real prerequisites (`Python 3.13`, `Node 22+`, SQLite default) and sequential setup steps with visible expected outputs (`/api/health/` -> `{"status": "ok"}`, `seed_brewmellow`, `/s/brewmellow`).
- [x] Linked [`architecture-sketch.md`](architecture-sketch.md) to the single canonical [Codebase Area Map](../week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map) without creating a duplicate steward list.
- [x] Documented cross-area dependencies and backup steward support paths when main stewards are unavailable.
- [x] Kept zero secrets, private credentials, or real user data across all handoff docs.

## 3. Confirm the Final Feature List

- [x] Built [`final-handoff.md`](final-handoff.md) matching [`final-demo-roadmap.md`](../week-09/final-demo-roadmap.md) & [`mvp-freeze-record.md`](../week-11/mvp-freeze-record.md).
- [x] Explicitly marked each behavior as **Ready**, **Post-Freeze Support**, **Limited (`#52` hardware open)**, or **Cut (`PR #45`)** — promoting zero untested features.

## 4. Prepare a Fair Handoff Trial

- [x] Picked concrete starter handoff routes (`README.md` cold read -> `setup-guide.md` clone/seed/`COD` smoke check -> `stores.tests.test_isolation` + `frontend` `npm test`).
- [x] Defined non-author trial prompts in [`peer-test-notes.md`](peer-test-notes.md) so testers follow the written path without coaching and use zero private secrets.
- [ ] **Execute Non-Author / First-Time Reader Trials (Due Wed Dec 2 EOD):** Have `@Kushan2191` (and an external peer if available), `@jaasly07` (cold README audit), and `@Rohit-coder201` (version & success-check audit) execute their routes and post results in [`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91).

## 5. Record What Happened

- [x] Created [`peer-test-notes.md`](peer-test-notes.md) recording baseline `d9fde40` check (`259` backend + `163/163` Vitest), `README.md` stale-version fix, and clean-worktree `.env.example` friction -> fix -> offline `COD` re-verification ([`w13-clean-clone-trial.txt`](evidence/w13-clean-clone-trial.txt)).
- [ ] **Record Live Reader Observations:** Update [`peer-test-notes.md`](peer-test-notes.md) Sections 3 & 4 once teammates/external testers run the route and report what worked vs. confused them.

## 6. Update the Plan from the Trial

- [ ] Fix any newly surfaced setup/README friction from teammate trials before Wed Dec 2 EOD, and have a non-author re-check the revised instructions.
- [ ] Confirm all 4 exact GitHub logins have updated contribution + direct evidence links in [`weekly-report.md`](weekly-report.md) after completing their Week 13 checks.
