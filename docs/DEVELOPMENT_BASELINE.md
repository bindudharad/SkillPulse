> **[HISTORICAL SNAPSHOT]** This file records the early pre-implementation baseline before the light-neumorphic UI transformation, `train_skill_clustering.py` pipeline, and final 19-route QA verification. For the authoritative final project state, see [`docs/FINAL_PROJECT_REPORT.md`](FINAL_PROJECT_REPORT.md) and [`docs/DOCUMENTATION_SOURCE_OF_TRUTH.md`](DOCUMENTATION_SOURCE_OF_TRUTH.md).

# SkillPulse — Development Baseline

**Baseline Date:** 2026-11-30  
**Workspace:** `C:\Projects\SkillPulse`

## 1. Existing Verified Components
- **Sources (`sources/`):** 12 immutable repositories & archives (166 files, 298.56 MB), SHA-256 verified.
- **Curated Data (`data/`):** 39 canonical raw/source datasets (SHA-256 verified), 4 PII-redacted datasets (`data/interim/pii_redacted/`, 6,662 emails & 11,172 phones redacted, 0 remaining), deduplicated job-skill relationships (`239,262` rows), geocoded jobs (`30,841` matched / 95.08%), and 7 core preprocessed tables.
- **Backend (`backend/`):** Initial Flask app with 10 endpoints (to be expanded to service-layered architecture with 17 endpoints including `/api/metadata`, `/api/filters`, `/api/skills/emerging`, `/api/roles/matrix`, `/api/clusters`, `/api/forecast/status`, `/api/forecast`).
- **Frontend (`frontend/`):** Initial 5-page Vite React app (to be upgraded to dark-mode 9-page dashboard with global filters, interactive India coordinate map, K-Means scatter plot, and print/PDF report export).
- **Tests (`tests/test_skillpulse.py`):** 10 passing pytest tests.

## 2. Components to Build in This Session
1. Phase 2 reusable validation & normalization CLI wrappers (`validate_datasets.py`, `preprocess_jobs.py`, `normalize_skills.py`, `city_reference_clean.csv`).
2. Phase 3 NLP skill extraction over privacy-safe `jobDescription` + ESCO v1.1.1 + technical domain classification + manual gold-sample Precision/Recall/F1 evaluation (`NLP_EVALUATION_REPORT.md`).
3. Phases 4–7 enriched analytics (`state_skill_demand.csv`, `role_skill_matrix.csv`, `skill_cooccurrence.csv`, role/city/experience salary summaries).
4. Phase 8 genuine K-Means clustering (`StandardScaler`, `K=2..8` silhouette & elbow evaluation, persisted `models/saved_models/kmeans/`, `KMEANS_EVALUATION_REPORT.md`).
5. Phase 9 snapshot import & forecasting readiness architecture (`import_jobspiq_snapshot.py`, `validate_monthly_snapshots.py`, `FORECASTING_READINESS_REPORT.md`).
6. Phase 10–14 full-stack Flask services/routes + 9-page dark-mode React dashboard + PDF export.
7. Phase 15–17 automated test suite, PowerShell startup scripts, and final academic documentation.
