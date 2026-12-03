# SkillPulse — ML Model Implementation Report

**Model:** K-Means Skill Demand Clustering (`skill_demand_kmeans`)  
**Implementation Date (UTC):** `2026-11-30T14:35:34Z`  
**Training Script:** [`scripts/train_skill_clustering.py`](file:///C:/Projects/SkillPulse/scripts/train_skill_clustering.py)  
**Saved Pipeline:** [`models/saved_models/skill_demand_kmeans.joblib`](file:///C:/Projects/SkillPulse/models/saved_models/skill_demand_kmeans.joblib)  
**Model Metadata:** [`models/saved_models/skill_demand_model_metadata.json`](file:///C:/Projects/SkillPulse/models/saved_models/skill_demand_model_metadata.json)

---

## 1. Datasets Used

All original raw datasets in [`sources/`](file:///C:/Projects/SkillPulse/sources/) (`166` files) and canonical datasets in `data/` (`39/39` SHA-256 verified by [`scripts/verify_storage.py`](file:///C:/Projects/SkillPulse/scripts/verify_storage.py)) remain completely untouched. Training consumes only the deduplicated, PII-redacted, ESCO-normalized, and city-geocoded processed tables:

- [`data/processed/cleaned_jobs/jobs_cleaned.csv`](file:///C:/Projects/SkillPulse/data/processed/cleaned_jobs/jobs_cleaned.csv) — `32,438` jobs (`19` canonical role categories, `304` matched Indian cities), SHA-256: `89f659438b6a9a9d044fcfbbd4251eeb4ceaaaafef9b58871e2e3bf205ae43c2`
- [`data/processed/job_skills/job_skill_relationships.csv`](file:///C:/Projects/SkillPulse/data/processed/job_skills/job_skill_relationships.csv) — `239,262` unique `(job_id, canonical_skill_id)` relationships (deduplicated from `241,109`), SHA-256: `d2abe390b58285c895f88c517c2ae97025f44ddfb97aaad3802122a17522b534`
- [`data/processed/normalized_skills/skills_normalized.csv`](file:///C:/Projects/SkillPulse/data/processed/normalized_skills/skills_normalized.csv) — `18,468` canonical skills (`23.41%` ESCO v1.1.1 direct match; unmatched technical terms preserved)

**Eligibility Filtering:** Skills with `job_count >= 25` are included, yielding **`1,350` eligible canonical skills**. Missing salary values (`disclosed_salary_count < 5`, `431` skills) are kept as `NaN` — never encoded as `0.0`.

---

## 2. Features Created (8 Numerical Features)

| Feature | Description | Non-Null | Missing | Median | Mean | Std |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| `log_job_count` | $\ln(1 + \text{job\_count})$ | 1,350 | 0 | 3.9890 | 4.2740 | 0.9217 |
| `demand_pct` | Percentage of all `32,438` jobs mentioning the skill | 1,350 | 0 | 0.1634 | 0.4218 | 0.9646 |
| `role_coverage_pct` | Share of `19` tech role categories mentioning the skill | 1,350 | 0 | 31.58 | 37.3687 | 21.3108 |
| `city_coverage_pct` | Share of `304` geocoded Indian cities mentioning the skill | 1,350 | 0 | 3.95 | 5.2731 | 3.7558 |
| `median_salary_lpa` | Median disclosed salary in INR LPA (when sample $\ge 5$) | 919 | 431 | 10.00 | 10.9671 | 6.8812 |
| `mean_min_experience` | Mean minimum experience required (years) | 1,350 | 0 | 4.9950 | 5.0828 | 1.4904 |
| `fresher_share_pct` | Share of skill postings open to freshers (`<= 1 yr`) | 1,350 | 0 | 18.67 | 22.2175 | 16.8977 |
| `remote_hybrid_share_pct` | Share of skill postings tagged remote or hybrid | 1,350 | 0 | 6.32 | 11.8865 | 15.1154 |

---

## 3. Training Methodology & Selected Cluster Count

- **Pipeline:** `sklearn.pipeline.Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler()), ("kmeans", KMeans(n_clusters=5, random_state=42, n_init=20))])`
- **Cluster-Count Evaluation ($K = 2 \dots 10$):**
  - $K=2$: Inertia `8400.86`, Silhouette `0.3238` (too coarse)
  - $K=3$: Inertia `6667.08`, Silhouette `0.2461`
  - $K=4$: Inertia `5789.77`, Silhouette `0.2394`
  - **$K=5$ (Selected):** Inertia **`4992.21`**, Silhouette **`0.2549`**, `min_cluster_size = 35`, `max_cluster_size = 637`
  - $K=6 \dots 10$: Silhouette drops to `0.2124 – 0.2341` and fragments into micro-clusters (`11 – 17` skills).
- **Forecasting Governance:** Time-series forecasting (SARIMAX) was intentionally **not** trained on the 2 available Jobspiq snapshots (`2026-10-18`, `2026-11-01`).

---

## 4. Evaluation Metrics & Cluster Profiles

- **Selected $K$:** `5`
- **Silhouette Score:** `0.2549`
- **Inertia (WCSS):** `4,992.21`
- **Multi-Seed Stability (Adjusted Rand Index across seeds `7, 21, 99, 123`):** **`0.9755`** (`[0.9978, 0.9543, 0.9522, 0.9978]`)
- **PCA 2D Explained Variance (Visualization Only):** `64.93%` (`PC1: 37.34%`, `PC2: 27.59%`)

| Cluster | Cross-Sectional Label | Skills | Avg Demand % | Median Salary (LPA) | Representative Skills |
| :---: | :--- | ---: | ---: | ---: | :--- |
| **3** | Core Broad-Market Skills | 35 | 5.059% | ₹15.50 | Python, Java, CSS, SQL, C#, JavaScript |
| **1** | Cross-Role Generalist Skills | 242 | 0.840% | ₹12.75 | hibernate, automation testing, AI, application design, Visual Studio .NET |
| **0** | Higher-Compensation Specialized Skills | 216 | 0.206% | ₹18.00 | boot, airflow, generative ai, data integration, pytorch |
| **2** | Domain-Specific / Narrower-Scope Skills (Cluster 2) | 637 | 0.158% | ₹7.50 | sap abap development, automation framework, sap s hana, salesforce lightning |
| **4** | Entry-Level Accessible Skills | 220 | 0.200% | ₹4.00 | English, mechanical/design/electrical/civil engineering, PLC |

---

## 5. Saved Model Locations & Artifacts

- [`models/saved_models/skill_demand_kmeans.joblib`](file:///C:/Projects/SkillPulse/models/saved_models/skill_demand_kmeans.joblib)
- [`models/saved_models/skill_demand_model_metadata.json`](file:///C:/Projects/SkillPulse/models/saved_models/skill_demand_model_metadata.json)
- [`data/processed/skill_clusters/skill_cluster_assignments.csv`](file:///C:/Projects/SkillPulse/data/processed/skill_clusters/skill_cluster_assignments.csv)
- [`data/processed/skill_clusters/skill_cluster_profiles.csv`](file:///C:/Projects/SkillPulse/data/processed/skill_clusters/skill_cluster_profiles.csv)
- [`reports/ml/kmeans_evaluation.json`](file:///C:/Projects/SkillPulse/reports/ml/kmeans_evaluation.json)
- [`reports/ml/kmeans_elbow_plot.png`](file:///C:/Projects/SkillPulse/reports/ml/kmeans_elbow_plot.png)
- [`reports/ml/kmeans_cluster_visualization.png`](file:///C:/Projects/SkillPulse/reports/ml/kmeans_cluster_visualization.png)

---

## 6. Inference Validation & Automated Test Results

Verified via [`tests/test_skill_clustering.py`](file:///C:/Projects/SkillPulse/tests/test_skill_clustering.py) and [`tests/test_skillpulse.py`](file:///C:/Projects/SkillPulse/tests/test_skillpulse.py) (**`17 passed in 15.04s`**):

1. **Fresh-Process Model Loading:** Isolated Python subprocess loaded `skill_demand_kmeans.joblib`, verified `["imputer", "scaler", "kmeans"]` steps, and matched **`1,350 / 1,350` (`100%`)** of saved assignments in `skill_cluster_assignments.csv`.
2. **Inference & NaN Handling:** `predict_skill_cluster()` returned valid cluster IDs (`0..4`) for both complete feature vectors and vectors with `median_salary_lpa=None`.
3. **Failure Protection:** Verified `ValueError` on invalid/infinite inputs, `FileNotFoundError` on missing `.joblib`, `RuntimeError` on corrupted `.joblib`, and graceful `HTTP 200 {available: false, error: ...}` fallback when model artifacts are absent without impacting `/api/overview`.

---

## 7. Backend & Frontend Integration (Additive & Minimal)

| File Modified / Added | Scope |
| :--- | :--- |
| [`scripts/train_skill_clustering.py`](file:///C:/Projects/SkillPulse/scripts/train_skill_clustering.py) | New reproducible K-Means training, evaluation, plotting, and saving script |
| [`backend/config.py`](file:///C:/Projects/SkillPulse/backend/config.py) | Additive path constants for saved `.joblib`, metadata, profiles, assignments, and evaluation JSON |
| [`backend/services/clustering_service.py`](file:///C:/Projects/SkillPulse/backend/services/clustering_service.py) | Added `load_saved_kmeans_pipeline()`, `predict_skill_cluster()`, and disk-verified payload serving with safe missing/corrupted fallbacks |
| [`backend/routes/clustering.py`](file:///C:/Projects/SkillPulse/backend/routes/clustering.py) | Added `GET /api/ml/skill-clusters` alongside backwards-compatible `GET /api/clusters` |
| [`frontend/src/api/client.js`](file:///C:/Projects/SkillPulse/frontend/src/api/client.js) | Pointed `fetchClusters` to `/api/ml/skill-clusters` (1-line additive change) |
| [`frontend/src/pages/Clustering.jsx`](file:///C:/Projects/SkillPulse/frontend/src/pages/Clustering.jsx) | Connected live ML payload into existing `PageHeader`, `MetricCard`, `neu-card`, Recharts `ScatterChart`, `data-table`, `ErrorState`, and `EmptyState` components with **zero CSS or layout redesign** |
| [`tests/test_skill_clustering.py`](file:///C:/Projects/SkillPulse/tests/test_skill_clustering.py) | New 8-test ML & failure-protection test suite |
| [`docs/ml/MODEL_DEVELOPMENT_REPORT.md`](file:///C:/Projects/SkillPulse/docs/ml/MODEL_DEVELOPMENT_REPORT.md) | Full academic ML model report |
| [`docs/ml/MODEL_IMPLEMENTATION_REPORT.md`](file:///C:/Projects/SkillPulse/docs/ml/MODEL_IMPLEMENTATION_REPORT.md) | This implementation report |
