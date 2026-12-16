# SKILLPULSE – MACHINE LEARNING DEVELOPMENT BLUEPRINT

**Date:** 2026-12-14  
**Repository:** `c:\Projects\SkillPulse`  
**Mode:** Inspection & Architecture Blueprint (No Existing Application Files Modified)  
**Core Principle:** Machine Learning-First — Genuine, leakage-free, reproducible, evaluated, and deployable ML models grounded strictly in observed Indian tech job-market data.

---

## 1. Executive Summary & Preserved Baseline

SkillPulse already has a clean, privacy-safe data foundation (`32,438` deduplicated Indian tech job postings in `data/processed/cleaned_jobs/jobs_cleaned.csv`, `239,262` job-skill links in `data/processed/job_skills/job_skill_relationships.csv`, and `18,468` ESCO-normalized skills in `data/processed/normalized_skills/skills_normalized.csv`).

### Preserved Existing ML Model (Do Not Retrain or Replace)
- **Model:** Unsupervised K-Means Skill Demand Segmentation (`k=5`, `Pipeline(SimpleImputer -> StandardScaler -> KMeans)`).
- **Script:** `scripts/train_skill_clustering.py` (trained `2026-11-30` on `1,350` eligible skills with `job_count >= 25`, silhouette score `0.2525`, inertia `4999.59`).
- **Artifacts:** `models/saved_models/skill_demand_kmeans.joblib` and `models/saved_models/skill_demand_model_metadata.json`.
- **Integration:** Actively served by `backend/services/clustering_service.py` (`/api/ml/skill-clusters`, `/api/clusters`) and visualized in `frontend/src/pages/Clustering.jsx`.

### Core Strategic Finding
Based on empirical inspection of every dataset in `data/processed/` and `data/interim/`:
1. **Supervised Regression (Job-Level Salary Prediction — `salary_lpa`)** and **Supervised Multi-Class Classification (Skill-to-Role Recommendation — `role_category`)** are **immediately viable** with genuine, non-synthetic labels.
2. **Time-Series Forecasting (SARIMAX / Prophet)** and **Supervised Emerging-Skill Prediction** are **scientifically blocked** by the current data's temporal span (`jobs_cleaned.csv` spans a 20-day cross-section `2025-09-25` to `2025-10-15`; `jobspiq_snapshots.csv` has only `2` dates: `2026-10-18` and `2026-11-01`). The existing 18-observation gate in `backend/services/forecast_service.py` **must be preserved** until genuine longitudinal monthly snapshots are accumulated.

---

## 2. Python Environment & Dependency Resolution Plan

### Observed Environment State (`Python 3.10.11`)
| Package | Installed Version | Status / Issue |
|---|---|---|
| `numpy` | `2.2.6` | Modern NumPy 2.x |
| `pandas` | `2.3.3` | NumPy 2.x compatible |
| `scikit-learn` | `1.7.2` | NumPy 2.x compatible (triggers `pyarrow` import in `sklearn.utils.fixes`) |
| `scipy` | `1.15.3` | NumPy 2.x compatible |
| `statsmodels` | `0.15.0` | NumPy 2.x compatible |
| `xgboost` | `2.0.3` | Installed & available |
| `lightgbm` | `4.1.0` | Installed & available |
| `joblib` | `1.4.2` | Installed & available |
| `Flask` | `3.0.3` | Installed & available |
| **`pyarrow`** | **`14.0.2`** | **BROKEN:** Compiled against NumPy 1.x; raises `AttributeError: _ARRAY_API not found` under NumPy 2.2.6, crashing `sklearn` and `pytest`. |
| **`pytest` / `pytest-asyncio`** | `8.4.2` / **`0.23.3`** | **BROKEN:** `pytest-asyncio 0.23.3` is incompatible with `pytest 8.4.2` (`AttributeError: 'Package' object has no attribute 'obj'`). |

### Safe Resolution Strategy (Before Running Training or Tests)
Option A (**Recommended — Preserves Modern `scikit-learn 1.7.2`, `pandas 2.3.3`, `numpy 2.2.6`**):
1. Create a project-local virtual environment (`.venv`) or upgrade only the two broken packages:
   ```powershell
   pip install --upgrade "pyarrow>=18.0.0" "pytest-asyncio>=0.24.0"
   ```
2. Verify without breaking existing modules:
   ```powershell
   python -c "import numpy, pandas, pyarrow, sklearn, lightgbm, xgboost, joblib; print('ALL OK')"
   pytest tests/test_skillpulse.py tests/test_skill_clustering.py -v
   ```
