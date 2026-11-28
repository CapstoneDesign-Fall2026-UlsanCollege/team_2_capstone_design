"use client";

import Link from "next/link";
import { WifiOff, ArrowLeft, RefreshCw } from "lucide-react";

export default function OfflinePage() {
  const handleReload = () => {
    window.location.reload();
  };

  return (
    <div className="min-h-dvh bg-paper text-ink flex flex-col items-center justify-center p-6 font-sans text-center">
      <div className="w-full max-w-md rounded-2xl bg-card border border-line p-8 sm:p-10 space-y-6">
        <div className="w-12 h-12 bg-paper-2 border border-line rounded-full flex items-center justify-center mx-auto text-ink-2">
          <WifiOff className="w-5 h-5" aria-hidden="true" />
        </div>

        <div className="space-y-2">
          <h1 className="font-display text-2xl sm:text-3xl font-semibold tracking-tight text-ink">
            You&apos;re offline
          </h1>
          <p className="text-sm text-ink-2 leading-relaxed">
            Your internet connection dropped. Reconnect to browse stores and place orders.
          </p>
        </div>

        <div className="flex flex-col gap-2.5 pt-1">
          <button
            type="button"
            onClick={handleReload}
            className="w-full min-h-[44px] inline-flex items-center justify-center gap-2 rounded-full bg-btn hover:bg-btn-hover text-btn-ink text-sm font-semibold transition-colors cursor-pointer"
          >
            <RefreshCw className="w-4 h-4" aria-hidden="true" />
            <span>Try again</span>
          </button>

          <Link
            href="/"
            className="w-full min-h-[44px] inline-flex items-center justify-center gap-1.5 rounded-full border border-line text-sm font-medium text-ink-2 hover:text-ink hover:bg-paper-2 transition-colors"
          >
            <ArrowLeft className="w-4 h-4" aria-hidden="true" />
            <span>Back to home</span>
          </Link>
        </div>
      </div>
    </div>
  );
}
