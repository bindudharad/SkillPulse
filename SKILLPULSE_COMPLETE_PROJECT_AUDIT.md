# SKILLPULSE – COMPLETE IMPLEMENTATION AUDIT & PROGRESS REPORT

**Audit Date:** 2026-12-14  
**Repository:** `c:\Projects\SkillPulse`  
**Audit Type:** Read-Only Technical & ML Implementation Audit  

---

## 1. Executive Summary

SkillPulse is an end-to-end Indian tech job-market analytics and skill intelligence platform built with Python (pandas, scikit-learn, Flask) and React + Vite.

**Key Findings:**
- **Data Collection, Data Engineering, and NLP Skill Extraction** are **COMPLETED** and well-structured, producing deduplicated, PII-redacted, ESCO-normalized, and geocoded datasets.
- **Machine Learning (Unsupervised Clustering):** A **K-Means clustering pipeline** (`SimpleImputer -> StandardScaler -> KMeans`, `k=5`) is **COMPLETED**, trained on 1,350 eligible skills (`job_count >= 25`), serialized to `models/saved_models/skill_demand_kmeans.joblib`, and actively served by the Flask backend (`/api/ml/skill-clusters`, `/api/clusters`) and visualized in the React dashboard (`Clustering.jsx`).
- **Machine Learning (Forecasting & Supervised Prediction):** **NOT STARTED / GATED.** No SARIMAX, Prophet, regression, or classification models have been trained for future skill demand forecasting, emerging skill prediction, salary prediction, or geographic hiring prediction. The forecasting module (`backend/services/forecast_service.py`) explicitly enforces a minimum of `18` monthly observations (`REQUIRED_OBSERVATIONS = 18`) and returns `available: false` with an empty `forecasts: []` list because only `2` snapshot dates exist (`2026-10-18` and `2026-11-01` in `jobspiq_snapshots.csv`).
- **Testing & Environment:** `frontend` ESLint (0 errors, 2 warnings) and `vite build` pass. However, `pytest` currently fails during collection due to a **NumPy 2.2.6 vs. NumPy 1.x compiled `pyarrow` / `scikit-learn` binary incompatibility** in the active Python 3.10 environment, plus a `pytest-asyncio` plugin collection error when run without `-p no:asyncio`.

---

## 2. Actual Project Objective

1. Collect and process Indian technology job-market data.
2. Extract and normalize technical skills from job descriptions.
3. Prepare high-quality datasets for Machine Learning.
4. Train and evaluate suitable Machine Learning models.
5. Forecast future technical skill demand and identify emerging skills.
6. Build Flask REST APIs to serve trained models.
7. Display model predictions, analytics, and insights through a React web dashboard.

---

## 3. Technology Stack

| Layer | Technologies Observed |
|---|---|
| **Data & NLP** | Python 3.10, `pandas`, `numpy`, `openpyxl`, `pyarrow` |
| **Machine Learning** | `scikit-learn` (`KMeans`, `SimpleImputer`, `StandardScaler`, `Pipeline`, `PCA`, `silhouette_score`, `adjusted_rand_score`), `joblib`, `matplotlib` |
| **Backend API** | `Flask`, `flask-cors` (with fallback CORS header handler in `backend/app.py`) |
| **Frontend** | `React 18.3.1`, `Vite 5.4.9`, `react-router-dom 6.27.0`, `axios 1.7.7`, `recharts 2.13.0`, `lucide-react 0.454.0` |
| **Testing & Linting** | `pytest 8.4.2`, `eslint 9.13.0` |

---

## 4. Repository Structure

```text
c:\Projects\SkillPulse\
├── backend/                  # Flask app factory, 8 route blueprints, services, data_loader
├── data/
│   ├── interim/              # PII-redacted files, duplicate analysis, NLP eval template
│   └── processed/            # Cleaned jobs, extracted/normalized skills, clusters, geo, roles
├── docs/                     # Project, ML, and QA documentation
├── frontend/                 # React + Vite SPA (10 pages, charts, 3D skill universe)
├── models/saved_models/      # Serialized K-Means joblib/pkl artifacts & evaluation JSONs
├── notebooks/                # 9 Jupyter notebooks (01_dataset_exploration .. 09_skill_demand_forecasting)
├── reports/                  # ML plots/JSON, QA screenshots, academic presentation
├── scripts/                  # 17 Python scripts + 2 PowerShell start scripts
├── sources/                  # 12 cataloged raw archives & repositories + source_manifest.csv
└── tests/                    # test_skillpulse.py, test_skill_clustering.py
```

---

## 5. Data Collection Progress

**Status: COMPLETED**

