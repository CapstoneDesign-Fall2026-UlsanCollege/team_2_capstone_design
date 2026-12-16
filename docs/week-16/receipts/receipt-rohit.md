# Individual Evidence Receipt — Week 16

**Student:** Rohit Chhantyal ([`@Rohit-coder201`](https://github.com/Rohit-coder201))  
**Team:** Team 2 — **ShopCraft**  
**Week:** Weeks 13–16 (Resilience Verification, Checkout & Console Demo Role, & Final Handoff)  
**Date:** Wednesday, December 16, 2026

> **Attribution & Pending Action Note:** Compiled from `@Rohit-coder201`'s verified Weeks 9–12 code/CI receipts and locked Week 16 presentation role (`Slides 5–6 + Live Acts 2B–2C + Slides 9–11 operator tap`). Weeks 13–16 setup confirmation and `Rehearsal 2` remain **pending** direct sign-off under `@Rohit-coder201`'s own GitHub login on [`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91).

## Receipt 1

- **What I did:** Owned Area 4 (Merchant Ops Console, Order Lifecycle State Machine, 5-Second Undo Toast, Packing Slip Workflow, & `/api/health/` Uptime Probe), landing `PR #65`/`PR #66` and verifying CI `FORCE ROW LEVEL SECURITY` execution.
- **Evidence link:** [`Week 9 Receipt`](../../week-09/receipts/receipt-rohit.md) · [`Week 10 Slice`](../../week-10/slices/slice-rohit-order-statemachine.md) · [`Week 11 Receipt`](../../week-11/receipts/receipt-rohit.md) · [`Area 4 Handoff`](../../week-10/evidence/rohit-resilience-health-handoff.md) · [`Issue #67` Verification](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/67#issuecomment-7155006562)
- **How I checked it:** Reviewed integration PR checks in CI PostgreSQL 16 and confirmed valid merchant queue order state transitions (`PAID -> PROCESSING -> SHIPPED`) with 5-second undo safety and `/api/health/` probe responsiveness.
- **What I learned or changed:** Immediate reversible transitions (5s undo) paired with distinct `PAID` vs `COD` packing-slip badges eliminate accidental fulfillment errors under busy shop conditions.

## Receipt 2

- **What I did:** Locked Week 16 stage responsibilities as **Checkout & Merchant Ops Presenter** (`~3:15 / 27.1%` speaking across **Slide 5 <-> Tab 2** 7-province validation/Khalti Sandbox v2/COD checkout and **Slide 6 <-> Tab 3** `/merchant/brewmellow/orders` live fulfillment + 5s undo, plus stepping to the laptop to tap Slides 9–11 while Kushan presents).
- **Evidence link:** [`final-demo-script.md#2`](../../week-14/final-demo-script.md#2-speaking-roles--time-allocation) · [`3-Tier Fallback Plan`](../../week-14/final-demo-script.md#6-3-tier-fallback-plan-course-template-required) · [`Week 16 Contribution Audit`](../contribution-receipt-audit.md)
- **How I checked it:** Aligned Slide 5 & Slide 6 script copy with live `/s/brewmellow/checkout` and `/merchant/brewmellow/orders` routes, including the Tier-1 Khalti >5s COD pivot cue. *(Pending pre-class `Rehearsal 2`, Tier-2 local `console.EmailBackend` merchant OTP drill, and direct `@Rohit-coder201` comment on `Issue #91`.)*
- **What I learned or changed:** Running buyer checkout straight into the live merchant console gives judges immediate visual proof that every Khalti/COD order flows cleanly into merchant operations.