3. Update `requirements.txt` to specify `pyarrow>=18.0.0` (instead of `pyarrow>=14.0.0`) so future installs do not regress.

---

## 3. Empirical Dataset Suitability Analysis

### 3.1 Primary Dataset Inventory
| Dataset | Rows | Cols | Temporal Coverage | Primary ML Role |
|---|---|---|---|---|
| `data/processed/cleaned_jobs/jobs_cleaned.csv` | `32,438` | `24` | ~20-day snapshot (`2025-09-25` to `2025-10-15`; `posted_relative` = Just Now to 10 Days Ago) | **Primary supervised dataset** (Salary Regression + Skill-to-Role Classification + Work-Mode Classification) |
| `data/processed/job_skills/job_skill_relationships.csv` | `239,262` | `19` | Same (`32,438` unique jobs; 100% coverage, 1–8 skills/job, median `8.0`, mean `7.38`) | **Core feature source** (multi-hot / TF-IDF ESCO skill vectors per `job_id`) |
| `data/processed/normalized_skills/skills_normalized.csv` | `18,468` | `9` | Cross-sectional | Skill domain taxonomy (`13` domains); note **26 rows (14 IDs)** have duplicate `canonical_skill_id` (`&` vs space) — must deduplicate before joining |
| `data/processed/monthly_skill_demand/jobspiq_snapshots.csv` | `152` | `12` | **Only 2 dates** (`2026-10-18`, `2026-11-01`, 76 skills each) | **Insufficient for time-series ML** (requires >=18 monthly points) |
| `data/interim/pii_redacted/indian_tech_jobs_2026_redacted.csv` (SRC-02) | `23,201` | `32` | Single scrape date (`2025-06-10`), `2,768` disclosed salaries (`11.9%`), 6 data/Python roles | Optional **external out-of-domain validation set** after ESCO alignment (do not blindly merge into primary training set due to schema/domain shift) |

### 3.2 Deep-Dive: Salary Target (`salary_lpa`) Quality & Distribution
Inspected directly from `data/processed/cleaned_jobs/jobs_cleaned.csv`:
- **Availability:** `6,376` disclosed valid rows out of `32,438` (`19.66%` disclosure rate); `26,062` (`80.34%`) are `NaN`.
- **Consistency:** `salary_disclosed == True` matches `salary_lpa.notna()` 100% (`6,376` == `6,376`). Zero rows have `salary_lpa <= 0`.
- **Distribution (LPA):**
  - `min = 0.09`, `p01 = 1.50`, `p05 = 2.12`, `p10 = 2.75`, `p25 = 4.25`, **`median = 9.00`**, `p75 = 18.00`, `p90 = 25.00`, `p95 = 30.00`, `p99 = 45.00`, `max = 250.00`.
  - `mean = 12.06`, `std = 10.27`.
- **Skewness & Outliers:**
  - Raw `salary_lpa` is heavily right-skewed (`skew = 3.33`), with `6` extreme low-end rows (`< 1.0 LPA`, likely stipends/typos), `32` rows `> 50 LPA`, and `1` extreme outlier at `250.0 LPA`.
  - **`log1p(salary_lpa)` has near-zero skewness (`skew = 0.05`)**!
  - **Modeling Decision:** Filter or winsorize/evaluate extreme anomalies transparently (e.g., primary training band `1.0 <= salary_lpa <= 60.0` LPA removes ~15–20 extreme noise rows while keeping >99.5% of disclosed market jobs, and report metrics on both filtered and unfiltered test sets) AND wrap regressors in `TransformedTargetRegressor(func=np.log1p, inverse_func=np.expm1)`.
- **Coverage across Roles & Cities (in the `6,376` salary subset):**
  - Covers `18` of `19` roles (`Software Engineer: 3,174`, `QA / Test Engineer: 476`, `Technical Lead / Architect: 431`, `Full Stack Developer: 413`, `Other Tech: 360`, `Data Engineer: 358`, `DevOps / Cloud Engineer: 186`, ..., `Product Manager: 5`; `AI Trainer / Data Labeler: 0`).
  - Covers all major Indian tech hubs (`Hyderabad: 950`, `Bangalore: 866`, `Pune: 842`, `Chennai: 523`, `Noida: 284`, `Gurgaon: 257`, `Mumbai: 208`, `Ahmedabad: 153`, `Kolkata: 121`).
