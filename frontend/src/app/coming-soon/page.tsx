import Link from "next/link";
import { ArrowLeft, Wrench } from "lucide-react";

export default function ComingSoonPage() {
  return (
    <div className="min-h-dvh bg-paper text-ink flex flex-col items-center justify-center p-6 text-center font-sans">
      <div className="w-full max-w-md rounded-2xl border border-line bg-card p-8 sm:p-10 space-y-5">
        <div className="w-12 h-12 rounded-xl bg-paper-2 border border-line text-accent mx-auto flex items-center justify-center">
          <Wrench className="w-5 h-5" aria-hidden="true" />
        </div>
        <div className="space-y-2">
          <h1 className="font-display text-2xl sm:text-3xl font-semibold tracking-tight text-ink">
            Not ready yet
          </h1>
          <p className="text-sm text-ink-2 leading-relaxed">
            We&apos;re still building this part of ShopCraft. Head back home or open your store console.
          </p>
        </div>
        <Link
          href="/"
          className="inline-flex items-center justify-center gap-2 min-h-[44px] px-6 rounded-full bg-btn hover:bg-btn-hover text-btn-ink text-sm font-semibold transition-colors"
        >
          <ArrowLeft className="w-4 h-4" aria-hidden="true" />
          <span>Back to ShopCraft</span>
        </Link>
      </div>
    </div>
  );
}
