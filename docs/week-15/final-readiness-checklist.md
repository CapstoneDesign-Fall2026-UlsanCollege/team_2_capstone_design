# Final Readiness Checklist — Week 15 (Team 2: ShopCraft)

**Team:** Team 2 — **ShopCraft**  
**Week:** 15 (`Hardening, Rescue, and Final Readiness` · Dec 10–16, 2026)  
**Verified Code Baseline:** [`0a9fc9c`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/0a9fc9c) (Green CI [Run #119](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46838380141))  

> This is a rescue and hardening checklist, not a new-feature list. Zero new product features were added after the Week 11 freeze (`w11-mvp-freeze-2026-11-18`).

---

## Demo Readiness

- [x] Final demo path works (verified live in Week 12 `#BR-2026-0005` / `f2b4096` and Week 14 `72.9s` partial timed rehearsal `#BR-2026-0009` + `/s/pahadi-honey` `Bag (0)`).
- [x] Fallback plan exists (3-Tier ladder documented in [`final-demo-script.md#6`](../week-14/final-demo-script.md#6-3-tier-fallback-plan-course-template-required) and [`final-demo-roadmap.md#6`](../week-09/final-demo-roadmap.md#6-final-demo-fallback-plan-linked-from-week-14)).
- [x] Presentation roles are assigned and synced to the finalized 13-slide deck (`Aditya` 60.4%, `Rohit` 27.1%, `Kushan` 12.5% + main laptop operator, `Aanchal` non-speaking / credited on Slide 12 in [`final-demo-script.md`](../week-14/final-demo-script.md)).
- [x] Final evidence links are easy to find (indexed in [`README.md`](../../README.md), [`final-readiness-report.md`](final-readiness-report.md), and [`pitch-assets/`](../week-14/pitch-assets/)).
- [ ] Full 3-speaker timed `Rehearsal 2` (`12:00` with 13-slide PDF/PPT + side-by-side Browser Tabs 1–4 + Tier-2 fallback switch) completed before Week 16.

## Project Readiness

- [x] README/setup guide updated (`Python 3.13`, `Django 6.1.1`, `Node 22+`, `Next.js 16.3.5`, zero-secret `.env.example` templates verified in [`w13-clean-clone-trial.txt`](../week-13/evidence/w13-clean-clone-trial.txt)).
- [x] Final handoff document updated ([`docs/week-13/final-handoff.md`](../week-13/final-handoff.md)).
- [x] Blocker bugs are fixed or clearly explained (`0` open Blockers; see [`bug-status.md`](bug-status.md)).
- [x] Major bugs are fixed or clearly explained (`0` open Major bugs on frozen path; `#51`/`#67`, `#60`, `#64` closed/verified; see [`bug-status.md`](bug-status.md)).
- [x] No risky new features are being added (Week 15 strictly limited to presentation deck/script sync, readiness docs, and non-feature hardening checks).

## Contribution Readiness

- [x] Each student has verified Weeks 9–12 contribution receipts and `#67` peer confirmations ([`contribution-receipt-audit.md`](contribution-receipt-audit.md)).
- [x] Important PRs/Issues are linked (`#49`, `#51`, `#52`, `#60`–`#67`, `#91`, `#92`, `4464ed7`, `f2b4096`, `0a9fc9c`).
- [x] AI-use notes are included where relevant ([`week-10`](../week-10/ai-use-and-code-ownership-audit.md), [`week-12`](../week-12/ai-use-and-code-ownership-audit.md), [`week-13`](../week-13/ai-use-and-code-ownership-audit.md), [`week-14`](../week-14/ai-use-and-code-ownership-audit.md)).
- [ ] All 4 members have posted Week 13–15 non-author trial / rehearsal confirmations under their own GitHub logins (`#91` & Week 15 Issue).

## Last Hardening Tasks

| Task | Owner | Due | Status |
|---|---|---|---|
| **Sync presentation script to finalized 13-slide deck + capture pitch assets (`docs/week-14/pitch-assets/`)** | `@notyouradhee` | Week 15 | **Done** ([`final-demo-script.md`](../week-14/final-demo-script.md)) |
| **Complete Week 15 Final Readiness Report, Bug Status & Sprint 4 Quick Checks** | `@notyouradhee` | Week 15 | **Done** (`docs/week-15/*`, pending GitHub Issue link) |
| **Run full 3-speaker `12:00` dress rehearsal (`Rehearsal 2`) + log actual timings** | `@notyouradhee`, `@Rohit-coder201`, `@Kushan2191` | Before Dec 17 | **Pending** |
| **Verify Tier-2 local SQLite + `console.EmailBackend` merchant OTP login independently** | `@Rohit-coder201` & `@Kushan2191` | Before Dec 17 | **Pending** |
| **Post `#91` cold README / setup / check confirmations under individual GitHub logins** | `@Kushan2191`, `@jaasly07`, `@Rohit-coder201` | Before Dec 17 | **Pending** |
| **Physical iPhone Safari keyboard check (`#52`) + optional `#checkout-province` `scroll-margin-bottom` above sticky bar (`w14-04`)** | `@jaasly07` *(Verifier: `@Kushan2191`)* | Before Dec 17 | **Pending** *(Scope boundary documented)* |
