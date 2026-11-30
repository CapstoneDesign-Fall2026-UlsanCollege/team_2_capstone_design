# AI Use and Code Ownership Audit — Week 13 Update (ShopCraft)

**Course:** Capstone Design — Fall 2026  
**Team:** Team 2 — **ShopCraft**  
**Sprint:** Sprint 3 — QA and Handoff (Week 13: Nov 26 – Dec 2, 2026)  
**Canonical Codebase Area Map Reference:** [`docs/week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map`](../week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map)

> Per Week 13 guidelines, the **Week 10 audit remains the single canonical Codebase Area Map** (stewards and backup support paths are linked directly rather than duplicated). This update documents AI-assisted tooling used during post-freeze security/template hardening (`PR #68`–`d9fde40`) and the Week 13 documentation/handoff package.

---

## 1. Responsible AI Use Disclosures (Post-Freeze Hardening & Week 13 Handoff)

| Commit / PR / File | AI Assisted? | What AI Helped With | What Team Personally Tested, Reviewed, & Owned | Verification Proof |
|---|---|---|---|---|
| **Commits `PR #68` / `PR #82` / `#69`–`#86` (`d9fde40`)**<br>Storefront themes, `seed_aayushman_shops`, inventory stock (`e8f8f91`), CSP/CSRF/RBAC hardening | **Yes** (AI coding assistant) | Helped draft theme token helpers, test boilerplate (`test_security_audit.py`, `ui-craft-audit.test.ts`), and input bounds validation. | **Team Owned & Bounded:** Separated post-freeze UI/security hardening strictly from the Week 11 frozen core demo promise; reviewed all PostgreSQL RLS & payment lock changes; ran full CI verification (`259` backend + `163` Vitest). | CI [Run #114 (`46471978568`)](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46471978568) (`d9fde40`) |
| **Week 13 Handoff Package (`README.md`, `docs/week-13/*`)**<br>Setup guide, architecture sketch, final handoff, peer notes, & JSON receipt | **Yes** (AI coding assistant) | Formatted starter-kit markdown tables, checked relative links, and wrote `w13-verification-checks.json` log aggregator. | **Team Directed & Audited:** Cross-checked exact Python `3.13` / Django `6.1.1` / Node `22+` / Next.js `16.3.5` versions against `requirements.txt` & `ci.yml`, added visible expected checks (`seed_brewmellow`, `/api/health/`), opened [`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91), and left teammate trials honestly marked Open until run. | [`w13-verification-checks.json`](evidence/w13-verification-checks.json) · [CI Run #115](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46473381642) |

---

## 2. Canonical Area Map & Shared Support Path Reminder

- **Link Only (Zero Duplicate Tables):** [`docs/week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map`](../week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map)
- **Handoff Readiness Check:** Every codebase area has a primary steward, an explicit backup steward, and repeatable terminal/CI checks (`stores.tests.test_isolation`, `npm run check:surfaces`, `npm test`) documented in [`setup-guide.md`](setup-guide.md) and [`architecture-sketch.md`](architecture-sketch.md) so no area relies exclusively on one person's account.
