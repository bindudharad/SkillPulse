# SkillPulse — Forecasting Readiness Report

**Validator:** `scripts/validate_monthly_snapshots.py`  
**Snapshot Archive:** `data/processed/monthly_skill_demand/jobspiq_snapshots.csv`

## 1. Scientific Readiness Verdict

- **Forecasting Available:** **NO (`available: false`)**
- **Reason:** Insufficient consistent monthly observations
- **Observed Snapshots Available:** 2 (2026-10-18, 2026-11-01)
- **Total Calendar Span:** 14 days (2 distinct months)
- **Minimum Monthly Observations Required for SARIMAX:** 18 (recommended 24+ for annual seasonality)

## 2. Why Forecasting Is Strictly Disabled Today
1. **Only 2 Jobspiq snapshots exist** (`2026-10-18` and `2026-11-01`), separated by just **14 days** with overlapping 30-day rolling windows.
2. **Naukri datasets cannot be stitched into a time series:** `indian-job-market-dataset-2025.xlsx` is a ~3-week broad crawl, while `indian_tech_jobs_2026.csv` is a single-day 6-role Data/AI crawl (`scraped_at = 2025-06-10`). Combining incompatible populations would fabricate trends.
3. **Crawler index expansion:** Raw Jobspiq `active_jobs` doubled between Oct 18 and Nov 1 due to index growth; only `share_of_tech_jobs_pct` is comparable across snapshots.

## 3. Planned Forecasting Architecture Once ≥18 Monthly Snapshots Are Collected
1. **Seasonal Naive baseline** (`y_hat(t) = y(t-12)`)
2. **Exponential Smoothing (Holt-Winters)**
3. **SARIMAX** with chronological rolling-origin cross-validation, evaluated via **MAE** and **RMSE** (and MAPE only where `y > 0`) plus 95% prediction intervals.
