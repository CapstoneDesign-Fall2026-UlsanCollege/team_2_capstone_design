# Final Readiness Report — Week 15 (Team 2: ShopCraft)

**Course:** Capstone Design — Fall 2026 (Ulsan College)  
**Week:** Week 15 (`Hardening, Rescue, and Final Readiness` · Dec 10–16, 2026)  
**Date:** Saturday, December 12, 2026  
**Link in Week 15 GitHub Issue:** *(Create & link Week 15 Readiness Issue referencing this report)*

---

## Team and Links

- **Team / project:** Team 2 — **ShopCraft** (Multi-Tenant Online Store Builder for Nepal's Independent Craft Economy)
- **Demo or presentation link:** [`https://shopcraft.me`](https://shopcraft.me) · Synced 13-Slide Script: [`docs/week-14/final-demo-script.md`](../week-14/final-demo-script.md) · Slide Visual Assets: [`docs/week-14/pitch-assets/`](../week-14/pitch-assets/) · HTML Backup Deck: [`docs/week-14/slides.html`](../week-14/slides.html)
- **Repository / release link:** [`CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design) · Verified Code Head [`0a9fc9c`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/0a9fc9c) / Docs [`848451d`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/848451d) · Green CI [Run #119 (`46838380141`)](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46838380141)
- **Final handoff guide link:** [`docs/week-13/final-handoff.md`](../week-13/final-handoff.md) · Setup Guide: [`docs/week-13/setup-guide.md`](../week-13/setup-guide.md) · Architecture: [`docs/week-13/architecture-sketch.md`](../week-13/architecture-sketch.md)
- **Readiness checklist link:** [`docs/week-15/final-readiness-checklist.md`](final-readiness-checklist.md) · Bug Status: [`bug-status.md`](bug-status.md) · Contribution Audit: [`contribution-receipt-audit.md`](contribution-receipt-audit.md) · Sprint 4 Checks: [`sprint-quality-quick-checks.md`](sprint-quality-quick-checks.md)

---

## Readiness Check

| Area | Ready? | Evidence or Remaining Action |
|---|---|---|
| **Demo path** | **Yes** *(Partial live verified; full dress run pending)* | Frozen 5-step path verified in [`w14-verification-checks.json`](../week-14/evidence/w14-verification-checks.json) and `72.9s` live Dec 7 partial rehearsal (`#BR-2026-0009` COD `CONFIRMED`, `683ms` bag reload, `/s/pahadi-honey` `Bag (0)`, [`w14-01`](../week-14/evidence/screenshots/w14-01-rehearsal-brewmellow-bag-reload.png)–[`w14-04`](../week-14/evidence/screenshots/w14-04-checkout-keyboard-focus-audit.png)), plus prior live Khalti `#BR-2026-0005` (`PAID`, [`w12-08`](../week-12/evidence/screenshots/w12-08-khalti-sandbox-order-br-2026-0005-paid.png)) & cancel recovery (`f2b4096`, [`w12-11`](../week-12/evidence/screenshots/w12-11-live-khalti-cancel-recovered.png)). **Remaining:** Run full 3-speaker `12:00` `Rehearsal 2` including side-by-side Slide ↔ Browser switching, Tab 3 merchant queue & Tier-2 fallback drill. |
| **Presentation** | **Yes** *(Rehearsal 2 pending)* | Finalized 13-slide investor-style PPT (`01`–`12` flow with real showcase captures in [`pitch-assets/`](../week-14/pitch-assets/), NSO 2018 census stats, Merchant Control slide, and scannable `shopcraft.me` QR) synced 1-to-1 with [`final-demo-script.md`](../week-14/final-demo-script.md). **Remaining:** Complete timed `Rehearsal 2` before Thu Dec 17. |
| **Setup and handoff** | **Partial** *(Clean clone passed; peer comments pending)* | [`README.md`](../../README.md), [`setup-guide.md`](../week-13/setup-guide.md), [`final-handoff.md`](../week-13/final-handoff.md), and zero-secret `.env.example` templates verified in [`w13-clean-clone-trial.txt`](../week-13/evidence/w13-clean-clone-trial.txt) (`COD HTTP 201`). **Remaining:** Collect non-author setup/readme comments from `@Kushan2191`, `@jaasly07`, and `@Rohit-coder201` on [`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91). |
| **Major bugs and blockers** | **Yes** | **0 open Blocker bugs** and **0 open Major bugs** on the frozen demo path (`422` CI checks passing on `0a9fc9c` Run `#119`). All prior Major bugs (`#51`/`#67` Khalti gateway & cancel crash, `#60` stock validation, `#64` promo release) are fixed and verified in [`bug-status.md`](bug-status.md). **Minor / Bounded:** Physical iPhone Safari keyboard check (`#52`) and `#checkout-province` sticky-bar scroll margin (`w14-04`). |
| **Contribution receipts** | **Partial** *(Weeks 9–12 complete; Weeks 13–15 pending)* | Weeks 9–12 receipts & `#67` peer comments verified for all 4 students; Week 14 script/audit roles locked. **Remaining:** Post Weeks 13–15 self-confirmations from `@Kushan2191`, `@jaasly07`, and `@Rohit-coder201` under their exact GitHub logins ([`contribution-receipt-audit.md`](contribution-receipt-audit.md)). |

---

## Final Roles and Fallback Plan

- **Demo roles:**
  - **Main Laptop Operator:** **Kushan Sunuwar (`@Kushan2191`)** — runs 5-minute server warm-up (`shopcraft.me` + `/api/health/`), pre-opens Tabs 1–4 at `115%–125%` zoom, executes all clicks/inputs from `0:00–8:30` and `10:00–12:00`, and steps forward at `8:30–10:00` while **Rohit Chhantyal (`@Rohit-coder201`)** taps Slides 9 → 10 → 11.
  - **Side-by-Side Live Demo Walkers:** **Aditya Kumar Gupta (`@notyouradhee`)** narrates Act 2A (Tabs 1 & 2 Storefront Persistence) & Act 2D (`/s/pahadi-honey` Isolation); **Rohit Chhantyal (`@Rohit-coder201`)** narrates Act 2B (7-Province Guard, Khalti Sandbox v2 + COD) & Act 2C (Merchant Console & 5s Undo).
- **Presentation roles (3 active speakers; Aanchal non-speaking / credited on Slide 12):**
  - **Aditya (`@notyouradhee`, ~7:15 / 60.4%):** Slides 1–4 + Act 2A, Act 2D + Slides 7–8, and Slides 11–13 (Go-To-Market, Founding Team Credits & QR Close).
  - **Rohit (`@Rohit-coder201`, ~3:15 / 27.1%):** Slides 5–6 + Live Demo Parts 2B–2C (Buyer Checkout & Merchant Control) + steps to laptop to tap Slides 9–11 (`8:30–10:00`).
  - **Kushan (`@Kushan2191`, ~1:30 / 12.5% + 10:30 ops):** Slides 9–10 (Business Model, Proposed Pricing & QA/Honest State Verification) + Main Laptop Operator.
  - **Aanchal (`@jaasly07`, `0:00` stage time):** Non-speaking in final presentation; Product & Mobile UX Lead contributions credited on Slide 12 and in ownership docs.
- **If a team member, device, or connection fails:**
  - **Connection / Gateway Failure (3-Tier Fallback Ladder — [`final-demo-script.md#6`](../week-14/final-demo-script.md#6-3-tier-fallback-plan-course-template-required)):**
    1. **Tier 1 (Khalti Sandbox > 5s hang):** Kushan gives subtle nod → **Rohit** pivots directly to offline-ready **COD** (`#BR-2026-0009` style) and shows pre-verified Khalti `#BR-2026-0005` (`PAID`) in `/merchant/brewmellow/orders`.
    2. **Tier 2 (Venue Wi-Fi / Cloud Host drops):** Kushan switches browser to pre-booted `http://localhost:3000/s/brewmellow` (SQLite `seed_brewmellow` + `console.EmailBackend` printing OTP in terminal stdout so any teammate can authenticate Tab 3 without `@notyouradhee`'s Gmail).
    3. **Tier 3 (Laptop / Network total outage):** Open [`slides.html`](../week-14/slides.html) (`B` key Backup Drawer) or display verified Week 12–14 screenshots (`w12-01`–`w14-04`) from USB/PDF backup.
  - **Team Member / Device Absence:** If Kushan is unavailable, **Rohit** takes primary laptop control using the Verbal Cue Map; if any 1-minute speaker is unavailable, **Aditya** seamlessly covers their beat; if the primary laptop fails, a pre-charged backup laptop has the repo + `final-demo-script.md` + 13-slide `.pptx`/PDF ready.

---

## Remaining Actions

| Action | Owner | Due Before Final Gate | Status |
|---|---|---|---|
| **1. Complete full 3-speaker timed `Rehearsal 2` (`12:00` + 13-slide PDF/PPT + side-by-side Tab 3 Merchant Console + Tier-1/Tier-2 fallback drill)** | Active Speakers (`@notyouradhee`, `@Rohit-coder201`, `@Kushan2191`) *(with `@jaasly07` crediting check)* | Before Thu Dec 17 (Week 16) | **Pending** |
| **2. Post non-author Week 13–15 setup/readme/check comments under exact GitHub logins on `Issue #91` & Week 15 Issue** | `@Kushan2191`, `@jaasly07`, `@Rohit-coder201` | Before Thu Dec 17 (Week 16) | **Pending** |
| **3. Execute uncoached Tier-2 local SQLite + `console.EmailBackend` merchant OTP login drill** | `@Rohit-coder201` & `@Kushan2191` *(Backup: `@notyouradhee`)* | Before Thu Dec 17 (Week 16) | **Pending** |
| **4. Run physical iPhone Safari keyboard check (`Issue #52`) + optional `scroll-margin-bottom` hardening on `#checkout-province` (`w14-04`), or retain explicit boundary** | `@jaasly07` *(Verifier: `@Kushan2191`)* | Before Thu Dec 17 (Week 16) | **Pending** *(Boundary documented)* |
| **5. Open Week 15 GitHub Issue & link this Readiness Package (`docs/week-15/*`)** | `@notyouradhee` | Week 15 Submission | **Pending GitHub Post** |

---

## Team Readiness Decision

- [ ] Ready for the final gate
- [x] Ready with the actions listed above
- [ ] Needs instructor guidance

---

## Instructor notes

<!-- Add any final guidance here. -->
