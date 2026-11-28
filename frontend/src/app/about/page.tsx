import type { Metadata } from "next";
import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { PlatformThemeProvider } from "@/context/PlatformThemeContext";
import { PlatformNav } from "@/components/platform/PlatformNav";
import { PlatformFooter } from "@/components/platform/PlatformFooter";

export const metadata: Metadata = {
  title: "About ShopCraft",
  description:
    "Why we built ShopCraft for Nepali sellers: NPR pricing, Khalti and cash on delivery, and ward-level delivery addresses.",
  alternates: { canonical: "/about" },
};

export default function AboutPage() {
  return (
    <PlatformThemeProvider>
      <div className="platform-shell min-h-dvh flex flex-col bg-paper text-ink font-sans">
        <PlatformNav />

        <main className="flex-1 max-w-3xl w-full mx-auto px-4 sm:px-6 py-14 sm:py-16 space-y-10">
          <header className="space-y-4">
            <h1 className="font-display text-3xl sm:text-5xl font-semibold tracking-tight text-ink">
              About ShopCraft
            </h1>
            <p className="text-base sm:text-lg text-ink-2 leading-relaxed">
              ShopCraft is a capstone project built for Nepali sellers who want a simple online store without international cards or complex setup.
            </p>
          </header>

          <div className="space-y-6 text-sm sm:text-base text-ink-2 leading-relaxed border-t border-line pt-8">
            <section className="space-y-2">
              <h2 className="text-lg font-semibold text-ink">
                Why we built it
              </h2>
              <p>
                Most store builders assume USD pricing, international credit cards, and zip codes. In Nepal, small roasters, tea gardens, and makers sell in rupees, take Khalti or cash on delivery, and deliver by province, district, and ward.
              </p>
            </section>

            <section className="space-y-2">
              <h2 className="text-lg font-semibold text-ink">
                What works right now
              </h2>
              <p>
                You can create a store at <code className="font-mono text-xs bg-paper-2 border border-line px-1 py-0.5 rounded text-ink">shopcraft.me/s/your-name</code>, pick one of four themes, add products with variants in NPR, accept Khalti or cash on delivery, and print a packing slip for each order.
              </p>
            </section>

            <section className="space-y-2">
              <h2 className="text-lg font-semibold text-ink">
                Beta status
              </h2>
              <p>
                ShopCraft is free while in beta. Features like SMS and WhatsApp order updates, courier label integration, and custom domain mapping are not built yet.
              </p>
            </section>
          </div>

          <div className="pt-4">
            <Link
              href="/signup?next=/merchant/new"
              className="inline-flex items-center gap-2 px-6 py-3 rounded-full bg-btn hover:bg-btn-hover text-btn-ink text-sm font-semibold transition-colors"
            >
              <span>Create my store</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </main>

        <PlatformFooter />
      </div>
    </PlatformThemeProvider>
  );
}
