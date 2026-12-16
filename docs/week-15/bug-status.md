# Bug & Blocker Status — Week 15 (Team 2: ShopCraft)

**Week:** Week 15 (`Hardening, Rescue, and Final Readiness` · Dec 10–16, 2026)  
**Verified Code Baseline:** [`0a9fc9c`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/0a9fc9c) (Green CI [Run #119](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46838380141))  
**Prior Triage Reference:** [`docs/week-12/bug-report.md`](../week-12/bug-report.md) · [`docs/week-12/issue-priority-guide.md`](../week-12/issue-priority-guide.md)

---

## 1. Current Severity Summary

| Severity | Open Count | Status on Frozen Demo Path |
|---|---|---|
| **Blocker** *(Demo cannot work)* | **0** | All 5 frozen demo steps + 3-Tier fallback verified ready (`422` CI checks passing on `0a9fc9c`). |
| **Major** *(Important feature broken)* | **0** | All Week 11–12 Major findings (`#51`/`#67`, `#60`, `#64`) fixed and verified in CI & live production. |
| **Minor / Bounded** | **2** | Non-blocking items explicitly documented below (`#52` physical iPhone Safari hardware check; `w14-04` `#checkout-province` sticky-bar scroll margin). |

---

## 2. Complete Bug & Readiness Register

| ID / Tracker | Summary | Severity | Current Status | Resolution / Mitigation & Proof |
|---|---|---|---|---|
| **[`Issue #51`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/51) / [`Issue #67`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/67)** | Live `brewmellow` Khalti Sandbox key missing (`Nov 18–22`) + `status=User canceled` HTTP `400` crash on callback return | **Major** *(was P1)* | **Resolved** | Encrypted `TEST (Sandbox)` credentials saved (`4464ed7`, [`w12-06`](../week-12/evidence/screenshots/w12-06-brewmellow-khalti-sandbox-connected.png)); Order `#BR-2026-0005` `PAID` ([`w12-08`](../week-12/evidence/screenshots/w12-08-khalti-sandbox-order-br-2026-0005-paid.png)); cancel crash fixed in [`f2b4096`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/f2b4096) & confirmed live by `@Kushan2191` ([`w12-11`](../week-12/evidence/screenshots/w12-11-live-khalti-cancel-recovered.png)). |
| **`PR #60` (`b03f7ca`)** | Checkout quote/place previously allowed out-of-stock variants and archived products | **Major** | **Resolved** | Fixed in [`b03f7ca`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/b03f7ca); verified by `CheckoutAvailabilityBug60Tests` (CI Run `#119`). |
| **`PR #64` (`11baf28`)** | Discount `used_count` stayed incremented if Khalti failed or cancelled | **Major** | **Resolved** | Fixed in [`11baf28`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/11baf28); verified by `PromoDiscountKhaltiReleaseBug64Tests` (CI Run `#119`). |
| **`PR #65` & `PR #66`** | Merchant COD vs Khalti packing slip clarity & order state-machine resilience | **Major** | **Resolved** | Merged & verified in Week 12 (`@jaasly07` & `@Rohit-coder201` confirmed in `#67`). |
| **Clean-Clone `.env` Crash (`w13-clean-clone-trial.txt`)** | Fresh clone previously crashed on missing `backend/.env` & `frontend/.env.local` | **Major** *(Handoff)* | **Resolved** | Tracked zero-secret `backend/.env.example` & `frontend/.env.example` (`a158e0a` / `0a9fc9c`); verified offline `COD` `HTTP 201` in [`w13-clean-clone-trial.txt`](../week-13/evidence/w13-clean-clone-trial.txt). |
| **[`Issue #52`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/52)** | Physical iPhone Safari virtual-keyboard focus/scroll ergonomics check on `/s/brewmellow/checkout` | **Minor** *(Bounded)* | **Open (Bounded)** | Emulated `390x844` mobile checkout (`w12-04`) and 12-control desktop keyboard `Tab` audit (`w14-04`) pass cleanly; hardware iOS test assigned to `@jaasly07` or retained as an explicit Week 16 limitation in [`final-handoff.md`](../week-13/final-handoff.md). |
| **Week 14 `w14-04` Scroll Margin Note** | `#checkout-province` input initially tucks near the sticky bottom CTA bar on element-only scroll until scrolled higher | **Minor** *(Polish)* | **Logged** | All 12 keyboard controls remain reachable via `Tab` (`0` console errors, [`w14-04`](../week-14/evidence/screenshots/w14-04-checkout-keyboard-focus-audit.png)); non-feature `scroll-margin-bottom` hardening assigned to `@jaasly07` in [`final-readiness-checklist.md`](final-readiness-checklist.md). |
| **[`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91) & [`Issue #92`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/92)** | Pending non-author teammate confirmation comments (`@Kushan2191`, `@jaasly07`, `@Rohit-coder201`) & full 4-speaker `Rehearsal 2` | **Process / Readiness** | **Open (Week 15 Action)** | Tracked explicitly in [`final-readiness-report.md`](final-readiness-report.md) and [`contribution-receipt-audit.md`](contribution-receipt-audit.md) due before Thu Dec 17. |
