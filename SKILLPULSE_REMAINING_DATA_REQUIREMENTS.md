# SKILLPULSE – REMAINING DATA REQUIREMENTS

**Date:** 2026-12-14

While SkillPulse's cross-sectional ML models (`salary_predictor`, `role_classifier`, `skill_demand_kmeans`) are fully trained, evaluated, and deployed, **two core objectives remain genuinely blocked by longitudinal data availability**:

1. **Future Skill Demand Forecasting (`SARIMAX` / `ExponentialSmoothing`):**
   - **Current State:** `data/processed/monthly_skill_demand/jobspiq_snapshots.csv` contains only **`2` distinct snapshot dates** (`2026-10-18` and `2026-11-01`).
   - **Required:** **`16` additional monthly snapshots** (`>= 18` total) to unlock the existing gate in `backend/services/forecast_service.py` and `ml/forecasting.py`.
   - **Ready Infrastructure:** `ml/forecasting.py` (`ingest_snapshot_file`, `validate_snapshot_dataframe`, `evaluate_forecast_series`) is already implemented and tested.

2. **Supervised Emerging-Skill Identification:**
   - **Current State:** Zero multi-quarter growth labels exist (`2` snapshots cannot compute a 6-month forward growth horizon).
   - **Required:** At least **`8` consistent monthly snapshots** (`horizon_steps + 2` for a 6-month horizon) to generate leakage-free forward growth labels via `ml/emerging_skills.py::generate_emerging_skill_labels()`.

3. **Optional Future Data Improvements:**
   - **Senior Executive Salaries (`13+ yrs`):** Only `18` held-out test records exist; more senior compensation disclosures will reduce high-end MAE (`14.06 LPA`).
   - **Rare Roles (`Product Manager`):** Only `45` total postings (`9` in test) exist; additional postings are needed for reliable rare-class recall.
   - **Remote Postings (`work_mode == 'Remote'`):** Currently `2.8%` of postings (`921 / 32,438`); richer company/job-description remote-policy features are needed to push `Remote-F1` above `0.30`.
