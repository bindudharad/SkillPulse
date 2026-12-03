# SkillPulse — Academic Project Explanation

**Title:** SkillPulse – AI-Powered Job Skill Demand Analysis and Trend Forecasting for the Indian Technology Job Market  
**Location:** `C:\Projects\SkillPulse`

---

## 1. Problem Statement

Students, job seekers, educators, and hiring planners in India often rely on anecdotal claims when deciding which technical skills to learn or prioritize. Raw job-portal listings are noisy, contain duplicate skill mentions, mix inconsistent city names, expose recruiter personal contact details (PII), and disclose salaries on only a fraction of postings.

## 2. Project Objectives

1. Build a governed, reproducible data-engineering pipeline over real Indian technology job-market datasets while preserving all raw sources untouched.
2. Clean, deduplicate, redact PII from, geocode, and normalize technical skills against the European ESCO v1.1.1 taxonomy.
3. Compute accurate, denominator-consistent demand, geographic, role-level, and salary analytics.
4. Train, evaluate, persist, and serve an unsupervised **K-Means Skill Demand Clustering** machine-learning model.
5. Present insights in a responsive, accessible, light-neumorphic React web application backed by a Flask REST API, while remaining scientifically honest about time-series forecasting limitations.

## 3. Dataset Sources

All `166` original files are preserved untouched under `sources/` and `39/39` canonical datasets are SHA-256 verified (`scripts/verify_storage.py`):

- **Primary Posting Corpus:** Cleaned Indian tech job postings (`32,438` jobs across `19` canonical role categories and `304` matched Indian cities).
- **Skill Taxonomy:** ESCO v1.1.1 skill ontology (`23.41%` direct canonical match; unmatched modern tech terms preserved cleanly).
- **Geographic Reference:** `city-coords.json` + `india_cities.csv` (`95.08%` geocoding match rate; `30,841` matched postings).
- **Historical Demand Snapshots:** Two Jobspiq India skill-demand snapshots (`2026-10-18` and `2026-11-01`, `76` benchmark skills).

## 4. Data Preprocessing & PII Redaction

- **Deduplication (`scripts/deduplicate_skill_relationships.py`):** Removed duplicate `(job_id, canonical_skill_id)` links (`241,109 -> 239,262` unique relationships) so repeated mentions in one job never inflate unique-job demand.
- **PII Redaction (`scripts/redact_pii.py`):** Redacted `6,662` email addresses and `11,172` Indian mobile numbers from derived job descriptions into `data/interim/pii_redacted/`, verified `0` PII across all 19 Flask API endpoints.

## 5. NLP & ESCO Skill Normalization (Distinguished from ML)

SkillPulse uses **rule-based / dictionary NLP matching combined with ESCO v1.1.1 taxonomy normalization** (`scripts/extract_skills_nlp.py`, `66,230` mentions across `18,563` jobs) to map variations and abbreviations to `18,468` canonical skills. This stage is deterministic rule/taxonomy engineering — **it is clearly distinguished from the trained K-Means machine-learning model**.

## 6. Analytics Modules

- **Demand Analytics:** Demand share = `(Unique jobs mentioning skill / Total relevant jobs) × 100`. Percentages do not sum to 100% because each job requests multiple skills (e.g., Python appears in `4,959 / 32,438 = 15.29%`).
- **Geographic Analysis:** Aggregates skill demand across `304` geocoded Indian cities (`95.08%` match; `161` ambiguous and `1,436` unmatched records excluded from coordinates rather than fabricated).
- **Role Analysis:** Maps technical skill demand across `19` technology career roles (e.g., Software Engineer, Data Scientist, ML / AI Engineer, DevOps Engineer).
- **Salary Analysis:** Strictly separates disclosed-salary samples (`6,376` postings, `19.66%` disclosure rate, median `₹9.0 LPA`) from total postings. Missing salaries are kept as `NaN` — never encoded as `0`.

## 7. Trained Machine-Learning Model: K-Means Skill Demand Clustering

- **Training Script:** `scripts/train_skill_clustering.py`
- **Eligible Universe:** `1,350` canonical skills with `job_count >= 25` (`median_salary_lpa` kept `NaN` when disclosed count `< 5`).
- **8 Engineered Features:** `log_job_count`, `demand_pct`, `role_coverage_pct`, `city_coverage_pct`, `median_salary_lpa`, `mean_min_experience`, `fresher_share_pct`, `remote_hybrid_share_pct`.
- **Pipeline:** `sklearn.pipeline.Pipeline([SimpleImputer(strategy="median"), StandardScaler(), KMeans(n_clusters=5, random_state=42, n_init=20)])` saved to `models/saved_models/skill_demand_kmeans.joblib`.
- **Evaluation ($K = 2 \dots 10$):** Selected **$K = 5$** with **Silhouette Score = `0.2549`**, **Inertia = `4,992.21`**, and **Multi-Seed Stability Mean ARI = `0.9755`** (4 random seeds). Because K-Means is unsupervised, no classification accuracy is fabricated.
- **5 Cross-Sectional Segments:**
  - `C3` Core Broad-Market Skills (`35` skills, avg demand `5.059%`, median `₹15.50 LPA` — Python, Java, SQL, CSS, C#, JavaScript)
  - `C1` Cross-Role Generalist Skills (`242` skills, avg demand `0.840%`, median `₹12.75 LPA`)
  - `C0` Higher-Compensation Specialized Skills (`216` skills, avg demand `0.206%`, median `₹18.00 LPA` — airflow, generative ai, pytorch)
  - `C2` Domain-Specific / Narrower-Scope Skills (`637` skills, avg demand `0.158%`, median `₹7.50 LPA` — SAP ABAP, Salesforce Lightning)
  - `C4` Entry-Level Accessible Skills (`220` skills, avg demand `0.200%`, median `₹4.00 LPA`, fresher share `51.49%`)

## 8. System Architecture (Flask + React)

- **Backend (`backend/`):** Modular Flask application exposing `19` registered REST endpoints (`4.0ms – 102.2ms` warm latency), cached `DataStore`, `@lru_cache` `.joblib` loader (`GET /api/ml/skill-clusters`), restricted CORS, and graceful fallback when artifacts are absent.
- **Frontend (`frontend/`):** React 18 + Vite 5 SPA using a light-neumorphic design system (`#e9eef5`, blue/violet/mint accents, Manrope & DM Sans typography), Recharts visualizations, an interactive 3D Skill Universe hero, lazy-loaded route chunks, and browser print stylesheet (`@media print`).

## 9. Forecasting Limitation & Future Improvements

- **Forecasting Honesty:** Only `2` Jobspiq snapshots (`2026-10-18`, `2026-11-01`, 14 days apart) exist. Training SARIMAX or Prophet on 2 points would be statistically invalid; SkillPulse therefore displays an honest readiness notice explaining that `12–24+` consistent monthly observations are required.
- **Future Work:** Automated monthly snapshot ingestion to unlock SARIMAX/Prophet forecasting, dedicated downloadable PDF/Excel report exports, and fine-tuned NER models for implicit skill extraction.
