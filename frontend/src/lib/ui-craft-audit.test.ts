import fs from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";

const FRONTEND_ROOT = path.resolve(__dirname, "..", "..");
const SRC_ROOT = path.join(FRONTEND_ROOT, "src");

function collectUiFiles(dir: string): string[] {
  if (!fs.existsSync(dir)) return [];
  const results: string[] = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      results.push(...collectUiFiles(full));
    } else if (
      entry.isFile() &&
      /\.(tsx?|css)$/.test(entry.name) &&
      !entry.name.includes(".test.")
    ) {
      results.push(full);
    }
  }
  return results;
}

function readSrc(relPath: string): string {
  return fs.readFileSync(path.join(SRC_ROOT, relPath), "utf-8");
}

describe("UI/UX Human Craft & Anti-AI Audit", () => {
  const uiFiles = [
    ...collectUiFiles(path.join(SRC_ROOT, "app")),
    ...collectUiFiles(path.join(SRC_ROOT, "components")),
  ];

  it("contains zero banned AI buzzwords or draft leaks in UI copy", () => {
    const bannedPatterns = [
      /\bseamless(?:ly)?\b/i,
      /\bcutting-edge\b/i,
      /\bempower(?:ing|s)?\b/i,
      /\brevolutioniz(?:e|ing|ed)\b/i,
      /\bgame-changer\b/i,
      /\bdelve\b/i,
      /have been provisioned/i,
      /Midterm Vertical Slice/i,
      /PWA Offline Resilience/i,
      /Technical Pillar \d+/i,
    ];

    for (const filePath of uiFiles) {
      const rel = path.relative(SRC_ROOT, filePath).replace(/\\/g, "/");
      const content = fs.readFileSync(filePath, "utf-8");
      for (const pattern of bannedPatterns) {
        expect(content, `${rel} matched ${pattern}`).not.toMatch(pattern);
      }
    }
  });

  it("contains zero AI-slop icon clichés (Sparkles, Wand2, PartyPopper) in UI files", () => {
    const bannedIcons = [/\bSparkles\b/, /\bWand2\b/, /\bPartyPopper\b/];
    for (const filePath of uiFiles) {
      const rel = path.relative(SRC_ROOT, filePath).replace(/\\/g, "/");
      const content = fs.readFileSync(filePath, "utf-8");
      for (const icon of bannedIcons) {
        expect(content, `${rel} contains ${icon}`).not.toMatch(icon);
      }
    }
  });

  it("contains zero decorative emoji icons in TSX UI files", () => {
    const bannedEmojis = ["📍", "📞", "🚀", "✨", "🔥", "🎉"];
    for (const filePath of uiFiles) {
      if (!filePath.endsWith(".tsx")) continue;
      const rel = path.relative(SRC_ROOT, filePath).replace(/\\/g, "/");
      const content = fs.readFileSync(filePath, "utf-8");
      for (const emoji of bannedEmojis) {
        expect(content, `${rel} contains emoji ${emoji}`).not.toContain(emoji);
      }
    }
  });

  it("removes ambient sun-glow, dust-mote, fake caret, and mouse-parallax gimmicks from platform hero", () => {
    const platformCss = readSrc("app/(platform)/platform.css");
    const heroTsx = readSrc("components/platform/HomeInteractiveTop.tsx");
    const storeNameFormTsx = readSrc("components/platform/StoreNameForm.tsx");

    const bannedTokens = [
      "platform-hero-sun",
      "platform-hero-mote",
      "platformDustFloat",
      "platformSunSweep",
      "platform-caret-blink",
      "platform-cinema-parallax",
    ];

    for (const token of bannedTokens) {
      expect(platformCss).not.toContain(token);
      expect(heroTsx).not.toContain(token);
      expect(storeNameFormTsx).not.toContain(token);
    }
  });

  it("avoids bouncy hover:-translate-y lifts on non-interactive platform cards", () => {
    const capabilityMatrix = readSrc("components/platform/CapabilityMatrix.tsx");
    const dashboardMockup = readSrc("components/platform/DashboardMockupPreview.tsx");

    expect(capabilityMatrix).not.toMatch(/hover:-translate-y-/);
    expect(dashboardMockup).not.toMatch(/hover:-translate-y-/);
  });

  it("honors each theme's real card and control border radii in ThemeTemplateStudio", () => {
    const studio = readSrc("components/platform/ThemeTemplateStudio.tsx");
    expect(studio).toContain("theme.radius.card");
    expect(studio).toContain("theme.radius.control");
    expect(studio).not.toContain("rounded-[22px]");
  });

  it("renders /merchant workspace chooser on the neutral .console surface without glassmorphism", () => {
    const merchantIndex = readSrc("app/merchant/page.tsx");
    expect(merchantIndex).toContain("console min-h-dvh");
    expect(merchantIndex).not.toContain("#09090B");
    expect(merchantIndex).not.toContain("backdrop-blur-md");
  });

  it("avoids duplicate unicode checkmarks alongside Lucide Check in ProductDetailView", () => {
    const pdp = readSrc("components/storefront/ProductDetailView.tsx");
    expect(pdp).not.toContain("Added to bag ✓");
    expect(pdp).not.toContain('"Added ✓"');
  });
});
