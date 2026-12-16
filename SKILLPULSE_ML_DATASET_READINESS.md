# SKILLPULSE – MACHINE LEARNING DATASET READINESS REPORT

**Audit Date:** 2026-12-14  
**Objective:** Evaluate exact dataset suitability, usable sample counts, target quality, and training readiness across all six target ML tasks without fabricating metrics or synthetic labels.

---

## 1. Master ML Readiness Comparison Table

| ML Task | Suitable Dataset | Usable Records | Target Column | Readiness |
|---|---|---:|---|---|
| **A. Salary Prediction (Regression)** | `data/processed/cleaned_jobs/jobs_cleaned.csv` + `job_skill_relationships.csv` | **`6,376`** (`~6,279` after exact feature-target dedup; `~6,338` in clean `1–60 LPA` band) | `salary_lpa` (`log1p` transformed) | **Ready** |
| **B. Skill Demand Prediction / Forecasting** | `data/processed/monthly_skill_demand/jobspiq_snapshots.csv` | `152` rows (`76` skills × **`2` dates only**) | `active_jobs` / `share_of_tech_jobs_pct` | **Not Ready** |
| **C. Emerging Skill Classification** | None (requires multi-quarter historical snapshots) | `0` labeled longitudinal growth records | None available | **Not Ready** |
| **D. Geographic Hiring Prediction** | `data/processed/geographic_analysis/city_skill_demand.csv` & `geocoded_jobs.csv` | `30,841` geocoded jobs (`304` cities, **single 20-day cross-section**) | Cross-sectional counts only (no time dimension) | **Partial** *(cross-sectional spatial demand modeling only; not temporal hiring forecasting)* |
| **E. Job Category / Skill Classification** | `data/processed/cleaned_jobs/jobs_cleaned.csv` + `job_skill_relationships.csv` | **`32,438`** (`19` classes, `0%` missing) | `role_category` *(strictly excluding `normalized_title`)* | **Ready** |
| **F. Skill Clustering (Unsupervised)** | `data/processed/skill_features/skill_features.csv` (rebuilt cleanly in `train_skill_clustering.py`) | **`1,350`** eligible skills (`job_count >= 25`) | Unsupervised (`k=5` clusters) | **Ready (Already Trained & Deployed)** |

---

## 2. Task-by-Task Readiness Analysis

### A. Salary Prediction — **READY (Recommended #1 First Model)**
- **Evidence:** `6,376` real disclosed salaries (`19.66%` of `32,438` jobs), `0` zeros/negatives, `median = 9.0 LPA`, `p25 = 4.25`, `p75 = 18.0`, `p99 = 45.0`. `log1p(salary_lpa)` has near-zero skewness (`0.05`).
- **Features Available:** `min_experience_yrs`, `max_experience_yrs`, `role_category` (18 roles), `work_mode` (3 levels), `normalized_city` / `state` / `city_tier_group` / `latitude` / `longitude`, `company_rating` (`0 -> NaN` + `has_company_rating`), `log1p(company_reviews_count)`, plus 100% ESCO skill vectors (`1–8` skills/job, `median = 8.0`).
- **Bonus External Validation Dataset:** `data/interim/pii_redacted/indian_tech_jobs_2026_redacted.csv` (`SRC-02`) has `2,768` independent disclosed salaries (`salary_disclosed == True`) from June 2025 across 6 data/Python roles, usable as an external domain-shift test set after ESCO skill normalization.
- **Required Safeguards:** Deduplicate `97` exact feature-target duplicates, use `GroupShuffleSplit` / `GroupKFold` grouped by `(company_name, normalized_title, normalized_city)`, and disclose the `19.66%` salary disclosure caveat in predictions.

### B. Skill Demand Forecasting — **NOT READY**
- **Evidence:** `jobspiq_snapshots.csv` contains only `2` dates (`2026-10-18` and `2026-11-01`, 14 days apart). `jobs_cleaned.csv` / `SRC-01` spans only ~20 days (`2025-09-25` to `2025-10-15`). `SRC-02` is a single scrape (`2025-06-10`).
- **Conclusion:** Cannot train or backtest SARIMAX, Prophet, or lag-based GBDT forecasting models. Keep the `18`-observation gate in `backend/services/forecast_service.py` until monthly snapshots are collected over time.