- **Inventory & Manifest:** `sources/source_manifest.csv` catalogs 12 sources (`SRC-01` through `SRC-12`) with SHA-256 hashes, file counts, sizes, and license status.
- **Primary Job Datasets:**
  - `SRC-01`: Raw Naukri.com India 2025-26 all-industry dataset (97,929 rows).
  - `SRC-02`: Raw Kaggle India Tech Job Market 2026 (23,201 rows).
  - `SRC-06`: `india-tech-talent-intelligence-2026` (32,438 cleaned tech jobs, 241,109 exploded skills).
  - `SRC-07`: `jobspiq-public` (CC BY 4.0, 2 snapshots: `2026-10-18` and `2026-11-01`).
  - `SRC-10`: `india-edu-cities-data` (MIT License, 4,242 Indian cities, 3,697 lat/lng coordinates).
  - `SRC-12`: `tabiya-open-dataset` (ESCO v1.1.1 taxonomy: 13,896 skills, 3,007 occupations, 123,788 relations).

---

## 6. Data Engineering Progress

**Status: COMPLETED**

Implemented via modular scripts in `scripts/`:
- **PII Redaction:** `scripts/redact_pii.py` -> outputs in `data/interim/pii_redacted/`.
- **Preprocessing & Cleaning:** `scripts/run_preprocessing_pipeline.py`, `scripts/preprocess_jobs.py` -> outputs `data/processed/cleaned_jobs/jobs_cleaned.csv` (32,438 jobs).
- **Duplicate Removal:** `scripts/deduplicate_skill_relationships.py` -> outputs `data/processed/normalized_skills/skill_job_relationships_deduplicated.csv`.
- **Geographic Normalization:** `scripts/normalize_city_coordinates.py` -> outputs `geocoded_jobs.csv`, `city_skill_demand.csv`, `state_skill_demand.csv` (304 matched cities).
- **Validation:** `scripts/validate_datasets.py`, `scripts/validate_monthly_snapshots.py`, `scripts/verify_storage.py`.

---

## 7. NLP and Feature Engineering Progress

**Status: COMPLETED (Rule/Taxonomy-Based)**

- **Skill Extraction:** `scripts/extract_skills_nlp.py` -> outputs `data/processed/extracted_skills/extracted_job_skills.csv` and `unmatched_skills.csv`.
- **Skill Normalization & ESCO Mapping:** `scripts/normalize_skills.py` -> outputs `data/processed/normalized_skills/skills_normalized.csv` (18,468 canonical skills) and `skill_taxonomy_mapping.csv`.
- **Feature Engineering:** `scripts/train_skill_clustering.py` and `scripts/train_kmeans.py` compute 8 skill-level numerical features for eligible skills (`job_count >= 25`, `1,350` skills):
  `log_job_count`, `demand_pct`, `role_coverage_pct` / `role_breadth`, `city_coverage_pct` / `city_breadth`, `median_salary_lpa`, `mean_min_experience`, `fresher_share_pct`, `remote_hybrid_share_pct`.

---

## 8. Machine Learning Model Inventory

| Prediction Task | Algorithm | Dataset | Features | Target | Training Status | Evaluation | Saved Model | Integration |
|---|---|---|---|---|---|---|---|---|
| **Skill Demand Segmentation** | `KMeans` (`k=5`, `Pipeline(SimpleImputer, StandardScaler, KMeans)`) | `jobs_cleaned.csv` + `job_skill_relationships.csv` (1,350 eligible skills) | 8 numerical skill features (`log_job_count`, `demand_pct`, `role_coverage_pct`, `city_coverage_pct`, `median_salary_lpa`, `mean_min_experience`, `fresher_share_pct`, `remote_hybrid_share_pct`) | Unsupervised cluster ID (`0..4`) | **Trained** (2026-11-30) | Silhouette Score: `0.2525`, Inertia: `4999.59` (evaluated `k=2..8`) | `models/saved_models/skill_demand_kmeans.joblib` (and `models/saved_models/kmeans/kmeans_model.pkl`) | **Integrated** in `backend/services/clustering_service.py` (`/api/ml/skill-clusters`, `/api/clusters`) |
| **Future Skill Demand Forecasting** | Planned: `SARIMAX` | `jobspiq_snapshots.csv` (currently only 2 dates) | Longitudinal monthly skill counts | Future monthly skill demand | **Not Trained** (Gated: requires 18 monthly observations) | None | None | Gated in `backend/services/forecast_service.py` (`/api/forecast` returns `forecasts: []`) |
| **Emerging Skill Prediction** | None | N/A | N/A | N/A | **Not Trained** | None | None | Historical/descriptive only (`/api/skills/emerging`) |
| **Salary / Compensation Prediction** | None | N/A | N/A | N/A | **Not Trained** | None | None | Descriptive aggregations only (`/api/salaries`) |
| **Geographic Hiring Prediction** | None | N/A | N/A | N/A | **Not Trained** | None | None | Descriptive aggregations only (`/api/geography/*`) |

