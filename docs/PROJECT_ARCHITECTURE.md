# SkillPulse — Project Architecture

**SkillPulse** is an end-to-end Data Engineering, NLP, Machine Learning, and Analytics platform for analyzing job skill demand, geographic talent hubs, compensation patterns, and longitudinal skill trends in the Indian technology job market.

## 1. End-to-End System Architecture

```mermaid
flowchart TD
    S["sources/ (12 Immutable Repos & Archives)"] --> R["data/raw/ (Hash-Verified Canonical Raw Inputs)"]
    R --> P["Preprocessing & PII Redaction (notebooks/02-03, scripts/)"]
    R_ESCO["data/raw/skill_taxonomy/esco/ (ESCO v1.1.1)"] --> NLP["NLP Extraction & ESCO Normalization (notebooks/04)"]
    R_GEO["data/raw/geographic/india_cities/ (Cities & Coords)"] --> GEO["Geographic Analysis (notebooks/06)"]
    P --> I["data/interim/ (PII-Redacted Postings)"]
    I --> NLP
    NLP --> PROC["data/processed/ (cleaned_jobs, normalized_skills, job_skills, monthly_skill_demand)"]
    PROC --> ANA["Analytics & ML (notebooks/05-09: Demand, Geo, Roles, K-Means, SARIMAX*)"]
    ANA --> MOD["models/saved_models/ (Classifiers, K-Means, SARIMAX*)"]
    PROC --> API["backend/ (Flask REST APIs)"]
    MOD --> API
    API --> UI["frontend/ (React Interactive Dashboard)"]
    PROC --> REP["reports/ (Analytical Figures & Academic Reports)"]
```

*\*SARIMAX forecasting and MAE/RMSE time-series evaluation are gated until 18–24+ consistent monthly snapshots are accumulated in `data/processed/monthly_skill_demand/`.*

## 2. Layer Responsibilities

1. **Provenance Layer (`sources/`):** Read-only storage of all 12 original repositories and archives (`sources/repositories/`, `sources/archives/`), indexed by `sources/source_manifest.csv` and `sources/SOURCE_README.md`.
2. **Curated Data Lake (`data/`):**
   - `data/raw/`: Hash-verified canonical raw datasets partitioned by domain (`job_postings/`, `historical_demand/`, `salary/`, `skill_taxonomy/esco/`, `geographic/india_cities/`, `job_descriptions/`, `other/`).
   - `data/interim/`: PII-redacted descriptions, deduplicated raw tables, and city-geocoded joins.
   - `data/processed/`: Analysis-ready tables partitioned by analytical domain (`cleaned_jobs/`, `normalized_skills/`, `job_skills/`, `monthly_skill_demand/`, `geographic_analysis/`, `role_analysis/`, `salary_analysis/`, `skill_features/`).
   - `data/external/`: Future external reference tables.
3. **Data Science & ML Layer (`notebooks/`, `scripts/`, `models/saved_models/`):**
   - `scripts/`: `audit_datasets.py`, `calculate_hashes.py`, `verify_storage.py` for automated governance and integrity checks.
   - `notebooks/01`–`09`: Reproducible pipeline from exploration and quality analysis through NLP extraction, ESCO normalization, geographic/role/salary analytics, K-Means clustering, and SARIMAX forecasting.
   - `models/saved_models/`: Serialized scikit-learn / statsmodels / NLP artifacts.
4. **Application Layer (`backend/`, `frontend/`):**
   - `backend/` (**Flask APIs**): Serves aggregated skill demand, role-skill matrices, geocoded city heatmaps, salary quartiles, K-Means cluster assignments, and future SARIMAX forecasts via JSON REST endpoints.
   - `frontend/` (**React Dashboard**): Interactive UI consuming Flask endpoints for recruiters, job seekers, and workforce analysts (filtering by role, city/state, experience tier, and skill group).
5. **Governance & Reporting (`docs/`, `reports/`):** Machine-readable inventory, 5-level duplicate audit, data dictionary, licence register, methodology guide, and final summary reports.