- **Selection Bias Caveat (Must Surface in API & UI):** Because only `19.66%` of postings disclose salary, predictions estimate **expected disclosed market compensation**, not causal pay uplift for undisclosed enterprise/FAANG roles.

### 3.3 Task-by-Task Suitability Matrix

| Task | Dataset & Sample Size | Suitability | Verdict & Rationale |
|---|---|---|---|
| **Task 1: Job-Level Salary Prediction (`salary_lpa`)** | `jobs_cleaned.csv` + `job_skill_relationships.csv` (`n = 6,376` disclosed rows) | **HIGH — READY NOW** | Rich numerical, categorical, geographic, and ESCO skill features; genuine continuous target; near-normal under `log1p`; strong business value for Indian tech candidates & recruiters. |
| **Task 2: Skill-to-Role Classification (`role_category`)** | `jobs_cleaned.csv` + `job_skill_relationships.csv` (`n = 32,438`, 19 classes, 0% missing) | **HIGH — READY NOW (Strict Non-Leaky Features)** | 100% labeled. **Must exclude `normalized_title`** (which was used to construct `role_category` via rules). Using only **skills + experience + work mode** builds a genuine **Skill-to-Role Recommender** (`Top-1` & `Top-3` accuracy + Macro-F1). |
| **Task 3: Work-Mode Classification (`work_mode`)** | `jobs_cleaned.csv` (`n = 32,438`: Onsite `27,939`, Hybrid `3,578`, Remote `921`) | **MEDIUM — OPTIONAL** | Imbalanced (`86.1%` Onsite, `11.0%` Hybrid, `2.8%` Remote). Useful secondary classifier (`Remote/Hybrid` vs `Onsite` probability), lower business priority than Salary & Role. |
| **Task 4: Fresher Eligibility (`fresher_eligible`)** | `jobs_cleaned.csv` (`True: 6,556`, `False: 25,882`) | **UNSUITABLE (Deterministic Leakage)** | Derived from experience thresholds (`min_experience_yrs`); predicting it from experience features is trivial rule leakage. Do not build as an ML showcase. |
| **Task 5: Future Skill Demand Forecasting** | `jobspiq_snapshots.csv` (`2` dates) / `jobs_cleaned.csv` (`20` days) | **BLOCKED (Insufficient History)** | Scientifically impossible to train/backtest SARIMAX/Prophet on 2 dates. Preserve existing 18-month gate in `forecast_service.py` and build an automated monthly snapshot ingestion pipeline. |
| **Task 6: Supervised Emerging-Skill Prediction** | Same as Task 5 | **BLOCKED (No Longitudinal Labels)** | Requires historical growth labels `demand(t+6m) / demand(t)` across multiple quarters. Never fabricate synthetic growth labels. |

---

## 4. Data Leakage, Duplicates & Data Quality Controls

Direct inspection uncovered **four critical data traps** that must be handled inside our ML pipeline:

1. **Near-Duplicate Job Postings (Train/Test Leakage Risk):**
   - Although `job_id` has 0 duplicates, **`8,329` extra rows** share identical `(normalized_title, company_name, normalized_city)` across `jobs_cleaned.csv`, and **`286` extra rows** do so inside the `6,376`-row salary subset (`97` rows even share identical `(normalized_title, company_name, normalized_city, min_experience_yrs, salary_lpa)`).
   - **Mandatory Control:** Deduplicate exact feature-target duplicates (`(normalized_title, company_name, normalized_city, min_experience_yrs, max_experience_yrs, salary_lpa)`) **before** splitting, AND use **`GroupShuffleSplit` / `GroupKFold`** grouped by `company_name + normalized_title + normalized_city` (or `company_name`) so near-identical reposts never straddle train and test splits!
2. **Hidden Sentinel Missing Values (`0` for Missing Company Rating):**
   - Exactly **`9,474` rows (`29.2%`)** have `company_rating == 0.0` AND `company_reviews_count == 0.0`.
   - **Mandatory Control:** Replace `company_rating == 0` with `NaN` inside a custom transformer, add explicit binary flag `has_company_rating = (company_rating > 0).astype(int)`, and apply `log1p(company_reviews_count)` with median imputation **fitted strictly on training folds**.
