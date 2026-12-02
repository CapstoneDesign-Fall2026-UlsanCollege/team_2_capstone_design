"use client";

import React from "react";
import { Check, MessageSquare, ShoppingBag, X } from "lucide-react";
import { PlatformReveal } from "@/components/platform/PlatformReveal";
import { usePlatformSandbox } from "@/components/platform/PlatformSandboxContext";

const DM_PAIN_POINTS = [
  "Repeating NPR prices and sizes on every message",
  "Vague landmarks instead of province, district and ward",
  "Hunting payment screenshots across chats before packing",
] as const;

const SHOPCRAFT_BENEFITS = [
  "Live NPR catalog with sizes and variants",
  "Structured province, district and ward checkout",
  "Printable packing slip showing PAID or cash to collect",
] as const;

export function DmComparisonSection() {
  const { resolvedSlug, province, district, ward, paymentMode, activeVariant } =
    usePlatformSandbox();

  const isPaid = paymentMode === "khalti";

  return (
    <section
      id="why-shopcraft"
      className="py-16 sm:py-22 bg-paper-2 border-t border-line scroll-mt-16"
    >
      <div className="max-w-[1180px] mx-auto px-4 sm:px-7">
        <PlatformReveal className="max-w-[820px]">
          <p className="font-mono text-[11.5px] uppercase tracking-[0.12em] text-ink-3 font-medium">
            Why a store link
          </p>
          <h2 className="mt-4 font-display font-semibold tracking-[-0.048em] leading-none text-ink text-[36px] sm:text-[60px] lg:text-[72px]">
            Leave DM order chaos behind.
          </h2>
          <p className="mt-5 max-w-[580px] text-base sm:text-lg text-ink-2 leading-relaxed">
            Taking orders over Instagram, TikTok, or Viber works for your first few buyers — until every order turns into ten messages.
          </p>
        </PlatformReveal>

        <div className="mt-12 sm:mt-16 grid grid-cols-1 lg:grid-cols-2 gap-5 items-stretch">
          {/* Left: Selling in DMs today */}
          <PlatformReveal
            delayMs={0}
            className="rounded-2xl bg-card border border-line p-6 sm:p-8 flex flex-col justify-between gap-7"
          >
            <div>
              <div className="flex items-center justify-between gap-2">
                <span className="inline-flex items-center gap-1.5 font-mono text-[11px] uppercase tracking-[0.08em] text-ink-3">
                  <MessageSquare className="w-3.5 h-3.5" />
                  <span>Before</span>
                </span>
                <span className="font-mono text-[11px] text-cash-ink bg-cash-bg px-2.5 py-0.5 rounded-full font-semibold">
                  Manual back-and-forth
                </span>
              </div>
              <h3 className="mt-3 font-display font-semibold tracking-[-0.04em] text-[26px] sm:text-[32px] leading-tight text-ink">
                Selling in DMs today
              </h3>

              {/* Compact realistic chat excerpt */}
              <div className="mt-5 rounded-2xl bg-paper-2 border border-line p-3.5 space-y-2 text-[13px]">
                <div className="rounded-xl bg-card border border-line px-3.5 py-2 text-ink-2 max-w-[88%]">
                  &ldquo;Price please? 500g available?&rdquo;
                </div>
                <div className="rounded-xl bg-card border border-line px-3.5 py-2 text-ink-2 max-w-[92%]">
                  &ldquo;Location: near Boudha gate, call when outside&rdquo;
                </div>
                <div className="rounded-xl bg-card border border-line px-3.5 py-2 text-ink-2 max-w-[88%]">
                  &ldquo;Sent screenshot on Viber, please confirm&rdquo;
                </div>
              </div>
            </div>

            <ul className="space-y-3 border-t border-line pt-5">
              {DM_PAIN_POINTS.map((item) => (
                <li key={item} className="flex items-start gap-2.5 text-[14.5px] text-ink-2">
                  <X className="w-4 h-4 text-cash-ink shrink-0 mt-0.5" />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          </PlatformReveal>

          {/* Right: With your ShopCraft link */}
          <PlatformReveal
            delayMs={60}
            className="rounded-2xl bg-card border border-accent/50 p-6 sm:p-8 flex flex-col justify-between gap-7"
          >
            <div>
              <div className="flex items-center justify-between gap-2">
                <span className="inline-flex items-center gap-1.5 font-mono text-[11px] uppercase tracking-[0.08em] text-accent font-medium">
                  <ShoppingBag className="w-3.5 h-3.5" />
                  <span>With ShopCraft</span>
                </span>
                <span className="font-mono text-[11px] text-paid-ink bg-paid-bg px-2.5 py-0.5 rounded-full font-semibold">
                  One clear checkout
                </span>
              </div>
              <h3 className="mt-3 font-display font-semibold tracking-[-0.04em] text-[26px] sm:text-[32px] leading-tight text-ink">
                With your ShopCraft link
              </h3>

              {/* Compact live structured order preview synced to sandbox */}
              <div className="mt-5 rounded-2xl bg-paper-2 border border-line p-4 space-y-2.5">
                <p className="font-mono text-[12px] text-accent truncate">
                  shopcraft.me/s/{resolvedSlug || "your-shop"}
                </p>
                <div className="flex items-center justify-between gap-3 pt-2 border-t border-line">
                  <div className="min-w-0">
                    <p className="text-[14px] font-semibold text-ink truncate">
                      Nuwakot Heritage Roast · {activeVariant.label}
                    </p>
                    <p className="text-[12.5px] text-ink-2 mt-0.5 truncate">
                      Ward {ward}, {district} · {province} Province
                    </p>
                  </div>
                  <div className="text-right shrink-0">
                    <p className="font-mono text-[13px] font-semibold text-ink">
                      {activeVariant.price}
                    </p>
                    <span
                      className={`inline-block mt-1 font-mono text-[10px] font-semibold px-2 py-0.5 rounded-full ${
                        isPaid
                          ? "bg-paid-bg text-paid-ink"
                          : "bg-cash-bg text-cash-ink"
                      }`}
                    >
                      {isPaid ? "Khalti" : "98/97 COD"}
                    </span>
                  </div>
                </div>
              </div>
            </div>

            <ul className="space-y-3 border-t border-line pt-5">
              {SHOPCRAFT_BENEFITS.map((item) => (
                <li key={item} className="flex items-start gap-2.5 text-[14.5px] text-ink">
                  <Check className="w-4 h-4 text-accent shrink-0 mt-0.5" />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          </PlatformReveal>
        </div>
      </div>
    </section>
  );
}