### C. Emerging Skill Classification — **NOT READY**
- **Evidence:** No multi-quarter historical demand series or skill emergence dates exist. Creating synthetic growth labels from a single snapshot would be scientifically invalid.
- **What Is Needed:** At least `6–12` monthly snapshots (e.g., via scheduled ingestion from Jobspiq CC BY 4.0 or Naukri/Adzuna APIs) to compute real forward growth rates $\Delta d_{t \to t+6m}$ and define genuine positive/negative emerging-skill labels.

### D. Geographic Hiring Prediction — **PARTIAL**
- **Evidence:** `30,841` (`95.1%`) jobs are cleanly geocoded across `304` Indian cities and `30` states/UTs (`geocoded_jobs.csv`, `city_skill_demand.csv`, `state_skill_demand.csv`).
- **Limitation:** Because all `30,841` jobs come from one 20-day snapshot, we **cannot** forecast future city hiring volume over time. However, geographic features (`normalized_city`, `state`, `city_tier_group`, `latitude`, `longitude`) are **immediately valuable** as predictors inside Salary Prediction and cross-sectional city-skill affinity modeling.

### E. Job Category / Skill Classification — **READY (Recommended #2 Second Model)**
- **Evidence:** `32,438` rows with `0%` missing `role_category` across `19` classes and `100%` ESCO skill coverage (`239,262` links).
- **Critical Leakage Rule:** Exclude `normalized_title` completely (it was used via keyword rules to assign `role_category`). Train strictly on **ESCO skill TF-IDF vectors + domain shares + experience + work mode** to build a genuine **Skill-to-Role Recommender** evaluated with **Macro-F1** and **Top-3 Accuracy** under `StratifiedGroupKFold`.

### F. Skill Clustering — **READY (Already Trained & Deployed)**
- **Evidence:** `scripts/train_skill_clustering.py` already trains a reproducible `SimpleImputer -> StandardScaler -> KMeans(k=5)` pipeline on `1,350` eligible skills (`silhouette = 0.2525`, `inertia = 4999.59`), serialized at `models/saved_models/skill_demand_kmeans.joblib` and served live at `/api/ml/skill-clusters`. Preserve as-is; do not retrain unnecessarily.

---

## 3. Which Datasets Can Be Combined (and Which Cannot)

- **Safe & Recommended Joins:**
  1. `jobs_cleaned.csv` ⋈ `job_skill_relationships.csv` on `job_id` (primary ML feature table).
  2. `job_skill_relationships.csv` ⋈ `skills_normalized.csv` (deduplicated on `canonical_skill_id`) for `13` skill domain features.
  3. `jobs_cleaned.csv` ⋈ `city_coordinates_clean.csv` on `normalized_city` (already pre-joined in `jobs_cleaned.csv`).
- **Cautious External Combination (Optional Phase 2):**
  - `SRC-02` (`indian_tech_jobs_2026_redacted.csv`, `2,768` disclosed salaries) is independent of `SRC-06` (`jobs_cleaned.csv`, `6,376` disclosed salaries). It can be ESCO-normalized and used first as an **external holdout validation set**, and optionally combined later with a `source_id` domain indicator.
- **FORBIDDEN Unions (Same Upstream Data):**
  - **NEVER** union `SRC-01` (`indian-job-market-dataset-2025.xlsx`), `SRC-05` (`india_job_market_intelligence/jobs.csv`), and `SRC-06` (`india_jobs_cleaned.csv` / `jobs_cleaned.csv`) — they are all derived from the same Sept–Oct 2025 Naukri scrape.
  - **NEVER** union `SRC-02`, `SRC-03`, and `SRC-04` — `SRC-03` and `SRC-04` are subsets of `SRC-02`.
