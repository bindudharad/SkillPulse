# SKILLPULSE — AI-POWERED JOB SKILL DEMAND ANALYSIS AND TREND FORECASTING FOR THE INDIAN TECHNOLOGY JOB MARKET

## 1. Title Page Details

- **Project Title:** SkillPulse – AI-Powered Job Skill Demand Analysis and Trend Forecasting for the Indian Technology Job Market
- **Student Name:** `[Insert Student Name]`
- **Roll / Registration Number:** `[Insert Roll Number]`
- **Degree / Programme:** `[Insert Degree & Department, e.g., B.Tech / B.Sc / M.Sc in Computer Science / Data Science]`
- **Institution / University:** `[Insert University / College Name]`
- **Project Supervisor:** `[Insert Supervisor Name & Designation]`
- **Submission Date:** `[Insert Submission Date]` *(Project Verified: `2026-11-30`)*
- **Project Repository Path:** `C:\Projects\SkillPulse`

---

## 2. Abstract

The Indian technology hiring landscape evolves rapidly, yet students, educators, and hiring analysts frequently rely on anecdotal guidance rather than structured labour-market evidence. Raw job-portal listings contain noisy skill tokens, duplicate job–skill records, unstandardized city names, recruiter personally identifiable information (PII), and partial salary disclosures. **SkillPulse** is an end-to-end Data Science, Natural Language Processing (NLP), Machine Learning (ML), and Full-Stack Analytics platform engineered to analyze Indian technology skill demand transparently and reproducibly.

Operating over `32,438` cleaned Indian technology job postings spanning `19` canonical role categories and `304` geocoded cities, the SkillPulse data pipeline preserves `166` original source files untouched (`39/39` canonical SHA-256 hashes verified), redacts `6,662` email addresses and `11,172` Indian mobile numbers (`0` PII leaked across all `19` REST API endpoints), deduplicates `241,109` raw links into `239,262` unique `(job_id, canonical_skill_id)` pairs, and normalizes `18,468` canonical skills using deterministic rule-based matching and the European Commission's ESCO v1.1.1 taxonomy (`23.41%` direct match). On `1,350` eligible skills (`job_count >= 25`), an unsupervised **K-Means Clustering Pipeline** (`SimpleImputer -> StandardScaler -> KMeans`, $K = 5$) segments the market into five cross-sectional demand profiles with **Silhouette Score = `0.2549`**, **Calinski-Harabasz = `391.18`**, **Davies-Bouldin = `1.2431`**, **Inertia = `4,992.21`**, and **Multi-Seed Stability Mean ARI = `0.9755`**. A modular Flask REST API (`19` endpoints, `4.0–102.2 ms` warm latency) serves a responsive light-neumorphic React 18 + Vite 5 dashboard verified across `10/10` viewports (`320×640` to `1920×1080`) and `17/17` automated pytest tests. Time-series forecasting (SARIMAX) is intentionally gated as unavailable because only two Jobspiq snapshots (`2026-10-18`, `2026-11-01`) currently exist, upholding strict scientific integrity.

---

## 3. Keywords

`Job Skill Demand Analysis`, `Indian Technology Job Market`, `ESCO Taxonomy`, `K-Means Clustering`, `PII Redaction`, `Rule-Based NLP`, `Flask REST API`, `React Analytics Dashboard`, `Data Governance`, `Forecasting Readiness`.

---

## 4. Introduction

Understanding which technical competencies employers actually demand—and how demand varies across Indian cities, job roles, experience bands, and compensation brackets—is critical for curriculum design and career planning. SkillPulse transforms fragmented, raw job-market datasets into an interactive intelligence platform grounded in verifiable statistics, clear denominators, and reproducible machine learning.

## 5. Problem Statement

Public job-market datasets suffer from five practical engineering challenges: (1) duplicate job–skill links inflate demand counts, (2) unstructured job descriptions expose recruiter contact details (PII), (3) non-standard city spellings and malformed coordinate tables break geographic mapping, (4) missing salaries (`80.34%` of postings) are often erroneously imputed as zero, and (5) short snapshot windows are frequently misrepresented as long-term time-series forecasts.

## 6. Motivation

Students and early-career engineers need a transparent, interactive platform that distinguishes core broad-market skills (e.g., Python, Java, SQL) from higher-compensation specialized skills (e.g., Airflow, PyTorch, Generative AI) and entry-level accessible skills—without fabricated metrics or opaque "black-box" claims.

## 7. Project Objectives

