# SkillPulse — Machine Learning Model Development Report

**Model:** K-Means Skill Demand Clustering (`skill_demand_kmeans`)  
**Training Timestamp (UTC):** `2026-11-30T14:35:34Z`  
**Training Script:** [`scripts/train_skill_clustering.py`](file:///C:/Projects/SkillPulse/scripts/train_skill_clustering.py)  
**Saved Pipeline:** [`models/saved_models/skill_demand_kmeans.joblib`](file:///C:/Projects/SkillPulse/models/saved_models/skill_demand_kmeans.joblib)  
**Model Metadata:** [`models/saved_models/skill_demand_model_metadata.json`](file:///C:/Projects/SkillPulse/models/saved_models/skill_demand_model_metadata.json)

---

## 1. Problem Statement

SkillPulse analyzes technical skill demand across the Indian technology job market. Rather than ranking skills solely by raw mention frequency, we formulate an **unsupervised multi-dimensional skill segmentation** problem: group canonical technical skills into interpretable market segments based jointly on their **demand volume**, **cross-role breadth**, **geographic reach**, **disclosed compensation**, **experience requirements**, **entry-level accessibility**, and **remote/hybrid prevalence**.

Because the primary cleaned Indian tech job dataset is a cross-sectional corpus (and the separate Jobspiq snapshot series contains only 2 timestamps: `2026-10-18` and `2026-11-01`), this model strictly performs **cross-sectional demand segmentation** and intentionally keeps time-series forecasting separate.

---

## 2. Dataset Sources & Fingerprints

The training pipeline consumes the deduplicated, PII-redacted, ESCO-normalized, and city-geocoded canonical tables produced by the SkillPulse preprocessing pipeline:

| Dataset | Path | Records | SHA-256 Fingerprint |
| :--- | :--- | ---: | :--- |
| Cleaned Indian Tech Jobs | [`data/processed/cleaned_jobs/jobs_cleaned.csv`](file:///C:/Projects/SkillPulse/data/processed/cleaned_jobs/jobs_cleaned.csv) | 32,438 jobs (19 role categories, 304 matched cities) | `89f659438b6a9a9d044fcfbbd4251eeb4ceaaaafef9b58871e2e3bf205ae43c2` |
| Deduplicated Job–Skill Links | [`data/processed/job_skills/job_skill_relationships.csv`](file:///C:/Projects/SkillPulse/data/processed/job_skills/job_skill_relationships.csv) | 239,262 unique `(job_id, canonical_skill_id)` pairs | `d2abe390b58285c895f88c517c2ae97025f44ddfb97aaad3802122a17522b534` |
| Normalized Skill Taxonomy | [`data/processed/normalized_skills/skills_normalized.csv`](file:///C:/Projects/SkillPulse/data/processed/normalized_skills/skills_normalized.csv) | 18,468 canonical skills (ESCO v1.1.1 + preserved custom tech terms) | Derived from canonical pipeline |

All original raw datasets under [`sources/`](file:///C:/Projects/SkillPulse/sources/) remain completely untouched.

---

## 3. Data Preparation

Before feature aggregation and clustering, the training pipeline enforces the following data hygiene rules:

1. **Deduplication:** Duplicate `(job_id, canonical_skill_id)` pairs are removed (`241,109` raw links → `239,262` unique relationships).
2. **Skill Normalization:** Skill strings are mapped to ESCO v1.1.1 canonical concepts where justified (`23.41%` direct match), while unmatched domain/technology terms are preserved cleanly as normalized canonical skills.
3. **Eligibility Threshold:** From `18,468` canonical skills, only skills appearing in at least **`25` distinct job postings** (`min_job_count_threshold = 25`) are included, yielding **`1,350` eligible skills** and preventing ultra-sparse tail noise from distorting cluster centroids.
4. **Honest Salary Missingness:** `median_salary_lpa` is computed **only** when a skill has at least **`5` postings with disclosed salary** (`min_salary_sample_threshold = 5`). Skills with `< 5` disclosed salaries retain `NaN` (`431` of `1,350` skills) and are **never** encoded as `0.0`. Missing salary values are imputed strictly inside the fitted `sklearn.pipeline.Pipeline` via `SimpleImputer(strategy="median")`.

---

## 4. Feature Engineering

Each of the `1,350` eligible canonical skills is represented by **8 numerical features**:

| Feature | Definition | Non-Null | Missing | Min | Median | Max | Mean | Std | IQR Outliers |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `log_job_count` | $\ln(1 + \text{job\_count})$ to tame right-skewed mention counts | 1,350 | 0 | 3.2581 | 3.9890 | 8.5092 | 4.2740 | 0.9217 | 53 |
| `demand_pct` | Percentage of all `32,438` jobs mentioning the skill | 1,350 | 0 | 0.0771 | 0.1634 | 15.2876 | 0.4218 | 0.9646 | 162 |
| `role_coverage_pct` | Share of the `19` canonical tech role categories mentioning the skill | 1,350 | 0 | 5.26 | 31.58 | 100.00 | 37.3687 | 21.3108 | 0 |
| `city_coverage_pct` | Share of the `304` geocoded Indian cities mentioning the skill | 1,350 | 0 | 0.00 | 3.95 | 27.30 | 5.2731 | 3.7558 | 108 |
| `median_salary_lpa` | Median disclosed annual salary (INR LPA, when disclosed count $\ge 5$) | 919 | 431 | 2.00 | 10.00 | 37.50 | 10.9671 | 6.8812 | 9 |
| `mean_min_experience` | Mean minimum years of experience requested across postings | 1,350 | 0 | 0.00 | 4.9950 | 11.00 | 5.0828 | 1.4904 | 84 |
| `fresher_share_pct` | Percentage of skill postings open to freshers (`min_experience <= 1`) | 1,350 | 0 | 0.00 | 18.67 | 100.00 | 22.2175 | 16.8977 | 80 |
| `remote_hybrid_share_pct` | Percentage of skill postings tagged remote or hybrid | 1,350 | 0 | 0.00 | 6.32 | 100.00 | 11.8865 | 15.1154 | 83 |

All 8 features are standardized to zero mean and unit variance using `StandardScaler()` inside the `Pipeline` so Euclidean K-Means distances are scale-invariant.

---

## 5. Model Selection ($K = 2 \dots 10$)

Candidate cluster counts from $K = 2$ to $K = 10$ were evaluated on the full 8-feature scaled matrix using **Within-Cluster Sum of Squares (Inertia)**, **Silhouette Score**, and cluster size balance (`random_state=42`, `n_init=20`):

| $K$ | Inertia (WCSS) | Silhouette Score | Min Cluster Size | Max Cluster Size | Selection Notes |
| ---: | ---: | ---: | ---: | ---: | :--- |
| 2 | 8,400.86 | 0.3238 | 308 | 1,042 | Too coarse (binary split only) |
| 3 | 6,667.08 | 0.2461 | 196 | 804 | Merges entry-level and specialized segments |
| 4 | 5,789.77 | 0.2394 | 180 | 665 | Local silhouette dip |
| **5** | **4,992.21** | **0.2549** | **35** | **637** | **Selected: best silhouette peak for $K \ge 3$ + clear elbow + distinct 5-segment structure** |
| 6 | 4,561.26 | 0.2127 | 35 | 503 | Sharp silhouette drop (`-0.0422`) |
| 7 | 4,218.32 | 0.2124 | 11 | 443 | Fragments into tiny 11-skill cluster |
| 8 | 3,913.96 | 0.2125 | 12 | 432 | Over-fragmented |
| 9 | 3,620.92 | 0.2213 | 17 | 419 | Diminishing inertia return |
| 10 | 3,405.89 | 0.2341 | 11 | 416 | Over-fragmented |

**Decision:** **$K = 5$** is selected because it achieves the **highest Silhouette Score (`0.2549`) among all multi-segment solutions ($K \ge 3$)**, aligns with the inertia elbow, avoids micro-clusters (`min_cluster_size = 35`), and separates the Indian tech skill market into 5 interpretable segments.

Visual diagnostic: [`reports/ml/kmeans_elbow_plot.png`](file:///C:/Projects/SkillPulse/reports/ml/kmeans_elbow_plot.png).

---

## 6. Training Method & Hyperparameters

- **Architecture:** `sklearn.pipeline.Pipeline`
  1. `("imputer", SimpleImputer(strategy="median"))`
  2. `("scaler", StandardScaler())`
  3. `("kmeans", KMeans(n_clusters=5, random_state=42, n_init=20))`
- **Reproducibility:** Fixed `random_state=42`, `n_init=20` restarts with `k-means++` initialization.
- **2D Projection (Visualization Only):** A separate `PCA(n_components=2)` is fit on the imputed + scaled 8-feature matrix strictly for 2D scatter plotting (`pca_pc1`, `pca_pc2`). **K-Means is trained on the full 8-dimensional standardized space, never on PCA coordinates.**

---

## 7. Evaluation Results

| Metric | Value | Interpretation |
| :--- | ---: | :--- |
| Selected $K$ | `5` | Optimal multi-segment trade-off |
| Inertia (WCSS) | `4,992.21` | `53.8%` reduction from unclustered total variance (`10,800` for `1,350 × 8` standardized features) |
| Silhouette Score | `0.2549` | Moderate separation expected for continuous, overlapping real-world job-market features |
| Multi-Seed Stability (ARI, seeds `7, 21, 99, 123`) | **`0.9755`** (`[0.9978, 0.9543, 0.9522, 0.9978]`) | Very high reproducibility across random initializations |
| PCA 2D Explained Variance (Visualization) | `64.93%` (`PC1: 37.34%`, `PC2: 27.59%`) | Captures nearly two-thirds of total variance in the 2D cluster plot |

Full evaluation JSON: [`reports/ml/kmeans_evaluation.json`](file:///C:/Projects/SkillPulse/reports/ml/kmeans_evaluation.json)  
2D PCA cluster plot: [`reports/ml/kmeans_cluster_visualization.png`](file:///C:/Projects/SkillPulse/reports/ml/kmeans_cluster_visualization.png)

---

## 8. Cluster Interpretation

All cluster labels are strictly **cross-sectional** and derived from empirical centroid characteristics (no speculative temporal labels such as "emerging" or "future-proof"):

| Cluster ID | Cross-Sectional Label | Skills | Avg Demand % | Avg Role Coverage | Avg City Coverage | Median Salary (LPA) | Avg Min Exp (Yrs) | Fresher Share % | Remote/Hybrid % | Representative Skills |
| :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **3** | **Core Broad-Market Skills** | 35 | 5.059% | 84.81% | 17.16% | ₹15.50 | 5.60 | 15.11% | 15.16% | Python, Java, CSS, SQL, C#, JavaScript |
| **1** | **Cross-Role Generalist Skills** | 242 | 0.840% | 65.44% | 7.42% | ₹12.75 | 5.24 | 18.75% | 12.24% | hibernate, automation testing, artificial intelligence, application design, Visual Studio .NET |
| **0** | **Higher-Compensation Specialized Skills** | 216 | 0.206% | 33.92% | 4.26% | ₹18.00 | 5.98 | 8.88% | 32.50% | boot, airflow, generative ai, data integration, pytorch |
| **2** | **Domain-Specific / Narrower-Scope Skills (Cluster 2)** | 637 | 0.158% | 30.26% | 3.56% | ₹7.50 | 5.38 | 18.34% | 6.31% | sap abap development, automation framework, sap s hana, salesforce lightning, sap fi |
| **4** | **Entry-Level Accessible Skills** | 220 | 0.200% | 22.92% | 6.99% | ₹4.00 | 3.08 | 51.49% | 6.88% | English, mechanical engineering, design engineering, electrical engineering, PLC, civil engineering |

---

## 9. Saved Artifacts & Locations

- **Fitted Pipeline:** [`models/saved_models/skill_demand_kmeans.joblib`](file:///C:/Projects/SkillPulse/models/saved_models/skill_demand_kmeans.joblib)
- **Model Metadata:** [`models/saved_models/skill_demand_model_metadata.json`](file:///C:/Projects/SkillPulse/models/saved_models/skill_demand_model_metadata.json)
- **Skill Assignments (1,350 rows):** [`data/processed/skill_clusters/skill_cluster_assignments.csv`](file:///C:/Projects/SkillPulse/data/processed/skill_clusters/skill_cluster_assignments.csv)
- **Cluster Profiles (5 rows):** [`data/processed/skill_clusters/skill_cluster_profiles.csv`](file:///C:/Projects/SkillPulse/data/processed/skill_clusters/skill_cluster_profiles.csv)
- **Evaluation JSON:** [`reports/ml/kmeans_evaluation.json`](file:///C:/Projects/SkillPulse/reports/ml/kmeans_evaluation.json)
- **Elbow & Silhouette Plot:** [`reports/ml/kmeans_elbow_plot.png`](file:///C:/Projects/SkillPulse/reports/ml/kmeans_elbow_plot.png)
- **2D PCA Cluster Visualization:** [`reports/ml/kmeans_cluster_visualization.png`](file:///C:/Projects/SkillPulse/reports/ml/kmeans_cluster_visualization.png)

---

## 10. Inference & Application Integration

- **Backend Service:** [`backend/services/clustering_service.py`](file:///C:/Projects/SkillPulse/backend/services/clustering_service.py)
  - `load_saved_kmeans_pipeline()` loads and caches `skill_demand_kmeans.joblib` with explicit `FileNotFoundError` (missing model) and `RuntimeError` (corrupted/invalid model) handling.
  - `predict_skill_cluster(feature_row)` validates finite numeric inputs (allowing `None`/`NaN` for `SimpleImputer`), runs `pipeline.predict()`, and returns `{cluster_id, cluster_label}`.
- **REST API Endpoints:** [`backend/routes/clustering.py`](file:///C:/Projects/SkillPulse/backend/routes/clustering.py) exposes `GET /api/ml/skill-clusters` (and backwards-compatible `GET /api/clusters`) returning `pipeline_loaded_from_disk`, `selected_k`, `silhouette_score`, `inertia`, `stability_ari_mean`, `cluster_profiles`, `assignments`, and `metadata`.
- **Frontend Page:** [`frontend/src/pages/Clustering.jsx`](file:///C:/Projects/SkillPulse/frontend/src/pages/Clustering.jsx) consumes `GET /api/ml/skill-clusters` via [`frontend/src/api/client.js`](file:///C:/Projects/SkillPulse/frontend/src/api/client.js) and displays live model metrics, cluster profiles, interactive scatter visualization, and top skill assignments.

---

## 11. Limitations & Governance Notes

1. **Cross-Sectional Scope:** Clusters reflect static co-occurrence and market structure in the cleaned corpus; they do **not** measure temporal growth rates or predict future demand.
2. **Forecasting Kept Separate:** The Jobspiq time-series dataset currently contains only `2` snapshots (`2026-10-18` and `2026-11-01`). No SARIMAX/Prophet model is trained until sufficient historical monthly observations are collected.
3. **Salary Disclosure Bias:** `431` of `1,350` skills (`31.9%`) have fewer than 5 postings with disclosed salaries and rely on median imputation during clustering. Disclosed salaries in Indian job boards can skew toward specific employer segments.
4. **Unsupervised Spherical Geometry:** K-Means assumes roughly convex, equal-variance clusters in standardized Euclidean space, yielding moderate silhouette separation (`0.2549`) on naturally continuous job-market distributions.

---

## 12. Reproduction Instructions

Run the complete training, verification, and test suite from `C:\Projects\SkillPulse`:

```powershell
# 1. Retrain the K-Means pipeline and regenerate all model, CSV, JSON, and PNG artifacts
python scripts/train_skill_clustering.py

# 2. Run automated ML + backend tests (includes fresh-process joblib verification)
python -m pytest -v tests/test_skill_clustering.py tests/test_skillpulse.py
```


---

## Additional Unsupervised Validation Metrics & Selection Trade-Off (`2026-11-30`)

Recalculated directly from the saved [`skill_demand_kmeans.joblib`](file:///C:/Projects/SkillPulse/models/saved_models/skill_demand_kmeans.joblib) pipeline on all `1,350` eligible skills:

- **Silhouette Score:** `0.2549`
- **Calinski-Harabasz Index:** `391.18` (higher indicates stronger between-cluster vs within-cluster variance)
- **Davies-Bouldin Index:** `1.2431` (lower indicates tighter, better-separated clusters)
- **Inertia (WCSS):** `4,992.21`
- **Multi-Seed Stability (Mean ARI, 4 seeds):** `0.9755`

**Why $K = 5$ was chosen even though $K = 2$ has a higher Silhouette Score (`0.3238` vs `0.2549`):**  
$K = 2$ splits the 1,350 skills into a coarse binary partition (`308` vs `1,042` skills) that collapses core high-demand skills, high-compensation niche AI/cloud skills, and fresher-accessible entry skills together. Among multi-segment solutions ($K \ge 3$), $K = 5$ achieves the **local Silhouette peak (`0.2549`)**, sits at the inertia elbow (`4,992.21`), maintains balanced cluster sizes (`min = 35`, `max = 637`), and produces 5 actionable market segments with `0.9755` multi-seed stability.
