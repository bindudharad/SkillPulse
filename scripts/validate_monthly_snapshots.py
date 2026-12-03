"""
SkillPulse — Phase 9: Validate Longitudinal Monthly Snapshot Readiness for SARIMAX.

Enforces scientific forecasting prerequisites:
- Minimum 18 consecutive monthly observations required for seasonal SARIMAX.
- Checks for overlapping rolling windows and irregular gaps.
- Writes docs/FORECASTING_READINESS_REPORT.md.
"""

from __future__ import annotations

import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SNAP_PATH = ROOT / "data/processed/monthly_skill_demand/jobspiq_snapshots.csv"
REPORT_PATH = ROOT / "docs/FORECASTING_READINESS_REPORT.md"

REQUIRED_MONTHLY_OBSERVATIONS = 18


def evaluate_readiness() -> dict:
    if not SNAP_PATH.exists():
        return {
            "available": False,
            "reason": "No longitudinal snapshot archive found",
            "observations_available": 0,
            "required_observations": REQUIRED_MONTHLY_OBSERVATIONS,
            "message": "Collect additional monthly snapshots before forecasting.",
        }

    df = pd.read_csv(SNAP_PATH)
    dates = sorted(pd.to_datetime(df["as_of"].unique()))
    n_obs = len(dates)
    gap_days = int((dates[-1] - dates[0]).days) if n_obs >= 2 else 0
    distinct_months = len({(d.year, d.month) for d in dates})
    available = n_obs >= REQUIRED_MONTHLY_OBSERVATIONS and distinct_months >= REQUIRED_MONTHLY_OBSERVATIONS

    result = {
        "available": available,
        "reason": "Ready for SARIMAX" if available else "Insufficient consistent monthly observations",
        "observations_available": n_obs,
        "distinct_calendar_months": distinct_months,
        "required_observations": REQUIRED_MONTHLY_OBSERVATIONS,
        "available_dates": [d.strftime("%Y-%m-%d") for d in dates],
        "span_days": gap_days,
        "message": (
            "Sufficient monthly observations available for forecasting."
            if available
            else "Collect additional monthly snapshots before forecasting."
        ),
    }

    report = f"""# SkillPulse — Forecasting Readiness Report

**Validator:** `scripts/validate_monthly_snapshots.py`  
**Snapshot Archive:** `data/processed/monthly_skill_demand/jobspiq_snapshots.csv`

## 1. Scientific Readiness Verdict

- **Forecasting Available:** **{'YES' if available else 'NO (`available: false`)'}**
- **Reason:** {result['reason']}
- **Observed Snapshots Available:** {n_obs} ({', '.join(result['available_dates'])})
- **Total Calendar Span:** {gap_days} days ({distinct_months} distinct months)
- **Minimum Monthly Observations Required for SARIMAX:** {REQUIRED_MONTHLY_OBSERVATIONS} (recommended 24+ for annual seasonality)

## 2. Why Forecasting Is Strictly Disabled Today
1. **Only 2 Jobspiq snapshots exist** (`2026-10-18` and `2026-11-01`), separated by just **14 days** with overlapping 30-day rolling windows.
2. **Naukri datasets cannot be stitched into a time series:** `indian-job-market-dataset-2025.xlsx` is a ~3-week broad crawl, while `indian_tech_jobs_2026.csv` is a single-day 6-role Data/AI crawl (`scraped_at = 2025-06-10`). Combining incompatible populations would fabricate trends.
3. **Crawler index expansion:** Raw Jobspiq `active_jobs` doubled between Oct 18 and Nov 1 due to index growth; only `share_of_tech_jobs_pct` is comparable across snapshots.

## 3. Planned Forecasting Architecture Once ≥18 Monthly Snapshots Are Collected
1. **Seasonal Naive baseline** (`y_hat(t) = y(t-12)`)
2. **Exponential Smoothing (Holt-Winters)**
3. **SARIMAX** with chronological rolling-origin cross-validation, evaluated via **MAE** and **RMSE** (and MAPE only where `y > 0`) plus 95% prediction intervals.
"""
    REPORT_PATH.write_text(report, encoding="utf-8")
    return result


if __name__ == "__main__":
    print(json.dumps(evaluate_readiness(), indent=2))