1. Establish an immutable, SHA-256-verified dataset governance framework (`sources/` and `data/`).
2. Clean, deduplicate, redact PII from, geocode, and normalize Indian tech job postings.
3. Implement deterministic rule-based NLP extraction with ESCO v1.1.1 taxonomy normalization.
4. Build denominator-accurate demand, geographic, role, and salary analytics.
5. Train, evaluate, persist, and serve a reproducible K-Means Skill Demand Clustering pipeline.
6. Deliver a responsive light-neumorphic React + Flask full-stack application with honest forecasting readiness gating and automated QA verification.

## 8. Scope

- **In Scope:** Cross-sectional Indian tech job demand (`32,438` Naukri postings), 2-snapshot Jobspiq benchmark comparison (`76` skills), ESCO v1.1.1 normalization, K-Means skill clustering (`1,350` skills), `19` Flask REST APIs, `9` React dashboard pages + `/skills` & `/cities` aliases + browser Print/Save-as-PDF stylesheet.
- **Out of Scope / Blocked:** SARIMAX/Prophet forecasting (blocked by only 2 snapshots), dedicated downloadable PDF/Excel server exports (not implemented), and live commercial job scraping.

## 9. Existing System and Limitations

Conventional job-market blogs and static Kaggle notebooks rely on uncleaned counts, rarely redact recruiter PII, mix incompatible data sources, omit salary disclosure caveats, lack persisted ML inference pipelines, and do not provide interactive cross-filtered web dashboards.

## 10. Proposed System

SkillPulse introduces a layered, privacy-first architecture separating raw provenance (`sources/`), privacy-redacted interim tables (`data/interim/pii_redacted/`), canonical analytics tables (`data/processed/`), a serialized `scikit-learn` pipeline (`models/saved_models/skill_demand_kmeans.joblib`), a 19-route Flask API (`backend/`), and a responsive light-neumorphic React 18 SPA (`frontend/`).

## 11. System Architecture

```mermaid
flowchart LR
    S["Immutable Sources (166 files, sources/)"] --> P["Preprocessing & PII Redaction (scripts/)"]
    P --> D["Canonical Processed Tables (data/processed/)"]
    D --> ML["K-Means Pipeline Training (train_skill_clustering.py)"]
    ML --> J["Saved Pipeline (.joblib + metadata.json)"]
    D --> API["Flask REST API (19 routes, 127.0.0.1:5000)"]
    J --> API
    API --> UI["React 18 + Vite 5 Light-Neumorphic Dashboard (127.0.0.1:5173)"]
```

## 12. Dataset Sources

| Source ID | Dataset / Repository | Role in SkillPulse | Record Count | Governance Status |
| :--- | :--- | :--- | ---: | :--- |
| `SRC-01` / `SRC-06` | Naukri Indian Tech Job Postings (`tech_jobs_cleaned.csv`) | Primary posting-level corpus | `32,438` jobs | `VERIFICATION_REQUIRED` (Local/Academic Only) |
| `SRC-07`–`SRC-09` | Jobspiq India Skill Demand (`2026-10-18`, `2026-11-01`) | Separate benchmark snapshots | `152` rows (`76` skills × 2) | `VERIFIED` (**CC BY 4.0**) |
| `SRC-12` | ESCO v1.1.1 Taxonomy (`tabiya-open-dataset`) | Canonical skill ontology | `98,319` labels | Upstream EU ESCO **CC BY 4.0**; Tabiya packaging `VERIFICATION_REQUIRED` |
| `SRC-10` | `india-edu-cities-data` (`city-coords.json`, `india_cities.csv`) | Validated WGS84 coordinates | `304` matched cities | `VERIFIED` (**MIT**) |
| `SRC-02` | `indian_tech_jobs_2026.csv` (6-role Data/AI scrape) | Kept strictly separate (not merged) | `23,201` rows | `VERIFICATION_REQUIRED` |

*Compatibility Rule:* Posting-level Naukri data (`32,438` rows) is **never** concatenated with aggregate Jobspiq benchmarks or the 6-role Data/AI scrape, preventing invalid denominators.

## 13. Dataset Description

The canonical posting table (`data/processed/cleaned_jobs/jobs_cleaned.csv`) contains `32,438` jobs across `19` technology role categories, `304` geocoded Indian cities, `6,376` postings with disclosed salary (`19.66%`), and `239,262` deduplicated job–skill links across `18,468` canonical skills.

## 14. Data Preprocessing