---

## 9. Training and Evaluation Status

- **Trained:** Only **K-Means Skill Clustering** has been trained and evaluated.
  - `scripts/train_skill_clustering.py` (primary pipeline) and `scripts/train_kmeans.py` (legacy/initial script) both exist.
  - `k=5` was selected with `silhouette_score = 0.2525` and `inertia = 4999.59`.
- **Not Trained:** No supervised ML models (regression/classification) and no time-series forecasting models (SARIMAX/Prophet/LSTM) have been trained.

---

## 10. Saved Model Artifacts

- `models/saved_models/skill_demand_kmeans.joblib` (7,921 bytes) — **Active**, loaded by `backend/services/clustering_service.py` via `joblib.load()`.
- `models/saved_models/skill_demand_model_metadata.json` (1,351 bytes) — **Active**, stores `feature_columns`, `cluster_labels`, and SHA-256 data fingerprints.
- `models/saved_models/kmeans/kmeans_model.pkl` (6,447 bytes) & `scaler.pkl` (1,315 bytes) & `evaluation_metrics.json` (3,006 bytes) — **Legacy/Duplicate** artifacts from `scripts/train_kmeans.py`.

---

## 11. Flask Backend Status

**Status: COMPLETED (for Analytics + K-Means Clustering); GATED (for Forecasting)**

- `backend/app.py` registers 8 blueprints (`health_bp`, `overview_bp`, `skills_bp`, `geography_bp`, `roles_bp`, `salaries_bp`, `clustering_bp`, `forecasting_bp`).
- **ML Inference:** `backend/services/clustering_service.py` loads `skill_demand_kmeans.joblib` and implements `predict_skill_cluster()` as well as `get_clusters_payload()`.
- **Forecasting:** `backend/routes/forecasting.py` and `backend/services/forecast_service.py` return `available: false` and `forecasts: []` until `observations_available >= 18`.

---

## 12. React Dashboard Status

**Status: COMPLETED (UI & API Integration); Forecasting Page Displays Gated Status**

- `frontend/src/api/client.js` connects to `http://127.0.0.1:5000` (or `VITE_API_BASE_URL`) with 17 API client functions.
- Pages implemented: `Overview.jsx`, `SkillExplorer.jsx`, `SkillTrends.jsx`, `GeographicAnalysis.jsx`, `RoleAnalysis.jsx`, `SalaryInsights.jsx`, `Clustering.jsx`, `Forecasting.jsx`, `DataSources.jsx`, `NotFound.jsx`.
- `Forecasting.jsx` calls `fetchForecastStatus()` (`/api/forecast/status`) and renders a progress/gate indicator showing `observations_available` vs. `required_observations` (18).

---

## 13. Testing and Validation Results

- **Frontend ESLint (`npm run lint`):** **PASSED** (0 errors, 2 `react-refresh/only-export-components` warnings in `Navbar.jsx` and `FilterContext.jsx`).
- **Frontend Build (`npm run build`):** **PASSED** (`vite build` succeeded in 9.33s).
- **Backend/ML Pytest (`pytest -v`):** **FAILED** during collection:
  1. `pytest-asyncio` plugin raises `AttributeError: 'Package' object has no attribute 'obj'` when run without `-p no:asyncio`.
  2. When run with `-p no:asyncio`, `tests/test_skillpulse.py` fails to import `sklearn` due to `ImportError: numpy.core.multiarray failed to import` (`pyarrow` compiled against NumPy 1.x running under `NumPy 2.2.6`).

---

## 14. End-to-End Architecture

```text
Sources (12) -> Cleaning & PII Redaction -> ESCO Skill Extraction & Normalization
  ├──> Analytics Tables -> Flask REST APIs -> React Dashboard (Overview, Skills, Geo, Roles, Salaries)
  ├──> Skill Features (1,350 skills) -> K-Means Pipeline (.joblib) -> Flask (/api/ml/skill-clusters) -> Clustering.jsx
  └──> Monthly Snapshots (2 dates) -> [GATED: < 18 obs] -> Forecast Service -> Forecasting.jsx
```

---

## 15. Completed Features

- Data collection & source manifest (`SRC-01` to `SRC-12`).
- PII redaction, job cleaning (32,438 jobs), deduplication, and city geocoding (304 cities).
- ESCO v1.1.1 skill extraction and normalization (18,468 canonical skills).
- K-Means skill clustering pipeline (`k=5`), serialized `.joblib` model, evaluation metrics, and Flask/React integration.
- Full Flask REST API (17 endpoints) and React + Vite dashboard (10 pages).
- Frontend ESLint and Vite production build.

---

## 16. Partially Completed Features

