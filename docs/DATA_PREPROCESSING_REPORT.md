# SkillPulse — Data Preprocessing Pipeline Report

**Script:** `scripts/run_preprocessing_pipeline.py`  
**Idempotent:** Yes (safe to re-run without creating duplicates or mutating raw/source files)

## 1. Input Provenance & Methodology Separation
- **Primary Posting Input:** `data/interim/pii_redacted/tech_jobs_cleaned_redacted.csv` (privacy-safe 2025 Naukri broad tech postings; 0 remaining emails).
- **Deduplicated Skill Input:** `data/processed/normalized_skills/skill_job_relationships_deduplicated.csv` (ESCO v1.1.1 normalized, unique `(job_id, canonical_skill_id)` keys).
- **Geographic Input:** `data/processed/geographic_analysis/geocoded_jobs.csv` (validated WGS84 coordinates, ambiguous cities not force-matched).
- **Methodology Safeguard:** The 2026 6-role Data/AI scrape (`indian_tech_jobs_2026.csv`) and multi-board Jobspiq aggregate snapshots are **never** merged or appended into `jobs_cleaned.csv`.

## 2. Generated Pipeline Outputs

| Output File | Rows | Key Granularity / Denominator |
|---|---:|---|
| `data/processed/cleaned_jobs/jobs_cleaned.csv` | 32,438 | 1 row per unique tech `job_id` (no raw PII; `salary_lpa` is `NaN` when undisclosed) |
| `data/processed/normalized_skills/skills_normalized.csv` | 18,468 | 1 row per canonical skill; `demand_pct` uses total tech postings (32,438) |
| `data/processed/job_skills/job_skill_relationships.csv` | 239,262 | Unique `(job_id, canonical_skill_id)` pairs joined with clean job metadata |
| `data/processed/skill_features/skill_features.csv` | 18,468 | ML-ready skill feature matrix for K-Means & classification |
| `data/processed/geographic_analysis/city_skill_demand.csv` | 56,067 | City-skill counts with **city-specific** `city_total_jobs` denominator (`geocode_status == matched`) |
| `data/processed/role_analysis/role_skill_demand.csv` | 35,197 | Role-skill counts with **role-specific** `role_total_jobs` denominator |
| `data/processed/salary_analysis/skill_salary_summary.csv` | 9,575 | Disclosed-only (`salary_lpa > 0`, 6,376 postings) quartiles per skill |
