# Sprint Quality Quick Checks — Week 14 (Sprint 3: QA and Handoff)

**Team:** Team 2 — **ShopCraft** (Multi-Tenant SaaS Platform for Nepal's Craft Economy)  
**Evaluation Gate:** Sprint 3 Exit Check (Week 14 — Final Demo Lock & Contribution Audit)  
**Verified Revision:** [`0a9fc9c`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/0a9fc9c) (Green CI [Run #119](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46838380141))  
**Date:** Monday, December 7, 2026

> Carried cleanly forward from [`docs/week-11/sprint-quality-quick-checks.md`](../week-11/sprint-quality-quick-checks.md) (Sprints 0, 1, and 2 remain **PASS**).

---

## Sprint 3 — QA and Handoff (Week 14)

- [x] **Main demo path, error/empty state, and key links or buttons have been checked:**
  - *Main Demo & COD Rehearsal (`Dec 7` live on `https://shopcraft.me`):* `/s/brewmellow` `Bag (1)` reload persistence (`683ms`, [`w14-01`](evidence/screenshots/w14-01-rehearsal-brewmellow-bag-reload.png)), pre-POST validation (`98412345`, `0` network POSTs), instant **COD** Order `#BR-2026-0009` (`CONFIRMED`, `2.74s`, [`w14-02`](evidence/screenshots/w14-02-rehearsal-cod-order-br-2026-0009.png)), prior live Khalti Sandbox `#BR-2026-0005` (`PAID`, [`w12-08`](../week-12/evidence/screenshots/w12-08-khalti-sandbox-order-br-2026-0005-paid.png)) & cancel recovery (`f2b4096`, [`w12-11`](../week-12/evidence/screenshots/w12-11-live-khalti-cancel-recovered.png)).
  - *Error & Empty States Verified (`Dec 7`):* `/s/nonexistent-store-404-check` returns `HTTP 404 — Store or Page Not Found`; `/s/pahadi-honey` displays clean empty catalog box (`"Products coming soon"`) and `Bag (0)` isolation ([`w14-03`](evidence/screenshots/w14-03-rehearsal-pahadi-honey-zero-bag.png)) with `0` console/page errors.
- [x] **Keyboard access, visible labels, and readable contrast have received a basic review:**
  - *Keyboard & Labels (`Dec 7` on `/s/brewmellow/checkout`):* Sequential `Tab` traversed all 12 controls in logical order with clear focus rings ([`w14-04`](evidence/screenshots/w14-04-checkout-keyboard-focus-audit.png)) and matching accessible field labels. *Minor Week 15 Hardening Note logged:* `#checkout-province` initially tucked beneath the sticky footer on element-only scroll until scrolled higher (`final-readiness-checklist.md`).
  - *Automated Contrast & Surfaces:* `theme-contrast.test.ts` (`6` tests) + `npm run check:surfaces` (`SURFACE_ISOLATION_OK`) + `163/163` Vitest pass cleanly (`w14-verification-checks.json`). *(Physical iPhone keyboard ergonomics stay explicitly open in [`Issue #52`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/52).)*
- [ ] **Setup and handoff instructions work for someone outside the team:**
  - *What passed:* Developer clean-worktree check (`@notyouradhee` in [`w13-clean-clone-trial.txt`](../week-13/evidence/w13-clean-clone-trial.txt)) caught missing `.env.example` startup errors -> added [`backend/.env.example`](../../backend/.env.example) + [`frontend/.env.example`](../../frontend/.env.example) -> verified fresh SQLite `migrate`, `seed_brewmellow`, `/api/health/`, and offline `COD` `HTTP 201`.
  - *Why kept unchecked:* No non-author teammate (`@Kushan2191` / `@jaasly07` / `@Rohit-coder201`) or external cross-team reader has yet posted their own Week 13 clean-setup comment on [`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91).
- [x] **The project has safe demo data and no secrets or private data in shared evidence:**
  - Seeded sample catalog (`seed_brewmellow`), sandbox Khalti test credentials (`9800000000` / OTP `987654`, zero real money), redacted screenshots (`...9fc1` masked), zero real personal data or API keys in Git, `.env.example` tracked with `DJANGO_DEBUG=True` dev defaults only.
- [x] **Demo fallback and remaining blocker plan are documented:**
  - 3-Tier Demo Fallback Plan (`Tier 1`: COD + pre-paid `#BR-2026-0005`, `Tier 2`: pre-booted local SQLite `:3000`, `Tier 3`: verified screenshot reel) linked directly from both [`final-demo-script.md`](final-demo-script.md#6-3-tier-fallback-plan-course-template-required) and [`docs/week-09/final-demo-roadmap.md`](../week-09/final-demo-roadmap.md#6-final-demo-fallback-plan-linked-from-week-14).
- [x] **Area boundaries and cross-area handoffs are reflected in the shared map; a new reader can find checks without the steward:**
  - Canonical [`Codebase Area Map`](../week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map) + single-person dependency & backup recovery routes documented in [`ai-use-and-code-ownership-audit.md`](ai-use-and-code-ownership-audit.md) and [`docs/week-13/setup-guide.md`](../week-13/setup-guide.md).

---

## Sprint 4 — Final Readiness (Week 15 Target Preview)

- [ ] Full 4-speaker timed rehearsal of [`final-demo-script.md`](final-demo-script.md) including 3-tier fallback switch without author coaching (`Rehearsal 2`).
- [ ] Presentation & demo operator roles reconfirmed by all 4 members.
- [ ] `#91` non-author handoff comments + `#52` hardware keyboard check closed or explicitly scoped in Final Readiness Report.
- [ ] All [`final-readiness-checklist.md`](final-readiness-checklist.md) Week 15 hardening tasks resolved cleanly before Final Gate.
