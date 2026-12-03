# SkillPulse — UI/UX & Responsiveness QA Report

**Audit Date:** `2026-11-30`  
**Design System Preserved:** Light neumorphism (`#e9eef5` surface, `#202b3b` primary ink, `#778397` muted ink, `#547bf3` blue, `#8d79ed` violet, `#62cbb8` mint, DM Sans / Manrope typography, 3D orbital hero, GSAP/CSS scroll reveals, reduced-motion support).

## 1. Six-Viewport Responsive Test Matrix

| Test ID | Viewport | Route | Horizontal Overflow | Console Errors | Failed Requests | Status | Evidence |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| UI-01 | `1920 × 1080` | `/` | None | 0 | 0 | **PASS** | [`step_4_shot_1_overview_1920x1080.png`](file:///C:/Projects/SkillPulse/reports/qa/baseline/step_4_shot_1_overview_1920x1080.png) |
| UI-02 | `1440 × 900` | `/` | None | 0 | 0 | **PASS** | [`step_62_shot_2_overview_1440x900_reverify.png`](file:///C:/Projects/SkillPulse/reports/qa/final/step_62_shot_2_overview_1440x900_reverify.png) |
| UI-03 | `1280 × 800` | `/` | None | 0 | 0 | **PASS** | [`step_8_shot_1_overview_1280x800.png`](file:///C:/Projects/SkillPulse/reports/qa/baseline/step_8_shot_1_overview_1280x800.png) |
| UI-04 | `768 × 1024` | `/` | None (hamburger nav active) | 0 | 0 | **PASS** | [`step_10_shot_1_overview_768x1024.png`](file:///C:/Projects/SkillPulse/reports/qa/baseline/step_10_shot_1_overview_768x1024.png) |
| UI-05 | `430 × 932` | `/` | **Fixed** (None) | 0 | 0 | **PARTIAL** | Overflow fixed; floating card still overlaps pills at `430px` (BUG-07) |
| UI-06 | `375 × 812` | `/` | 16px hero right-padding overflow | 0 | 0 | **FAIL (Pre-existing)** | Floating cards hidden (no overlap); 16px hero right overflow remains in `components.css` (BUG-07) |
| UI-07 | `1440 × 900` | `/clustering` | None | 0 | 0 | **PASS** | All 5 clusters in scatter legend & profiles table ([`step_64_shot_1_clustering_1440x900_reverify.png`](file:///C:/Projects/SkillPulse/reports/qa/final/step_64_shot_1_clustering_1440x900_reverify.png)) |
| UI-08 | `375 × 812` | `/clustering` | None (tables scroll cleanly inside wrapper) | 0 | 0 | **PASS** | [`step_24_shot_1_clustering_375x812.png`](file:///C:/Projects/SkillPulse/reports/qa/baseline/step_24_shot_1_clustering_375x812.png) |

## 2. Accessibility & Interaction Audit

- **Semantic HTML & ARIA:** Verified `<main>`, `<nav>`, `aria-pressed="true"` on role buttons, focus-visible styles on `.universe-node-btn`, and `@media (prefers-reduced-motion: reduce)` support in `responsive.css`.
- **Non-Color Cluster Encoding:** Cluster groups on `/clustering` display both color-coded scatter points and explicit `C0`–`C4` IDs + text labels in legends and tables.
- **Interactive Controls Tested:** City filter (`Bangalore -> 9,415 tech jobs`), skill search (`Docker -> 666 postings`), trend toggle (`Docker` active skills `4 -> 5`), role selector (`ML / AI Engineer`), `/skills -> /explorer` & `/cities -> /geography` redirects, and 404 fallback (`NotFound.jsx`).


---

## Final 10-Viewport Verification (`2026-11-30`)

Following the minimal `.universe-stage` / `.universe-insights` remediation in [`SkillUniverse3D.jsx`](file:///C:/Projects/SkillPulse/frontend/src/components/3d/SkillUniverse3D.jsx) and mobile-only rules in [`responsive.css`](file:///C:/Projects/SkillPulse/frontend/src/styles/responsive.css), all **10/10 viewports** (`320×640`, `360×800`, `375×812`, `390×844`, `414×896`, `430×932`, `768×1024`, `1280×800`, `1440×900`, `1920×1080`) passed with **`0px` horizontal overflow**, **`0` floating-card/pill overlap**, **`0` console errors**, and **`0` failed network requests**. Evidence archived in [`reports/qa/final/`](file:///C:/Projects/SkillPulse/reports/qa/final/).
