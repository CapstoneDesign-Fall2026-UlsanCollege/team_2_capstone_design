# Final Presentation & Demo Script — ShopCraft (Team 2)

**Course:** Capstone Design — Fall 2026 (Ulsan College)  
**Team:** Team 2 — **ShopCraft**  
**Week:** 14–16 (Final Demo Lock → Final Presentation & Handoff)  
**Target Duration:** `12:00` *(Allowed Window: `8:00 – 15:00`)*  
**Audience Balance:** `80%` Seed-Stage Investor Pitch / `20%` Capstone Engineering & Contribution Evidence  
**Live Production URL:** [`https://shopcraft.me`](https://shopcraft.me)  
**Repository:** [`team_2_capstone_design`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design)  
**Verified Baseline:** [`0a9fc9c`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/0a9fc9c) ([CI Run #119](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46838380141) · Frozen Scope Baseline: [`w11-mvp-freeze-2026-11-18`](../week-11/mvp-freeze-record.md))  
**Roadmap & Fallback Reference:** [`docs/week-09/final-demo-roadmap.md#5-sprint-3-qa-checkpoints-updated-without-changing-promised-scope`](../week-09/final-demo-roadmap.md#5-sprint-3-qa-checkpoints-updated-without-changing-promised-scope) · **Rehearsal Evidence:** [`weekly-report.md`](weekly-report.md)

---

## 1. Opening Summary (Course Template)

- **Project name:** **ShopCraft** — Multi-Tenant E-Commerce SaaS Platform for Nepal's Craft Economy
- **Target users:**
  - **Merchants:** Independent Nepali craft producers (specialty coffee roasters like *BrewMellow*, wild cliff honey harvesters like *Pahadi Honey*, handloom weavers) currently trapped managing orders in Instagram/Viber DMs and spreadsheets.
  - **Buyers:** Mobile-first Nepali shoppers who pay via local digital wallets (Khalti) or Cash on Delivery (COD) using 7-province Nepali addresses and 10-digit `98/97` mobile numbers.
- **Problem solved:** Eliminates the "DM order chaos" (repeated NPR price queries, vague landmark addresses, hunting Viber payment screenshots) without forcing small Nepali makers onto USD-priced global platforms like Shopify that lack native Khalti, COD workflows, and localized provincial checkout.
- **Final project state:** Live multi-tenant SaaS engine on [`https://shopcraft.me`](https://shopcraft.me) (Next.js `16.3.5` on Vercel + Django `6.1.1`/DRF on Heroku + Neon PostgreSQL `16`), powering two isolated live brands (`/s/brewmellow` and `/s/pahadi-honey`), dual-rail checkout (**Khalti Sandbox v2** + **COD**), a Polaris-style merchant fulfillment console (`/merchant/brewmellow/orders`), 11-table PostgreSQL `FORCE ROW LEVEL SECURITY`, and **422 automated CI tests passing** (`259` Django backend + `163/163` Vitest frontend, `0` TypeScript errors, `SURFACE_ISOLATION_OK`).

---

## 2. Speaking Roles & Time Allocation

| Student | GitHub Login | Stage Role | Timestamp Segments | Speaking Time | Share |
|---|---|---|---|---|---|
| **Aditya Kumar Gupta** | `@notyouradhee` | **Lead Founder & Front Anchor** | `0:00–2:15`, `3:15–5:30`, `6:30–9:30`, `10:30–12:00` | **~9:00** | **75.0%** |
| **Aanchal Chand Thakuri** | `@jaasly07` | **Buyer & Mobile UX Lead** | `2:15–3:15` *(Live Demo Part 1)* | **~1:00** | **8.3%** |
| **Rohit Chhantyal** | `@Rohit-coder201` | **Operations & Resilience Lead** | `5:30–6:30` *(Live Demo Part 3 + taps Slide 7 for Kushan at `9:30`)* | **~1:00** | **8.3%** |
| **Kushan Sunuwar** | `@Kushan2191` | **Main Laptop Operator + QA Lead** | Drives laptop `0:00–9:30` & `10:30–12:00` · Speaks `9:30–10:30` | **~1:00** *(+ 11m ops)* | **8.3%** |

---

## 3. Locked 5-Step Live Demo Path

Strictly aligned with the frozen scope in [`docs/week-13/final-handoff.md`](../week-13/final-handoff.md) *(post-freeze UI/security hardening PRs `#68`, `#82`, `#69`–`#86` remain cleanly separated and are not promoted as new required demo gates)*:

1. **Storefront Discovery (`/s/brewmellow`):** Add *Gulmi Reserve* (`150g`, `Rs. 450`) and verify the bag persists across page reload.
2. **Localized Validation & Khalti Sandbox v2 (`/s/brewmellow/checkout`):** Enter invalid mobile `98412345` to prove pre-POST client rejection (`^(98|97)\d{8}$`), correct to `9841234567` with **Bagmati Province / Kathmandu**, then complete **Khalti Sandbox ePayment v2** (`9800000000` / OTP `987654`, zero real fiat) → land on verified `PAID` invoice.
3. **Instant COD Fallback (`/s/brewmellow/checkout`):** Place a fast second order via **Cash on Delivery (COD)** showing zero external gateway latency and Nepal market fit.
4. **Merchant Operations Console (`/merchant/brewmellow/orders`):** Inspect both the `PAID` Khalti order and the `COD` ("cash to collect") order + printable packing slip (`PR #65`), advance status (`PAID → PROCESSING`), and trigger the **5-second undo toast**.
5. **Cross-Tenant Boundary Proof (`/s/pahadi-honey`):** Switch to our second live tenant to show `0`-item cart isolation and completely independent catalog/theme, backed by backend `test_isolation.py` (`HTTP 404` cross-store guard) and 11-table PostgreSQL `FORCE RLS`.

---

## 4. Full Word-for-Word 12-Minute Timed Script

> **Delivery Rule:** Speak to the audience, never to the laptop screen. Kushan drives all clicks silently based on the `[OPERATOR: ...]` verbal cues. Aim for natural, conversational startup-founder pacing (~135–145 words per minute).

---

### Act 1 & 2 — Cold Open, DM Chaos & The Post-Midterm Pivot (`0:00 – 2:15` | 2:15 | **Aditya**)

`[OPERATOR: Show Slide 1 — ShopCraft Title: "Shopify Built Natively for Nepal's Craft Economy"]`

**ADITYA:**  
"Good afternoon everyone. Imagine you run a specialty coffee roastery in Patan, or you harvest wild cliff honey in the hills of Nepal, and your product is finally blowing up on Instagram and TikTok. You wake up to forty messages.

`[OPERATOR: Advance to Slide 2 — The Instagram / Viber DM Trap]`

Every single sale looks like this: *'Price please? Is 500 grams available?'* *'Location: near Boudha gate, just call when outside.'* And then twenty minutes later: *'I sent the payment screenshot on Viber—please confirm.'* 

That is the reality for thousands of independent craft producers across Nepal today. They are trapped between two bad options. Either they drown in chaotic DMs, spreadsheets, and lost QR screenshots—or they try global tools like Shopify, which charge twenty-nine US dollars a month, don't support Nepal's seven-province addressing, and have zero native integration with Khalti or local Cash on Delivery workflows.

`[OPERATOR: Advance to Slide 3 — The Pivot: BrewMellow → ShopCraft]`

We are Team 2, and we built **ShopCraft**—a multi-tenant e-commerce SaaS engine built natively for Nepal's craft economy.

Here is the honest story of how we got here. At Midterm, we built a single coffee storefront called **BrewMellow** cleanly against our vertical-slice rubric—and class feedback challenged us directly: *'Building one website for one coffee shop isn't a scalable platform.'* So instead of stopping, we pivoted our entire architecture after Midterm. We kept **BrewMellow** as our flagship pilot tenant, and rebuilt the core into **ShopCraft**: one multi-tenant platform where any Nepali craft brand gets its own isolated storefront, localized Nepal checkout, and merchant operations console in minutes.

Don't take my word for it—let's walk through the live production app at `shopcraft.me`. I'll hand over the buyer experience to **Aanchal**, who engineered our mobile checkout and accessibility."

---

### Act 3A — Live Demo Part 1: Buyer Experience & Nepal Checkout (`2:15 – 3:15` | 1:00 | **Aanchal**)

`[OPERATOR: Switch browser to Tab 1 — https://shopcraft.me (quick 3-second glance at hero), then click into Tab 2 — https://shopcraft.me/s/brewmellow]`

**AANCHAL:**  
"Thanks, Aditya. We are live right now on `shopcraft.me/s/brewmellow`—our flagship Himalayan coffee brand. Over eighty percent of Nepali social commerce happens on phones, so I audited and built this buyer flow for small 360-to-390-pixel mobile screens with WCAG AA contrast and touch-friendly targets.

`[OPERATOR: Click "Gulmi Reserve", select 150g (Rs. 450), click "Add to Bag", then reload the page once to show the persistent bag badge]`

Watch as we add **Gulmi Reserve**, 150 grams at 450 rupees, to our bag—and even after a full page reload, the bag state persists cleanly.

`[OPERATOR: Open Bag → Proceed to Checkout (/s/brewmellow/checkout). Type invalid phone "98412345" and trigger validation error]`

When the buyer moves to checkout, notice there's no multi-page friction or vague landmark box. It is a single-screen localized Nepal form covering all seven provinces. Watch what happens if a shopper mistypes an eight-digit phone number like `98412345`: our client-side `98/97` validation catches it immediately *before* a broken order ever hits the server or wastes a courier's trip.

`[OPERATOR: Fix phone number to "9841234567", select "Bagmati Province", city "Kathmandu"]`

Once we enter a valid ten-digit mobile number and select Bagmati Province, the buyer is ready to pay—and Aditya will take us through our dual-rail payment engine."

---

### Act 3B — Live Demo Part 2: Dual-Rail Payments — Khalti v2 & COD (`3:15 – 5:30` | 2:15 | **Aditya**)

**ADITYA:**  
"Now watch what happens at the payment step—because in Nepal, getting checkout right means supporting *both* instant digital wallets and real-world Cash on Delivery.

`[OPERATOR: Select "Khalti Digital Wallet" and click Submit to redirect to Khalti Sandbox Portal]`

First, let's pay with **Khalti**. To be completely transparent: this is connected to Khalti's official Sandbox ePayment v2 environment, so no real money moves today—but the exact cryptographic initiate-and-verify handshake runs live against Khalti's servers.

`[OPERATOR: On Khalti Sandbox page, enter test mobile "9800000000", submit, enter OTP "987654", and confirm payment]`

Notice the crucial engineering detail behind the scenes: the frontend never trusts a browser redirect URL to mark an order paid. When Khalti sends us back to ShopCraft, our Django backend takes the transaction `pidx`, calls Khalti's `epayment/lookup/` endpoint server-side, verifies the exact total in paisa, and idempotently commits the invoice.

`[OPERATOR: Wait for redirect to ShopCraft order confirmation invoice showing status PAID]`

And just like that—without a single Viber screenshot—the buyer lands on a verified `PAID` invoice, and the merchant already knows the money cleared.

`[OPERATOR: Click back to /s/brewmellow, quickly add Gulmi Reserve 150g again, go to Checkout, fill valid Bagmati / 9841234567, select "Cash on Delivery (COD)", and submit]`

Now, what if a buyer in Pokhara or Kathmandu prefers Cash on Delivery, or their wallet app is down? With one tap on **Cash on Delivery**, the order commits immediately with zero external gateway latency. For Nepal's market, COD isn't a nice-to-have—it is the majority of transactions. And architecturally, it gives every store on ShopCraft an unbreakable offline-ready payment rail.

Once that order lands, the merchant needs to pack and ship it without making costly mistakes. **Rohit** will show you how our fulfillment console handles that live."

---

### Act 3C — Live Demo Part 3: Merchant Ops & Resilience (`5:30 – 6:30` | 1:00 | **Rohit**)

`[OPERATOR: Switch browser to Tab 3 — https://shopcraft.me/merchant/brewmellow/orders (pre-authenticated as BrewMellow Owner) and refresh if needed so both new orders appear at the top]`

**ROHIT:**  
"Thank you, Aditya. I'm now looking at the **BrewMellow Merchant Console**—inspired by Shopify Polaris, designed so a busy roaster can process an entire morning's orders in seconds.

`[OPERATOR: Open the newly placed Khalti PAID order and briefly point/scroll to the COD order badge and printable packing slip preview]`

Right at the top of the queue, both orders we just placed are waiting. Notice the crystal-clear payment separation: the Khalti order carries a green **PAID** badge, while the COD order clearly flags the exact rupee amount of **cash to collect**—including right on the printable packing slip, so a courier never hands over a paid package twice or forgets to collect cash.

`[OPERATOR: Click status transition on the order from PAID → PROCESSING so the 5-second Undo Toast appears at the bottom]`

When the merchant starts packing and moves the order from `PAID` to `PROCESSING`, our state machine enforces valid lifecycle transitions—and notice that **five-second undo toast** at the bottom. One accidental tap during a rush doesn't trigger a false customer update. Behind the scenes, our `/api/health/` probe and PostgreSQL CI checks keep this operations queue resilient—and Aditya will now prove what happens when a second brand joins the exact same platform."

---

### Act 3D — Live Demo Part 4: Multi-Tenant Proof (`6:30 – 7:15` | 0:45 | **Aditya**)

`[OPERATOR: Switch browser to Tab 4 — https://shopcraft.me/s/pahadi-honey]`

**ADITYA:**  
"Look closely at the URL: we just switched from `/s/brewmellow` to `/s/pahadi-honey`—a wild cliff honey brand running on the exact same ShopCraft deployment.

`[OPERATOR: Point out the Pahadi Honey branding/catalog and the "0" item cart counter]`

Different brand identity, different theme tokens (`pahadi-honey` displays its distinct header, catalog state, and store-scoped links cleanly)—and notice the shopping bag at the top: **zero items**. Zero cart bleed from BrewMellow. And on the backend, if BrewMellow's owner ever tries to query Pahadi Honey's orders or API routes, our server doesn't even leak a 'Forbidden' hint—it returns **HTTP 404 Not Found**, enforced down at the PostgreSQL database engine level.

That is the live loop: buyer discovery, localized validation, Khalti plus COD, merchant fulfillment, and true multi-tenant isolation."

---

### Act 4 & 5 — Market Edge, Business Model, Roadmap & Engineering Moat (`7:15 – 9:30` | 2:15 | **Aditya**)

`[OPERATOR: Switch back to Presentation Slides — Advance to Slide 4 (Market Comparison Matrix)]`

**ADITYA:**  
"So, stepped back as an investor: **why does ShopCraft win this market?**

Today, a Nepali craft seller has three choices. **Instagram or Viber DMs** cost zero rupees, but break the moment you hit ten orders a day. **Global platforms like Shopify** scale well, but cost twenty-nine dollars a month in foreign currency and force Nepali merchants to hack together provinces, phone rules, and local wallets. **ShopCraft** gives them global-grade SaaS discipline built specifically around NPR pricing, seven-province delivery, Khalti, and COD.

`[OPERATOR: Advance to Slide 5 — Business Model & Next 90 Days]`

That connects directly to our business model—and what you see right on `shopcraft.me` today. Right now, we are in **Transparent Beta at Rs. 0 per month**, with no credit card required, so we can onboard our first wave of Nepali craft founders with zero friction. As merchants grow, we monetize on simple local NPR SaaS tiers—Starter, Growth, and Pro—for store management and team seats, while keeping checkout completely free of recurring subscription friction for shoppers.

Over the next ninety days, our roadmap focuses on three high-leverage unlocks: first, onboarding live merchant Khalti keys alongside **eSewa**; second, automated **SMS and WhatsApp order notifications** plus direct **courier shipping labels**; and third, **custom `.com.np` and `.com` domain mapping**.

`[OPERATOR: Advance to Slide 6 — The Engineering Moat (Stack & 11-Table FORCE RLS)]`

And before anyone asks, *'Will this hold up when a hundred merchants sign on?'*—here is our technical moat. We run **Next.js 16** on Vercel, **Django 6.1** with REST Framework on Heroku, and **PostgreSQL 16** on Neon. Instead of relying solely on developer discipline in application code, we enforce **PostgreSQL `FORCE ROW LEVEL SECURITY` across eleven tenant-owned tables**. Even if an endpoint bug ever forgot a filter, the database engine itself blocks cross-tenant reads and writes.

To prove how thoroughly we verified this system—and to be completely upfront about our engineering boundaries—let me bring up **Kushan**, who led our independent QA and clean-clone handoff."

---

### Act 6 — QA Receipts, Honest Scope & Handoff Proof (`9:30 – 10:30` | 1:00 | **Kushan**)

`[OPERATOR HANDOFF: Kushan steps forward from the laptop to speak; Rohit steps to the laptop and taps once to Advance to Slide 7 — QA Proof & Transparent Scope Boundaries]`

**KUSHAN:**  
"Thanks, Aditya. As QA Lead, my job was to verify that this platform works outside the author's laptop and behaves honestly when things go wrong.

First, on automated quality: our `main` branch (`0a9fc9c`) runs green in **GitHub Actions CI Run #119** with **422 automated checks passing**—that is **259 Django backend tests** executed against real PostgreSQL 16 with `NOSUPERUSER` and `NOBYPASSRLS` flags active, **163 out of 163 Vitest unit tests**, **zero TypeScript errors**, and automated surface isolation passing.

Second, during live Week 12 verification on **Issues #51 and #67**, Aditya uncovered and fixed a real production lookup bug (`f2b4096`) where cancelling mid-flow at Khalti returned HTTP `400` instead of `200`, and I confirmed the live cancel-recovery flow directly on `shopcraft.me`. Anyone can also clone this repo with zero secrets and boot a local SQLite demo with offline COD in five steps using our `.env.example` templates and `setup-guide.md`.

Finally, our honest boundaries: Khalti runs strictly in **Sandbox v2** with zero real money; our physical iPhone Safari keyboard check remains open in **Issue #52**; and we intentionally cut shopper subscriptions, live courier GPS, and AI quizzes to guarantee a rock-solid core."

---

### Act 7 & 8 — Founding Team Close & Live Q&A (`10:30 – 12:00` | 1:30 | **Aditya**)

`[OPERATOR HANDOFF: Kushan returns to the laptop and advances to Slide 8 — Founding Team & Verified Ownership]`

**ADITYA:**  
"That discipline—shipping fast while refusing to fake a single boundary—comes down to this four-person team:

- **Aanchal Chand Thakuri** owned our buyer storefront, 390-pixel mobile ergonomics, WCAG AA contrast, and localized seven-province checkout.
- **Rohit Chhantyal** built our order lifecycle state machine, the five-second undo safety net, `/api/health/` monitoring, and CI database checks.
- **Kushan Sunuwar** led independent non-author QA, live Khalti cancellation verification, and our zero-secret clean-clone handoff runbook.
- And I'm **Aditya Kumar Gupta**—I led the post-midterm SaaS pivot, multi-tenant RLS architecture, Khalti Sandbox v2 integration, and production deployment.

`[OPERATOR: Advance to Slide 9 — Live QR Code to https://shopcraft.me & GitHub Repo]`

To close: Nepal's best coffee roasters, honey harvesters, and craft makers shouldn't have to choose between losing orders in Viber DMs or paying foreign software bills built for someone else's country. **ShopCraft** gives them their own online store in minutes—localized for Nepal, isolated at the database layer, and live today.

Scan the QR code on screen to try `shopcraft.me` on your own phone right now. Thank you—we're ready for your questions."

---

## 5. Kushan's Operator Cheat Sheet & Pre-Flight Checklist

### A. 5-Minute Pre-Flight (Before Stepping Up)
1. **Warm up production servers** so Heroku & Neon have zero cold-start lag:
   - Open `https://shopcraft.me` (confirm hero loads cleanly).
   - Hit `https://api.<domain>/api/health/` (or load `/s/brewmellow` once) and confirm instant response.
2. **Set browser zoom to `115%` or `125%`** (1080p projector readability—audiences must see prices, `PAID` badges, and the 5s undo toast from the back row).
3. **Clear carts & pre-open 4 browser tabs in exact left-to-right order:**
   - **Tab 1:** `https://shopcraft.me` (Platform landing page)
   - **Tab 2:** `https://shopcraft.me/s/brewmellow` (**Empty cart** — verify bag shows `0`)
   - **Tab 3:** `https://shopcraft.me/merchant/brewmellow/orders` (**Already signed in** as BrewMellow Owner)
   - **Tab 4:** `https://shopcraft.me/s/pahadi-honey` (**Empty cart** — verify bag shows `0`)
4. **Keep a tiny copy-paste note off-screen** (or in clipboard history `Win + V`):
   - Invalid phone test: `98412345`
   - Valid buyer phone: `9841234567`
   - Khalti Sandbox phone: `9800000000`
   - Khalti Sandbox OTP: `987654`
   - Khalti Sandbox MPIN (if prompted): `1111`
5. **Local Tier-2 Backup Ready:** Have `backend` (`python manage.py runserver`) and `frontend` (`npm run dev`) ready in minimized terminals just in case venue Wi-Fi drops.

### B. Invisible Verbal Cue Map

| Speaker | When You Hear This Phrase… | Kushan's Exact Action |
|---|---|---|
| **Aditya** | *"Every single sale looks like this…"* | Advance Slide 1 → Slide 2 |
| **Aditya** | *"We are Team 2, and we built ShopCraft…"* | Advance Slide 2 → Slide 3 |
| **Aditya** | *"…hand over the buyer experience to Aanchal."* | Alt+Tab to Browser Tab 1 (`shopcraft.me`) for 3s → click Tab 2 (`/s/brewmellow`) |
| **Aanchal** | *"Watch as we add Gulmi Reserve…"* | Select `150g`, click **Add to Bag**, press `F5` reload once |
| **Aanchal** | *"When the buyer moves to checkout…"* | Open Bag → Checkout → type `98412345` → trigger validation error |
| **Aanchal** | *"Once we enter a valid ten-digit mobile number…"* | Change phone to `9841234567`, select `Bagmati Province`, city `Kathmandu` |
| **Aditya** | *"First, let's pay with Khalti."* | Select **Khalti Digital Wallet** → Submit |
| **Aditya** | *"…our Django backend takes the transaction `pidx`…"* | Enter `9800000000` → OTP `987654` → Confirm on Khalti portal |
| **Aditya** | *"Now, what if a buyer in Pokhara or Kathmandu prefers Cash on Delivery…"* | Click back to `/s/brewmellow`, add *Gulmi Reserve* `150g`, Checkout (`9841234567` / `Bagmati`), select **COD**, Submit |
| **Aditya** | *"Rohit will show you how our fulfillment console handles that live."* | Switch to Tab 3 (`/merchant/brewmellow/orders`), refresh once |
| **Rohit** | *"Right at the top of the queue…"* | Open newest `PAID` order + show COD order / packing slip |
| **Rohit** | *"When the merchant starts packing…"* | Transition `PAID → PROCESSING` to fire the **5-second Undo Toast** |
| **Rohit** | *"…Aditya will now prove what happens when a second brand joins…"* | Switch to Tab 4 (`/s/pahadi-honey`) |
| **Aditya** | *"So, stepped back as an investor: why does ShopCraft win…"* | Alt+Tab back to Slides → Slide 4 |
| **Aditya** | *"That connects directly to our business model…"* | Advance Slide 4 → Slide 5 |
| **Aditya** | *"And before anyone asks, 'Will this hold up…'"* | Advance Slide 5 → Slide 6 |
| **Aditya** | *"…let me bring up Kushan…"* | **Kushan stands up**; **Rohit steps to laptop** and taps once → Slide 7 |
| **Kushan** | *"…and AI quizzes to guarantee a rock-solid core."* | **Kushan returns to laptop**, taps once → Slide 8 |
| **Aditya** | *"To close: Nepal's best coffee roasters…"* | Advance Slide 8 → Slide 9 (Live QR Code) |

---

## 6. 3-Tier Fallback Plan (Course Template Required)

If the live demo fails at any point, we execute the following seamless fallback ladder without breaking pitch momentum:

1. **Tier 1 — Khalti Public Sandbox Slow or Down (`> 5 seconds` hang):**
   - **Signal:** Kushan gives a subtle headshake/nod.
   - **Action:** Aditya says smoothly: *"Because Khalti is running on public sandbox servers right now, let's jump straight to our offline-ready Cash on Delivery flow and inspect our pre-verified Khalti order `#BR-2026-0005` already cleared in the merchant queue."*
   - Skip the Khalti redirect, place the instant **COD** order, and show `#BR-2026-0005` (`PAID`) in `/merchant/brewmellow/orders`.
2. **Tier 2 — Venue Wi-Fi or Production Host Drops:**
   - **Action:** Kushan switches browser to `http://localhost:3000/s/brewmellow` (pre-booted SQLite + Next.js local environment via `seed_brewmellow`) and completes the exact same 5-step flow using the offline COD rail.
3. **Tier 3 — Total Laptop / Network Failure:**
   - **Action:** Play the pre-recorded 90-second backup demo video from the slide deck or display the verified Week 12 production screenshots:
     - [`w12-01` BrewMellow Cart Persistence](../week-12/evidence/screenshots/w12-01-brewmellow-template-cart-persistence.png)
     - [`w12-03` Pahadi Honey Bag Isolation](../week-12/evidence/screenshots/w12-03-pahadi-honey-template-bag-isolation.png)
     - [`w12-04` 390px Mobile Validation](../week-12/evidence/screenshots/w12-04-mobile-390-checkout-validation.png)
     - [`w12-08` Khalti Sandbox Paid Invoice (`#BR-2026-0005`)](../week-12/evidence/screenshots/w12-08-khalti-sandbox-order-br-2026-0005-paid.png)
     - [`w12-09` Merchant Fulfillment Queue](../week-12/evidence/screenshots/w12-09-merchant-orders-queue-khalti-verified.png)
     - [`w12-11` Khalti Cancel Recovery (`f2b4096`)](../week-12/evidence/screenshots/w12-11-live-khalti-cancel-recovered.png)

---

## 7. 9-Slide Visual Deck Blueprint ("Billboard Style")

> Keep slides visual and scannable (max ~20 words per slide). The **live browser** is the star of Acts 3A–3D.

| Slide | Title | Core Visual / Big Numbers | Speaker |
|---|---|---|---|
| **1** | **ShopCraft** | Clean logo + tagline: *"Multi-Tenant Commerce Built Natively for Nepal's Craft Economy"* + `https://shopcraft.me` | Aditya |
| **2** | **The Instagram / Viber DM Trap** | 3 realistic chat bubbles (*"Price please?"*, *"Near Boudha gate"*, *"Sent screenshot on Viber"*) vs. 3 clean ShopCraft outcomes | Aditya |
| **3** | **The Week 8 → Week 16 Pivot** | Simple arrow diagram: *Midterm Single-Store (BrewMellow)* → *Multi-Tenant SaaS (ShopCraft)* powering **BrewMellow** + **Pahadi Honey** | Aditya |
| *(Live)* | *Browser Stage (`4:15`)* | `shopcraft.me` → `/s/brewmellow` → Khalti Sandbox v2 + COD → `/merchant/brewmellow/orders` → `/s/pahadi-honey` | Aanchal → Aditya → Rohit → Aditya |
| **4** | **Why ShopCraft Wins** | Crisp 3-column table: **Instagram/Viber DMs** vs. **Global SaaS (Shopify)** vs. **ShopCraft** (NPR, 7 Provinces, Khalti + COD) | Aditya |
| **5** | **Business Model & 90-Day Roadmap** | Left: `Rs. 0/mo` Transparent Beta → Starter / Growth / Pro SaaS tiers · Right: Live Khalti + eSewa, SMS/WhatsApp, Courier Labels, `.com.np` | Aditya |
| **6** | **Engineering Moat** | 3-tier architecture diagram (Next.js `16.3.5` / Vercel → Django `6.1.1` / Heroku → Neon Postgres `16`) + callout badge: **11-Table `FORCE RLS` (`HTTP 404` Guard)** | Aditya |
| **7** | **Verified Quality & Honest Scope** | **3 Big Numbers:** `422` CI Tests (`259` Django + `163` Vitest) · `0` TS Errors · `f2b4096` Cancel Fix + 3 Honest Boundary bullets | Kushan |
| **8** | **The Founding Team** | 4 clean cards (Aditya, Aanchal, Rohit, Kushan) — 1 owned system + 1 verified GitHub receipt per card | Aditya |
| **9** | **Try ShopCraft Live** | Large QR code to `https://shopcraft.me` + GitHub repo link + *"Questions?"* | Aditya |

---

## 8. Evidence to Show (Course Template Links)

- **Repository (`main` at `0a9fc9c`):** [`team_2_capstone_design`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design)
- **Project Starting Point (`README.md`):** [`README.md`](../../README.md)
- **Final Handoff & Frozen Feature List:** [`docs/week-13/final-handoff.md`](../week-13/final-handoff.md)
- **Setup Guide (Clean-Clone Runbook):** [`docs/week-13/setup-guide.md`](../week-13/setup-guide.md) · [`w13-clean-clone-trial.txt`](../week-13/evidence/w13-clean-clone-trial.txt)
- **Architecture Sketch & Ownership Map:** [`docs/week-13/architecture-sketch.md`](../week-13/architecture-sketch.md) · [`Area Map`](../week-10/ai-use-and-code-ownership-audit.md#2-codebase-area-map) · [`Week 14 Audit`](ai-use-and-code-ownership-audit.md)
- **Week 14 Rehearsal Report & Hardening Audit:** [`weekly-report.md`](weekly-report.md) · [`contribution-receipt-audit.md`](contribution-receipt-audit.md) · [`sprint-quality-quick-checks.md`](sprint-quality-quick-checks.md) · [`final-readiness-checklist.md`](final-readiness-checklist.md) · [`w14-verification-checks.json`](evidence/w14-verification-checks.json)
- **Green CI Verification (`259` Backend + `163` Frontend):** [CI Run #119 (`46838380141`)](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46838380141) · [CI Run #114 (`46471978568`)](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/actions/runs/46471978568)
- **Key Issues, PRs & Commits:**
  - Khalti cancel recovery & independent QA: [`Issue #51`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/51), [`Issue #67`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/67), [`f2b4096`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/commit/f2b4096)
  - Physical iOS hardware keyboard boundary: [`Issue #52`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/52)
  - Packing slip & backend/resilience integration: `PR #65`, `PR #66`
  - Week 13 handoff trial tracker: [`Issue #91`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/91)
  - Week 14 demo lock & rehearsal tracker: [`Issue #92`](https://github.com/CapstoneDesign-Fall2026-UlsanCollege/team_2_capstone_design/issues/92)

---

## 9. Top 6 Investor & Professor Q&A Cheat Sheet

| Likely Question | Who Answers | Crisp 1–2 Sentence Answer |
|---|---|---|
| **1. "Why won't small Nepali shops just stay on Instagram DMs?"** | **Aditya** *(or Aanchal)* | DMs work up to ~5 orders a day, then collapse on wrong landmark addresses, repeated price replies, and lost Viber screenshots. ShopCraft replaces ten back-and-forth messages with one structured link and a printable packing slip. |
| **2. "How do you compete with Shopify or Daraz?"** | **Aditya** | Daraz is a crowded marketplace that owns the customer relationship and takes commissions; Shopify bills in USD (`$29+/mo`) without native Khalti, 7-province validation, or 98/97 COD ergonomics. ShopCraft gives independent craft brands their own direct storefront built natively for Nepal. |
| **3. "How do you guarantee Store A cannot read Store B's customer or order data?"** | **Aditya** *(or Rohit)* | We enforce PostgreSQL `FORCE ROW LEVEL SECURITY` across 11 tenant-owned tables using a restricted DB role (`shopcraft_app`), not just Django view filters. Automated tests (`test_isolation.py`) prove cross-store API probes return `HTTP 404` under `NOSUPERUSER NOBYPASSRLS`. |
| **4. "What happens if a customer cancels Khalti mid-checkout or refreshes twice?"** | **Kushan** | Our return handler deduplicates verification calls, verifies `pidx` server-side via Khalti's `epayment/lookup/` endpoint in paisa, and cleanly recovers from mid-flow cancellations (`f2b4096`, verified live after fixing `#51/#67`) without corrupting order state. |
| **5. "Is real money moving right now, and how do you make revenue?"** | **Aditya** | No real money moves today—Khalti runs transparently in Sandbox v2 (`9800000000`), and live merchant keys plug into encrypted per-store settings. We onboard merchants free during beta (`Rs. 0/mo`) and monetize via Starter, Growth, and Pro merchant SaaS tiers. |
| **6. "Can a new developer or judge actually run this locally without your secrets?"** | **Kushan** | Yes—follow Steps 1–5 of `setup-guide.md` using the tracked `.env.example` files. It boots locally on Python `3.13` + Node `22+` with zero external secrets using SQLite (`seed_brewmellow`) and works end-to-end with offline COD. |

---

## 10. Timing Check (Rehearsal Log)

- **Target Time:** `12:00` *(Acceptable Range: `8:00 – 15:00`)*
- **Hard Stop Buffer:** Keep live demo under `4:45` so total runtime never crosses `14:00`.

| Rehearsal # | Date | Actual Measured Scope / Total | Aditya | Aanchal | Rohit | Kushan | Notes / Trims Needed |
|---|---|---|---|---|---|---|---|
| **Rehearsal 1 (Partial Live Browser Timed Check)** | `2026-12-07` | **Live Steps 1, 2, 3, & 5 took `72.9s` (`~1:13`)** (`683ms` reload, `2.74s` COD `#BR-2026-0009`, `716ms` `/s/pahadi-honey` `Bag (0)`) | Coordinated | Partial scope checked | Pending console tap | Pending operator run | **Verified on [`https://shopcraft.me`](https://shopcraft.me):** `0` console errors; caught minor keyboard focus sticky-bar overlap on `#checkout-province` + confirmed empty catalog text on `/s/pahadi-honey` ([`w14-01`](evidence/screenshots/w14-01-rehearsal-brewmellow-bag-reload.png)–[`w14-04`](evidence/screenshots/w14-04-checkout-keyboard-focus-audit.png)). |
| **Rehearsal 2 (Full 4-Speaker Timed Dress Run)** | *Target Dec 10–14 (Week 15)* | *Pending live run with all 4 speakers + Slides 1–9 + Merchant Console* | TBD | TBD | TBD | TBD | Validate 12:00 total runtime + Tier-1/Tier-2 fallback drill without steward coaching. |
