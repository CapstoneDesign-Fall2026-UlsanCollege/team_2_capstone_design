# Individual Evidence Receipt — Week 16

**Student:** Aditya Kumar Gupta ([`@notyouradhee`](https://github.com/notyouradhee))  
**Team:** Team 2 — **ShopCraft**  
**Week:** Weeks 13–16 (Handoff, Demo Lock, Week 15 Readiness, & Week 16 Final Presentation)  
**Date:** Wednesday, December 16, 2026

> Summarizes verified Weeks 13–16 delivery and presentation readiness work under `@notyouradhee` on verified code head [`0a9fc9c`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/0a9fc9c) ([CI Run #119](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46838380141)).

## Receipt 1

- **What I did:** Authored and verified the Week 13 clean-clone handoff package ([`setup-guide.md`](../../week-13/setup-guide.md), [`architecture-sketch.md`](../../week-13/architecture-sketch.md), [`final-handoff.md`](../../week-13/final-handoff.md)), tracked zero-secret local `.env.example` templates (`a158e0a`, `0a9fc9c`), and fixed live Khalti mid-flow cancellation handling (`f2b4096`).
- **Evidence link:** [Commit `0a9fc9c`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/0a9fc9c) · [CI Run #119 (`46838380141`)](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46838380141) · [`w13-clean-clone-trial.txt`](../../week-13/evidence/w13-clean-clone-trial.txt) · [Issue #67](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/67)
- **How I checked it:** Executed an unassisted clean-clone setup (`w13-clean-clone-trial.txt`) confirming offline COD checkout (`HTTP 201`) with zero secret keys, alongside green CI Run `#119` (`259` Django Postgres `FORCE RLS` tests + `163/163` Vitest + `0` TS/ESLint errors + `SURFACE_ISOLATION_OK`).
- **What I learned or changed:** Tracking realistic zero-secret `.env.example` defaults makes SQLite COD verification immediate for external evaluators without weakening production Neon PostgreSQL RLS guards.

## Receipt 2

- **What I did:** Ran timed partial live browser rehearsal `Rehearsal 1` (`2026-12-07` on `https://shopcraft.me`), captured production storefront/checkout/merchant screenshots and the scannable QR code ([`pitch-assets/`](../../week-14/pitch-assets/)), built the standalone zero-CDN backup deck ([`slides.html`](../../week-14/slides.html)), and locked the 12-minute 3-speaker side-by-side script ([`final-demo-script.md`](../../week-14/final-demo-script.md)).
- **Evidence link:** [`final-demo-script.md`](../../week-14/final-demo-script.md) · [`w14-verification-checks.json`](../../week-14/evidence/w14-verification-checks.json) · [`w14-02` Rehearsal COD (`#BR-2026-0009`)](../../week-14/evidence/screenshots/w14-02-rehearsal-cod-order-br-2026-0009.png) · [`pitch-assets/`](../../week-14/pitch-assets/)
- **How I checked it:** Measured Steps 1, 2, 3, and 5 live in `72.9s` (`683ms` reload bag persistence, `2.74s` COD `#BR-2026-0009`, `716ms` `/s/pahadi-honey` `Bag (0)`, `12/12` Tab controls focused in `w14-04`), verified `1,645` spoken words with `21/21` cue phrases synced verbatim, and checked `0` broken local links.
- **What I learned or changed:** Placing the live demo side-by-side immediately after Problem & Solution (`Slides 4–6 <-> Tabs 1–4`) keeps audience energy high and proves real execution before pricing/market claims.

## Receipt 3, optional

- **What I did:** Compiled the Week 15 Final Readiness package ([`final-readiness-report.md`](../../week-15/final-readiness-report.md), [`bug-status.md`](../../week-15/bug-status.md), [`final-readiness-checklist.md`](../../week-15/final-readiness-checklist.md)) and Week 16 Final Report/Contribution Audit while preserving honest pending status on unrun `Rehearsal 2` and teammate GitHub sign-offs.
- **Evidence link:** [`docs/week-15/final-readiness-report.md`](../../week-15/final-readiness-report.md) · [`docs/week-16/weekly-report.md`](../weekly-report.md) · [`docs/week-16/contribution-receipt-audit.md`](../contribution-receipt-audit.md)
- **How I checked it:** Audited all local markdown links (`0` broken links) and verified zero new product features were introduced after the Week 11 freeze (`w11-mvp-freeze-2026-11-18`).
- **What I learned or changed:** Separating completed automated/rehearsal proof from pending live teammate actions protects grading credibility.
