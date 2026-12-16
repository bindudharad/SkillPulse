# SKILLPULSE – 12-SLIDE FACULTY PRESENTATION OUTLINE

---

### Slide 1 — Title
- **SkillPulse:** AI-Powered Job Skill Demand Analysis & Trend Forecasting (India Tech Market)
- **Tagline:** Genuine, Leakage-Free Machine Learning for Indian Technology Labor-Market Intelligence
- **Stack:** Python · scikit-learn · LightGBM · XGBoost · ESCO v1.1.1 · Flask · React + Vite

### Slide 2 — Problem Statement
- Tech candidates and recruiters in India rely on hype rather than quantitative market evidence.
- Raw job portals suffer from unstandardized skill names, PII exposure, duplicate reposts, and ~80% salary non-disclosure.
- Many student projects leak targets (predicting roles from job titles) or fabricate time-series forecasts from single snapshots.

### Slide 3 — Motivation & Core Objectives
- Normalize raw Indian tech job postings against international **ESCO v1.1.1** skill standards.
- Train & rigorously evaluate **genuine ML models** (Salary Regression, Skill-to-Role Classification, K-Means Skill Clustering).
- Deploy real `.joblib` pipelines via Flask REST APIs to an interactive React dashboard with full metric transparency.

### Slide 4 — Proposed System Architecture
- **4-Layer Pipeline:** Curated Data & ESCO NLP → Reusable `ml/` Engine → 22-Endpoint Flask API & Model Registry → 11-Page React + Vite Dashboard.
- Strictly separates **deployed models (3)**, **experimental models (1)**, and **data-gated future models (2)**.

### Slide 5 — Datasets & Data Collection
- **Primary Corpus (`SRC-06`):** `32,438` Indian tech postings, `239,262` job-skill edges, `6,376` disclosed salaries (`19.66%`).
- **Reference Taxonomies:** ESCO v1.1.1 (`18,468` canonical skills, `13` domains) + `india-edu-cities-data` (`304` matched cities, `95.08%` WGS84 geocode rate).
- **External Holdout (`SRC-02`):** `2,653` independent June 2025 disclosed salaries for cross-source domain-shift validation.
- **Longitudinal Benchmark (`SRC-07`):** Jobspiq CC BY 4.0 (`2` snapshots: `2026-10-18`, `2026-11-01`).

### Slide 6 — Data Engineering & NLP Rigor
- PII redaction (emails, Indian phones, URLs) before modeling.
- Hidden sentinel fix: `9,474` rows (`29.2%`) had `company_rating == 0` → converted to `NaN` + `has_company_rating`.
- Resolved `14` colliding `canonical_skill_id`s and indexed `skill_taxonomy_mapping.csv` aliases for training/inference parity.
- Eliminated train/test repost leakage via `GroupShuffleSplit` & `StratifiedGroupKFold` (**0 group overlap**).

### Slide 7 — Machine Learning Architecture
- **Model 1 (Salary Regression):** `TransformedTargetRegressor(log1p/expm1)` + `LGBMRegressor_Tuned` + 80% conformal residual intervals.
- **Model 2 (Skill-to-Role Classifier):** `LGBMClassifier_Balanced` across 19 roles (**strictly excluding `normalized_title`**).
- **Model 3 (Skill Clustering):** `Pipeline(SimpleImputer -> StandardScaler -> KMeans(k=5))` on `1,350` eligible skills.
- **Model 4 (Work Mode — Experimental):** Location leakage (`Remote` city) caught & removed; withheld due to `Remote-F1 = 0.2188`.

### Slide 8 — Model Training & Algorithm Comparison
- **Salary (9 models, 5-fold GroupKFold):** `Dummy (RMSE 9.77)` → `Ridge (6.17)` → `RF (5.85)` → `XGB (5.78)` → `HistGBR (5.77)` → **`LGBM_Tuned (5.67)`**.
- **Role (5 models, 4-fold StratifiedGroupKFold):** `Dummy (Macro-F1 0.036)` → `LogReg (0.505)` → `XGB (0.512)` → `CalibratedSVC (0.527)` → **`LGBM_Balanced (0.540)`**.

### Slide 9 — Held-Out Test Results & External Validation
- **Salary Test (`n=1,253`):** **MAE `₹3.66 LPA`**, **RMSE `₹6.04 LPA`**, **R² `0.6273`**, **MdAE `₹1.81 LPA`**, **80% PI Coverage `78.93%`**.
- **Salary External `SRC-02` (`n=2,653`):** `R² = 0.3837`, `MAE = ₹5.27 LPA` (honest domain-shift benchmark).
- **Role Test (`n=6,477`):** **Macro-F1 `0.5663`**, **Weighted-F1 `0.6723`**, **Top-1 `65.96%`**, **Top-3 `91.29%`**.
- **K-Means:** `K=5`, **Silhouette `0.2549`**, **Multi-seed ARI `0.9755`**.

### Slide 10 — Web Dashboard & Live Demo
- Live interactive **AI Salary Estimator** (`/salaries`), **Skill-to-Role Recommender** (`/roles`), **Model Performance & Proof** (`/models`), **K-Means Clusters** (`/clustering`), **3D Skill Universe** (`/`), and **Forecasting Gate** (`/forecasting`).
- Verified live E2E: `27/27` `pytest` tests passing, `0` ESLint errors, `0` browser console errors.

### Slide 11 — Limitations & Future Enhancements
- **Forecasting & Emerging Skills:** Currently `2 / 18` monthly snapshots; ingestion & validation pipeline (`ml/forecasting.py`, `ml/emerging_skills.py`) ready to unlock SARIMAX once 16 more monthly snapshots are collected.
- **Data Coverage:** `19.66%` salary disclosure bias; rare classes (`Product Manager`, `n=9`) and senior executive bands (`13+ yrs`, `n=18`) need larger sample sizes.

### Slide 12 — Conclusion
- SkillPulse delivers a reproducible, leakage-free, scientifically honest ML system ready for live demonstration and future longitudinal expansion.
- **Thank You — Questions & Live Demo!**
