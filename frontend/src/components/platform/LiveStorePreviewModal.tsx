"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import {
  ArrowRight,
  ArrowUpRight,
  Loader2,
  Lock,
  Monitor,
  Smartphone,
  X,
} from "lucide-react";
import { PLATFORM_DEMO_STORES } from "@/components/platform/platform-content";
import { STOREFRONT_THEME_MAP } from "@/lib/storefront-themes";

interface LiveStorePreviewModalProps {
  activeSlug: string | null;
  onSelectSlug: (slug: string) => void;
  onClose: () => void;
  storeName?: string;
}

const MODAL_EASE: [number, number, number, number] = [0.16, 1, 0.3, 1];

export function LiveStorePreviewModal({
  activeSlug,
  onSelectSlug,
  onClose,
  storeName = "",
}: LiveStorePreviewModalProps) {
  const [viewport, setViewport] = useState<"desktop" | "mobile">("desktop");
  const [loadedSlug, setLoadedSlug] = useState<string | null>(null);
  const reduceMotion = useReducedMotion();

  const activeDemo =
    PLATFORM_DEMO_STORES.find((demo) => demo.slug === activeSlug) ?? null;

  useEffect(() => {
    if (!activeDemo) return;
    const prevOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";

    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    document.addEventListener("keydown", onKeyDown);

    return () => {
      document.body.style.overflow = prevOverflow;
      document.removeEventListener("keydown", onKeyDown);
    };
  }, [activeDemo, onClose]);

  const trimmedName = storeName.trim();
  const signupHref = activeDemo
    ? `/signup?next=${encodeURIComponent(
        trimmedName
          ? `/merchant/new?theme=${encodeURIComponent(activeDemo.themeId)}&name=${encodeURIComponent(trimmedName)}`
          : `/merchant/new?theme=${encodeURIComponent(activeDemo.themeId)}`
      )}`
    : "/signup";

  const isFrameLoading = activeDemo ? loadedSlug !== activeDemo.slug : false;

  return (
    <AnimatePresence>
      {activeDemo && (
        <motion.div
          role="dialog"
          aria-modal="true"
          aria-labelledby="live-store-preview-title"
          initial={reduceMotion ? false : { opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={reduceMotion ? undefined : { opacity: 0 }}
          transition={{ duration: 0.18, ease: MODAL_EASE }}
          onClick={(e) => {
            if (e.target === e.currentTarget) onClose();
          }}
          className="fixed inset-0 z-[90] bg-black/75 backdrop-blur-sm flex flex-col p-2.5 sm:p-4 lg:p-6"
        >
          <motion.div
            initial={reduceMotion ? false : { opacity: 0, y: 10, scale: 0.99 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={reduceMotion ? undefined : { opacity: 0, y: 8, scale: 0.99 }}
            transition={{ duration: 0.22, ease: MODAL_EASE }}
            onClick={(e) => e.stopPropagation()}
            className="w-full h-full flex flex-col gap-3 min-h-0 max-w-[1400px] mx-auto"
          >
            {/* Top Toolbar */}
            <div className="rounded-2xl bg-card border border-line px-3 py-2.5 sm:px-4 flex flex-wrap items-center justify-between gap-2.5 shadow-lg shrink-0">
              <h2 id="live-store-preview-title" className="sr-only">
                {activeDemo.storeName} live storefront preview
              </h2>

              {/* 4-Store Switcher Tabs */}
              <div
                role="tablist"
                aria-label="Live demo stores"
                className="flex items-center gap-1.5 overflow-x-auto no-scrollbar max-w-full py-0.5"
              >
                {PLATFORM_DEMO_STORES.map((demo) => {
                  const preset = STOREFRONT_THEME_MAP[demo.themeId];
                  const selected = demo.slug === activeDemo.slug;
                  return (
                    <button
                      key={demo.slug}
                      type="button"
                      role="tab"
                      aria-selected={selected}
                      onClick={() => onSelectSlug(demo.slug)}
                      title={`${demo.storeName} — ${demo.themeName}`}
                      className={`min-h-[38px] px-3 rounded-xl border text-left inline-flex items-center gap-2 shrink-0 transition-colors cursor-pointer ${
                        selected
                          ? "bg-paper-2 border-accent text-ink font-semibold"
                          : "bg-card border-line text-ink-2 hover:text-ink hover:border-line-strong"
                      }`}
                    >
                      <span
                        aria-hidden="true"
                        className="w-4 h-4 rounded-md border border-line flex items-center justify-center shrink-0"
                        style={{ backgroundColor: preset?.tokens.canvas }}
                      >
                        <span
                          className="w-1.5 h-1.5 rounded-full"
                          style={{ backgroundColor: preset?.tokens.primary }}
                        />
                      </span>
                      <span className="text-[12.5px] whitespace-nowrap">
                        {demo.storeName}
                      </span>
                      <span className="hidden xl:inline font-mono text-[10px] text-ink-3 whitespace-nowrap">
                        {demo.themeName}
                      </span>
                    </button>
                  );
                })}
              </div>

              {/* Controls & Actions */}
              <div className="flex items-center gap-2 ml-auto shrink-0">
                <div
                  className="hidden sm:inline-flex items-center rounded-xl bg-paper-2 border border-line p-0.5"
                  role="group"
                  aria-label="Preview viewport size"
                >
                  <button
                    type="button"
                    aria-pressed={viewport === "desktop"}
                    onClick={() => setViewport("desktop")}
                    className={`min-h-[32px] px-2.5 rounded-lg text-[12px] font-medium inline-flex items-center gap-1.5 transition-colors cursor-pointer ${
                      viewport === "desktop"
                        ? "bg-card text-ink shadow-xs"
                        : "text-ink-2 hover:text-ink"
                    }`}
                  >
                    <Monitor className="w-3.5 h-3.5" />
                    <span>Desktop</span>
                  </button>
                  <button
                    type="button"
                    aria-pressed={viewport === "mobile"}
                    onClick={() => setViewport("mobile")}
                    className={`min-h-[32px] px-2.5 rounded-lg text-[12px] font-medium inline-flex items-center gap-1.5 transition-colors cursor-pointer ${
                      viewport === "mobile"
                        ? "bg-card text-ink shadow-xs"
                        : "text-ink-2 hover:text-ink"
                    }`}
                  >
                    <Smartphone className="w-3.5 h-3.5" />
                    <span>Mobile</span>
                  </button>
                </div>

                <Link
                  href={`/s/${activeDemo.slug}`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="min-h-[38px] px-3 rounded-xl border border-line bg-card hover:bg-paper-2 text-[12.5px] font-medium text-ink-2 hover:text-ink inline-flex items-center gap-1.5 whitespace-nowrap transition-colors"
                >
                  <span className="hidden md:inline">Open full page</span>
                  <span className="md:hidden">Full page</span>
                  <ArrowUpRight className="w-3.5 h-3.5 shrink-0" />
                </Link>

                <Link
                  href={signupHref}
                  className="min-h-[38px] px-3.5 sm:px-4 rounded-xl bg-btn hover:bg-btn-hover text-btn-ink text-[12.5px] font-semibold inline-flex items-center gap-1.5 whitespace-nowrap transition-colors"
                >
                  <span>Use {activeDemo.themeName}</span>
                  <ArrowRight className="w-3.5 h-3.5 shrink-0" />
                </Link>

                <button
                  type="button"
                  onClick={onClose}
                  aria-label="Close live store preview"
                  className="min-h-[38px] min-w-[38px] rounded-xl border border-line bg-card hover:bg-paper-2 text-ink-2 hover:text-ink inline-flex items-center justify-center transition-colors cursor-pointer"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            </div>

            {/* Preview Stage */}
            <div
              onClick={(e) => {
                if (e.target === e.currentTarget) onClose();
              }}
              className="flex-1 min-h-0 flex items-center justify-center"
            >
              <div
                data-preview-viewport={viewport}
                className={
                  viewport === "desktop"
                    ? "w-full max-w-[1320px] h-full rounded-2xl border border-line bg-card shadow-2xl overflow-hidden flex flex-col transition-all duration-300"
                    : "w-[390px] max-w-full h-full max-h-[820px] rounded-[36px] border-[6px] border-line-strong bg-card shadow-2xl overflow-hidden flex flex-col transition-all duration-300"
                }
              >
                {/* Frame Address Bar */}
                <div className="px-3.5 py-2.5 border-b border-line bg-card flex items-center justify-between gap-3 shrink-0">
                  <div className="inline-flex items-center gap-1.5 rounded-full bg-paper-2 border border-line px-3 py-1 font-mono text-[11px] text-ink-2 truncate max-w-full">
                    <Lock className="w-3 h-3 text-accent shrink-0" />
                    <span className="truncate">
                      shopcraft.me/s/{activeDemo.slug}
                    </span>
                  </div>
                  {viewport === "desktop" && (
                    <span className="hidden sm:inline font-mono text-[10.5px] text-ink-3 truncate shrink-0">
                      {activeDemo.themeName} · {activeDemo.category}
                    </span>
                  )}
                </div>

                {/* Live Store Iframe */}
                <div className="relative flex-1 min-h-0 bg-paper">
                  {isFrameLoading && (
                    <div className="absolute inset-0 z-10 flex flex-col items-center justify-center gap-3 bg-paper/95 text-center px-4">
                      <Loader2 className="w-5 h-5 text-accent animate-spin" />
                      <p className="text-[13px] font-medium text-ink">
                        Loading {activeDemo.storeName}...
                      </p>
                      <Link
                        href={`/s/${activeDemo.slug}`}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-[12px] font-mono text-accent underline underline-offset-4 hover:opacity-85"
                      >
                        Open in new tab
                      </Link>
                    </div>
                  )}

                  <iframe
                    key={activeDemo.slug}
                    src={`/s/${activeDemo.slug}`}
                    title={`${activeDemo.storeName} live store preview`}
                    onLoad={() => setLoadedSlug(activeDemo.slug)}
                    className="w-full h-full border-0 bg-paper block"
                  />
                </div>
              </div>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
