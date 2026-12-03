# SkillPulse — Machine Learning Model Validation Report

**Validation Date:** `2026-11-30`  
**Model Artifact:** [`models/saved_models/skill_demand_kmeans.joblib`](file:///C:/Projects/SkillPulse/models/saved_models/skill_demand_kmeans.joblib)  
**Metadata:** [`models/saved_models/skill_demand_model_metadata.json`](file:///C:/Projects/SkillPulse/models/saved_models/skill_demand_model_metadata.json)

## 1. Stage-by-Stage Verification Matrix

| ML Stage | Status | Evidence |
| :--- | :---: | :--- |
| Training Script Written | **PASS** | [`scripts/train_skill_clustering.py`](file:///C:/Projects/SkillPulse/scripts/train_skill_clustering.py) |
| Training Data Prepared | **PASS** | `1,350` eligible canonical skills (`job_count >= 25`) from `32,438` jobs & `239,262` deduplicated links |
| Model Trained | **PASS** | `Pipeline([SimpleImputer(median), StandardScaler(), KMeans(n_clusters=5, random_state=42, n_init=20)])` |
| Model Evaluated ($K=2 \dots 10$) | **PASS** | `K=5`: Silhouette `0.2549`, Inertia `4,992.21`, Mean 4-seed ARI `0.9755` ([`kmeans_evaluation.json`](file:///C:/Projects/SkillPulse/reports/ml/kmeans_evaluation.json)) |
| Model Saved to Disk | **PASS** | `skill_demand_kmeans.joblib` + `skill_demand_model_metadata.json` verified non-empty |
| Fresh-Process Model Load | **PASS** | Isolated Python subprocess matched `1,350 / 1,350` (`100%`) predictions vs `skill_cluster_assignments.csv` |
| Single-Skill & NaN Inference | **PASS** | `predict_skill_cluster()` verified on complete and `median_salary_lpa=None` inputs |
| Error & Failure Protection | **PASS** | `ValueError` on invalid/inf inputs, `FileNotFoundError` on missing file, `RuntimeError` on corrupted file, HTTP 200 `{available: false}` when artifacts absent |
| Flask Integration | **PASS** | `GET /api/ml/skill-clusters` (`48.3ms`, `HTTP 200`, `pipeline_loaded_from_disk=true`, all 5 clusters `[0, 1, 2, 3, 4]`) |
| React Integration | **PASS** | `/clustering` displays live `K=5`, `Silhouette=0.2549`, `ARI=0.9755`, all 5 cluster labels in scatter legend & profiles table |
| Time-Series Forecasting (SARIMAX) | **BLOCKED (Insufficient Data)** | Only 2 Jobspiq snapshots (`2026-10-18`, `2026-11-01`); intentionally not trained; `/forecasting` renders truthful unavailable state |

## 2. Unsupervised Evaluation Note

K-Means is an unsupervised clustering algorithm; therefore no fabricated classification accuracy percentage is reported. Evaluation relies on Silhouette Score (`0.2549`), Inertia/WCSS (`4,992.21`), multi-seed Adjusted Rand Index (`0.9755`), and empirical centroid interpretability. All cluster labels are strictly cross-sectional (verified by `test_cluster_assignments_data_integrity_and_label_neutrality`).


---

## Final Reconciliation Note (`2026-11-30`)

- Verified that `models/saved_models/skill_demand_kmeans.joblib` and `reports/ml/kmeans_evaluation.json` remain unchanged (`K=5`, **Silhouette = `0.2549`**, **Inertia = `4,992.21`**, **Mean 4-seed ARI = `0.9755`**).
- Earlier `0.2525` figure in `docs/qa/TEST_CASES.md` belonged to the pre-pipeline Phase 10 prototype run and has been reconciled to `0.2549` with historical provenance preserved.
- **Additional Verified Metrics (recalculated from saved `.joblib`):** Calinski-Harabasz = `391.18`, Davies-Bouldin = `1.2431`, Cluster Sizes = `{C0: 216, C1: 242, C2: 637, C3: 35, C4: 220}` (total `1,350`).
- **K=2 vs K=5 Honesty Note:** $K=2$ achieves a higher overall Silhouette (`0.3238`), but produces only a coarse binary split; $K=5$ achieves the highest Silhouette among multi-segment solutions ($K \ge 3$) with `0.9755` multi-seed ARI stability.
