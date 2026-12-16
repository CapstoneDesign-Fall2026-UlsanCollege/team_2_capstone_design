# Final Presentation & Demo Script — ShopCraft (Team 2)

**Course:** Capstone Design — Fall 2026 (Ulsan College)  
**Team:** Team 2 — **ShopCraft**  
**Week:** 14–16 (Final Demo Lock → Week 15 Final Readiness → Week 16 Presentation & Handoff)  
**Target Duration:** `12:00` *(Allowed Window: `8:00 – 15:00`)*  
**Audience Balance:** `80%` Investor-Style Pitch / `20%` Capstone Engineering & Contribution Evidence  
**Live Production URL:** [`https://shopcraft.me`](https://shopcraft.me)  
**Slide Deck Assets:** [`pitch-assets/`](pitch-assets/) *(13-Slide Final `.pptx` Deck + [`slides.html`](slides.html) HTML Backup)*  
**Repository:** [`team_2_capstone_design`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design)  
**Verified Baseline:** [`0a9fc9c`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/0a9fc9c) / Docs [`848451d`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/848451d) ([CI Run #119](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46838380141) · Frozen Scope Baseline: [`w11-mvp-freeze-2026-11-18`](../week-11/mvp-freeze-record.md))  
**Week 15 Readiness & Fallback Links:** [`docs/week-15/final-readiness-report.md`](../week-15/final-readiness-report.md) · [`docs/week-09/final-demo-roadmap.md#6-final-demo-fallback-plan-linked-from-week-14`](../week-09/final-demo-roadmap.md#6-final-demo-fallback-plan-linked-from-week-14)

---

## 1. Opening Summary (Course Template)

- **Project name:** **ShopCraft** — Online Store Builder Built Natively for Nepal's Independent Brands
- **Target users:**
  - **Merchants:** Independent Nepali craft, coffee, botanical, streetwear, and honey brands (showcased on the homepage by *Kora Coffee & Tea*, *Jadibuti Botanicals*, *Chauk Streetwear*, and *Bhir Honey & Harvest*; piloted live with *BrewMellow* and *Pahadi Honey*) currently managing orders manually across Instagram, Facebook, and Viber DMs.
  - **Buyers:** Mobile-first Nepali shoppers paying via **Khalti** or **Cash on Delivery (COD)** with 7-province addresses and 10-digit `98/97` mobile validation.
- **Problem solved:** Replaces the 10-message DM order loop (repeating NPR prices, vague landmarks, hunting Viber screenshots) without forcing small Nepali brands onto USD-priced global tools that lack native Khalti, COD workflows, and 7-province addressing.
- **Final project state:** Live multi-tenant commerce engine at [`https://shopcraft.me`](https://shopcraft.me) with 4 switchable storefront themes, localized 7-province mobile checkout (**Khalti Sandbox v2** + **COD**), a neutral merchant operations console (`/merchant/[storeSlug]`), 11-table database tenant isolation, and **422 automated CI checks passing** (`259` Django Postgres `FORCE RLS` + `163/163` Vitest, `0` TS/ESLint errors, `SURFACE_ISOLATION_OK`).

---

## 2. Speaking Roles & Time Allocation

| Student | GitHub Login | Stage Role | Timestamp Segments | Speaking Time | Share |
|---|---|---|---|---|---|
| **Aditya Kumar Gupta** | `@notyouradhee` | **Founder & Lead Anchor** | `0:00–3:00` *(Slides 1–4 + Live Demo Part 1)*, `6:15–8:30` *(Live Demo Part 4 + Slides 7–8)*, `10:00–12:00` *(Slides 11–13)* | **~7:15** | **60.4%** |
| **Rohit Chhantyal** | `@Rohit-coder201` | **Checkout & Merchant Ops Presenter** | `3:00–6:15` *(Slides 5–6 + Live Demo Parts 2–3)* + steps to laptop at `8:30–10:00` *(taps Slides 9 → 10 → 11 while Kushan speaks)* | **~3:15** | **27.1%** |
| **Kushan Sunuwar** | `@Kushan2191` | **Main Laptop Operator + Business & Quality Lead** | Drives slides & browser `0:00–8:30` & `10:00–12:00` · Speaks `8:30–10:00` *(Slides 9–10 + QA & Honest State)* | **~1:30** *(+ 10:30 ops)* | **12.5%** |
| **Aanchal Chand Thakuri** | `@jaasly07` | **Product & Mobile UX Lead** *(Non-Speaking in Live Pitch)* | Credited on Slide 12 & engineering ownership docs *(storefronts, 4 themes, 7-province mobile checkout)* | **0:00** | **0.0%** |

---

## 3. Locked 5-Step Live Demo Path

Strictly aligned with the frozen scope in [`docs/week-13/final-handoff.md`](../week-13/final-handoff.md) *(post-freeze UI/security hardening PRs `#68`, `#82`, `#69`–`#86` remain cleanly separated and are not promoted as new required demo gates)*:

1. **Storefront Discovery (`/s/brewmellow`):** Add *Gulmi Reserve* (`150g`, `Rs. 450`) and verify the bag persists across page reload.
2. **Localized Validation & Khalti Sandbox v2 (`/s/brewmellow/checkout`):** Enter invalid mobile `98412345` to prove pre-POST client rejection (`^(98|97)\d{8}$`), correct to `9841234567` with **Bagmati Province / Kathmandu**, then complete **Khalti Sandbox ePayment v2** (`9800000000` / OTP `987654`, zero real fiat) → land on verified `PAID` invoice.
3. **Instant COD Fallback (`/s/brewmellow/checkout`):** Place a fast second order via **Cash on Delivery (COD)** showing zero external gateway latency and Nepal market fit.
4. **Merchant Operations Console (`/merchant/brewmellow/orders`):** Inspect both the `PAID` Khalti order and the `COD` ("cash to collect") order + printable packing slip (`PR #65`), advance status (`PAID → PROCESSING`), and trigger the **5-second undo toast**.
5. **Cross-Tenant Boundary Proof (`/s/pahadi-honey`):** Switch to our second live pilot tenant to show `Bag (0)` cart isolation and clean store-scoped rendering, backed by backend `test_isolation.py` (`HTTP 404` cross-store guard) and 11-table PostgreSQL `FORCE RLS`.

---

## 4. Full Word-for-Word 12-Minute Timed Script

> **Delivery Rule:** Speak to the room, never to the laptop screen. Kushan drives all slides and browser clicks silently based on the `[OPERATOR: ...]` verbal cues (with Rohit stepping to the laptop during `8:30–10:00`). Keep pace natural (~130–145 words per minute). Notice how Slides **4–6** run **side-by-side** with the live browser right after Problem (`Slide 2`) and Solution (`Slide 3`).

---

### Act 1 — Opening, Problem & Solution (`0:00 – 1:45` | 1:45 | **Aditya** | Slides 1–3)

`[OPERATOR: Show Slide 1 — "Your shop, online, before your chiya cools."]`

**ADITYA:**  
"Good afternoon everyone. We are Team 2, presenting **ShopCraft**—your shop, online, before your chiya cools.

`[OPERATOR: Advance to Slide 2 — "01 / THE PROBLEM: Every sale shouldn't take ten DMs."]`

Think about what happens today when a Nepali coffee roaster, botanical brand, or streetwear label starts blowing up on Instagram or TikTok. Every single sale turns into ten messages. *'Price please? 500g available?'* *'Near Boudha gate, call when outside.'* And twenty minutes later: *'Sent screenshot on Viber—please confirm.'*

Nepali brands drown in chat orders—while global tools like Shopify bill in US dollars with zero native support for Khalti or local Cash on Delivery workflows.

`[OPERATOR: Advance to Slide 3 — "02 / THE SOLUTION: From Instagram page to live store in three steps."]`

**ShopCraft** fixes that in three steps: name your store to claim `shopcraft.me/s/your-shop`, pick one of four curated brand looks with your logo, and add products priced in rupees with sizes and variants.

Instead of saving the product for the end, let's walk through the deck and live platform side-by-side right after the problem and solution."

---

### Act 2 — Product & Live Platform Side-by-Side (`1:45 – 6:45` | 5:00 | Slides 4–6 ↔ Browser Tabs 1–4)

#### Act 2A — Four Storefront Looks & Live Storefront Persistence (`1:45 – 3:00` | 1:15 | **Aditya** | Slide 4 ↔ Tabs 1 & 2)

`[OPERATOR: Advance to Slide 4 — "03 / PRODUCT IN ACTION: One engine. Four Nepali industries."]`

**ADITYA:**  
"Look at how flexible one engine is across four distinct Nepali industries right on our homepage: **Kora Coffee & Tea** in *Editorial Warm*, **Jadibuti Botanicals** in *Pahadi Sage*, **Chauk Streetwear** in *KTM Bold*, and **Bhir Honey & Harvest** in *Midnight Obsidian*. Each brand gets its own link, visual identity, catalog, and isolated customer list.

`[OPERATOR: Alt+Tab from Slides to Browser Tab 1 (https://shopcraft.me) for 3 seconds, then click Tab 2 (https://shopcraft.me/s/brewmellow)]`

Now let's switch directly to `shopcraft.me` and open `shopcraft.me/s/brewmellow`—our live pilot roastery store. Because social commerce buyers in Nepal browse on compact phones, this storefront is designed mobile-first with clean contrast and thumb-friendly controls.

`[OPERATOR: Click "Gulmi Reserve", select 150g (Rs. 450), click "Add to bag", then reload the page once (F5) to prove Bag (1) persists]`

Watch as we add **Gulmi Reserve**, 150 grams at 450 rupees, to our bag—and even after a full page reload, `Bag (1)` persists cleanly. Now I'll hand over to **Rohit** to walk through buyer checkout—both on the slide and live."

---

#### Act 2B — Buyer Checkout, 7-Province Guard, Khalti & COD (`3:00 – 5:00` | 2:00 | **Rohit** | Slide 5 ↔ Tab 2)

`[OPERATOR: Alt+Tab back to Deck — Advance to Slide 5 ("04 / BUYER CHECKOUT: Built for Khalti, cash, and seven provinces.")]`

**ROHIT:**  
"Thanks, Aditya. Look at Slide 5 first: Nepal checkout fails when platforms copy US postal forms. Our buyer flow is thumb-first on a single screen—enforcing Nepal's seven provinces and a ten-digit `98/97` phone guard before an order ever dispatches, with Khalti, instant Cash on Delivery, and clean cancellation recovery.

`[OPERATOR: Alt+Tab back to Browser Tab 2 → Open Bag → Checkout (/s/brewmellow/checkout). Type invalid phone "98412345" and trigger the client validation message]`

Let's prove that live on `/s/brewmellow/checkout`. If a buyer mistypes an eight-digit number like `98412345`, our client-side `98/97` check rejects it immediately *before* a broken order ever hits the server or wastes a courier trip.

`[OPERATOR: Correct phone to "9841234567", select "Bagmati Province", city "Kathmandu", select "Khalti", and click Pay to redirect to Khalti Sandbox Portal]`

Once we enter a valid ten-digit number and select **Bagmati Province**, we can pay with **Khalti**. To be completely transparent: this runs against Khalti's official **Sandbox ePayment v2** test environment, so zero real money moves today—but the full cryptographic initiate-and-verify handshake runs live.

`[OPERATOR: On Khalti Sandbox page, enter test mobile "9800000000", submit, enter OTP "987654", confirm, and wait for redirect to PAID confirmation]`

Our backend never trusts a browser redirect alone. It takes the transaction `pidx`, queries Khalti's server-side lookup endpoint in paisa, and marks the invoice **PAID**—zero Viber screenshots needed.

`[OPERATOR: Return to /s/brewmellow, add Gulmi Reserve 150g again, open Checkout (9841234567 / Bagmati), select "Cash on Delivery", and submit]`

And when a buyer prefers **Cash on Delivery**—which still drives most deliveries across Nepal—one tap commits the order immediately with zero gateway wait."

---

#### Act 2C — Merchant Control & Live Operations Console (`5:00 – 6:15` | 1:15 | **Rohit** | Slide 6 ↔ Tab 3)

`[OPERATOR: Alt+Tab back to Deck — Advance to Slide 6 ("05 / MERCHANT CONTROL: Full command of your store — without hiring a developer.")]`

**ROHIT:**  
"Now look at the merchant side on Slide 6, illustrated here with a sample roastery console: without hiring a developer, owners manage NPR products and discounts, switch between four live themes, print `PAID` or `COD` packing slips with a five-second undo net, and toggle Khalti, COD, shipping rates, and staff roles.

`[OPERATOR: Alt+Tab to Browser Tab 3 — https://shopcraft.me/merchant/brewmellow/orders (pre-authenticated as BrewMellow Owner) and refresh once]`

Switching to our live **BrewMellow Merchant Console**, both orders we just placed sit right at the top. Notice the operational clarity: the Khalti order carries a green **PAID** badge, while the COD order shows the exact rupee amount of **cash to collect**—carried onto our printable packing slip so riders never guess at the door.

`[OPERATOR: Open the newly placed PAID order / packing slip preview, then transition status PAID → PROCESSING so the 5-second Undo Toast appears at the bottom]`

As we advance the Khalti order from `PAID` to `PROCESSING`, our state machine validates the transition and pops a **five-second undo toast** at the bottom—protecting busy owners from accidental taps, backed by live `/api/health/` checks. Now **Aditya** will prove multi-tenant isolation on a second live brand before covering our market and rollout."

---

#### Act 2D — Multi-Tenant Boundary Proof (`6:15 – 6:45` | 0:30 | **Aditya** | Tab 4)

`[OPERATOR: Switch browser to Tab 4 — https://shopcraft.me/s/pahadi-honey]`

**ADITYA:**  
"Look at the URL: we just switched from `/s/brewmellow` to `/s/pahadi-honey`—a separate brand running on the exact same ShopCraft deployment.

`[OPERATOR: Point out the Pahadi Honey brand header, clean empty catalog box, and "Bag (0)" counter]`

Separate brand header, separate store-scoped routes, clean empty-catalog state, and notice the top counter: **Bag (0)**. Zero cart bleed from BrewMellow. On the server, our 11-table database isolation rejects cross-store probes with **HTTP 404 Not Found**.

Now let's step back to the market and business case."

---

### Act 3 — Market, Why We Win, Business Model & Quality Proof (`6:45 – 10:00` | 3:15 | **Aditya** + **Kushan** | Slides 7–10)

#### Act 3A — Market Opportunity & Competitive Edge (`6:45 – 8:30` | 1:45 | **Aditya** | Slides 7–8)

`[OPERATOR: Alt+Tab back to Presentation Deck — Slide 7 ("06 / MARKET OPPORTUNITY")]`

**ADITYA:**  
"So, why is this a real business opportunity in Nepal?

Nepal's National Economic Census recorded **923,356 active establishments** nationwide. Within that base, our team estimates **50,000+ urban D2C and social-commerce sellers** are already selling daily across Instagram, Facebook, and TikTok. Capturing even **1,000 independent Nepali craft brands** in Year 1 to 2 builds a clear wedge—and today, zero dominant Nepal-native D2C storefront leader exists.

`[OPERATOR: Advance to Slide 8 ("07 / WHY WE WIN: Instagram is free. Shopify is foreign. We are neither.")]`

**Why do we win?** Instagram is free, but collapses past ten orders a day on landmark addresses and chat screenshots. Shopify scales globally, but bills in US dollars with zero native Khalti or localized seven-province checkout. ShopCraft combines SaaS structure with Nepal-native rails from day one.

For our business model, pricing roadmap, and honest engineering verification, I'll bring up **Kushan**."

---

#### Act 3B — Business Model, Pricing Tiers & Quality Verification (`8:30 – 10:00` | 1:30 | **Kushan** | Slides 9–10)

`[OPERATOR HANDOFF: Kushan steps forward from the laptop to speak; Rohit steps to the laptop and taps once to Advance to Slide 9 ("08 / BUSINESS MODEL & PRICING")]`

**KUSHAN:**  
"Thanks, Aditya. Looking at Slide 9: we remove every adoption hurdle with **`Rs. 0` per month in beta**, zero card required. Long-term revenue comes from predictable merchant SaaS subscriptions in rupees—never forced buyer checkout fees.

`[OPERATOR (ROHIT): Tap once to Advance to Slide 10 ("08B / PRICING TIERS: Starter / Growth / Pro")]`

On Slide 10, to be completely transparent: **Starter (`Rs. 0–499/mo`)**, **Growth (`Rs. 1,499/mo`)**, and **Pro (`Rs. 3,499/mo`)** are our **proposed post-beta tiers**. Brands start free with their link and COD, then scale into live eSewa and Khalti settlement, staff seats, courier labels, and `.com.np` domains.

Behind that business model sits verified engineering honesty: our baseline runs green in **GitHub Actions CI** with **422 automated checks passing**—**259 backend tests** against real PostgreSQL with row-level isolation enforced, plus **163 out of 163 frontend tests**. In **Issues #51 and #67**, we fixed and verified live Khalti cancel recovery (`f2b4096`), and anyone can boot a zero-secret SQLite COD demo in five steps via `setup-guide.md`. Honestly stated: Khalti stays in **Sandbox v2** today with zero real fiat, and our physical iPhone Safari keyboard check remains tracked in **Issue #52**.

With that verified foundation in place, Aditya will close with our rollout, team ownership, and live QR."

---

### Act 4 — Go-To-Market, Founding Team & Live QR Close (`10:00 – 12:00` | 2:00 | **Aditya** | Slides 11–13)

`[OPERATOR HANDOFF: Kushan returns to the laptop and advances to Slide 11 ("09 / GO-TO-MARKET: How we onboard our first 500 Nepali brands.")]`

**ADITYA:**  
"Our 90-day rollout targets our first 500 Nepali brands in three focused steps: direct grassroots onboarding across Kathmandu Valley craft, coffee, and streetwear in Days 1 to 30 at zero cost; live Khalti, eSewa, and SMS/WhatsApp alerts in Days 31 to 60; and direct courier labels plus `.com.np` and `.com` domains in Days 61 to 90.

`[OPERATOR: Advance to Slide 12 ("10 / FOUNDING TEAM & CONTRIBUTIONS")]`

Everything you just saw was built and owned across all four builders on Team 2:
- **Aanchal Chand Thakuri**, our Product & Mobile UX Lead, designed our mobile-first storefronts, four switchable themes, and seven-province checkout.
- **Rohit Chhantyal**, Merchant Ops & Resilience Lead, engineered the fulfillment console, order flow, five-second undo, and uptime checks.
- **Kushan Sunuwar**, Quality & Merchant Readiness Lead, drove payment-cancel recovery QA, edge-case testing, runbooks, and operated today's live demo.
- And I'm **Aditya Kumar Gupta**—I built the multi-tenant engine, data isolation, Khalti pipeline, and live cloud deploy.

`[OPERATOR: Advance to Slide 13 ("11 / LIVE TODAY: Every Nepali craft brand deserves its own store link." + QR Code)]`

Every Nepali craft brand deserves its own store link—without losing orders in DMs or paying foreign software bills. **ShopCraft** is live today at `shopcraft.me`, with our full code and documentation linked right on GitHub.

Scan the QR code on screen to try `shopcraft.me` on your phone right now. Thank you—we're ready for your questions."

---

## 5. Kushan's Operator Cheat Sheet & Pre-Flight Checklist

### A. 5-Minute Pre-Flight (Before Stepping Up)
1. **Warm up production servers** so Heroku & Neon have zero cold-start lag:
   - Open `https://shopcraft.me` (confirm hero loads cleanly).
   - Load `/s/brewmellow` and hit `/api/health/` to confirm `{"status": "ok"}`.
2. **Set browser zoom to `115%` or `125%`** (1080p projector readability—audiences must see NPR prices, `PAID` badges, and the 5s undo toast from the back row).
3. **Clear carts & pre-open 4 browser tabs in exact left-to-right order:**
   - **Tab 1:** `https://shopcraft.me` (Platform landing page)
   - **Tab 2:** `https://shopcraft.me/s/brewmellow` (**Empty cart** — verify `Bag (0)`)
   - **Tab 3:** `https://shopcraft.me/merchant/brewmellow/orders` (**Already signed in** as BrewMellow Owner)
   - **Tab 4:** `https://shopcraft.me/s/pahadi-honey` (**Empty cart** — verify `Bag (0)`)
4. **Keep a tiny copy-paste note off-screen** (or in clipboard history `Win + V`):
   - Invalid phone test: `98412345`
   - Valid buyer phone: `9841234567`
   - Khalti Sandbox phone: `9800000000`
   - Khalti Sandbox OTP: `987654`
   - Khalti Sandbox MPIN (if prompted): `1111`
5. **Local Tier-2 Backup Ready:** Have `backend` (`python manage.py runserver`) and `frontend` (`npm run dev`) ready in minimized terminals just in case venue Wi-Fi drops.

### B. Invisible Verbal Cue Map (Synced to Finalized 13-Slide Deck + Side-by-Side Demo)

| Speaker | When You Hear This Phrase… | Operator's Exact Action (`Kushan`, or `Rohit` during Slides 9–10) |
|---|---|---|
| **Aditya** | *"Think about what happens today…"* | Advance Slide 1 → **Slide 2** (`01 / THE PROBLEM`) |
| **Aditya** | *"ShopCraft fixes that in three steps…"* | Advance Slide 2 → **Slide 3** (`02 / THE SOLUTION`) |
| **Aditya** | *"Look at how flexible one engine is…"* | Advance Slide 3 → **Slide 4** (`03 / PRODUCT IN ACTION` — 4 brands) |
| **Aditya** | *"Now let's switch directly to shopcraft.me…"* | Alt+Tab from Deck → Browser Tab 1 (`shopcraft.me`) for 3s → click Tab 2 (`/s/brewmellow`) |
| **Aditya** | *"Watch as we add Gulmi Reserve…"* | Select `150g`, click **Add to bag**, press `F5` reload once |
| **Aditya** | *"…hand over to Rohit to walk through buyer checkout…"* | Alt+Tab back to Deck → **Slide 5** (`04 / BUYER CHECKOUT`) |
| **Rohit** | *"Let's prove that live on /s/brewmellow/checkout…"* | Alt+Tab to Browser Tab 2 → Open Bag → Checkout → type `98412345` → trigger validation error |
| **Rohit** | *"Once we enter a valid ten-digit number…"* | Change phone to `9841234567`, select `Bagmati Province`, `Kathmandu`, select **Khalti**, click **Pay** |
| **Rohit** | *"Our backend never trusts a browser redirect alone…"* | Enter `9800000000` → OTP `987654` → Confirm on Khalti portal → wait for `PAID` invoice |
| **Rohit** | *"And when a buyer prefers Cash on Delivery…"* | Click back to `/s/brewmellow`, add *Gulmi Reserve* `150g`, Checkout (`9841234567` / `Bagmati`), select **Cash on Delivery**, Submit |
| **Rohit** | *"Now look at the merchant side on Slide 6…"* | Alt+Tab back to Deck → **Slide 6** (`05 / MERCHANT CONTROL`) |
| **Rohit** | *"Switching to our live BrewMellow Merchant Console…"* | Alt+Tab to Browser Tab 3 (`/merchant/brewmellow/orders`), refresh once |
| **Rohit** | *"As we advance the Khalti order…"* | Open `PAID` order / packing slip, then transition `PAID → PROCESSING` to trigger the **5-second Undo Toast** |
| **Rohit** | *"Now Aditya will prove multi-tenant isolation…"* | Switch to Browser Tab 4 (`/s/pahadi-honey`) |
| **Aditya** | *"Now let's step back to the market…"* | Alt+Tab back to Deck → **Slide 7** (`06 / MARKET OPPORTUNITY`) |
| **Aditya** | *"Why do we win?"* | Advance Slide 7 → **Slide 8** (`07 / WHY WE WIN`) |
| **Aditya** | *"…I'll bring up Kushan."* | **Kushan stands up**; **Rohit steps to laptop** and taps once → **Slide 9** (`08 / BUSINESS MODEL`) |
| **Kushan** | *"On Slide 10, to be completely transparent…"* | **Rohit** taps once → **Slide 10** (`08B / PRICING TIERS`) |
| **Kushan** | *"With that verified foundation in place…"* | **Kushan returns to laptop** and advances Slide 10 → **Slide 11** (`09 / GO-TO-MARKET`) |
| **Aditya** | *"Everything you just saw was built and owned…"* | Advance Slide 11 → **Slide 12** (`10 / FOUNDING TEAM & CONTRIBUTIONS`) |
| **Aditya** | *"Every Nepali craft brand deserves its own store link…"* | Advance Slide 12 → **Slide 13** (`11 / LIVE TODAY` + QR Code) |

---

## 6. 3-Tier Fallback Plan (Course Template Required)

If the live demo fails at any point, we execute the following seamless fallback ladder without breaking pitch momentum:

1. **Tier 1 — Khalti Public Sandbox Slow or Down (`> 5 seconds` hang):**
   - **Signal:** Kushan gives a subtle headshake/nod.
   - **Action:** Rohit says smoothly: *"Because Khalti is running on public sandbox servers right now, let's jump straight to our offline-ready Cash on Delivery flow and inspect our pre-verified Khalti order `#BR-2026-0005` already cleared in the merchant queue."*
   - Skip the Khalti redirect, place the instant **COD** order, and show `#BR-2026-0005` (`PAID`) in `/merchant/brewmellow/orders`.
2. **Tier 2 — Venue Wi-Fi or Production Host Drops:**
   - **Action:** Kushan switches browser to `http://localhost:3000/s/brewmellow` (pre-booted SQLite + Next.js local environment via `seed_brewmellow` + `console.EmailBackend` printing OTP in terminal stdout) and completes the exact same 5-step flow using the offline COD rail.
3. **Tier 3 — Total Laptop / Network Failure:**
   - **Action:** Open the Tier-3 Backup Drawer in [`slides.html`](slides.html) (`B` key) or display the verified Week 12 & Week 14 production screenshots:
     - [`w12-01` BrewMellow Cart Persistence](../week-12/evidence/screenshots/w12-01-brewmellow-template-cart-persistence.png)
     - [`w12-03` Pahadi Honey Bag Isolation](../week-12/evidence/screenshots/w12-03-pahadi-honey-template-bag-isolation.png)
     - [`w12-04` 390px Mobile Validation](../week-12/evidence/screenshots/w12-04-mobile-390-checkout-validation.png)
     - [`w12-08` Khalti Sandbox Paid Invoice (`#BR-2026-0005`)](../week-12/evidence/screenshots/w12-08-khalti-sandbox-order-br-2026-0005-paid.png)
     - [`w12-09` Merchant Fulfillment Queue](../week-12/evidence/screenshots/w12-09-merchant-orders-queue-khalti-verified.png)
     - [`w12-11` Khalti Cancel Recovery (`f2b4096`)](../week-12/evidence/screenshots/w12-11-live-khalti-cancel-recovered.png)
     - [`w14-01`–`w14-04` Week 14 Timed Rehearsal (`#BR-2026-0009` COD)](evidence/screenshots/w14-02-rehearsal-cod-order-br-2026-0009.png)

---

## 7. Finalized 13-Slide Visual Deck Reference

| Slide | Eyebrow / Title | Visual / Key Content | Speaker |
|---|---|---|---|
| **1** | **Cover** *(Dark `#0C1713`)* | *"Your shop, online, before your chiya cools."* + 4 showcase brands + `shopcraft.me` | Aditya |
| **2** | `01 / THE PROBLEM` | *"Every sale shouldn't take ten DMs."* + IG/FB/Viber chat cards + `10 MESSAGES → 1 ORDER` | Aditya |
| **3** | `02 / THE SOLUTION` | *"From Instagram page to live store in three steps."* + [`slide-03-homepage-1280x800.png`](pitch-assets/slide-03-homepage-1280x800.png) | Aditya |
| **4** | `03 / PRODUCT IN ACTION` *(Dark `#0C1713`)* | *"One engine. Four Nepali industries."* — Kora, Jadibuti, Chauk, Bhir ([`pitch-assets/`](pitch-assets/)) ↔ **Live Tabs 1 & 2** (`/s/brewmellow` bag persistence) | Aditya |
| **5** | `04 / BUYER CHECKOUT` | *"Built for Khalti, cash, and seven provinces."* + [`slide-05-mobile-checkout-390x844.png`](pitch-assets/slide-05-mobile-checkout-390x844.png) ↔ **Live Tab 2** (`98/97` validation, Khalti Sandbox v2, COD) | Rohit |
| **6** | `05 / MERCHANT CONTROL` | *"Full command of your store — without hiring a developer."* + [`slide-06-merchant-console-1280x800.png`](pitch-assets/slide-06-merchant-console-1280x800.png) ↔ **Live Tab 3** (`/merchant/brewmellow/orders` + 5s undo) | Rohit |
| *(Live)* | *Multi-Tenant Proof (`0:30`)* | **Live Tab 4** (`/s/pahadi-honey` `Bag (0)` isolation + 11-table `FORCE RLS`) | Aditya |
| **7** | `06 / MARKET OPPORTUNITY` | `923,356` (NSO 2018) · `50,000+` estimated urban D2C/social sellers · `1,000` Year 1–2 target | Aditya |
| **8** | `07 / WHY WE WIN` | *"Instagram is free. Shopify is foreign. We are neither."* (4-column comparison table) | Aditya |
| **9** | `08 / BUSINESS MODEL` | `Rs. 0 / month in Beta` — Zero card required, predictable SaaS revenue, zero buyer fees *(Rohit taps)* | Kushan |
| **10** | `08B / PRICING TIERS` | Proposed post-beta tiers: **Starter (`Rs. 0–499`)** · **Growth (`Rs. 1,499`)** · **Pro (`Rs. 3,499`)** + CI/QA & honest state *(Rohit taps)* | Kushan |
| **11** | `09 / GO-TO-MARKET` | 90-day rollout (`Days 1–30` Creators → `Days 31–60` Wallets/Alerts → `Days 61–90` Courier/Domains) | Aditya |
| **12** | `10 / FOUNDING TEAM` | `AG` · `AT` · `RC` · `KS` (credits all 4 team members including Aanchal) | Aditya |
| **13** | `11 / LIVE TODAY` *(Dark `#0C1713`)* | *"Every Nepali craft brand deserves its own store link."* + GitHub URL + [`slide-12-shopcraft-qr.png`](pitch-assets/slide-12-shopcraft-qr.png) | Aditya |

---

## 8. Evidence to Show (Course Template Links)

- **Repository (`main` at `848451d` / Verified Code `0a9fc9c`):** [`team_2_capstone_design`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design)
- **Project Starting Point (`README.md`):** [`README.md`](../../README.md)
- **Week 15 Final Readiness Package:** [`final-readiness-report.md`](../week-15/final-readiness-report.md) · [`final-readiness-checklist.md`](../week-15/final-readiness-checklist.md) · [`bug-status.md`](../week-15/bug-status.md) · [`contribution-receipt-audit.md`](../week-15/contribution-receipt-audit.md) · [`sprint-quality-quick-checks.md`](../week-15/sprint-quality-quick-checks.md)
- **Final Handoff & Frozen Feature List:** [`docs/week-13/final-handoff.md`](../week-13/final-handoff.md)
- **Setup Guide (Clean-Clone Runbook):** [`docs/week-13/setup-guide.md`](../week-13/setup-guide.md) · [`w13-clean-clone-trial.txt`](../week-13/evidence/w13-clean-clone-trial.txt)
- **Architecture Sketch & Ownership Map:** [`docs/week-13/architecture-sketch.md`](../week-13/architecture-sketch.md) · [`Area Map`](../week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map) · [`Week 14 Dependency Audit`](ai-use-and-code-ownership-audit.md)
- **Week 14 Rehearsal & Verification Logs:** [`weekly-report.md`](weekly-report.md) · [`w14-verification-checks.json`](evidence/w14-verification-checks.json) · [CI Run #119 (`46838380141`)](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46838380141)
- **Key Issues, PRs & Commits:**
  - Khalti cancel recovery & independent QA: [`Issue #51`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/51), [`Issue #67`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/67), [`f2b4096`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/f2b4096)
  - Physical iOS hardware keyboard boundary: [`Issue #52`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/52)
  - Packing slip & backend/resilience integration: `PR #65`, `PR #66`
  - Week 13–14 trackers: [`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91) · [`Issue #92`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/92)

---

## 9. Top 6 Investor & Professor Q&A Cheat Sheet

| Likely Question | Who Answers | Crisp 1–2 Sentence Answer |
|---|---|---|
| **1. "Why won't small Nepali shops just stay on Instagram DMs?"** | **Aditya** *(or Rohit)* | DMs work up to ~5 orders a day, then collapse on wrong landmark addresses, repeated price replies, and lost Viber screenshots. ShopCraft replaces ten back-and-forth messages with one structured link and a printable packing slip. |
| **2. "How do you compete with Shopify or Daraz?"** | **Aditya** | Daraz is a crowded marketplace that owns the customer relationship and takes commissions; Shopify bills in USD (`$29+/mo`) without native Khalti, 7-province validation, or 98/97 COD ergonomics. ShopCraft gives independent craft brands their own direct storefront built natively for Nepal. |
| **3. "How do you guarantee Store A cannot read Store B's customer or order data?"** | **Aditya** *(or Rohit)* | We enforce PostgreSQL `FORCE ROW LEVEL SECURITY` across 11 tenant-owned tables using a restricted DB role (`shopcraft_app`), not just Django view filters. Automated tests (`test_isolation.py`) prove cross-store API probes return `HTTP 404` under `NOSUPERUSER NOBYPASSRLS`. |
| **4. "What happens if a customer cancels Khalti mid-checkout or refreshes twice?"** | **Kushan** | Our return handler deduplicates verification calls, verifies `pidx` server-side via Khalti's `epayment/lookup/` endpoint in paisa, and cleanly recovers from mid-flow cancellations (`f2b4096`, verified live after fixing `#51/#67`) without corrupting order state. |
| **5. "Is real money moving right now, and are the pricing tiers live?"** | **Kushan** *(or Aditya)* | No real money moves today—Khalti runs transparently in Sandbox v2 (`9800000000`), and ShopCraft is free (`Rs. 0/mo`) during beta. Starter/Growth/Pro NPR tiers and eSewa/courier labels are our proposed post-beta rollout. |
| **6. "Can a new developer or judge actually run this locally without your secrets?"** | **Kushan** | Yes—follow Steps 1–5 of `setup-guide.md` using the tracked `.env.example` files. It boots locally on Python `3.13` + Node `22+` with zero external secrets using SQLite (`seed_brewmellow`) and works end-to-end with offline COD. |

---

## 10. Timing Check (Rehearsal Log)

- **Target Time:** `12:00` *(Acceptable Range: `8:00 – 15:00`)*
- **Hard Stop Buffer:** Keep side-by-side live demo (`Acts 2A–2D`) under `5:15` so total runtime never crosses `14:00`.

| Rehearsal # | Date | Actual Measured Scope / Total | Aditya | Rohit | Kushan | Aanchal *(Non-Speaking)* | Notes / Trims Needed |
|---|---|---|---|---|---|---|---|
| **Rehearsal 1 (Partial Live Browser Timed Check)** | `2026-12-07` | **Live Steps 1, 2, 3, & 5 took `72.9s` (`~1:13`)** (`683ms` reload, `2.74s` COD `#BR-2026-0009`, `716ms` `/s/pahadi-honey` `Bag (0)`) | Coordinated | Pending console tap | Pending operator run | Partial scope checked | **Verified on [`https://shopcraft.me`](https://shopcraft.me):** `0` console errors; caught minor keyboard focus sticky-bar overlap on `#checkout-province` + confirmed empty catalog text on `/s/pahadi-honey` ([`w14-01`](evidence/screenshots/w14-01-rehearsal-brewmellow-bag-reload.png)–[`w14-04`](evidence/screenshots/w14-04-checkout-keyboard-focus-audit.png)). |
| **Rehearsal 2 (Full 3-Speaker Timed Dress Run)** | *Target Before Week 16 Gate* | *Pending live run with 3 active speakers (Aditya, Rohit, Kushan) + Finalized 13-Slide PDF/PPT + Merchant Console* | TBD | TBD | TBD | `0:00` *(Credited on Slide 12)* | Validate 12:00 total runtime, side-by-side Slide ↔ Browser switching, + Tier-1/Tier-2 fallback drill without coaching. |
