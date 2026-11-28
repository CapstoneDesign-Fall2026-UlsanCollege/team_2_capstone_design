import type { Metadata } from "next";
import Link from "next/link";
import { ArrowLeft } from "lucide-react";

export const metadata: Metadata = {
  title: "Terms of Service",
  description: "Beta terms of service for ShopCraft merchants and shoppers.",
  alternates: { canonical: "/terms" },
};

export default function TermsPage() {
  return (
    <div className="min-h-screen bg-paper text-ink font-sans">
      <div className="max-w-3xl mx-auto px-4 sm:px-6 py-16 space-y-10">
        <Link
          href="/"
          className="inline-flex items-center gap-2 text-xs font-mono text-ink-3 hover:text-ink transition-colors"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back to ShopCraft</span>
        </Link>

        <header className="space-y-2">
          <h1 className="font-display text-3xl sm:text-4xl font-semibold tracking-tight text-ink">
            Terms of Service
          </h1>
          <p className="text-xs font-mono text-ink-3">
            Last updated: November 2026 · ShopCraft (Capstone Beta)
          </p>
        </header>

        <div className="space-y-8 text-sm text-ink-2 leading-relaxed border-t border-line pt-8">
          <section className="space-y-2">
            <h2 className="text-base font-semibold text-ink">
              1. Beta service
            </h2>
            <p>
              ShopCraft is a student capstone project currently in beta and free to use. Features may change or be reset during development, so please do not rely on it as your sole accounting record yet.
            </p>
          </section>

          <section className="space-y-2">
            <h2 className="text-base font-semibold text-ink">
              2. Store owners and orders
            </h2>
            <p>
              Each merchant is responsible for the products they list, their prices in NPR, and delivering orders placed through their storefront.
            </p>
          </section>

          <section className="space-y-2">
            <h2 className="text-base font-semibold text-ink">
              3. Payments and delivery
            </h2>
            <p>
              Storefronts support Khalti and cash on delivery. Order cancellations, refunds, and courier hand-off are handled directly by the store you purchased from.
            </p>
          </section>

          <section className="space-y-2">
            <h2 className="text-base font-semibold text-ink">
              4. Contact
            </h2>
            <p>
              If you have questions about these terms, email{" "}
              <a href="mailto:hello@shopcraft.me" className="underline font-medium text-ink">
                hello@shopcraft.me
              </a>
              .
            </p>
          </section>
        </div>

        <p className="text-xs text-ink-3 border-t border-line pt-6">
          See also our <Link href="/privacy" className="underline text-ink-2 hover:text-ink">Privacy Policy</Link>.
        </p>
      </div>
    </div>
  );
}
