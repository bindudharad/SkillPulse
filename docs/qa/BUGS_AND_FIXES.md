# SkillPulse — Bugs & Fixes Log

**Last Updated:** `2026-11-30`  
*(Preserves prior QA fixes BUG-01 through BUG-06 and appends newly detected & verified QA fixes BUG-07 through BUG-09.)*

| Bug ID | Module | Severity | Description | Root Cause | Fix Applied | Files Involved | Retest Status |
| :--- | :--- | :---: | :--- | :--- | :--- | :--- | :---: |
| **BUG-01** | Frontend Routing | Medium | Invalid routes showed blank page | Missing wildcard 404 route | Added `NotFound.jsx` catch-all route | `App.jsx`, `NotFound.jsx` | **FIXED & PASS** |
| **BUG-02** | Backend `/api/overview` | Medium | Filtered `top_skills` ignored active filter | Unfiltered aggregation | Scoped `top_skills` to filtered job subset | `backend/services/` | **FIXED & PASS** |
| **BUG-03** | Forecasting Page | Low | Forecasting readiness copy needed exact 2-snapshot explanation | Generic message | Updated honest 2-snapshot readiness notice | `Forecasting.jsx` | **FIXED & PASS** |
| **BUG-04** | `IndiaCityMap.jsx` | Low | Bangalore / Chennai map labels overlapped | Adjacent coordinates | Offset SVG label anchors cleanly | `IndiaCityMap.jsx` | **FIXED & PASS** |
| **BUG-05** | 3D Orbital Hero | Low | `TensorFlow` spacing & `375px` eyebrow wrap | Tight node offset | Adjusted node positioning | `OrbitalSkillVisual.jsx` | **FIXED & PASS** |
| **BUG-06** | Backend `/api/salaries` | Low | Experience bands sorted alphabetically | Missing numeric sort key | Sorted ascending by experience band | `backend/services/` | **FIXED & PASS** |
| **BUG-07** | Mobile Hero (`430×932`, `375×812`) | Medium | Horizontal overflow (~40px at `430px`, ~94.4px at `375px`) & floating card overlap with `TensorFlow`/`Python` pills | Pre-existing hero container & floating-card breakpoint rules | Added mobile-only `@media (max-width: 430px)` rules in `responsive.css` (without modifying `components.css`/`global.css`) | `frontend/src/styles/responsive.css` | **PARTIALLY FIXED** (`430×932` overflow **PASS**; `430px` floating card overlap & `375px` 16px right padding remain in untouched `components.css`) |
| **BUG-08** | Backend `/api/ml/skill-clusters` | Medium | Initial `/clustering` scatter legend showed only 2 of 5 clusters (`C0`, `C1`) | `sub.head(300)` sliced `skill_cluster_assignments.csv` ordered by `cluster_id` | Implemented stratified top-`N` per cluster ordered by `job_count` descending | `backend/services/clustering_service.py` | **FIXED & PASS** (all 5 clusters `[0,1,2,3,4]` appear in scatter legend) |
| **BUG-09** | Frontend Routing (`/skills`, `/cities`) | Low | Direct navigation to `/skills` or `/cities` hit 404 instead of `/explorer` or `/geography` | Only `/explorer` and `/geography` were registered | Added `<Navigate>` redirect aliases for `/skills` and `/cities` | `frontend/src/App.jsx` | **FIXED & PASS** |


---

## Final Remediation Update (`2026-11-30`)

- **BUG-07 Status Updated to `FIXED & PASS`:** Wrapped the 3D orbital stage (`.universe-stage`) and floating insight cards (`.universe-insights`) in [`SkillUniverse3D.jsx`](file:///C:/Projects/SkillPulse/frontend/src/components/3d/SkillUniverse3D.jsx) and added mobile-only `<= 600px` / `<= 360px` rules in [`responsive.css`](file:///C:/Projects/SkillPulse/frontend/src/styles/responsive.css) (keeping `display: contents` on `> 600px` for zero desktop/tablet change). Verified **10/10 viewports PASS** (`320×640` through `1920×1080`, `scrollDelta = 0`, `anyPillOverlap = false`, `0` console/network errors). Evidence: [`reports/qa/final/`](file:///C:/Projects/SkillPulse/reports/qa/final/).
