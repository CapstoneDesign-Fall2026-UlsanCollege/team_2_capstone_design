import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it, vi } from "vitest";
import { NextRequest } from "next/server";
import { GET as getAuthMe, PATCH as patchAuthMe } from "../app/api/auth/me/route";
import { sanitizeExternalHttpUrl } from "./storefront-helpers";
import { sanitizeOptionalRedirectTarget } from "./merchant-guard";

describe("sanitizeExternalHttpUrl (#70)", () => {
  it("allows http and https external links", () => {
    expect(sanitizeExternalHttpUrl("https://instagram.com/shopcraft")).toBe(
      "https://instagram.com/shopcraft"
    );
    expect(sanitizeExternalHttpUrl("  http://facebook.com/shopcraft  ")).toBe(
      "http://facebook.com/shopcraft"
    );
  });

  it("blocks javascript:, data:, relative, and malformed URLs", () => {
    expect(sanitizeExternalHttpUrl("javascript:alert(1)")).toBeNull();
    expect(sanitizeExternalHttpUrl("JAVASCRIPT:alert(1)")).toBeNull();
    expect(sanitizeExternalHttpUrl("data:text/html,<script>alert(1)</script>")).toBeNull();
    expect(sanitizeExternalHttpUrl("/relative/path")).toBeNull();
    expect(sanitizeExternalHttpUrl("")).toBeNull();
    expect(sanitizeExternalHttpUrl(null)).toBeNull();
  });
});

describe("sanitizeOptionalRedirectTarget (#71)", () => {
  it("keeps safe relative same-origin paths", () => {
    expect(sanitizeOptionalRedirectTarget("/s/himalayan/checkout")).toBe("/s/himalayan/checkout");
    expect(sanitizeOptionalRedirectTarget("  /merchant/demo?tab=orders  ")).toBe(
      "/merchant/demo?tab=orders"
    );
  });

  it("blocks external redirects, protocol-relative URLs, backslashes, and schemes", () => {
    expect(sanitizeOptionalRedirectTarget("https://evil.com")).toBeNull();
    expect(sanitizeOptionalRedirectTarget("//evil.com/phish")).toBeNull();
    expect(sanitizeOptionalRedirectTarget("/\\evil.com")).toBeNull();
    expect(sanitizeOptionalRedirectTarget("javascript:alert(1)")).toBeNull();
    expect(sanitizeOptionalRedirectTarget("/foo\nbar")).toBeNull();
    expect(sanitizeOptionalRedirectTarget("")).toBeNull();
    expect(sanitizeOptionalRedirectTarget(null)).toBeNull();
  });
});

describe("Content-Security-Policy header (#81, #88)", () => {
  it("exports Content-Security-Policy with core hardening directives, https: images, and configured API origins", async () => {
    const prevDjango = process.env.DJANGO_API_ORIGIN;
    const prevBase = process.env.NEXT_PUBLIC_API_BASE_URL;
    const prevPublic = process.env.NEXT_PUBLIC_API_URL;
    process.env.DJANGO_API_ORIGIN = "https://django.example.com/";
    process.env.NEXT_PUBLIC_API_BASE_URL = "https://django.example.com";
    process.env.NEXT_PUBLIC_API_URL = "https://public-api.example.com/";
    try {
      vi.resetModules();
      const freshConfig = (await import("../../next.config")).default;
      const headerRules = await freshConfig.headers?.();
      expect(headerRules?.length).toBeGreaterThan(0);
      const rootRule = headerRules?.find((r) => r.source === "/(.*)");
      const csp = rootRule?.headers.find((h) => h.key === "Content-Security-Policy")?.value ?? "";
      expect(csp).toContain("object-src 'none'");
      expect(csp).toContain("frame-ancestors 'self'");
      expect(csp).toContain("https://accounts.google.com/gsi/client");
      expect(csp).toContain("img-src 'self' data: blob: https:");
      const connectSrcDirective = csp
        .split(";")
        .map((part) => part.trim())
        .find((part) => part.startsWith("connect-src "));
      expect(connectSrcDirective).toContain("https://django.example.com");
      expect(connectSrcDirective).toContain("https://public-api.example.com");
      expect(connectSrcDirective?.match(/https:\/\/django\.example\.com/g)?.length).toBe(1);
    } finally {
      if (prevDjango === undefined) delete process.env.DJANGO_API_ORIGIN;
      else process.env.DJANGO_API_ORIGIN = prevDjango;
      if (prevBase === undefined) delete process.env.NEXT_PUBLIC_API_BASE_URL;
      else process.env.NEXT_PUBLIC_API_BASE_URL = prevBase;
      if (prevPublic === undefined) delete process.env.NEXT_PUBLIC_API_URL;
      else process.env.NEXT_PUBLIC_API_URL = prevPublic;
    }
  }, 15_000);
});