- **Time-Series Forecasting:** Backend gate (`/api/forecast/status`) and frontend UI (`Forecasting.jsx`) are built, but no forecasting model is trained due to insufficient monthly snapshots (2 of 18 required).
- **Automated Testing:** Test files (`tests/test_skillpulse.py`, `tests/test_skill_clustering.py`) exist, but cannot execute in the current Python environment due to NumPy 2.2.6 / `pyarrow` / `pytest-asyncio` incompatibilities.

---

## 17. Not Started Features

- Supervised ML models for **Salary Prediction** (e.g., Ridge/RandomForest/XGBoost).
- Supervised ML models for **Emerging Skill Classification / Growth Prediction**.
- Trained **SARIMAX / Prophet** time-series forecasting models.

---

## 18. Unverified Features

- Live runtime execution of `pytest` suite (`tests/test_skillpulse.py`, `tests/test_skill_clustering.py`) in a compatible Python environment (`numpy<2`).
- Live end-to-end HTTP integration between the running Flask server and React dev server.

---

## 19. Critical Missing Components

1. **Compatible Python Environment (`numpy<2`):** `pytest` and `sklearn` imports fail under `numpy 2.2.6`.
2. **Longitudinal Monthly Snapshots:** Only 2 dates exist; 18+ monthly snapshots are required for SARIMAX forecasting.
3. **Supervised ML Models:** No salary or emerging-skill predictive models exist yet.

---

## 20. Risks and Technical Issues

- **Dependency Conflict:** `NumPy 2.2.6` breaks `pyarrow` and `scikit-learn` imports at runtime.
- **Duplicate Clustering Scripts/Artifacts:** Both `scripts/train_kmeans.py` (`models/saved_models/kmeans/*.pkl`) and `scripts/train_skill_clustering.py` (`models/saved_models/skill_demand_kmeans.joblib`) exist, creating potential confusion.
- **Forecasting Data Bottleneck:** Without historical monthly data ingestion, `/api/forecast` will remain gated.

---

## 21. Remaining Development Roadmap

| Phase | Task Description | Existing Files to Reuse | Files to Modify / Create | Dependencies | Expected Output | Verification Method | Priority |
|---|---|---|---|---|---|---|---|
| **Phase 1: Environment & Tests** | Pin `numpy<2` (or upgrade `pyarrow`/`pytest-asyncio`) in a clean venv and run `pytest` | `requirements.txt`, `tests/` | `requirements.txt` | None | Passing `pytest` suite | `pytest -v` exits 0 | **Critical** |
| **Phase 2: Supervised ML (Salary / Emerging Skills)** | Train & evaluate a salary prediction model (e.g., `RandomForestRegressor` / `GradientBoostingRegressor`) on `jobs_cleaned.csv` | `scripts/train_skill_clustering.py`, `jobs_cleaned.csv` | New: `scripts/train_salary_model.py`, `models/saved_models/salary_model.joblib` | Phase 1 | Trained model + `R²`/`RMSE`/`MAE` metrics | Unit test + evaluation JSON | **High** |
| **Phase 3: Forecasting Pipeline** | Collect/backfill 18+ monthly snapshots or implement a baseline trend-projection model with clear confidence bounds | `backend/services/forecast_service.py`, `jobspiq_snapshots.csv` | `scripts/import_jobspiq_snapshot.py`, New: `scripts/train_forecast_model.py` | Monthly data | Serialized SARIMAX/forecasting model | Backtest MAPE/RMSE | **High** |
| **Phase 4: Flask & React Integration** | Expose new `/api/ml/predict-salary` and `/api/forecast` predictions and wire them to `SalaryInsights.jsx` / `Forecasting.jsx` | `backend/routes/salaries.py`, `frontend/src/pages/Forecasting.jsx` | `backend/routes/salaries.py`, `frontend/src/api/client.js` | Phases 2 & 3 | Live ML predictions in UI | End-to-end API + UI check | **Medium** |
| **Phase 5: Cleanup** | Remove or archive legacy `scripts/train_kmeans.py` and `models/saved_models/kmeans/` | `scripts/train_skill_clustering.py` | `scripts/train_kmeans.py` | Phase 1 | Single canonical clustering pipeline | `pytest` + `git status` | **Low** |

---

## 22. Final Project Completion Assessment

- **Overall Completion:** **~70%** (Data Engineering, NLP/ESCO Normalization, K-Means Clustering, Flask API, and React Dashboard are complete; **Forecasting, Supervised ML Models, and Python Test Environment** remain incomplete).
- **Main ML Objective Achieved?** **Partially.** Unsupervised skill segmentation (K-Means) is trained, saved, and integrated. However, **future skill demand forecasting** and **supervised predictive modeling** are not yet trained or deployed.
