# SKILLPULSE – FINAL CORRECTION & QA REPORT

**Date:** 2026-12-16  
**Final Readiness Verdict:** **READY FOR FACULTY DEMONSTRATION**

---

## 1. Summary of Issues Identified, Confirmed & Fixed

| Area | Finding | Classification | Verification Evidence |
|---|---|---|---|
| **K-Means Metric Consistency** | `0.2525` (Overview/Registry) vs `0.2549` (Clustering) | **FIXED AND VERIFIED** | Single authoritative source `reports/ml/kmeans_evaluation.json` (`0.2549`, ARI `0.9755`, Inertia `4,992.21`) verified identically across `/`, `/clustering`, and `/models` in live browser QA. |
| **Salary Model Train/Serve Feature Parity** | v1.0.0 used `company_rating` / `company_reviews_count` not collected in UI | **FIXED AND VERIFIED** | Upgraded to Option A Inference-Pure `v1.1.0` (`XGBRegressor_Tuned`, 0 train-serve skew): Held-out Test (`n=1,253`) **MAE `₹3.773 LPA`**, **RMSE `₹6.169 LPA`**, **R² `0.6114`**, **80% Conformal PI `78.93%`**. |
| **Salary Estimator Live Workflow** | Live prediction not shown in prior video | **FIXED AND VERIFIED** | Live browser + Flask test (`Data Engineer`, Bangalore, `3–6 yrs`, Hybrid, `Python, SQL, AWS`) → **`₹14.08 LPA`** (`₹8.91 – ₹22.90 LPA`), `HTTP 200`, `XGBRegressor_Tuned v1.1.0`. Added `pointer-events: none` on `.btn-wipe::before`. |
| **Skill-to-Role Recommender Live Workflow** | Live Top-3 not shown in prior video; score labeling | **FIXED AND VERIFIED** | Live browser + Flask test (`Python, SQL, Machine Learning, Pandas, TensorFlow, AWS`, `2–3 yrs`, Hybrid) → **#1 `Data Scientist` (`Model Score: 86.8%`)**, **#2 `ML / AI Engineer` (`10.7%`)**, **#3 `Other Tech` (`1.6%`)**. Explicitly labeled `Model Score` (not calibrated probability) with rare-class note. |
| **Homepage Copy & Marketing Claims** | Awkward hero text & `"Live Market Telemetry"` / `"shifts every quarter"` | **FIXED AND VERIFIED** | Updated in `Overview.jsx` and verified live in browser (`"TECHNICAL SKILLS ANALYZED THROUGH DATA*"`, `"Observed Job-Market Data"`, `"TECHNOLOGY HIRING CHANGES. TRACK THE SIGNALS."`). |
| **Dataset & ESCO Wording** | `18,468` skills vs `13,896` ESCO; `32,438` deduplicated vs near-duplicates | **FIXED AND VERIFIED** | Updated to `"18,468 project-normalized skill records (mapped against ESCO v1.1.1 where applicable)"` and `"32,438 cleaned job records"`. |
| **Forecasting Snapshot Clarity** | `2 / 18 monthly` ambiguous for 14-day interval | **FIXED AND VERIFIED** | Updated `Forecasting.jsx` & `Overview.jsx` to state `"2 snapshot dates available"`, `"18 October 2026 – 1 November 2026"`, `"14 days"`, `"18 consistent monthly observations required"`. Gate preserved. |
| **Geographic Chart Accuracy** | Coordinate scatter lacked India basemap | **FIXED AND VERIFIED** | Renamed to `"Geocoded City Distribution"` across `/` and `/geography` with honest WGS84 coordinate description (no fake borders). |
| **Mobile Responsive Overflow (`390×844`)** | Marquee & quartile table cards caused horizontal scroll at `390px` | **FIXED BUT NOT RE-TESTED IN BROWSER** | Fixed via `overflow-x: clip` on `html, body`, `min-width: 0; max-width: 100%` on `.neu-card`, and `max-width: 100%` on `.table-wrap`; verified by clean `eslint` + `vite build`. |
| **SARIMAX Forecasting & Emerging Skills** | Only 2 snapshot dates available | **REQUIRES EXTERNAL DATA** | 18-month gate preserved; `ml/forecasting.py` and `ml/emerging_skills.py` ready for future monthly snapshots. |

---

## 2. Files Modified in This Final Correction Phase
- `ml/registry.py` — Authoritative K-Means metrics from `reports/ml/kmeans_evaluation.json`.
- `scripts/train_salary_model.py` — Upgraded to Option A Inference-Pure `v1.1.0` (`XGBRegressor_Tuned`), regenerated `models/saved_models/salary_predictor.joblib`, metadata, evaluation JSON, comparison CSV, and plots.
- `frontend/src/pages/Overview.jsx` — K-Means `0.2549`, homepage copy, ESCO/dataset wording, `Geocoded City Distribution`, Forecasting 14-day clarity.
- `frontend/src/pages/Forecasting.jsx` — Exact 2 snapshot dates / 14-day interval / 18 monthly observations wording.
- `frontend/src/pages/GeographicAnalysis.jsx` — Renamed to `Geocoded City Distribution`.
- `frontend/src/pages/ModelPerformance.jsx` — Added K-Means `0.2549` / ARI `0.9755` display, Top 12 Salary Features, and all 19 Per-Role F1 rows.
- `frontend/src/components/ml/RoleRecommenderWidget.jsx` — Explicit rare-class limitation note.
- `frontend/src/components/layout/MobileMenu.jsx` & `navItems.js` — Accurate cleaned-records & ESCO wording.
- `frontend/src/styles/global.css` & `components.css` — Mobile `overflow-x: clip`, `.neu-card` `min-width: 0`, `.btn-wipe::before` `pointer-events: none`.
- `docs/final_submission/FINAL_DEMO_CHECKLIST.md`, `FINAL_DEMO_STARTUP_GUIDE.md`, `FINAL_ISSUES_RESOLVED.md`.

---

## 3. Test, Build & E2E Verification Summary
- **`pytest tests/ -v`:** **27 / 27 PASSED** (`0` failed, `38.97s`).
- **`npm run lint`:** **0 errors** (1 pre-existing warning in `FilterContext.jsx`).
- **`npm run build`:** **PASSED**.
- **Live Browser E2E (Flask `:5000` + React `:5173`):** **0 JS console errors**, **0 failed HTTP requests**, live Salary prediction (`₹14.08 LPA`) and live Top-3 Role recommendation (`Data Scientist 86.8%`, `ML / AI Engineer 10.7%`, `Other Tech 1.6%`) verified end-to-end.
