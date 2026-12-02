"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import { ArrowRight, Eye } from "lucide-react";
import { usePlatformSandbox } from "@/components/platform/PlatformSandboxContext";

export function MobileStickyCta() {
  const { storeName, previewStoreSlug, openStorePreview } = usePlatformSandbox();
  const [pastHero, setPastHero] = useState(false);
  const [bottomInView, setBottomInView] = useState(false);
  const reduceMotion = useReducedMotion();

  useEffect(() => {
    const onScroll = () => {
      setPastHero(window.scrollY > 560);
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  useEffect(() => {
    if (typeof IntersectionObserver === "undefined") return;
    const targets = [
      document.getElementById("closing-cta"),
      document.querySelector("footer"),
    ].filter((el): el is HTMLElement => Boolean(el));

    if (targets.length === 0) return;

    const visibleMap = new Map<Element, boolean>();
    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          visibleMap.set(entry.target, entry.isIntersecting);
        }
        setBottomInView(Array.from(visibleMap.values()).some(Boolean));
      },
      { threshold: 0.05 }
    );

    targets.forEach((el) => observer.observe(el));
    return () => observer.disconnect();
  }, []);

  const visible = pastHero && !bottomInView && !previewStoreSlug;
  const trimmedName = storeName.trim();
  const ctaHref = trimmedName
    ? `/signup?name=${encodeURIComponent(trimmedName)}&next=/merchant/new`
    : "/signup?next=/merchant/new";

  return (
    <AnimatePresence>
      {visible && (
        <motion.div
          role="region"
          aria-label="Quick store signup"
          initial={reduceMotion ? false : { opacity: 0, y: 18 }}
          animate={{ opacity: 1, y: 0 }}
          exit={reduceMotion ? undefined : { opacity: 0, y: 18 }}
          transition={{ duration: 0.2, ease: [0.16, 1, 0.3, 1] }}
          className="sm:hidden fixed inset-x-0 bottom-0 z-40 border-t border-line bg-paper/95 backdrop-blur-md px-3.5 pt-2.5 pb-[max(0.75rem,env(safe-area-inset-bottom))] shadow-[0_-8px_24px_rgba(0,0,0,0.18)]"
        >
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => openStorePreview("kora-coffee-tea")}
              className="min-h-[44px] px-3.5 rounded-full border border-line-strong bg-card text-ink text-[13px] font-medium inline-flex items-center justify-center gap-1.5 whitespace-nowrap shrink-0 cursor-pointer"
            >
              <Eye className="w-3.5 h-3.5 text-accent" />
              <span>Live stores</span>
            </button>

            <Link
              href={ctaHref}
              className="flex-1 min-h-[44px] px-4 rounded-full bg-btn hover:bg-btn-hover text-btn-ink text-[13.5px] font-semibold inline-flex items-center justify-center gap-1.5 whitespace-nowrap transition-colors"
            >
              <span>Create my store</span>
              <ArrowRight className="w-4 h-4 shrink-0" />
            </Link>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