describe("/api/auth/me proxy (#87)", () => {
  it("treats 401/403 as logged out, surfaces 503 on 5xx/network failure, and forwards Origin/Referer on PATCH", async () => {
    const prevOrigin = process.env.DJANGO_API_ORIGIN;
    process.env.DJANGO_API_ORIGIN = "https://api.example.com";
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    try {
      fetchSpy.mockResolvedValueOnce(new Response("{}", { status: 401 }));
      const unauthRes = await getAuthMe(new NextRequest("https://shop.example.com/api/auth/me"));
      expect(unauthRes.status).toBe(200);
      expect(await unauthRes.json()).toEqual({ authenticated: false, user: null });

      fetchSpy.mockResolvedValueOnce(new Response("upstream error", { status: 502 }));
      const badGwRes = await getAuthMe(new NextRequest("https://shop.example.com/api/auth/me"));
      expect(badGwRes.status).toBe(503);

      fetchSpy.mockRejectedValueOnce(new Error("connect ECONNREFUSED"));
      const netErrRes = await getAuthMe(new NextRequest("https://shop.example.com/api/auth/me"));
      expect(netErrRes.status).toBe(503);

      fetchSpy.mockResolvedValueOnce(
        new Response(JSON.stringify({ authenticated: true, user: { full_name: "Updated" } }), { status: 200 })
      );
      const patchRes = await patchAuthMe(
        new NextRequest("https://shop.example.com/api/auth/me", {
          method: "PATCH",
          headers: {
            cookie: "sessionid=abc; csrftoken=xyz",
            "x-csrftoken": "xyz",
            origin: "https://shop.example.com",
            referer: "https://shop.example.com/account",
            "content-type": "application/json",
          },
          body: JSON.stringify({ full_name: "Updated" }),
        })
      );
      expect(patchRes.status).toBe(200);
      const patchCall = fetchSpy.mock.calls.at(-1);
      const forwardedHeaders = patchCall?.[1]?.headers as Record<string, string>;
      expect(forwardedHeaders["origin"]).toBe("https://shop.example.com");
      expect(forwardedHeaders["referer"]).toBe("https://shop.example.com/account");
      expect(forwardedHeaders["x-csrftoken"]).toBe("xyz");
      expect(forwardedHeaders["cookie"]).toContain("sessionid=abc");
    } finally {
      fetchSpy.mockRestore();
      if (prevOrigin === undefined) {
        delete process.env.DJANGO_API_ORIGIN;
      } else {
        process.env.DJANGO_API_ORIGIN = prevOrigin;
      }
    }
  });
});

describe("CheckoutForm customer lookup (#89)", () => {
  it("passes lookupOnly: true when prefilling checkout so browsing/entering checkout does not provision Customer records", () => {
    const checkoutSource = readFileSync(
      join(process.cwd(), "src/components/storefront/CheckoutForm.tsx"),
      "utf8"
    );
    expect(checkoutSource).toContain("fetchStorefrontAccount(store.slug, { lookupOnly: true })");
    expect(checkoutSource).not.toContain("fetchStorefrontAccount(store.slug)");
  });
});

describe("PDP SSR malformed percent encoding (#90)", () => {
  it("runs decodeURIComponent inside try/catch so malformed % sequences do not trigger 500 URIError", () => {
    const pdpSource = readFileSync(
      join(process.cwd(), "src/app/s/[storeSlug]/products/[productId]/page.tsx"),
      "utf8"
    );
    const tryIdx = pdpSource.indexOf("try {");
    const decodeIdx = pdpSource.indexOf("decodeURIComponent(productIdOrSlug)");
    expect(tryIdx).toBeGreaterThan(-1);
    expect(decodeIdx).toBeGreaterThan(tryIdx);
  });
});
