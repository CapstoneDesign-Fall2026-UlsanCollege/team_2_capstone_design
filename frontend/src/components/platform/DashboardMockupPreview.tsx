"use client";

import React, { useState } from "react";
import Image from "next/image";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import { Lock, Printer } from "lucide-react";
import { PlatformReveal } from "@/components/platform/PlatformReveal";
import { usePlatformSandbox } from "@/components/platform/PlatformSandboxContext";

interface SlipEntry {
  key: string;
  label: string;
  id: string;
  customer: string;
  phone?: string;
  ward: string;
  province: string;
  items: string;
  badge: string;
  paid: boolean;
}

const SLIP_ORDERS: SlipEntry[] = [
  {
    key: "khalti",
    label: "Khalti",
    id: "#HR-2026-0001",
    customer: "Aarav Shrestha",
    ward: "Ward 04, Kathmandu",
    province: "Bagmati Province",
    items: "2 × Gulmi Reserve Bourbon (250g)",
    badge: "PAID VIA KHALTI · Rs. 1,450",
    paid: true,
  },
  {
    key: "cod",
    label: "COD",
    id: "#HR-1044",
    customer: "Sita Gurung",
    ward: "Ward 06, Kaski (Pokhara)",
    province: "Gandaki Province",
    items: "1 × Nuwakot Heritage Roast (500g)",
    badge: "COLLECT CASH · Rs. 1,450",
    paid: false,
  },
];

