# Individual Evidence Receipt — Week 16

**Student:** Kushan Sunuwar ([`@Kushan2191`](https://github.com/Kushan2191))  
**Team:** Team 2 — **ShopCraft**  
**Week:** Weeks 13–16 (Handoff QA, Demo Operator Role, & Final Presentation)  
**Date:** Wednesday, December 16, 2026

> **Attribution & Pending Action Note:** Compiled from `@Kushan2191`'s verified Weeks 9–12 QA receipts and locked Week 16 presentation role (`Slides 9–10 + Main Laptop Operator`). Weeks 13–16 non-author setup confirmation and `Rehearsal 2` remain **pending** direct sign-off under `@Kushan2191`'s own GitHub login on [`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91).

## Receipt 1

- **What I did:** Owned Area 2 (Independent Non-Author Checkout QA, Khalti Cancellation Recovery, & Clean-Clone Setup Runbook), independently verifying live Khalti cancel recovery after `f2b4096` resolved `Issue #51` / `Issue #67`.
- **Evidence link:** [`Week 9 Receipt`](../../week-09/receipts/receipt-kushan.md) · [`Week 10 Slice`](../../week-10/slices/slice-kushan-checkout-cancellation.md) · [`Week 11 Receipt`](../../week-11/receipts/receipt-kushan.md) · [`Tested-By Note`](../../week-11/tested-by-note.md) · [`Issue #67` Live Confirmation](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/67#issuecomment-7154959427)
- **How I checked it:** Tested mid-flow cancellation and retry behavior outside the author environment and confirmed clean state recovery (`Issue #67`).
- **What I learned or changed:** Independent cancellation testing caught HTTP 400 recovery regressions before freeze lock, improving checkout resilience for real Nepali wallet users.

## Receipt 2

- **What I did:** Locked Week 16 stage responsibilities as **Main Laptop Operator + Business & Quality Lead** (`10:30` laptop navigation across Tabs 1–4 & 13 slides + `~1:30 / 12.5%` speaking segment on **Slides 9–10**: Business Model, Proposed Post-Beta Tiers, CI `422` checks & Honest Boundaries).
- **Evidence link:** [`final-demo-script.md#2`](../../week-14/final-demo-script.md#2-speaking-roles--time-allocation) · [`Operator Cheat Sheet`](../../week-14/final-demo-script.md#5-kushans-operator-cheat-sheet--pre-flight-checklist) · [`Week 16 Contribution Audit`](../contribution-receipt-audit.md)
- **How I checked it:** Synced 21 verbatim `[OPERATOR]` cue triggers with Section 4 of `final-demo-script.md`. *(Pending final pre-class 3-speaker `Rehearsal 2` timing + uncoached Tier-2 local SQLite drill and direct `@Kushan2191` comment on `Issue #91`.)*
- **What I learned or changed:** Separating operator keyboard/tab execution from narration keeps side-by-side slide-to-browser transitions clean under classroom time limits.
