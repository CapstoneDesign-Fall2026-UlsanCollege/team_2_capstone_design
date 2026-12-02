"use client";

import React from "react";
import Link from "next/link";
import { ArrowRight, Check, Clock } from "lucide-react";
import { PlatformReveal } from "@/components/platform/PlatformReveal";
import { usePlatformSandbox } from "@/components/platform/PlatformSandboxContext";

const INCLUDED_TODAY = [
  "Instant store link at shopcraft.me/s/your-shop",
  "4 switchable storefront looks with your logo",
  "Unlimited products with NPR prices, sizes & variants",
  "Province, district and ward address checkout",
  "Khalti (test mode until you add your live key) & 98/97 COD",
  "Merchant Orders Console & printable packing slips",
] as const;

const COMING_NEXT = [
  {
    title: "SMS & WhatsApp order updates",
    detail:
      "Automated buyer notifications (today COD validates 10-digit 98/97 format without SMS).",
  },
  {
    title: "Courier shipping labels",
    detail: "Direct partner courier labels alongside printable packing slips.",
  },
  {
    title: "Your own custom domain",
    detail:
      "Connect a .com.np or .com domain in addition to shopcraft.me/s/your-shop.",
  },
] as const;

export function BetaTransparencySection() {
  const { storeName } = usePlatformSandbox();
  const trimmedName = storeName.trim();
  const ctaHref = trimmedName
    ? `/signup?name=${encodeURIComponent(trimmedName)}&next=/merchant/new`
    : "/signup?next=/merchant/new";

  return (
    <section
      id="beta"
      className="py-16 sm:py-22 bg-paper border-t border-line scroll-mt-16"
    >
      <div className="max-w-[1180px] mx-auto px-4 sm:px-7">
        <PlatformReveal className="max-w-[820px]">
          <p className="font-mono text-[11.5px] uppercase tracking-[0.12em] text-ink-3 font-medium">
            Transparent beta
          </p>
          <h2 className="mt-4 font-display font-semibold tracking-[-0.048em] leading-none text-ink text-[36px] sm:text-[60px] lg:text-[72px]">
            Free while in beta. <span className="text-accent">Clear on what&apos;s next.</span>
          </h2>
          <p className="mt-5 max-w-[580px] text-base sm:text-lg text-ink-2 leading-relaxed">
            No paid tiers, no trial countdown, and no credit card needed to open your shop.
          </p>
        </PlatformReveal>

        <div className="mt-12 sm:mt-16 grid grid-cols-1 lg:grid-cols-2 gap-5 items-stretch">
          {/* Left: Included free today */}
          <PlatformReveal
            delayMs={0}
            className="rounded-2xl bg-card border border-line-strong p-6 sm:p-8 flex flex-col justify-between gap-7"
          >
            <div>
              <div className="flex items-center justify-between gap-2">
                <span className="font-mono text-[11px] font-semibold uppercase tracking-[0.08em] px-2.5 py-1 rounded-full bg-paid-bg text-paid-ink">
                  Available now
                </span>
                <span className="font-mono text-[11px] text-ink-3">
                  No credit card required
                </span>
              </div>

              <div className="mt-5 flex items-baseline gap-2.5">
                <span className="font-display font-semibold tracking-[-0.04em] text-[44px] sm:text-[52px] leading-none text-ink tabular-nums">
                  Rs. 0
                </span>
                <span className="font-mono text-[13px] text-ink-2">
                  / month during beta
                </span>
              </div>

              <p className="mt-2 text-[14.5px] text-ink-2">
                Included free today for every independent shop in Nepal:
              </p>

              <ul className="mt-6 space-y-3 border-t border-line pt-5">
                {INCLUDED_TODAY.map((item) => (
                  <li key={item} className="flex items-start gap-2.5 text-[14.5px] text-ink">
                    <Check className="w-4 h-4 text-accent shrink-0 mt-0.5" />
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            </div>

            <Link
              href={ctaHref}
              className="group w-full min-h-[48px] px-6 rounded-full bg-btn hover:bg-btn-hover text-btn-ink text-sm font-semibold inline-flex items-center justify-center gap-2 transition-colors"
            >
              <span>Create my store</span>
              <ArrowRight className="w-4 h-4 transition-transform duration-200 group-hover:translate-x-0.5" />
            </Link>
          </PlatformReveal>

          {/* Right: Honest roadmap */}
          <PlatformReveal
            delayMs={60}
            className="rounded-2xl bg-paper-2 border border-line p-6 sm:p-8 flex flex-col justify-between gap-7"
          >
            <div>
              <span className="inline-block font-mono text-[11px] font-semibold uppercase tracking-[0.08em] px-2.5 py-1 rounded-full bg-card border border-line text-ink-2">
                On the roadmap
              </span>

              <h3 className="mt-5 font-display font-semibold tracking-[-0.04em] text-[28px] sm:text-[34px] leading-tight text-ink">
                What is not live yet
              </h3>
              <p className="mt-2 text-[14.5px] text-ink-2 leading-relaxed">
                We only list features you can test right now. Here is what we are building next:
              </p>

              <ul className="mt-6 space-y-5 border-t border-line pt-5">
                {COMING_NEXT.map((item) => (
                  <li key={item.title} className="flex items-start gap-3">
                    <span className="w-7 h-7 rounded-lg bg-card border border-line flex items-center justify-center shrink-0 mt-0.5">
                      <Clock className="w-3.5 h-3.5 text-ink-2" />
                    </span>
                    <div className="min-w-0">
                      <p className="text-[15px] font-semibold text-ink">
                        {item.title}
                      </p>
                      <p className="mt-1 text-[13.5px] text-ink-2 leading-relaxed">
                        {item.detail}
                      </p>
                    </div>
                  </li>
                ))}
              </ul>
            </div>

            <div className="border-t border-line pt-4 flex flex-wrap items-center justify-between gap-2 text-[13px] text-ink-2">
              <span>Need help setting up your catalog?</span>
              <a
                href="mailto:hello@shopcraft.me"
                className="font-mono text-accent underline underline-offset-4 hover:opacity-85"
              >
                hello@shopcraft.me
              </a>
            </div>
          </PlatformReveal>
        </div>
      </div>
    </section>
  );
}