export function DashboardMockupPreview() {
  const { resolvedSlug, sandboxOrder } = usePlatformSandbox();
  const [selection, setSelection] = useState<{ key: string; sentAt: number | null }>({
    key: "khalti",
    sentAt: null,
  });
  const [printedFor, setPrintedFor] = useState<string | null>(null);
  const reduceMotion = useReducedMotion();

  const allOrders: SlipEntry[] = sandboxOrder
    ? [
        {
          key: "sandbox",
          label: "Your test",
          id: sandboxOrder.id,
          customer: sandboxOrder.customer,
          phone: sandboxOrder.phone,
          ward: sandboxOrder.ward,
          province: sandboxOrder.province,
          items: sandboxOrder.items,
          badge: sandboxOrder.badge,
          paid: sandboxOrder.paid,
        },
        ...SLIP_ORDERS,
      ]
    : SLIP_ORDERS;

  const activeKey =
    sandboxOrder && selection.sentAt !== sandboxOrder.sentAt
      ? "sandbox"
      : selection.key;

  const order = allOrders.find((item) => item.key === activeKey) ?? allOrders[0];
  const currentSlipToken = `${order.key}:${order.badge}:${order.ward}`;
  const printed = printedFor === currentSlipToken;

  const selectOrder = (key: string) => {
    setSelection({ key, sentAt: sandboxOrder?.sentAt ?? null });
    setPrintedFor(null);
  };

  return (
    <section
      id="orders"
      className="py-16 sm:py-24 bg-paper-2 border-y border-line scroll-mt-16"
    >
      <div className="max-w-[1180px] mx-auto px-4 sm:px-7">
        <PlatformReveal className="max-w-[820px]">
          <p className="font-mono text-[11.5px] uppercase tracking-[0.12em] text-ink-3 font-medium">
            Merchant console
          </p>
          <h2 className="mt-4 font-display font-semibold tracking-[-0.048em] leading-none text-ink text-[36px] sm:text-[60px] lg:text-[76px]">
            See every order, paid or cash to collect.
          </h2>
          <p className="mt-5 max-w-[560px] text-base sm:text-lg text-ink-2 leading-relaxed">
            Orders arrive in one calm list. Open one, print the packing slip, and send it out.
          </p>
        </PlatformReveal>

        <PlatformReveal delayMs={60} className="mt-12 sm:mt-16 grid grid-cols-1 lg:grid-cols-[1.55fr_0.95fr] gap-6 items-start max-w-[1120px] mx-auto">
          <div className="rounded-2xl bg-card border border-line p-2.5 sm:p-3.5 shadow-sm">
            <div className="rounded-xl overflow-hidden border border-line bg-paper-2">
              <div className="flex items-center justify-between gap-3 px-3.5 sm:px-4 py-2.5 border-b border-line bg-card">
                <div className="inline-flex items-center gap-1.5 rounded-full bg-paper-2 border border-line px-3 py-1 font-mono text-[10.5px] text-ink-2 truncate max-w-[340px]">
                  <Lock className="w-3 h-3 text-accent shrink-0" />
                  <span className="truncate">
                    shopcraft.me/merchant/{resolvedSlug || "himalayan-roasters"}/orders
                  </span>
                </div>
                <span className="hidden sm:inline font-mono text-[10.5px] uppercase tracking-[0.08em] text-ink-3 shrink-0">
                  Orders
                </span>
              </div>
              <div className="hidden sm:block relative aspect-[16/10] bg-paper-2">
                <Image
                  src="/images/merchant-orders-real.png"
                  alt="ShopCraft merchant orders fulfillment table showing sample order #HR-2026-0001 paid via Khalti"
                  width={2560}
                  height={1600}
                  loading="eager"
                  decoding="sync"
                  sizes="(max-width: 1080px) 100vw, 720px"
                  className="w-full h-full object-cover object-top block"
                />
              </div>
              <div className="sm:hidden divide-y divide-line bg-card">
                {allOrders.map((item) => (
                  <button
                    key={item.key}
                    type="button"
                    onClick={() => selectOrder(item.key)}
                    className={`w-full p-3.5 text-left flex items-center justify-between gap-3 transition-colors cursor-pointer ${
                      item.key === order.key ? "bg-paper-2" : "bg-card"
                    }`}
                  >
                    <div className="min-w-0">
                      <p className="font-mono text-xs font-semibold text-ink">{item.id}</p>
                      <p className="text-xs text-ink-2 truncate mt-0.5">{item.customer} · {item.ward}</p>
                    </div>
                    <span
                      className={`font-mono text-[10px] font-semibold px-2 py-1 rounded-md shrink-0 ${
                        item.paid ? "bg-paid-bg text-paid-ink" : "bg-cash-bg text-cash-ink"
                      }`}
                    >
                      {item.paid ? "Khalti" : "COD"}
                    </span>
                  </button>
                ))}
              </div>
            </div>
          </div>

          <div className="w-full rounded-2xl bg-card text-ink p-5 sm:p-6 border border-line-strong shadow-sm">
            <div className="flex items-center justify-between gap-2 font-mono text-[10px] tracking-[0.1em] uppercase text-ink-3">
              <span>Packing slip</span>
              <div className="flex items-center gap-1">
                {allOrders.map((item) => (
                  <button
                    key={item.key}
                    type="button"
                    onClick={() => selectOrder(item.key)}
                    aria-pressed={item.key === order.key}
                    className={`min-h-[44px] min-w-[44px] sm:min-h-[28px] sm:min-w-0 px-2.5 rounded-md text-[10px] font-mono tracking-normal transition-colors cursor-pointer ${
                      item.key === order.key
                        ? "bg-btn text-btn-ink font-semibold"
                        : "bg-paper-2 text-ink-2 hover:text-ink"
                    }`}
                  >
                    {item.label}
                  </button>
                ))}
              </div>
            </div>

            <AnimatePresence mode="wait">
              <motion.div
                key={`${order.key}-${order.badge}-${order.ward}`}
                initial={reduceMotion ? false : { opacity: 0, y: 6 }}
                animate={{ opacity: 1, y: 0 }}
                exit={reduceMotion ? undefined : { opacity: 0, y: -4 }}
                transition={{ duration: 0.2, ease: [0.16, 1, 0.3, 1] }}
              >
                <p className="font-mono text-[15px] font-semibold text-ink mt-2.5">
                  {order.id}
                </p>
                <hr className="border-0 border-t border-dashed border-line-strong my-3" />
                <div className="text-[12.5px] text-ink-2 leading-relaxed">
                  <p className="font-semibold text-ink">{order.customer}</p>
                  {order.phone && (
                    <p className="font-mono text-[11.5px] text-ink-2">{order.phone}</p>
                  )}
                  <p>{order.ward}</p>
                  <p>{order.province}</p>
                </div>
                <hr className="border-0 border-t border-dashed border-line-strong my-3" />
                <p className="text-[12.5px] text-ink-2">{order.items}</p>

                <div className="mt-3.5 flex items-center justify-between gap-2">
                  <motion.span
                    key={order.badge}
                    initial={reduceMotion ? false : { scale: 0.94 }}
                    animate={{ scale: 1 }}
                    transition={{ type: "spring", stiffness: 420, damping: 24 }}
                    className={`inline-block rounded-lg px-2.5 py-1.5 font-mono text-[11px] font-semibold tracking-[0.04em] ${
                      order.paid
                        ? "bg-paid-bg text-paid-ink"
                        : "bg-cash-bg text-cash-ink"
                    }`}
                  >
                    {order.badge}
                  </motion.span>

                  <button
                    type="button"
                    onClick={() => setPrintedFor(currentSlipToken)}
                    aria-label="Preview packing slip print formatting"
                    className="min-h-[44px] sm:min-h-[32px] px-2.5 rounded-lg border border-line text-[11px] font-medium text-ink-2 hover:text-ink hover:bg-paper-2 inline-flex items-center gap-1 transition-colors cursor-pointer shrink-0"
                  >
                    <Printer className="w-3.5 h-3.5" />
                    <span>Print</span>
                  </button>
                </div>

                {printed && (
                  <p
                    aria-live="polite"
                    className="mt-2 font-mono text-[11px] text-accent platform-pop-in"
                  >
                    Ready for A4 / 80mm thermal slip
                  </p>
                )}
              </motion.div>
            </AnimatePresence>
          </div>
        </PlatformReveal>

        <p className="mt-6 text-center text-[13px] text-ink-3">
          Screenshot of the live merchant console. Switch between Khalti &amp; COD packing slips.
        </p>
      </div>
    </section>
  );
}
