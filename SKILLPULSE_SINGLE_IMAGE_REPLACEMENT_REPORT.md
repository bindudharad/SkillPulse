# SKILLPULSE – SINGLE HERO IMAGE REPLACEMENT REPORT

**Date:** 2026-12-16  
**Scope:** Single image replacement on the SkillPulse homepage hero section (`frontend/src/pages/Overview.jsx`), preserving all other homepage images, charts, animations, and content.

---

## 1. Original Image Identified & Preserved on Disk
- **Replaced Element:** Homepage hero image inside `.plumb-scan-frame` (`frontend/src/pages/Overview.jsx`)
- **Previous File:** `frontend/public/images/hero-signal.jpg` (crystal/prism graphic, `864 × 1152 px`, aspect ratio `0.75`) — **preserved on disk, not deleted**.
- **All Other Images Preserved Untouched:** `card-tech-hubs.jpg`, `card-ml-clusters.jpg`, and `card-salary-intel.jpg` remain identical in `#showcase` and returned `HTTP 200` during verification.

## 2. Replacement Photograph Details & Attribution
- **Local Asset:** `frontend/public/images/hero-engineer.jpg`
- **Original Source Page:** https://www.pexels.com/photo/person-in-brown-long-sleeve-shirt-typing-on-a-keyboard-9553909/
- **Direct Download URL:** https://images.pexels.com/photos/9553909/pexels-photo-9553909.jpeg?auto=compress&cs=tinysrgb&w=1200
- **Photographer:** **Mikhail Fesenko** (https://www.pexels.com/@usehex/)
- **License:** Free to use under the **Pexels License** (https://www.pexels.com/license/ — commercial & academic use permitted, no attribution required, attributed cleanly here and in project docs).
- **Subject:** Software engineer typing at a dark dual-monitor workstation displaying Python C-API code (`PyObject*`) and live terminal telemetry (`htop`) in moody neutral lighting.

## 3. Image & Container Dimensions Comparison
- **Original Image (`hero-signal.jpg`):** `864 × 1152 px` (ratio `0.75`, portrait)
- **Replacement Image (`hero-engineer.jpg`):** `1200 × 1800 px` (ratio `0.667`, portrait; original Pexels upload `4000 × 6000 px`)
- **CSS Fit Rules Applied (`frontend/src/styles/components.css`):**
  - `.plumb-scan-frame`: `aspect-ratio: 3 / 4; max-width: clamp(320px, 27vw, 400px); max-height: 540px; border-radius: 14px; overflow: hidden;`
  - `.plumb-scan-frame img`: `width: 100%; height: 100%; object-fit: cover; object-position: center 22%;` (keeps the engineer's head and both code/telemetry screens framed cleanly above the floating `.scan-finding-card`).

### Measured Container Bounding Boxes Across Laptop Viewports
| Laptop Viewport | `.plumb-scan-frame` | `<img>` Rendered Size | Horizontal Overflow |
|---|---|---|---|
| **`1366 × 768`** | `368.93 × 491.90 px` | `367.33 × 490.30 px` | None (`1357.6 <= 1366`) |
| **`1440 × 900`** | `388.80 × 518.40 px` | `387.20 × 516.80 px` | None (`1431.2 <= 1440`) |
| **`1536 × 864`** | `400.00 × 533.33 px` | `398.40 × 531.73 px` | None (`1527.2 <= 1536`) |

## 4. Files Modified
- `frontend/public/images/hero-engineer.jpg` *(added)*
- `frontend/src/pages/Overview.jsx` *(updated ONLY the hero `<img>` `src` and `alt`)*
- `frontend/src/styles/components.css` *(tuned `.plumb-scan-frame` max-width/max-height and `object-position: center 22%`)*

## 5. Verification Screenshots & Build Results
- **BEFORE (`1440 × 900`):** `C:\Users\Bindudhara D\.gemini\antigravity\brain\9b0fd52e-3230-424d-8bbb-6a4d831fb11b\browser_evidence\fdffbe89-4f96-48ce-9f07-21ab75e94814\final_step_4.png`
- **AFTER (`1366 × 768`, `1440 × 900`, `1536 × 864`, `#showcase`):** Verified with zero JS console errors, `HTTP 200` on all 4 homepage images, and working hero CTAs (`Try Salary Estimator` → `/salaries`, `Observed Job-Market Data` → `#live-dashboard`). Latest host-verified screenshot: `C:\Users\Bindudhara D\.gemini\antigravity\brain\9b0fd52e-3230-424d-8bbb-6a4d831fb11b\browser_evidence\0960c194-6a04-479b-b5fb-7dfcdb44aa05\final_step_12.png`
- **`npm run lint`:** **0 errors** (1 pre-existing warning in `FilterContext.jsx`)
- **`npm run build`:** **PASSED** (`vite build` succeeded in `14.39s`)