3. **Target Leakage Prevention:**
   - For **Salary Prediction:** Exclude `salary_inr` (1:1 linear transform of `salary_lpa`), `salary_disclosed` (constant `True`), and any precomputed skill/role/city median salary tables from `data/processed/salary_analysis/` (those were aggregated over the entire dataset including the test fold!). If target encoding is used, it **must** be computed strictly inside scikit-learn CV folds via `TargetEncoder` (sklearn `1.7.2` built-in).
   - For **Role Classification:** Exclude `normalized_title` completely (rule-based parent of `role_category`).
4. **Duplicate `canonical_skill_id` in `skills_normalized.csv`:**
   - `14` IDs (`26` rows) have duplicate IDs due to `&` vs space (`NORM:ai_ml` -> `ai&ml`, `ai ml`). Deduplicate by `canonical_skill_id` before any domain lookup.

---

## 5. Detailed ML Model Specifications

### 5.1 MODEL 1 (RECOMMENDED FIRST MODEL): Job-Level Salary Prediction (`salary_lpa`)

- **Problem Type:** Supervised Regression (predicting expected Indian tech compensation in LPA, with prediction interval `[p10, p90]` via quantile models or residual conformal intervals).
- **Dataset:** `jobs_cleaned.csv` joined with `job_skill_relationships.csv` (`n = 6,376` disclosed rows; after exact feature-target deduplication: `~6,279` rows; primary clean band `1.0 <= salary_lpa <= 60.0` LPA).
- **Target Variable:** `y = salary_lpa` (transformed via `np.log1p` during training, inverted via `np.expm1` for LPA evaluation).
- **Exact Input Features (All Leakage-Free & Available at Inference Time):**
  1. **Experience Features (Numeric):** `min_experience_yrs`, `max_experience_yrs`, `exp_mid = (min + max) / 2`, `exp_span = max - min`, `is_fresher_exp = (min_experience_yrs == 0)`.
  2. **Role & Work Context (Categorical):** `role_category` (18 levels), `work_mode` (`Onsite`, `Hybrid`, `Remote`).
  3. **Geography Features (Categorical + Numeric):** `normalized_city` (top 25 cities + `Other`), `state`, `city_tier_group`, `latitude`, `longitude` (median-imputed for `unmatched` cities).
  4. **Company Context (Numeric + Binary):** `has_company_rating`, `company_rating_clean` (`0 -> NaN`, median-imputed), `log1p_reviews_count`.
  5. **Skill Vector Features (from `job_skill_relationships.csv`):**
     - `skill_count` (number of skills on the posting, 1–8).
     - `domain_counts` (count of skills in each of the 13 ESCO/curated domains).
     - **TF-IDF / Multi-Hot Top-K Canonical Skills** (`TfidfVectorizer` or `MultiLabelBinarizer` restricted to skills appearing in `>= 15` training jobs, `~300–500` binary/TF-IDF features, fitted strictly inside the training fold).
- **Validation Methodology:**
  - Outer holdout: `80%` Train / `20%` Test using `GroupShuffleSplit` grouped by `dedup_group_key = (company_name, normalized_title, normalized_city)`.
  - Inner CV: `5-fold GroupKFold` on the 80% training split for hyperparameter tuning and model comparison.
- **Baseline Models:**
  1. `DummyRegressor(strategy="median")` (market median baseline: `9.0 LPA`).
  2. `Ridge` regression on `OneHotEncoder` + `StandardScaler` + `TfidfVectorizer` (fast, interpretable linear baseline).
- **Candidate Algorithms (All Installed in Environment):**
  1. `Ridge` (L2 linear baseline with `log1p` target).
  2. `ElasticNet` (L1+L2 sparse linear model).
  3. `RandomForestRegressor` (bagged trees baseline).
  4. `HistGradientBoostingRegressor` (scikit-learn native GBDT).
  5. `LightGBMRegressor` (`lightgbm 4.1.0` — strong on sparse multi-hot skills + categoricals).
  6. `XGBRegressor` (`xgboost 2.0.3` — strong regularized gradient boosting).
- **Hyperparameter Tuning Strategy:**
  - `RandomizedSearchCV` (`n_iter=30`, `cv=GroupKFold(5)`, `scoring="neg_root_mean_squared_error"`, `random_state=42`, `n_jobs=-1`) on the top 2–3 performing families (e.g., LightGBM, XGBoost, HistGBR).
- **Evaluation Metrics (Reported in Real LPA Scale on Held-Out 20% Test Set):**
  - Primary: **RMSE (LPA)** and **MAE (LPA)** (interpretable error in ₹ Lakhs/year).
  - Secondary: **$R^2$**, **MdAE (Median Absolute Error in LPA)**, **MAPE (%)**, and **Within ±20% / ±3 LPA Accuracy Rate**.
  - Subgroup Diagnostics: MAE & $R^2$ broken down by `experience_band`, `role_category`, and `city_tier_group` to verify fairness and expose weak slices.