Preprocessing (`scripts/run_preprocessing_pipeline.py`, `scripts/build_analytics_tables.py`) standardizes text encodings, parses experience bands, validates numeric ranges, preserves missing salaries as `NaN`, and generates reproducible analytical tables verified by `scripts/verify_storage.py`.

## 15. Data Cleaning and Deduplication

`scripts/deduplicate_skill_relationships.py` removed **`1,847` duplicate `(job_id, canonical_skill_id)` pairs** (`241,109 -> 239,262` unique relationships; `0` duplicates remaining), ensuring multiple mentions of a skill inside one job posting never inflate unique-job demand.

## 16. PII Redaction

`scripts/redact_pii.py` scrubbed **`6,662` email addresses** and **`11,172` Indian mobile numbers** into `data/interim/pii_redacted/` with `0` remaining contact patterns, while preserving 12-digit job IDs and postal codes. Live scanning confirmed **`0` PII hits** across all `19` Flask API responses.

## 17. NLP Skill Extraction

`scripts/extract_skills_nlp.py` performs **deterministic rule-based / dictionary phrase matching** with alias expansion over redacted descriptions, extracting `66,230` deduplicated skill mentions across `18,563` job descriptions. This is **rule-based NLP, not a trained deep-learning NER model**. A small 12-description pilot benchmark achieved `F1 = 1.0000` (pilot check only, not proof of universal 100% accuracy); a blank human-annotation template (`data/interim/nlp_manual_eval_template_200.csv`) is provided for future 200+ description evaluation.

## 18. ESCO Normalization

*This publication uses the ESCO classification of the European Commission.* Extracted and structured skill tokens are normalized against ESCO v1.1.1 (`56,020 / 239,262` links = **`23.41%`** direct canonical match), while unmatched modern technical terms (e.g., frameworks/cloud tooling) are preserved as clean canonical identifiers rather than discarded.

## 19. Demand Analytics

Demand share is strictly defined as:

$$\text{Demand Share (\%)} = \frac{\text{Unique Relevant Jobs Mentioning Skill}}{\text{Total Relevant Jobs in Selected Scope}} \times 100$$

Because a single job posting lists multiple skills, skill percentages do not sum to 100%. Top broad-market skill: **Python** (`4,959` jobs = `15.29%` of `32,438` jobs).

## 20. Geographic Analytics

`scripts/normalize_city_coordinates.py` replaced a malformed coordinate file with `city-coords.json` + `india_cities.csv`, matching **`30,841 / 32,438` postings (`95.08%`)** across `304` Indian cities (`Bangalore`: `9,415` postings). `161` ambiguous and `1,436` unmatched locations are excluded from map markers rather than fabricated.

## 21. Role Analysis

Postings are grouped into **`19` canonical technology role categories** (including Software Engineer, Data Scientist, ML / AI Engineer, DevOps Engineer, QA/Testing, Cloud Architect), powering interactive role-to-skill matrices (`/api/roles`, `/api/roles/skills`, `/api/roles/matrix`).

## 22. Salary Analysis

Only **`6,376 / 32,438` postings (`19.66%`)** disclose annual compensation (median **`₹9.0 LPA`** across disclosed postings; Python median **`₹18.0 LPA`**, `n = 697`; Docker median **`₹17.0 LPA`**). Missing salaries are strictly preserved as `NaN`—never zero—and every salary view explicitly reports disclosure counts and sample-bias caveats.

## 23. K-Means Feature Engineering

From `18,468` canonical skills, **`1,350` eligible skills** (`job_count >= 25`) are represented by **8 numerical features**: `log_job_count`, `demand_pct`, `role_coverage_pct`, `city_coverage_pct`, `median_salary_lpa` (`NaN` for `431` skills with `< 5` disclosed salaries), `mean_min_experience`, `fresher_share_pct`, and `remote_hybrid_share_pct`.

## 24. Model Training and Selection

