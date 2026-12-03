> **[HISTORICAL PROTOTYPE SNAPSHOT]** This file records the earlier Phase 8 prototype K-Means run (`scripts/train_kmeans.py`, `K=2..8`, Silhouette `0.2525`, cluster sizes `215/245/229/35/626`). It has been **superseded** by the final production pipeline [`scripts/train_skill_clustering.py`](../scripts/train_skill_clustering.py) saved to `models/saved_models/skill_demand_kmeans.joblib` (`K=2..10`, selected `K=5`, Silhouette `0.2549`, Calinski-Harabasz `391.18`, Davies-Bouldin `1.2431`, Mean ARI `0.9755`, cluster sizes `C0=216, C1=242, C2=637, C3=35, C4=220`). See [`docs/ml/MODEL_DEVELOPMENT_REPORT.md`](ml/MODEL_DEVELOPMENT_REPORT.md) for the authoritative model evaluation.

# SkillPulse — K-Means Skill Clustering Evaluation Report

**Script:** `scripts/train_kmeans.py`  
**Saved Model Artifacts:** `models/saved_models/kmeans/` (`kmeans_model.pkl`, `scaler.pkl`, `evaluation_metrics.json`)  
**Eligible Skills Clustered:** 1,350 deduplicated canonical skills (`job_count >= 25`)

## 1. Feature Engineering & Missing-Value Handling
- Features: `log_job_count, demand_pct, role_breadth, city_breadth, median_salary_lpa, mean_min_experience, fresher_share_pct, remote_hybrid_share_pct`
- Missing salaries (`disclosed_salary_count < 5`) are **never** filled with zero; they are preserved as `NaN` in `skill_clusters.csv` and median-imputed strictly inside the `StandardScaler` matrix prior to distance computation.

## 2. K-Value Evaluation (Elbow Inertia & Silhouette Score, K = 2..8)

| K | Inertia (Elbow) | Silhouette Score |
|---:|---:|---:|
| 2 | 8,413.71 | 0.3274 |
| 3 | 6,688.27 | 0.2460 |
| 4 | 5,812.52 | 0.2385 |
| 5 | 4,999.59 | 0.2525 |
| 6 | 4,570.92 | 0.2135 |
| 7 | 4,218.98 | 0.2120 |
| 8 | 3,913.30 | 0.2116 |

- **Selected K:** **5** (highest Silhouette Score among multi-segment `K >= 3`: **0.2525**).

## 3. Observed Cluster Centroids & Interpretation

| Cluster | Interpretation Label | Skills | Avg Jobs | Avg Demand % | Avg Role Breadth | Avg City Breadth | Median Salary | Fresher Share |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | High-Compensation Specialist Skills | 215 | 66.5 | 0.20% | 6.4 | 15.1 | ₹18.0 LPA | 8.9% |
| 1 | Widely Used Cross-Role Skills | 245 | 269.4 | 0.83% | 12.4 | 25.7 | ₹13.0 LPA | 18.4% |
| 2 | Entry-Level & Fresher-Accessible Skills | 229 | 65.8 | 0.20% | 4.4 | 24.4 | ₹4.0 LPA | 50.8% |
| 3 | Core High-Demand Skills | 35 | 1641.2 | 5.06% | 16.1 | 66.1 | ₹15.5 LPA | 15.1% |
| 4 | Specialized / Niche Skills (Group 5) | 626 | 51.0 | 0.16% | 5.7 | 11.8 | ₹7.5 LPA | 18.2% |
