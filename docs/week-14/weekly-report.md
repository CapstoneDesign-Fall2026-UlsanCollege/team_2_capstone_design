# Weekly Report — Week 14 (Final Demo Lock and Contribution Audit)

**Team:** Team 2 — **ShopCraft** (Multi-Tenant SaaS Platform for Nepal's Craft Economy)  
**Week:** Week 14 (Sprint 3 Exit: QA and Handoff · Class Thu, Dec 3, 2026 · Homework Due Wed, Dec 9, 2026 EOD KST)  
**Evaluated Revision:** [`0a9fc9c`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/0a9fc9c) (Green CI [Run #119](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46838380141))  
**Date:** Monday, December 7, 2026

---

## 1. This Week's Goal

Lock the 12-minute final demo script ([`final-demo-script.md`](final-demo-script.md)) strictly to verified frozen-scope evidence ([`final-handoff.md`](../week-13/final-handoff.md)), bind a documented 3-Tier fallback plan to [`docs/week-09/final-demo-roadmap.md`](../week-09/final-demo-roadmap.md#6-final-demo-fallback-plan-linked-from-week-14), run a timed partial live rehearsal + Sprint 3 keyboard/error/empty-state review on `https://shopcraft.me`, complete an honest 4-student contribution receipt & single-person dependency audit, and freeze Week 15 hardening tasks with **zero new features added**.

---

## 2. What We Committed to Do

- [x] **Lock Demo Script Against Frozen Promise (`final-demo-script.md`):** Audited speaking roles (`@notyouradhee`, `@jaasly07`, `@Rohit-coder201`, `@Kushan2191`), fixed script attribution (`f2b4096` credit & factual midterm story), synced SHA/CI (`0a9fc9c` / Run `#119`), and aligned Act 3D (`Pahadi Honey`) with live production empty-catalog rendering.
- [x] **Link 3-Tier Live Fallback Plan Directly to Roadmap:** Added Section 6 ([`final-demo-roadmap.md`](../week-09/final-demo-roadmap.md#6-final-demo-fallback-plan-linked-from-week-14)) linking `Tier 1` (COD + `#BR-2026-0005`), `Tier 2` (local SQLite `:3000` + `console.EmailBackend`), and `Tier 3` (verified screenshot reel `w12-01`–`w14-04`).
- [x] **Run Timed Partial Live Rehearsal & Keyboard/Error/Empty-State Audit (`Dec 7` on `https://shopcraft.me`):** Rehearsed Steps 1, 2, 3, & 5 in **`72.9s` (`~1:13`)** browser execution (`683ms` reload persistence [`w14-01`](evidence/screenshots/w14-01-rehearsal-brewmellow-bag-reload.png), pre-POST `98412345` block, **`2.74s` COD Order `#BR-2026-0009` `CONFIRMED`** [`w14-02`](evidence/screenshots/w14-02-rehearsal-cod-order-br-2026-0009.png), `/s/nonexistent-store-404-check` HTTP `404`, `/s/pahadi-honey` `Bag (0)` isolation [`w14-03`](evidence/screenshots/w14-03-rehearsal-pahadi-honey-zero-bag.png), 12-control `Tab` focus audit [`w14-04`](evidence/screenshots/w14-04-checkout-keyboard-focus-audit.png)), plus fresh suite verification (`259` backend, `163/163` Vitest, `0` TS/ESLint errors, `SURFACE_ISOLATION_OK` in [`w14-verification-checks.json`](evidence/w14-verification-checks.json)).
- [x] **Complete Audit Deliverables & Week 15 Hardening List:** Finished [`contribution-receipt-audit.md`](contribution-receipt-audit.md), [`sprint-quality-quick-checks.md`](sprint-quality-quick-checks.md), [`ai-use-and-code-ownership-audit.md`](ai-use-and-code-ownership-audit.md) (identifying prod Email OTP single-person dependency), and [`final-readiness-checklist.md`](final-readiness-checklist.md).
- [ ] **Execute Full 4-Speaker Timed Dress Run & Close Open Teammate Audit Items (Before Wed Dec 9 EOD / Week 15):** Run full 12:00 rehearsal (`Rehearsal 2` with Slides 1–9 + Merchant Console + non-steward Tier-2 fallback drill) and collect remaining [`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91) teammate comments.

---

## 3. Evidence Links

| Evidence | Link |
|---|---|
| **Week 14 Demo Lock Issue** | [`Issue #92` ([Week 14 Demo Lock] Locked Demo Script, Roadmap Fallback, Contribution Audit & Timed Rehearsal)](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/92) |
| **Final Demo Script (With 3-Tier Fallback & Timing Log)** | [`final-demo-script.md`](final-demo-script.md) |
| **Roadmap Checkpoint & Linked Fallback Plan** | [`docs/week-09/final-demo-roadmap.md`](../week-09/final-demo-roadmap.md#6-final-demo-fallback-plan-linked-from-week-14) · [`docs/week-11/mvp-freeze-record.md`](../week-11/mvp-freeze-record.md) |
| **Contribution Receipt Audit (All 4 Logins)** | [`contribution-receipt-audit.md`](contribution-receipt-audit.md) |
| **Sprint 3 Quality Quick Checks & Week 15 Hardening** | [`sprint-quality-quick-checks.md`](sprint-quality-quick-checks.md) · [`final-readiness-checklist.md`](final-readiness-checklist.md) |
| **Single-Person Dependency & AI Ownership Audit** | [`ai-use-and-code-ownership-audit.md`](ai-use-and-code-ownership-audit.md) · [`Canonical Week 10 Area Map`](../week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map) |
| **Rehearsal Screenshots & Automated Checks (`0a9fc9c`)** | [`w14-01`](evidence/screenshots/w14-01-rehearsal-brewmellow-bag-reload.png) · [`w14-02` (`#BR-2026-0009`)](evidence/screenshots/w14-02-rehearsal-cod-order-br-2026-0009.png) · [`w14-03`](evidence/screenshots/w14-03-rehearsal-pahadi-honey-zero-bag.png) · [`w14-04`](evidence/screenshots/w14-04-checkout-keyboard-focus-audit.png) · [`w14-verification-checks.json`](evidence/w14-verification-checks.json) · [CI Run #119 (`46838380141`)](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46838380141) |

---

## 4. Individual Contribution Entries — One Row Per Student

| Student | What They Did in Week 14 | Evidence Link |
|---|---|---|
| **Aditya Kumar Gupta**<br>([`@notyouradhee`](https://github.com/notyouradhee)) | Audited & aligned [`final-demo-script.md`](final-demo-script.md) (fixed credit attribution & `0a9fc9c` sync), linked fallback plan to [`final-demo-roadmap.md`](../week-09/final-demo-roadmap.md), authored [`contribution-receipt-audit.md`](contribution-receipt-audit.md), [`sprint-quality-quick-checks.md`](sprint-quality-quick-checks.md), [`ai-use-and-code-ownership-audit.md`](ai-use-and-code-ownership-audit.md), & [`final-readiness-checklist.md`](final-readiness-checklist.md), executed timed live partial demo rehearsal (`72.9s`, `#BR-2026-0009`, keyboard audit `w14-01`–`w14-04`), and verified `259` backend + `163/163` Vitest (`w14-verification-checks.json`). | [`final-demo-script.md`](final-demo-script.md) · [`contribution-receipt-audit.md`](contribution-receipt-audit.md) · [`w14-02`](evidence/screenshots/w14-02-rehearsal-cod-order-br-2026-0009.png) · [`w14-verification-checks.json`](evidence/w14-verification-checks.json) |
| **Kushan Sunuwar**<br>([`@Kushan2191`](https://github.com/Kushan2191)) | **Stage Role Locked (`Main Laptop Operator + Act 6 QA Lead`):** Audited Weeks 9–12 receipts (`receipt-kushan.md`, `kushan-independent-qa-handoff.md`, `#67` live cancel confirm). **Pending Before Week 15 (`final-readiness-checklist.md`):** Rehearse full 4-tab live switch + Tier-2 local SQLite fallback without `@notyouradhee` coaching and post Week 13–14 confirmation on [`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91). | [`final-demo-script.md#5`](final-demo-script.md#5-kushans-operator-cheat-sheet--pre-flight-checklist) · [`contribution-receipt-audit.md`](contribution-receipt-audit.md) |
| **Aanchal Chand Thakuri**<br>([`@jaasly07`](https://github.com/jaasly07)) | **Stage Role Locked (`Buyer & Mobile UX Lead — Act 3A`):** Weeks 9–12 receipts + `#52` & `#67` comments verified; keyboard & contrast checks updated in [`sprint-quality-quick-checks.md`](sprint-quality-quick-checks.md). **Pending Before Week 15:** Address `#checkout-province` `scroll-margin-bottom` above sticky CTA bar ([`w14-04`](evidence/screenshots/w14-04-checkout-keyboard-focus-audit.png)), complete `#52` physical iPhone check, & post cold README check on [`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91). | [`sprint-quality-quick-checks.md`](sprint-quality-quick-checks.md) · [`final-readiness-checklist.md`](final-readiness-checklist.md) · [`w14-04`](evidence/screenshots/w14-04-checkout-keyboard-focus-audit.png) |
| **Rohit Chhantyal**<br>([`@Rohit-coder201`](https://github.com/Rohit-coder201)) | **Stage Role Locked (`Merchant Ops & Resilience Lead — Act 3C + Act 6 Slide Tap`):** Weeks 9–12 receipts + `PR #66` & `#67` CI comment audited; CI [Run #119](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46838380141) verified green. **Pending Before Week 15:** Practice Tier-2 local merchant login (`console.EmailBackend` stdout OTP backup without `@notyouradhee` Gmail), time `Act 3C` 5s undo flow, and comment on [`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91). | [`ai-use-and-code-ownership-audit.md`](ai-use-and-code-ownership-audit.md) · [`contribution-receipt-audit.md`](contribution-receipt-audit.md) · [`final-readiness-checklist.md`](final-readiness-checklist.md) |

---

## 5. Blockers, Threats to Final Demo & Next Check

| Threat / Blocker | Owner | Mitigation / Fallback | Next Action (Before Wed Dec 9 EOD / Week 15) |
|---|---|---|---|
| **1. Single-Person Prod Merchant OTP Dependency (`aayushman1234511@gmail.com`)** | `@notyouradhee` & `@Rohit-coder201` | Pre-authenticate Tab 3 in pre-flight + verify Tier-2 local SQLite (`console.EmailBackend` prints OTP in stdout). | Have `@Rohit-coder201` / `@Kushan2191` run Tier-2 local merchant login check independently. |
| **2. Pending Full 4-Speaker Timed Rehearsal & Teammate `#91` Receipts** | All 4 Members | Partial live browser path verified (`72.9s`, `w14-01`–`w14-04`). | Run `Rehearsal 2` (`12:00` full deck + live Tabs 1–4) and log teammate comments cleanly on GitHub. |
| **3. Sticky Bottom Bar Briefly Overlaps Focused `#checkout-province` on Small Scroll (`w14-04`)** | `@jaasly07` | Full keyboard tab order still works (`12/12` controls focused). | Add `scroll-margin-bottom` hardening fix in Week 15 without changing checkout logic (`#52`). |

---

## 6. Decision Record

| Decision | Why We Chose It | Owner | Evidence Link |
|---|---|---|---|
| **Adjust Act 3D Script Copy to Match Live `/s/pahadi-honey` Empty Catalog State** | Dec 7 live rehearsal showed `/s/pahadi-honey` cleanly displays `"Products coming soon"` + `Bag (0)` (`w14-03`); narrowing script claim avoids misstating a full catalog there without adding pre-demo data changes. | `@notyouradhee` | [`final-demo-script.md#act-3d`](final-demo-script.md#act-3d--live-demo-part-4-multi-tenant-proof-630--715--045--aditya) · [`w14-03`](evidence/screenshots/w14-03-rehearsal-pahadi-honey-zero-bag.png) |
| **Keep Feature Freeze Tight; Defer Only Non-Feature Sticky-Focus Polish to Week 15 Hardening** | Week 14 rules forbid project redesigns (`week-14-2026-12-03-final-demo-lock.md`); all 422 CI checks pass cleanly on `0a9fc9c`. | All 4 Members | [`final-readiness-checklist.md`](final-readiness-checklist.md) · [`w14-verification-checks.json`](evidence/w14-verification-checks.json) |
