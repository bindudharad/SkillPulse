# SKILLPULSE – FINAL ACADEMIC PROJECT REPORT
## AI-Powered Job Skill Demand Analysis & Trend Forecasting (India Tech Market)

**Date:** December 2026  
**Repository:** `c:\Projects\SkillPulse`  
**Status:** Ready for Faculty Demonstration (3 Production ML Models Deployed, 27/27 Automated Tests Passing, Full-Stack Live E2E Verified)

---

## 1. Abstract
**SkillPulse** is an end-to-end Machine Learning and labor-market intelligence platform built for the Indian technology sector. Using `32,438` PII-redacted, deduplicated Indian tech job postings, `239,262` job-skill relationships, `18,468` ESCO v1.1.1 normalized canonical skills, and `304` geocoded Indian cities, SkillPulse delivers three genuine, reproducible, leakage-free Machine Learning models served through a 22-endpoint Flask REST API and an interactive React + Vite web dashboard:
1. **Job-Level Salary Predictor (`LGBMRegressor_Tuned`, `log1p/expm1`):** Held-out test **MAE `₹3.6631 LPA`**, **RMSE `₹6.0417 LPA`**, **R² `0.6273`**, **MdAE `₹1.811 LPA`**, and calibrated 80% conformal prediction intervals (**`78.93%`** empirical test coverage).
2. **Skill-to-Role Multi-Class Classifier (`LGBMClassifier_Balanced`, 19 roles, zero job-title leakage):** Held-out test **Macro-F1 `0.5663`**, **Weighted-F1 `0.6723`**, **Top-1 Accuracy `65.96%`**, and **Top-3 Accuracy `91.29%`**.
3. **Unsupervised Skill Demand Segmentation (`KMeans`, `k=5`):** Segments `1,350` high-volume technical skills (`Silhouette = 0.2549`, multi-seed `ARI = 0.9755`).

In strict adherence to scientific integrity, an experimental **Work Mode Classifier** (`Macro-F1 = 0.5189`, `Remote-F1 = 0.2188` after removing location leakage) was intentionally withheld from production, and **SARIMAX Time-Series Forecasting** & **Emerging-Skill Classification** remain scientifically gated (`2 / 18` monthly snapshots currently available) with full ingestion and validation infrastructure ready for future longitudinal data.

---

## 2. Problem Statement & Motivation
Students, engineers, educators, and hiring teams in India often rely on anecdotal hype rather than structured evidence when deciding which technical skills to learn, how compensation varies across roles and cities, or which career paths match an existing skill stack. Raw job-board data is noisy, unstandardized (thousands of skill synonyms), contains PII, suffers from ~80% salary non-disclosure, and includes near-duplicate repostings that cause severe ML data leakage if handled naively.

## 3. Objectives
1. Curate, deduplicate, PII-redact, and geocode Indian technology job-market data.
2. Extract and normalize technical skills against the international **ESCO v1.1.1** competency taxonomy.
3. Engineer leakage-free, inference-aligned ML feature pipelines.
4. Train, tune, compare, and rigorously evaluate supervised and unsupervised ML models using group-aware validation.
5. Deploy trained `.joblib` artifacts through a validated Flask REST API with a dynamic model registry.
6. Deliver an interactive React + Vite web application with live ML inference, model performance transparency, and honest longitudinal forecasting gates.

## 4. Existing System vs. Proposed System
- **Existing Systems:** Static PDF reports or descriptive BI dashboards with no live ML inference, unstandardized raw skill tags, zero-imputed missing salaries, or unverified black-box "forecasts" extrapolated from tiny snapshots.
- **Proposed System (SkillPulse):** Reproducible Python `ml/` engine + 3 deployed `.joblib` models + leakage-proof `GroupKFold`/`StratifiedGroupKFold` validation + conformal prediction intervals + external domain-shift testing (`SRC-02`) + dynamic Flask model registry + interactive React dashboard.

## 5. Technology Stack
- **Data & NLP:** Python 3.10.11 (`.venv`), `pandas 2.3.3`, `numpy 2.2.6`, `pyarrow 25.0.1`, `openpyxl`.
- **Machine Learning:** `scikit-learn 1.7.2`, `lightgbm 4.1.0`, `xgboost 2.0.3`, `scipy 1.15.3`, `statsmodels 0.15.0`, `joblib 1.4.2`, `matplotlib`.
- **Backend:** `Flask 3.0.3`, `flask-cors`, `pytest 8.4.2`, `pytest-asyncio 1.5.0`.
- **Frontend:** `React 18.3.1`, `Vite 5.4.9`, `react-router-dom 6.27.0`, `recharts 2.13.0`, `axios 1.7.7`, `lucide-react 0.454.0`.

## 6. Datasets, Data Engineering & NLP
- **12 Cataloged Sources (`sources/source_manifest.csv`):** Primary curated corpus from `SRC-06` (Naukri Sept–Oct 2025, `32,438` tech jobs), independent external validation corpus `SRC-02` (Kaggle June 2025, `2,653` aligned disclosed salaries), geographic reference `SRC-10` (`india-edu-cities-data`, MIT, `4,242` cities), taxonomy `SRC-12` (Tabiya ESCO v1.1.1, `13,896` skills), and longitudinal benchmark `SRC-07` (Jobspiq, CC BY 4.0, 2 dates: `2026-10-18` and `2026-11-01`).
- **Engineering Controls:** PII redaction (`scripts/redact_pii.py`), exact job-skill deduplication (`239,262` unique edges), resolution of `14` colliding `canonical_skill_id`s, ESCO taxonomy alias indexing (`skill_taxonomy_mapping.csv`), conversion of `9,474` hidden `company_rating == 0` sentinels to `NaN` + `has_company_rating`, and WGS84 city geocoding (`95.08%` match across `304` cities).