[`scripts/train_skill_clustering.py`](file:///C:/Projects/SkillPulse/scripts/train_skill_clustering.py) fits `sklearn.pipeline.Pipeline([SimpleImputer(strategy="median"), StandardScaler(), KMeans(n_clusters=5, random_state=42, n_init=20)])` and saves it to [`models/saved_models/skill_demand_kmeans.joblib`](file:///C:/Projects/SkillPulse/models/saved_models/skill_demand_kmeans.joblib). Candidate values $K = 2 \dots 10$ were evaluated:

| $K$ | Inertia (WCSS) | Silhouette Score | Min Size | Max Size | Selection Rationale |
| ---: | ---: | ---: | ---: | ---: | :--- |
| 2 | 8,400.86 | 0.3238 | 308 | 1,042 | Highest overall silhouette, but overly coarse binary split |
| 3 | 6,667.08 | 0.2461 | 196 | 804 | Merges entry-level and specialized segments |
| 4 | 5,789.77 | 0.2394 | 180 | 665 | Local silhouette dip |
| **5** | **4,992.21** | **0.2549** | **35** | **637** | **Selected: local silhouette peak ($K \ge 3$), clear elbow, interpretable 5-segment market** |
| 6–10 | 4,561.26–3,405.89 | 0.2124–0.2341 | 11–35 | 416–503 | Lower silhouette & micro-cluster fragmentation |

*Honest Trade-Off:* $K=2$ has a higher raw Silhouette (`0.3238`), but $K=5$ was selected as the optimal multi-segment trade-off combining the $K \ge 3$ Silhouette peak (`0.2549`), inertia elbow (`4,992.21`), balanced sizes, and `0.9755` multi-seed stability.

## 25. Model Evaluation

Recalculated directly from the saved `.joblib` pipeline on all `1,350` skills (no fabricated classification accuracy):
- **Silhouette Score:** `0.2549`
- **Calinski-Harabasz Index:** `391.18`
- **Davies-Bouldin Index:** `1.2431`
- **Inertia (WCSS):** `4,992.21`
- **Multi-Seed Stability (Mean ARI across seeds `7, 21, 99, 123`):** **`0.9755`**
- **PCA 2D Variance (Visualization Only):** `64.93%` (`PC1: 37.34%`, `PC2: 27.59%`)
- **Fresh-Process Persistence Check:** Isolated subprocess matched `1,350 / 1,350` (`100%`) predictions.
- **Visual Artifacts:** [`reports/ml/kmeans_elbow_plot.png`](file:///C:/Projects/SkillPulse/reports/ml/kmeans_elbow_plot.png), [`reports/ml/kmeans_cluster_visualization.png`](file:///C:/Projects/SkillPulse/reports/ml/kmeans_cluster_visualization.png).

## 26. Cluster Interpretation

| Cluster | Cross-Sectional Label | Skills | Avg Demand % | Median Salary (LPA) | Fresher % | Representative Skills |
| :---: | :--- | ---: | ---: | ---: | ---: | :--- |
| **3** | Core Broad-Market Skills | 35 | 5.059% | ₹15.50 | 15.11% | Python, Java, CSS, SQL, C#, JavaScript |
| **1** | Cross-Role Generalist Skills | 242 | 0.840% | ₹12.75 | 18.75% | hibernate, automation testing, AI, application design |
| **0** | Higher-Compensation Specialized Skills | 216 | 0.206% | ₹18.00 | 8.88% | boot, airflow, generative ai, data integration, pytorch |
| **2** | Domain-Specific / Narrower-Scope Skills (Cluster 2) | 637 | 0.158% | ₹7.50 | 18.34% | sap abap, automation framework, sap s hana, salesforce lightning |
| **4** | Entry-Level Accessible Skills | 220 | 0.200% | ₹4.00 | 51.49% | English, mechanical/design/electrical/civil engineering, PLC |

## 27. Flask Backend

`backend/` implements a service-layered Flask API (`127.0.0.1:5000`, `FLASK_DEBUG=false`) with **`19` unique registered REST routes**, memory-cached `DataStore`, `@lru_cache` `.joblib` loading (`GET /api/ml/skill-clusters`), restricted local CORS, `4.0–102.2 ms` warm latency, `10/10` concurrent reliability, and graceful HTTP 200 `{available: false}` fallback if ML artifacts are missing.

## 28. React Frontend

`frontend/` is a React 18 + Vite 5 SPA (`127.0.0.1:5173`) styled in light neumorphism (`#e9eef5`, `#547bf3` blue, `#8d79ed` violet, `#62cbb8` mint, Manrope & DM Sans), featuring an interactive 3D Skill Universe hero, Recharts visualizations, lazy-loaded routes, reduced-motion support, and `@media print` browser Print/Save-as-PDF styling.

## 29. Dashboard Features

`9` live pages (`/`, `/explorer`, `/trends`, `/geography`, `/roles`, `/salaries`, `/clustering`, `/forecasting`, `/sources`), `2` route aliases (`/skills -> /explorer`, `/cities -> /geography`), and a `404` fallback (`NotFound.jsx`).

## 30. Testing and QA Results

- **Automated Tests (`pytest`):** `17 / 17 PASSED` (`10.00s`) covering data integrity, PII redaction, geocoding, NLP, fresh-process `.joblib` loading, inference, missing/corrupted model fallbacks, and Flask APIs.
- **Storage Governance (`verify_storage.py`):** `PASSED` (`166` sources, `39/39` SHA-256 hashes, `30/30` artifacts).
- **Frontend Lint & Build:** `npm run lint` (`0` errors), `vite build` (`6.79s`).
- **Browser Visual & Responsive QA:** `10 / 10` viewports **PASS** (`320×640` through `1920×1080`, `0px` horizontal overflow, `0` console errors, `0` failed requests; `BUG-01`–`BUG-09` fixed).

## 31. Results and Discussion

SkillPulse demonstrates that India's technology job market is strongly bimodal between a compact core of `35` broad-market foundational skills (`C3`, led by Python, Java, SQL) and specialized high-compensation tooling (`C0`, median `₹18.0 LPA`, `32.5%` remote/hybrid), alongside `220` entry-level accessible skills (`C4`, `51.49%` fresher share).

## 32. Limitations

1. **SARIMAX Forecasting Unavailable:** Only `2` Jobspiq snapshots (`2026-10-18`, `2026-11-01`, 14 days apart) exist; `12–24+` consistent monthly observations are required for valid chronological forecasting (MAE/RMSE evaluation).
2. **Salary Disclosure Bias:** Only `19.66%` (`6,376`) of postings disclose salary.
3. **Geographic Exclusions:** `4.92%` (`1,597`) of postings are ambiguous or unmatched.
4. **Rule-Based NLP Pilot:** Evaluated on 12 pilot samples; larger 200+ manual evaluation pending.
5. **Exports:** Browser Print/Save-as-PDF is supported; dedicated downloadable PDF/Excel `.xlsx` exports are not implemented.

## 33. Ethical and Privacy Considerations

All recruiter emails and Indian phone numbers are redacted prior to NLP, ML, and API serving (`0` PII leaked). Unverified datasets are restricted from public redistribution, and no synthetic observations or fabricated accuracy metrics are presented.

## 34. Licensing and Attribution Considerations

- **Jobspiq (`SRC-07`–`SRC-09`):** CC BY 4.0 (mandatory attribution included).
- **European Commission ESCO v1.1.1:** CC BY 4.0 / Decision `2011/833/EU` (*"This publication uses the ESCO classification of the European Commission."*).
- **MIT Code/City Packages (`SRC-06` code, `SRC-10`, `SRC-11`):** MIT notices preserved.
- **Naukri/Kaggle & Tabiya Local Packaging (`SRC-01`–`SRC-06` data, `SRC-12`):** Retained as `VERIFICATION_REQUIRED`; excluded from external redistribution. See [`docs/ACADEMIC_DATA_USAGE_AND_ATTRIBUTION.md`](ACADEMIC_DATA_USAGE_AND_ATTRIBUTION.md).

## 35. Conclusion

SkillPulse achieves all academic objectives, delivering a governed, privacy-safe, ML-powered Indian tech skill analytics platform verified as **DEMONSTRATION READY**.

## 36. Future Enhancements

1. Automated monthly Jobspiq snapshot ingestion (`scripts/import_jobspiq_snapshot.py`) to unlock SARIMAX/Prophet forecasting evaluated via chronological train/test splits, MAE, and RMSE.
2. Large-scale manual NLP evaluation (`200+` descriptions using `nlp_manual_eval_template_200.csv`) and domain-adapted NER.
3. Dedicated server-side PDF/Excel report export endpoints and Vite `manualChunks` bundle optimization.

## 37. References

1. European Commission — ESCO (European Skills, Competences, Qualifications and Occupations) v1.1.1: `https://esco.ec.europa.eu/en` (CC BY 4.0 / Commission Decision 2011/833/EU).
2. Jobspiq Public India Skill Demand Dataset (`2026-10-18`, `2026-11-01`): `https://github.com/jobspiq/jobspiq-public` (CC BY 4.0).
3. India Edu Cities Data (`city-coords.json`, `india_cities.csv`): `https://npmjs.com/package/india-edu-cities-data` (MIT License).
4. Scikit-learn (`Pipeline`, `SimpleImputer`, `StandardScaler`, `KMeans`, `silhouette_score`, `calinski_harabasz_score`, `davies_bouldin_score`, `adjusted_rand_score`): `https://scikit-learn.org/`.
5. Flask Web Framework (`https://flask.palletsprojects.com/`), React (`https://react.dev/`), Vite (`https://vitejs.dev/`), Recharts (`https://recharts.org/`).