- **Model Comparison & Selection:**
  - Compare all 6 candidates on identical 5-fold `GroupKFold` splits; select champion by lowest CV RMSE (tie-breaker: lower MAE & simpler/faster inference); retrain champion on full 80% train set and evaluate once on untouched 20% test set.
  - Optional: Train `LightGBMRegressor(objective="quantile", alpha=0.10)` and `alpha=0.90` alongside the champion to return honest `[lower_lpa, upper_lpa]` salary bands in the API!
- **Saved Artifacts & Paths:**
  - `models/saved_models/salary_predictor.joblib` (complete `sklearn.pipeline.Pipeline` + `TransformedTargetRegressor`).
  - `models/saved_models/salary_predictor_metadata.json` (feature schema, valid roles/cities/skills, SHA-256 data fingerprint, training timestamp, hyperparameter config, disclosure caveat).
  - `reports/ml/salary_model_evaluation.json` (full CV comparison table, test metrics, subgroup errors, top feature importances).
  - `reports/ml/salary_actual_vs_predicted.png` & `reports/ml/salary_feature_importance.png`.

---

### 5.2 MODEL 2 (SECOND PRIORITY): Skill-to-Role Multi-Class Classifier (`role_category`)

- **Problem Type:** Supervised Multi-Class Classification (`19` tech roles — recommends top-3 matching roles for any given skill set + experience level).
- **Dataset:** `jobs_cleaned.csv` + `job_skill_relationships.csv` (`n = 32,438`, 100% labeled).
- **Target Variable:** `role_category` (19 classes; note strong class imbalance: `Software Engineer = 51.4%` vs `Product Manager = 0.14%`).
- **Exact Input Features (STRICTLY NO `normalized_title`):**
  - Canonical skill bag-of-words (`TfidfVectorizer` on space/pipe-joined `canonical_skill_id` tokens, `min_df=5`).
  - `skill_count`, 13 skill-domain share features.
  - `min_experience_yrs`, `max_experience_yrs`, `work_mode`.
- **Validation Methodology:** `StratifiedGroupKFold(n_splits=5)` grouped by `(company_name, normalized_title)` and stratified by `role_category` (80/20 outer split).
- **Baseline & Candidate Algorithms:**
  - Baseline: `DummyClassifier(strategy="most_frequent")` + `LogisticRegression(class_weight="balanced")`.
  - Candidates: `LinearSVC` (calibrated with `CalibratedClassifierCV`), `LogisticRegression(C=...)`, `LightGBMClassifier(class_weight="balanced")`, `XGBClassifier`.
- **Evaluation Metrics:** **Macro-F1** (primary, handles imbalance), **Weighted-F1**, **Top-1 Accuracy**, **Top-3 Accuracy** (crucial for role recommendation UX), and per-class precision/recall/F1.
- **Saved Artifacts:**
  - `models/saved_models/role_classifier.joblib`
  - `models/saved_models/role_classifier_metadata.json`
  - `reports/ml/role_classifier_evaluation.json`

---

### 5.3 MODEL 3 (DEFERRED UNTIL DATA READY): Time-Series Skill Demand Forecasting

- **Current Status:** Scientifically gated (`2 / 18` monthly observations).
- **Prerequisite:** Collect monthly snapshots via `scripts/import_jobspiq_snapshot.py` until `>= 18` consistent monthly observations exist.
- **Planned Architecture (When Unlocked):** Per-skill `SARIMAX` / `ExponentialSmoothing` + `LightGBM` lag-feature benchmark evaluated with expanding-window time-series CV (`TimeSeriesSplit`) using **MAE, RMSE, and sMAPE**.

---

## 6. Flask Backend & React Dashboard Integration Design

### 6.1 Flask API Design (Additive — Zero Breaking Changes to Existing 17 Endpoints)
Follow the exact pattern established in `backend/services/clustering_service.py`:
- **New Service:** `backend/services/salary_ml_service.py`
  - `@lru_cache(maxsize=1)` loader for `models/saved_models/salary_predictor.joblib` and metadata JSON.
  - Strict input validation (experience `0 <= min <= max <= 40`, non-empty skills list, allowed `work_mode`, graceful fallback for unseen cities/skills).
  - Returns predicted `predicted_salary_lpa`, `prediction_band_lpa: [p10, p90]`, `model_version`, `test_mae_lpa`, `test_r2`, and the mandatory `disclosure_caveat`.