## 7. Machine Learning Architecture, Comparison & Actual Results
### Model 1 — Salary Prediction (`scripts/train_salary_model.py`)
- **Validation:** Outer 80/20 `GroupShuffleSplit` (`5,032` train / `1,253` clean test / `1,257` unfiltered test) + Inner 5-fold `GroupKFold` grouped by `(company_name, normalized_title, normalized_city)`. **Group overlap = `0`**.
- **9 Models Compared (`log1p/expm1`):** `DummyRegressor` (`CV RMSE 9.769`), `ElasticNet` (`6.502`), `Ridge` (`6.167`), `RandomForest` (`5.848`), `XGBoost` (`5.777`), `HistGBR` (`5.768`), `LightGBM` (`5.761`), `XGBoost_Tuned` (`5.743`), **`LGBMRegressor_Tuned` (Winner, `5.667`)**.
- **Held-Out Test (`n=1,253`):** **MAE `₹3.6631 LPA`**, **RMSE `₹6.0417 LPA`**, **R² `0.6273`**, **MdAE `₹1.811 LPA`**, **Within ±3 LPA `62.33%`**, **80% Conformal Interval Coverage `78.93%`**.
- **A/B API Simulation & External Validation (`scripts/evaluate_salary_models_ab.py`):** Without company rating/reviews (simulating live user Estimator), Model 1A achieves `R² = 0.6105` (`MAE = 3.80 LPA`) vs Inference-Pure Model 1B `R² = 0.6129` (`MAE = 3.78 LPA`). On completely independent external `SRC-02` (`n=2,653`, June 2025, 6 data roles), Model 1A achieves `R² = 0.3837` (`MAE = 5.27 LPA`), outperforming Model 1B (`R² = 0.3762`) and demonstrating realistic cross-source generalization.

### Model 2 — Skill-to-Role Classifier (`scripts/train_role_classifier.py`)
- **Non-Leakage Guarantee:** `normalized_title` is strictly excluded; features are ESCO skill TF-IDF (`min_df=5`, `max_features=1200`), 13 domain shares, experience range, and work mode.
- **Validation:** Outer 80/20 + Inner 4-fold `StratifiedGroupKFold` (`25,961` train / `6,477` test, `19` classes, **0 group overlap**).
- **5 Models Compared:** `DummyClassifier` (`CV Macro-F1 0.0357`), `LogisticRegression_Balanced` (`0.5053`), `XGBClassifier_Balanced` (`0.5121`), `Calibrated_LinearSVC` (`0.5270`), **`LGBMClassifier_Balanced` (Winner, `0.5396`)**.
- **Held-Out Test (`n=6,477`):** **Macro-F1 `0.5663`**, **Weighted-F1 `0.6723`**, **Top-1 `65.96%`**, **Top-3 `91.29%`**.

### Model 3 — K-Means Skill Clustering (`scripts/train_skill_clustering.py`, Preserved)
- `Pipeline(SimpleImputer -> StandardScaler -> KMeans(k=5))` on `1,350` eligible skills (`job_count >= 25`): **Silhouette `0.2549`**, **Inertia `4,992.21`**, **Multi-seed ARI `0.9755`**.

### Model 4 — Work Mode Classifier (`scripts/train_work_mode_model.py`, Experimental)
- Caught and removed `city_tier_group == "Remote"` leakage (`0.9973` F1). Leakage-free `LGBMClassifier_Balanced` achieved `Macro-F1 = 0.5189`, `Remote-F1 = 0.2188` (below `0.55 / 0.30` gate) → withheld as `experimental`.

## 8. Flask API, React Dashboard & Testing
- **22 Flask REST Endpoints** (17 analytics/clustering/forecasting + 5 new ML inference, metrics, and dynamic registry endpoints).
- **11 React + Vite Pages** including interactive **AI Tech Salary Estimator** (`/salaries`), **Skill-to-Role Recommender** (`/roles`), **Model Performance & Proof** (`/models`), **3D Skill Universe** (`/`), **K-Means Clusters** (`/clustering`), and **Forecasting Gate** (`/forecasting`).
- **Verification:** `27 / 27` `pytest` tests passing, `0` ESLint errors, clean Vite production build, and live full-stack browser E2E verification with `0` console errors.

## 9. Limitations & Future Work
1. **Longitudinal History:** Only 2 Jobspiq snapshots exist (`2026-10-18`, `2026-11-01`); 16 additional monthly snapshots are needed to unlock SARIMAX forecasting and emerging-skill classification.
2. **Salary Selection Bias:** Only `19.66%` of postings disclose salary; senior `13+ yrs` executive compensation (`n=18`, MAE `14.06 LPA`) has high variance.
3. **Rare Roles:** `Product Manager` (`n=9` in test) has insufficient training support (`F1=0.00`).

## 10. Conclusion & References
SkillPulse successfully demonstrates a complete, honest, production-engineered ML system for Indian tech labor-market intelligence.  
**References:** ESCO v1.1.1 (European Commission / Tabiya Open Dataset), Jobspiq Open Data (CC BY 4.0, `https://jobspiq.in/data`), `india-edu-cities-data` (MIT License), `scikit-learn`, `LightGBM`, `XGBoost`.
