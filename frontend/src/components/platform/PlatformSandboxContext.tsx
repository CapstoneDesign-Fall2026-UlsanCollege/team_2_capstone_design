"use client";

import React, { createContext, useCallback, useContext, useMemo, useState } from "react";
import { slugifyStoreName } from "@/components/platform/StoreNameForm";

export const NEPAL_LOCATIONS: Record<string, Record<string, string[]>> = {
  Bagmati: {
    Kathmandu: ["04", "01", "03", "10", "16", "31"],
    Lalitpur: ["03", "01", "05", "15", "20"],
    Bhaktapur: ["02", "04", "06", "08"],
  },
  Gandaki: {
    Kaski: ["06", "01", "08", "11", "17"],
    Tanahun: ["02", "01", "05", "09"],
  },
  Koshi: {
    Morang: ["02", "01", "05", "09"],
    Ilam: ["01", "03", "07"],
  },
  Lumbini: {
    Rupandehi: ["04", "01", "06", "09"],
    Banke: ["02", "01", "08"],
  },
};

export const WEIGHT_VARIANTS = [
  { label: "250g", price: "Rs. 750" },
  { label: "500g", price: "Rs. 1,450" },
  { label: "1kg", price: "Rs. 2,750" },
] as const;

export interface SandboxOrder {
  id: string;
  customer: string;
  phone: string;
  ward: string;
  province: string;
  items: string;
  badge: string;
  paid: boolean;
  sentAt: number;
}

interface PlatformSandboxContextValue {
  storeName: string;
  setStoreName: (value: string) => void;
  resolvedSlug: string;
  province: string;
  district: string;
  ward: string;
  handleProvinceChange: (nextProvince: string) => void;
  handleDistrictChange: (nextDistrict: string) => void;
  setWard: (nextWard: string) => void;
  phone: string;
  setPhone: (nextPhone: string) => void;
  isPhoneValid: boolean;
  paymentMode: "khalti" | "cod";
  setPaymentMode: (mode: "khalti" | "cod") => void;
  variantIdx: number;
  setVariantIdx: (idx: number) => void;
  activeVariant: (typeof WEIGHT_VARIANTS)[number];
  sandboxOrder: SandboxOrder | null;
  sendTestOrder: () => void;
  previewStoreSlug: string | null;
  openStorePreview: (slug: string) => void;
  closeStorePreview: () => void;
}

function getStoreInitials(slug: string): string {
  if (!slug) return "SC";
  const parts = slug.split("-").filter(Boolean);
  if (parts.length >= 2) {
    return `${parts[0][0]}${parts[1][0]}`.toUpperCase();
  }
  return slug.slice(0, 2).toUpperCase();
}

const DEFAULT_FALLBACK: PlatformSandboxContextValue = {
  storeName: "",
  setStoreName: () => {},
  resolvedSlug: "",
  province: "Bagmati",
  district: "Kathmandu",
  ward: "04",
  handleProvinceChange: () => {},
  handleDistrictChange: () => {},
  setWard: () => {},
  phone: "9841234567",
  setPhone: () => {},
  isPhoneValid: true,
  paymentMode: "khalti",
  setPaymentMode: () => {},
  variantIdx: 1,
  setVariantIdx: () => {},
  activeVariant: WEIGHT_VARIANTS[1],
  sandboxOrder: null,
  sendTestOrder: () => {},
  previewStoreSlug: null,
  openStorePreview: () => {},
  closeStorePreview: () => {},
};

const PlatformSandboxContext = createContext<PlatformSandboxContextValue>(DEFAULT_FALLBACK);

