> **[HISTORICAL SNAPSHOT]** This file captures the earlier 9-test / 17-route run before `npm install` and before the final `skill_demand_kmeans.joblib` pipeline. For the authoritative final test results (`17/17` pytest passed, `19/19` Flask routes, `0` ESLint errors, clean Vite build, `10/10` viewports passed), see [`docs/qa/REGRESSION_TEST_RESULTS.md`](qa/REGRESSION_TEST_RESULTS.md) and [`docs/qa/FINAL_DEMONSTRATION_READINESS_REPORT.md`](qa/FINAL_DEMONSTRATION_READINESS_REPORT.md).

# SkillPulse — Automated Testing & Quality Assurance Report

**Test Suite:** `tests/test_skillpulse.py`  
**Runner:** `python -m pytest -v tests/test_skillpulse.py`

## 1. Automated Backend, NLP, ML & Privacy Tests

| Test Case | Scope Verified | Status |
|---|---|---|
| `test_01_dataset_loading` | Cached loading of `jobs_cleaned.csv` (32,438), `skills_normalized.csv`, `job_skill_relationships.csv` (239,262), `skill_clusters.csv`, `jobspiq_snapshots.csv` (152) | **PASSED** |
| `test_02_duplicate_job_skill_prevention` | Exact + alias duplicate removal while preserving distinct job IDs | **PASSED** |
| `test_03_pii_redaction_emails_and_indian_phones` | Email & Indian mobile redaction without corrupting 12-digit job IDs or pincodes | **PASSED** |
| `test_04_city_normalization_and_coordinates` | Alias normalization (`Bengaluru`→`bangalore`), WGS84 bounds, strict multi-state ambiguity protection | **PASSED** |
| `test_05_nlp_extraction_and_domain_classification` | Gold-standard Precision/Recall/F1 and technical domain assignment | **PASSED** |
| `test_06_demand_percentage_and_denominators` | Controlled fixture percentages + zero-division guard + verified city & role denominators | **PASSED** |
| `test_07_salary_missing_value_handling` | Undisclosed salaries stored as `NaN` (never `0.0`), null-safe serialization | **PASSED** |
| `test_08_kmeans_features_and_artifacts` | Missing salary protection (`disclosed < 5` → `NaN`), persisted `kmeans_model.pkl`, `scaler.pkl`, `evaluation_metrics.json` | **PASSED** |
| `test_09_all_17_flask_endpoints_cors_and_privacy` | All 17 endpoints return HTTP 200 JSON, restricted CORS enforced, forecast gate returns `available: false`, HTTP 400/404 validation, **0 emails/phones leaked** | **PASSED** |

## 2. Storage & Hash Integrity Verification
- `python scripts/verify_storage.py`: **PASSED** (166 original source files preserved, 39/39 canonical SHA-256 hashes matched, 30/30 pipeline & application artifacts verified).

## 3. Frontend Lint & Build Status
- `npm run lint` & `npm run build` in `frontend/`: **Blocked by uninstalled `node_modules`** (`'eslint'` and `'vite'` not yet installed; `npm install` was withheld per no-unapproved-install rule). Run `cd frontend && npm install && npm run lint && npm run build` to execute frontend checks.
