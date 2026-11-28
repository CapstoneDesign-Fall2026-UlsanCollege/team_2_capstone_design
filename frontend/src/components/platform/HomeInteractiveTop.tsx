"use client";

import React, { useEffect, useRef, useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import { ArrowRight, ArrowUpRight, ChevronDown } from "lucide-react";
import { PLATFORM_DEMO_STORES } from "@/components/platform/platform-content";
import { slugifyStoreName } from "@/components/platform/StoreNameForm";
import { ThemeTemplateStudio } from "@/components/platform/ThemeTemplateStudio";
import { STOREFRONT_THEME_MAP } from "@/lib/storefront-themes";

const HERO_PHRASES = [
  "for coffee roasters",
  "for local brands",
  "for handmade craft",
] as const;

export function HomeInteractiveTop() {
  const [storeName, setStoreName] = useState("");
  const [activeCut, setActiveCut] = useState(0);
  const [storesOpen, setStoresOpen] = useState(false);
  const menuRef = useRef<HTMLDivElement>(null);
  const videoRef = useRef<HTMLVideoElement>(null);
  const reduceMotion = useReducedMotion();

  const resolvedSlug = slugifyStoreName(storeName);
  const activePhrase = HERO_PHRASES[activeCut] ?? HERO_PHRASES[0];

  useEffect(() => {
    if (!storesOpen) return;
    const onMouseDown = (e: MouseEvent) => {
      if (menuRef.current && !menuRef.current.contains(e.target as Node)) {
        setStoresOpen(false);
      }
    };
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") setStoresOpen(false);
    };
    document.addEventListener("mousedown", onMouseDown);
    document.addEventListener("keydown", onKeyDown);
    return () => {
      document.removeEventListener("mousedown", onMouseDown);
      document.removeEventListener("keydown", onKeyDown);
    };
  }, [storesOpen]);

  const handleVideoTimeUpdate = () => {
    const t = videoRef.current?.currentTime ?? 0;
    const nextCut = t < 4.2 ? 0 : t < 8.4 ? 1 : 2;
    setActiveCut((prev) => (prev === nextCut ? prev : nextCut));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = storeName.trim();
    window.location.href = trimmed
      ? `/signup?name=${encodeURIComponent(trimmed)}&next=/merchant/new`
      : "/signup?next=/merchant/new";
  };

  return (
    <>
      {/* 1. Documentary Cinema Video Hero */}
      <section
        aria-label="ShopCraft introduction"
        className="relative platform-hero-cinema"
      >
        <div className="relative min-h-[660px] sm:min-h-[760px] flex flex-col justify-center">
          {/* Full-bleed 1080p Cinema Video Backdrop */}
          <div aria-hidden="true" className="pointer-events-none absolute inset-0 overflow-hidden z-0">
            {reduceMotion ? (
              <Image
                src="/videos/hero-poster.webp"
                alt=""
                width={1920}
                height={1080}
                unoptimized
                priority
                sizes="100vw"
                className="w-full h-full object-cover object-center platform-hero-video"
              />
            ) : (
              <video
                ref={videoRef}
                autoPlay
                muted
                loop
                playsInline
                preload="auto"
                poster="/videos/hero-poster.webp"
                onTimeUpdate={handleVideoTimeUpdate}
                className="w-full h-full object-cover object-center platform-hero-video"
              >
                <source src="/videos/hero-reel.webm" type="video/webm" />
                <source src="/videos/hero-reel.mp4" type="video/mp4" />
              </video>
            )}

            <div className="platform-hero-scrim-h" />
            <div className="platform-hero-scrim-b" />
          </div>

          <div className="relative z-30 max-w-[1180px] w-full mx-auto px-4 sm:px-7 pt-14 sm:pt-20 pb-20 sm:pb-24">
            <p className="text-[14px] font-medium platform-hero-muted flex items-center gap-2">
              <span className="font-devanagari text-[20px] leading-none platform-hero-accent font-semibold">
                नमस्ते
              </span>
              <span aria-hidden="true">·</span>
              <span>Built for independent shops in Nepal</span>
            </p>

            <h1 className="mt-4 font-display font-semibold tracking-[-0.044em] leading-[1.02] text-[40px] sm:text-[64px] lg:text-[76px] max-w-[12.5ch]">
              Open your shop
              <span className="block overflow-hidden pb-2 -mb-2">
                <span
                  key={activePhrase}
                  className="inline-block platform-hero-accent platform-word-rise"
                >
                  {activePhrase}
                </span>
              </span>
            </h1>

            <p className="mt-4 text-[16px] sm:text-[18.5px] leading-[1.6] platform-hero-body max-w-[46ch]">
              Launch at{" "}
              <span className="font-mono text-white" aria-live="polite">
                shopcraft.me/s/{resolvedSlug || "your-store"}
              </span>{" "}
              in minutes. Price in rupees, accept Khalti test mode or 98/97 Cash on Delivery, down to the ward.
            </p>

            <div className="mt-8 flex flex-col sm:flex-row sm:items-center gap-3 max-w-[700px] w-full">
              <form
                onSubmit={handleSubmit}
                className="flex-1 flex flex-col sm:flex-row sm:items-center gap-2 p-1.5 rounded-[20px] sm:rounded-full platform-hero-form transition-colors"
              >
                <div className="flex items-center px-3.5 min-w-0 flex-1">
                  <span className="font-mono text-[13px] platform-hero-muted select-none shrink-0">
                    shopcraft.me/s/
                  </span>
                  <input
                    id="hero-store-name"
                    type="text"
                    value={storeName}
                    onChange={(e) => setStoreName(e.target.value)}
                    placeholder="kora-coffee-tea"
                    aria-label="Store name"
                    className="w-full min-h-[46px] pl-0.5 bg-transparent font-mono text-[13.5px] text-white placeholder:text-white/55 focus:outline-none"
                  />
                </div>
                <button
                  type="submit"
                  className="group min-h-[46px] px-6 rounded-[14px] sm:rounded-full platform-hero-btn-primary text-[14px] font-semibold inline-flex items-center justify-center gap-2 whitespace-nowrap shrink-0 transition-colors cursor-pointer"
                >
                  <span>Create my store</span>
                  <ArrowRight className="w-4 h-4 transition-transform duration-200 group-hover:translate-x-0.5" />
                </button>
              </form>

              <div ref={menuRef} className="relative">
                <button
                  type="button"
                  onClick={() => setStoresOpen((prev) => !prev)}
                  aria-expanded={storesOpen}
                  aria-haspopup="menu"
                  className="min-h-[48px] w-full sm:w-auto px-5 rounded-full platform-hero-btn-secondary text-[14px] font-medium inline-flex items-center justify-center gap-1.5 whitespace-nowrap shrink-0 transition-colors cursor-pointer"
                >
                  <span>See live stores</span>
                  <ChevronDown
                    className={`w-4 h-4 transition-transform duration-200 ${
                      storesOpen ? "rotate-180" : ""
                    }`}
                  />
                </button>

                <AnimatePresence>
                  {storesOpen && (
                    <motion.div
                      role="menu"
                      aria-label="Live demo storefronts"
                      initial={reduceMotion ? false : { opacity: 0, y: 6, scale: 0.98 }}
                      animate={{ opacity: 1, y: 0, scale: 1 }}
                      exit={reduceMotion ? undefined : { opacity: 0, y: 4, scale: 0.98 }}
                      transition={{ duration: 0.18, ease: [0.16, 1, 0.3, 1] }}
                      className="absolute left-0 top-full mt-2.5 z-40 w-[300px] sm:w-[328px] rounded-2xl p-2 platform-hero-menu text-left"
                    >
                      <p className="px-3 pt-1.5 pb-1 font-mono text-[10.5px] uppercase tracking-[0.1em] platform-hero-muted">
                        Live demo stores · 4 looks
                      </p>
                      <div className="space-y-0.5">
                        {PLATFORM_DEMO_STORES.map((demo) => {
                          const preset = STOREFRONT_THEME_MAP[demo.themeId];
                          return (
                            <Link
                              key={demo.slug}
                              role="menuitem"
                              href={`/s/${demo.slug}`}
                              onClick={() => setStoresOpen(false)}
                              className="flex items-center justify-between gap-3 rounded-xl px-3 py-2.5 platform-hero-menu-item transition-colors"
                            >
                              <div className="flex items-center gap-3 min-w-0">
                                <span
                                  aria-hidden="true"
                                  className="w-7 h-7 rounded-lg border border-white/15 flex items-center justify-center shrink-0"
                                  style={{ backgroundColor: preset?.tokens.canvas }}
                                >
                                  <span
                                    className="w-2.5 h-2.5 rounded-full"
                                    style={{ backgroundColor: preset?.tokens.primary }}
                                  />
                                </span>
                                <div className="min-w-0">
                                  <p className="text-[13.5px] font-semibold text-white truncate leading-tight">
                                    {demo.storeName}
                                  </p>
                                  <p className="text-[11.5px] platform-hero-muted truncate mt-0.5">
                                    {demo.themeName} · {demo.category}
                                  </p>
                                </div>
                              </div>
                              <ArrowUpRight className="w-4 h-4 platform-hero-muted shrink-0" />
                            </Link>
                          );
                        })}
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>
            </div>

            <p className="mt-4 text-[12.5px] font-mono platform-hero-muted max-w-[34ch] sm:max-w-none">
              Free while in beta · No card needed · Made in Nepal
            </p>
          </div>
        </div>
      </section>

      {/* 2. Staggered Desktop / Swipeable Mobile Storefront Looks */}
      <ThemeTemplateStudio storeName={storeName} slug={resolvedSlug} />
    </>
  );
}