export function PlatformSandboxProvider({ children }: { children: React.ReactNode }) {
  const [storeName, setStoreName] = useState("");
  const [province, setProvince] = useState("Bagmati");
  const [district, setDistrict] = useState("Kathmandu");
  const [ward, setWard] = useState("04");
  const [phone, setPhone] = useState("9841234567");
  const [paymentMode, setPaymentMode] = useState<"khalti" | "cod">("khalti");
  const [variantIdx, setVariantIdx] = useState(1);
  const [sandboxOrder, setSandboxOrder] = useState<SandboxOrder | null>(null);
  const [previewStoreSlug, setPreviewStoreSlug] = useState<string | null>(null);

  const openStorePreview = useCallback((slug: string) => {
    setPreviewStoreSlug(slug);
  }, []);

  const closeStorePreview = useCallback(() => {
    setPreviewStoreSlug(null);
  }, []);

  const resolvedSlug = useMemo(() => slugifyStoreName(storeName), [storeName]);
  const isPhoneValid = useMemo(
    () => /^(97|98)\d{8}$/.test(phone.replace(/[\s-]/g, "")),
    [phone]
  );
  const activeVariant = WEIGHT_VARIANTS[variantIdx] ?? WEIGHT_VARIANTS[1];

  const handleProvinceChange = useCallback((nextProvince: string) => {
    setProvince(nextProvince);
    const districts = Object.keys(NEPAL_LOCATIONS[nextProvince] ?? {});
    const firstDistrict = districts[0] ?? "Kathmandu";
    setDistrict(firstDistrict);
    const wards = NEPAL_LOCATIONS[nextProvince]?.[firstDistrict] ?? ["01"];
    setWard(wards[0] ?? "01");
  }, []);

  const handleDistrictChange = useCallback(
    (nextDistrict: string) => {
      setDistrict(nextDistrict);
      const wards = NEPAL_LOCATIONS[province]?.[nextDistrict] ?? ["01"];
      setWard(wards[0] ?? "01");
    },
    [province]
  );

  const sendTestOrder = useCallback(() => {
    const paid = paymentMode === "khalti";
    const initials = getStoreInitials(resolvedSlug);
    const cleanPhone = phone.trim() || "9841234567";
    const nextOrder: SandboxOrder = {
      id: `#${initials}-LIVE-01`,
      customer: "Your test order",
      phone: cleanPhone,
      ward: `Ward ${ward}, ${district}`,
      province: `${province} Province`,
      items: `1 × Nuwakot Heritage Roast (${activeVariant.label})`,
      badge: paid
        ? `PAID VIA KHALTI · ${activeVariant.price}`
        : `COLLECT CASH · ${activeVariant.price}`,
      paid,
      sentAt: Date.now(),
    };
    setSandboxOrder(nextOrder);

    if (typeof window !== "undefined") {
      const target = document.getElementById("orders");
      if (target) {
        const prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        target.scrollIntoView({
          behavior: prefersReduced ? "auto" : "smooth",
          block: "start",
        });
      }
    }
  }, [activeVariant.label, activeVariant.price, district, paymentMode, phone, province, resolvedSlug, ward]);

  const value = useMemo<PlatformSandboxContextValue>(
    () => ({
      storeName,
      setStoreName,
      resolvedSlug,
      province,
      district,
      ward,
      handleProvinceChange,
      handleDistrictChange,
      setWard,
      phone,
      setPhone,
      isPhoneValid,
      paymentMode,
      setPaymentMode,
      variantIdx,
      setVariantIdx,
      activeVariant,
      sandboxOrder,
      sendTestOrder,
      previewStoreSlug,
      openStorePreview,
      closeStorePreview,
    }),
    [
      storeName,
      resolvedSlug,
      province,
      district,
      ward,
      handleProvinceChange,
      handleDistrictChange,
      phone,
      isPhoneValid,
      paymentMode,
      variantIdx,
      activeVariant,
      sandboxOrder,
      sendTestOrder,
      previewStoreSlug,
      openStorePreview,
      closeStorePreview,
    ]
  );

  return (
    <PlatformSandboxContext.Provider value={value}>
      {children}
    </PlatformSandboxContext.Provider>
  );
}

export function usePlatformSandbox(): PlatformSandboxContextValue {
  return useContext(PlatformSandboxContext);
}