- **New Endpoints:**
  - `POST /api/ml/predict-salary` — live inference from user-selected skills, role, city, experience, and work mode.
  - `GET /api/ml/salary-model/metrics` — serves real evaluation metrics and feature importances directly from `reports/ml/salary_model_evaluation.json` (never hardcoded).
  - *(Phase 2)* `POST /api/ml/predict-role` — live top-3 role recommendations from a user's skill list via `role_classifier.joblib`.

### 6.2 React Dashboard Integration (Additive — Preserves All Existing Pages)
- **`frontend/src/api/client.js`:** Add `predictSalary(payload)` (`POST /api/ml/predict-salary`) and `fetchSalaryModelMetrics()` (`GET /api/ml/salary-model/metrics`).
- **`frontend/src/pages/SalaryInsights.jsx`:** Add an interactive **"ML Salary Estimator"** panel alongside the existing descriptive charts:
  - Inputs: Multi-select Skills, Role Category, City, Experience Range, Work Mode.
  - Outputs: Predicted LPA + Prediction Range + Model Test MAE / $R^2$ badge + Disclosure Bias Caveat + Loading/Error states.
- **`frontend/src/pages/RoleAnalysis.jsx` (Phase 2):** Add an interactive **"Skill-to-Role Recommender"** widget powered by `/api/ml/predict-role`.
- **`frontend/src/pages/Forecasting.jsx`:** Keep the honest 18-month data readiness gate intact (no fake forecasts).

---

## 7. Execution Sequence & Verification Gates

1. **Gate 0 — Fix Python Environment:** Upgrade `pyarrow>=18.0.0` and `pytest-asyncio>=0.24.0`, confirm `pytest tests/ -v` passes 100% with existing K-Means tests intact.
2. **Gate 1 — Train & Evaluate Model 1 (Salary Predictor):** Implement `scripts/train_salary_model.py`, run `GroupKFold` comparison across all 6 models, inspect real test metrics & subgroup errors, save `.joblib` + evaluation JSON + plots.
3. **Gate 2 — Integrate Model 1 into Flask & React:** Add `salary_ml_service.py`, `POST /api/ml/predict-salary`, `GET /api/ml/salary-model/metrics`, pytest API tests, and the interactive Estimator UI in `SalaryInsights.jsx`.
4. **Gate 3 — Train, Evaluate & Integrate Model 2 (Skill-to-Role Classifier):** Implement `scripts/train_role_classifier.py`, validate strictly without `normalized_title`, and integrate `POST /api/ml/predict-role`.

---

## 8. Final Recommendation: Exact First Model to Train

### Recommended First Model: **Job-Level Tech Salary Predictor (`salary_lpa` Regression)**

**Why this MUST be the first model trained (backed by dataset evidence):**
1. **Genuine, High-Signal Ground Truth:** `jobs_cleaned.csv` contains **`6,376` real, non-zero, disclosed Indian tech salaries** spanning `18` tech roles and all major Indian tech hubs (`Hyderabad`, `Bangalore`, `Pune`, `Chennai`, `Noida`, `Gurgaon`, `Mumbai`), with 100% ESCO skill linkage (`median = 8` skills/job).
2. **Clean Statistical Structure:** While raw `salary_lpa` is right-skewed (`skew = 3.33`), `log1p(salary_lpa)` is almost perfectly symmetric (`skew = 0.05`), making it ideal for rigorous regression modeling and fair comparison across linear (`Ridge`/`ElasticNet`) and gradient-boosted (`HistGBR`, `LightGBM`, `XGBoost`) architectures.
3. **Zero Synthetic Labels & Zero Rule Leakage:** Unlike `fresher_eligible` (experience threshold) or `role_category` with titles (regex rules), `salary_lpa` is an authentic market outcome that cannot be reverse-engineered by a simple rule — it genuinely requires ML to learn non-linear interactions between **skills × experience × role × city × work mode**.
4. **Immediate End-to-End Portfolio & Product Value:** Deploying `POST /api/ml/predict-salary` directly upgrades `SalaryInsights.jsx` from static descriptive medians to a real-time, interactive **AI Compensation Estimator** with honest error bounds (`MAE`, `R²`, prediction intervals) while preserving the existing K-Means model and the scientifically honest Forecasting gate.
