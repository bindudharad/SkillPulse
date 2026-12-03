# SkillPulse — AI-Powered Job Skill Demand Analysis & Trend Forecasting (India Tech Market)

**SkillPulse** is a reproducible, privacy-conscious Data Engineering, NLP, Machine Learning, Flask API, and React Dashboard platform for analyzing technical skill demand, ESCO-normalized competencies, geographic hiring hubs, compensation patterns, and skill trends across India's technology job market.

## Quick Verification & Pipeline Execution

```bash
# 1. Verify immutable sources & SHA-256 hashes
python scripts/verify_storage.py

# 2. Run idempotent data-quality & preprocessing scripts
python scripts/deduplicate_skill_relationships.py
python scripts/redact_pii.py
python scripts/normalize_city_coordinates.py
python scripts/run_preprocessing_pipeline.py

# 3. Run unit & Flask API test suite
pytest -v tests/test_skillpulse.py
```

## Running the Application

### Backend (Flask REST API)
```bash
python -m backend.app
# Serves on http://127.0.0.1:5000 (10 privacy-safe endpoints under /api/*)
```

### Frontend (Vite + React)
```bash
cd frontend
cp .env.example .env
npm install
npm run lint
npm run build
npm run dev
# Serves on http://127.0.0.1:5173
```

## Documentation Index

- [Fixes & Validation Report](docs/FIXES_AND_VALIDATION_REPORT.md)
- [Current State Verification](docs/CURRENT_STATE_VERIFICATION.md)
- [PII Redaction Report](docs/PII_REDACTION_REPORT.md)
- [Geographic Data Quality Report](docs/GEOGRAPHIC_DATA_QUALITY_REPORT.md)
- [Data Preprocessing Report](docs/DATA_PREPROCESSING_REPORT.md)
- [Licence Review Actions](docs/LICENCE_REVIEW_ACTIONS.md)
- [Source Licences Register](docs/SOURCE_LICENSES.md)
- [Final Dataset Summary](docs/FINAL_DATASET_SUMMARY.md)
- [Dataset Storage Report](docs/DATASET_STORAGE_REPORT.md)
- [Duplicate Audit Report](docs/DUPLICATE_AUDIT_REPORT.md)
- [Dataset Inventory CSV](docs/DATASET_INVENTORY.csv)
- [Data Dictionary](docs/DATA_DICTIONARY.md)
- [Source Methodology](docs/SOURCE_METHODOLOGY.md)
- [Project Architecture](docs/PROJECT_ARCHITECTURE.md)
