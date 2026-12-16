# SKILLPULSE – DATA PIPELINE REPORT

**Date:** 2026-12-14

## 1. Curated Data Foundation (Verified)
- `data/processed/cleaned_jobs/jobs_cleaned.csv`: `32,438` unique `job_id`s, PII-redacted, `6,376` disclosed salaries (`19.66%`), `30,841` geocoded (`95.1%`, `304` Indian cities).
- `data/processed/job_skills/job_skill_relationships.csv`: `239,262` deduplicated `(job_id, canonical_skill_id)` links (100% job coverage, 1–8 skills/job).
- `data/processed/normalized_skills/skills_normalized.csv`: `18,468` skills across `13` technical domains; `ml/data_pipeline.py` resolves `14` colliding `canonical_skill_id`s (`&` vs space) and indexes `skill_taxonomy_mapping.csv` aliases (`Python`, `AWS`, `Java`, `Go`, etc.) for training/inference parity.

## 2. Leakage & Data Quality Safeguards Implemented in `ml/`
1. **Hidden Zero Sentinel Fix:** `company_rating == 0` (`9,474` rows, `29.2%`) converted to `NaN` with explicit `has_company_rating` binary indicator + `log1p` reviews.
2. **Exact & Group Deduplication:** Exact feature-target duplicates removed before splitting; `GroupShuffleSplit` / `GroupKFold` / `StratifiedGroupKFold` enforce **0 group overlap** across train/test.
3. **Target Leakage Blocks:** Excluded `salary_inr`, `salary_disclosed`, and full-dataset salary aggregates from Salary Model; excluded `normalized_title` from Role Classifier; excluded location columns from Work Mode Classifier.
4. **Longitudinal Snapshot Ingestion (`ml/forecasting.py`):** Validates ISO dates, rejects duplicate `(as_of, skill)` pairs, normalizes skill IDs, generates SHA-256 fingerprints, and strictly enforces `REQUIRED_FORECAST_OBSERVATIONS = 18`.
5. **Emerging Skill Infrastructure (`ml/emerging_skills.py`):** Enforces `horizon_steps + 2` distinct longitudinal dates so future demand never leaks into features.
