# SKILLPULSE – FINAL TEST & VALIDATION REPORT

**Date:** 2026-12-14  
**Python Runner:** `C:\Projects\SkillPulse\.venv\Scripts\python.exe` (`pytest 8.4.2`, `pytest-asyncio 1.5.0`)

---

## 1. Automated Python Test Suite (`pytest tests/ -v`)
- **Result:** **27 / 27 PASSED** (`0` failed, `20.44s`).
- **Suites Executed:**
  1. `tests/test_ml_pipeline.py` (**10 / 10 PASSED**):
     - `test_data_loading_and_skill_id_deduplication`
     - `test_salary_feature_engineering_hidden_zero_sentinel_and_no_leakage`
     - `test_role_features_exclude_normalized_title_and_zero_group_overlap`
     - `test_salary_model_artifacts_and_fresh_load`
     - `test_salary_inference_valid_unknown_city_unseen_skills` *(caught and verified real fix for ESCO taxonomy alias indexing in `ml/data_pipeline.py`!)*
     - `test_salary_inference_rejects_invalid_inputs`
     - `test_role_classifier_artifacts_and_top3_prediction`
     - `test_role_classifier_rejects_unrecognized_only_skills`
     - `test_snapshot_validation_and_strict_18_month_gate`
     - `test_flask_ml_endpoints_end_to_end`
  2. `tests/test_skill_clustering.py` (**8 / 8 PASSED**): All existing K-Means artifact, inference, error-handling, and Flask tests pass intact.
  3. `tests/test_skillpulse.py` (**9 / 9 PASSED**): All existing data quality, PII redaction, city geocoding, NLP extraction, and 17 legacy Flask endpoint tests pass intact.

## 2. Frontend Lint & Build (`frontend/`)
- **`npm run lint`:** **0 errors** (1 pre-existing `react-refresh/only-export-components` warning in `src/context/FilterContext.jsx`).
- **`npm run build`:** **PASSED** (`vite build` succeeded in `10.90s`, bundling all 11 pages including `ModelPerformance`, `SalaryInsights`, and `RoleAnalysis`).

## 3. Live End-to-End Inference Smoke Verification
- `POST /api/ml/predict-salary` (`Data Engineer`, `bangalore`, `4-7 yrs`, `Hybrid`, `['Python', 'SQL', 'AWS']`):
  - Returned **`₹20.51 LPA`** (80% calibrated band `₹13.03 – ₹32.60 LPA`, `3/3` skills matched, `test_mae_lpa: 3.6631`, `test_r2: 0.6273`).
- `POST /api/ml/predict-role` (`['Python', 'PyTorch', 'TensorFlow', 'Machine Learning']`, `3-6 yrs`, `Hybrid`):
  - Returned Top-3: **#1 `Data Scientist` (`85.5%`)**, **#2 `Other Tech` (`8.3%`)**, **#3 `ML / AI Engineer` (`5.3%`)** (`4/4` skills matched, `test_macro_f1: 0.5663`, `test_top3_accuracy: 91.29%`).
