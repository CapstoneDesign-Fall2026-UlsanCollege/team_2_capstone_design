# Final Readiness & Week 15 Hardening Checklist — Team 2 (ShopCraft)

**Team:** Team 2 — **ShopCraft**  
**Prepared in Week:** 14 *(Target Gate: Week 15 Final Readiness)*  
**Verified Revision:** [`0a9fc9c`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/0a9fc9c) (Green CI [Run #119](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46838380141))

> This is a **rescue and hardening checklist** anchored to observed Week 12–14 rehearsals — zero risky new features will be added.

---

## 1. Demo Readiness
- [x] Core frozen demo path verified live (`#BR-2026-0005` Khalti Sandbox `PAID`, `#BR-2026-0007` cancel fix `f2b4096`, `#BR-2026-0009` COD `CONFIRMED`, `/s/pahadi-honey` `Bag (0)`).
- [x] 3-Tier fallback plan documented and linked from both [`final-demo-script.md`](final-demo-script.md#6-3-tier-fallback-plan-course-template-required) and [`docs/week-09/final-demo-roadmap.md`](../week-09/final-demo-roadmap.md#6-final-demo-fallback-plan-linked-from-week-14).
- [x] Presentation roles & silent operator cues assigned in [`final-demo-script.md`](final-demo-script.md#2-speaking-roles--time-allocation).
- [x] Final evidence links & machine-readable verification receipts organized in `docs/week-12/`–`docs/week-14/`.
- [x] Canonical [Codebase Area Map](../week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map) + single-person OTP/console dependency mitigation documented in [`ai-use-and-code-ownership-audit.md`](ai-use-and-code-ownership-audit.md).
- [ ] Complete one **full 4-speaker timed 12:00 rehearsal** including slide transitions + live Tab 3 merchant queue (`Rehearsal 2` in [`final-demo-script.md`](final-demo-script.md#10-timing-check-rehearsal-log)).

## 2. Project Readiness
- [x] [`README.md`](../../README.md), [`setup-guide.md`](../week-13/setup-guide.md), and zero-secret `.env.example` templates verified in clean worktree ([`w13-clean-clone-trial.txt`](../week-13/evidence/w13-clean-clone-trial.txt)).
- [x] [`final-handoff.md`](../week-13/final-handoff.md) updated and feature scope strictly frozen (post-freeze UI/security PRs separated cleanly).
- [x] Zero unresolved Blocker bugs on frozen path (`422` automated CI checks passing on `0a9fc9c`, Run `#119`).
- [ ] Resolve or retain explicit boundary for [`Issue #52`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/52) physical iPhone Safari virtual-keyboard test.

## 3. Contribution Readiness
- [x] Weeks 9–12 receipts & `#67` comments verified for all 4 students in [`contribution-receipt-audit.md`](contribution-receipt-audit.md).
- [x] Critical PRs/Issues (`#49`, `#51`, `#52`, `#60`–`#67`, `#91`) & `f2b4096` / `0a9fc9c` linked cleanly.
- [x] AI-use & code-ownership updates documented cleanly (`week-10`–`week-14`).
- [ ] Non-author teammate logs uncoached Tier-2 setup / fallback drill + [`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91) handoff notes without steward coaching.

---

## 4. Week 15 Hardening Tasks (No New Features — Threat Removal Only)

| Hardening Task | Why Found | Owner | Backup / Verifier | Due |
|---|---|---|---|---|
| **1. Add `scroll-margin-bottom` / scroll padding to Checkout fields above sticky bottom bar** | Dec 7 keyboard `Tab` audit showed `#checkout-province` initially tucked behind fixed sticky CTA bar on element-only scroll until scrolled higher. | `@jaasly07` *(Area 3)* | `@Kushan2191` | Before Week 15 Gate |
| **2. Verify Tab 3 Merchant Console Pre-Flight & Tier-2 Local Fallback Drill Without `@notyouradhee` OTP** | [`ai-use-and-code-ownership-audit.md`](ai-use-and-code-ownership-audit.md) flagged single-person prod OTP dependency (`aayushman1234511@gmail.com`). Must rehearse Tier-2 local SQLite (`console.EmailBackend` prints OTP in stdout) with `@Rohit-coder201` / `@Kushan2191`. | `@Rohit-coder201` & `@Kushan2191` | `@notyouradhee` | Before Week 15 Gate |
| **3. Close Non-Author Handoff Confirmations (`Issue #91`) & Rehearse Full `12:00` 4-Speaker Run (`Rehearsal 2`)** | Partial live browser rehearsal (`72.9s`) ran cleanly, but full 4-speaker timed run (`Slides 1–9` + Live Tabs 1–4) and `@Kushan2191`/`@jaasly07`/`@Rohit-coder201` `#91` comments remain pending in [`contribution-receipt-audit.md`](contribution-receipt-audit.md). | All 4 Members | `@notyouradhee` tracks log | Wed Dec 9 EOD / Week 15 Class |
| **4. Confirm `/s/brewmellow` Banner Asset & `/s/pahadi-honey` Empty-State Script Cue (or Seed Demo Item if Desired)** | Dec 7 live screenshots showed `/s/pahadi-honey` cleanly displaying `"Products coming soon"` ([`w14-03`](evidence/screenshots/w14-03-rehearsal-pahadi-honey-zero-bag.png)); `final-demo-script.md` Act 3D already updated to match actual state, and `@jaasly07`/`@notyouradhee` confirm BrewMellow banner visual polish stays clean (`>0` layout clipping). | `@notyouradhee` & `@jaasly07` | `@Rohit-coder201` | Before Week 15 Gate |
| **5. Physical iPhone Safari Keyboard Focus Check (`Issue #52`)** | Emulated `390x844` passes (`w12-04`); physical iOS virtual keyboard check stays open in `#52`. | `@jaasly07` *(Area 3)* | `@Kushan2191` | Week 15 |
