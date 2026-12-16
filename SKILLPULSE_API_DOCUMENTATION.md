# SKILLPULSE – REST API DOCUMENTATION

**Base URL:** `http://127.0.0.1:5000` (22 total endpoints: 17 preserved analytics/clustering/forecasting endpoints + 5 new supervised ML & registry endpoints).

---

## New Supervised ML & Registry Endpoints (`backend/routes/ml_models.py`)

### 1. `GET /api/ml/models/status`
Dynamically inspects artifacts and evaluation reports on disk (never hardcoded).
- **200 Response:** Lists `salary_predictor` (`trained`, `deployed: true`), `role_classifier` (`trained`, `deployed: true`), `skill_demand_kmeans` (`trained`, `deployed: true`), `work_mode_classifier` (`experimental`, `deployed: false`), and `skill_forecaster` (`blocked_insufficient_history`, `deployed: false`, `2 / 18` observations).

### 2. `POST /api/ml/predict-salary`
Live inference using `models/saved_models/salary_predictor.joblib`.
- **Request JSON:**
  ```json
  {
    "skills": ["Python", "SQL", "AWS"],
    "role_category": "Data Engineer",
    "city": "bangalore",
    "min_experience_yrs": 4,
    "max_experience_yrs": 7,
    "work_mode": "Hybrid"
  }
  ```
- **200 Response:** Returns `predicted_salary_lpa`, `lower_lpa`, `upper_lpa` (80% calibrated conformal interval), `model_version`, `best_algorithm`, `test_mae_lpa`, `test_rmse_lpa`, `test_r2`, `matched_skill_count`, `unmatched_skills`, and `disclosure_caveat`.
- **Error Handling:** `400` on invalid experience range, empty skills, or invalid work mode; `503` if model artifact is missing.

### 3. `GET /api/ml/salary-model/metrics`
Returns full real evaluation JSON from `reports/ml/salary_model_evaluation.json` (7-algorithm CV comparison, test metrics, subgroup errors, top 25 feature importances).

### 4. `POST /api/ml/predict-role`
Live Top-3 role recommendation using `models/saved_models/role_classifier.joblib` (trained strictly without job titles).
- **Request JSON:**
  ```json
  {
    "skills": ["Python", "PyTorch", "TensorFlow", "Machine Learning"],
    "min_experience_yrs": 3,
    "max_experience_yrs": 6,
    "work_mode": "Hybrid"
  }
  ```
- **200 Response:** Returns `top_roles` (ranked 1–3 with `role_category` and `model_score`), `probabilities_calibrated`, `model_version`, `best_algorithm`, `test_macro_f1`, `test_top1_accuracy`, `test_top3_accuracy`, and `recommendation_note`.

### 5. `GET /api/ml/role-model/metrics`
Returns full real evaluation JSON from `reports/ml/role_classifier_evaluation.json` (5-algorithm CV comparison, per-class precision/recall/F1, confusion matrix).

## Preserved Existing Endpoints (17)
- `GET /api/health`, `/api/metadata`, `/api/filters`, `/api/overview`
- `GET /api/skills/top`, `/api/skills/trends`, `/api/skills/emerging`, `/api/skills/profile`
- `GET /api/geography/overview`, `/api/geography/skills`
- `GET /api/roles`, `/api/roles/skills`, `/api/roles/matrix`
- `GET /api/salaries`
- `GET /api/ml/skill-clusters`, `/api/clusters` (K-Means `skill_demand_kmeans.joblib`)
- `GET /api/forecast/status`, `/api/forecast` (18-month gate preserved)
