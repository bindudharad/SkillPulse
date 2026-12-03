# SkillPulse — Project Feature Inventory

**Audit Date:** `2026-11-30`  
**Project Root:** `C:\Projects\SkillPulse`

| Feature / Module | Classification | Evidence / Notes |
| :--- | :--- | :--- |
| **Dataset Governance & SHA-256 Registry** (`sources/`, `data/`, `scripts/verify_storage.py`) | Implemented and verified | `166` original files preserved, `39/39` canonical hashes verified, `30/30` pipeline/app artifacts verified |
| **PII Redaction Pipeline** (`scripts/redact_pii.py`) | Implemented and verified | `6,662` emails + `11,172` Indian phones redacted in `data/interim/pii_redacted/`; `0` PII in all 19 API responses |
| **Job-Skill Deduplication & ESCO v1.1.1 Normalization** (`scripts/deduplicate_skill_relationships.py`) | Implemented and verified | `241,109 -> 239,262` unique `(job_id, canonical_skill_id)` pairs; `0` duplicates verified |
| **City Geocoding & Normalization** (`scripts/normalize_city_coordinates.py`) | Implemented and verified | `30,841 / 32,438` (`95.08%`) matched across `304` Indian cities using `city-coords.json` + `india_cities.csv` |
| **Rule-Based / Dictionary NLP Extraction** (`scripts/extract_skills_nlp.py`) | Implemented and verified | `66,230` mentions across `18,563` jobs (explicitly documented as rule-based/ESCO dictionary matching, not a trained LLM) |
| **K-Means Skill Demand Clustering ML Pipeline** (`scripts/train_skill_clustering.py`) | Implemented and verified | Fitted `Pipeline(SimpleImputer -> StandardScaler -> KMeans(k=5))` saved to `skill_demand_kmeans.joblib`; `Silhouette=0.2549`, `ARI=0.9755`, fresh-process load `1,350/1,350` match |
| **Flask REST API (19 Endpoints)** (`backend/`) | Implemented and verified | All 19 registered routes return `HTTP 200` (`4.0ms–102.2ms`), `0` PII, `10/10` concurrent requests pass, graceful missing-model fallback |
| **React Light-Neumorphic Web App (9 Pages + 404 + Aliases)** (`frontend/`) | Implemented and verified | Overview (`/`), Explorer (`/explorer`, `/skills`), Trends (`/trends`), Geography (`/geography`, `/cities`), Roles (`/roles`), Salaries (`/salaries`), Clustering (`/clustering`), Forecasting (`/forecasting`), Data Sources (`/sources`), 404 (`NotFound.jsx`) |
| **Interactive 3D Skill Universe Hero** (`frontend/src/components/3d/`, `components/hero/`) | Implemented and verified | 7 interactive skill nodes, orbital rings, reduced-motion support, WebGL fallback |
| **Time-Series Demand Forecasting (SARIMAX / Prophet)** (`/forecasting`, `/api/forecast`) | **Blocked by insufficient data** | Jobspiq snapshots contain only 2 timestamps (`2026-10-18`, `2026-11-01`, 14 days apart); truthfully displays unavailable readiness state |
| **Automated Report Export (PDF / Excel)** | **Not implemented** | Interactive web dashboards and CSV tables exist; PDF/Excel export endpoints are not implemented |
