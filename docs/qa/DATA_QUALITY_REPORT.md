# SkillPulse — Data Quality & Independent Analytics Audit Report

## 1. Dataset Provenance & Integrity
- **Original Raw Files:** 166 files preserved unmodified under `sources/`; 39/39 canonical datasets in `data/` verified via SHA-256 (`scripts/verify_storage.py` = PASSED).
- **Schema Validation (`scripts/validate_datasets.py`):**
  - `jobs_cleaned.csv`: `32,438` rows, `0` missing expected columns, `0` duplicate `job_id`s, `0` undisclosed salaries mislabeled as disclosed.
  - `job_skill_relationships.csv`: `239,262` rows, `0` duplicate `(job_id, canonical_skill_id)` pairs, `0` null skill names.
  - `city_coordinates_clean.csv`: `3,793` unique `(normalized_city, state)` rows, `100%` valid WGS84 bounds.

## 2. Independent Analytics Recalculation Verification

| Metric | Independent Pandas Calculation | Live API Value | Match |
|---|---:|---:|---|
| Total Unique Tech Postings | `32,438` | `32,438` | EXACT |
| Disclosed Salary Postings (`> 0` LPA) | `6,376` (19.66%) | `6,376` (19.66%) | EXACT |
| Median Disclosed Tech Salary | `₹9.0 LPA` | `₹9.0 LPA` | EXACT |
| #1 Demanded Skill | `Python (computer programming)` (`4,959` jobs, `15.29%`) | `Python (computer programming)` (`4,959` jobs, `15.29%`) | EXACT |
| Bangalore Top Skill & City Denominator | Matched `city_total_jobs` & top skill count | Matched API response | EXACT |
| K-Means Cluster Sizes (`K=5`, `seed=42`) | `{0: 215, 1: 245, 2: 229, 3: 35, 4: 626}` | `{0: 215, 1: 245, 2: 229, 3: 35, 4: 626}` | EXACT |

## 3. Data Separation & Limitations
- Broad 2025 Naukri tech postings (`32,438`) are strictly separated from the 2026 6-role Data/AI scrape (`23,201`) and multi-board aggregate Jobspiq snapshots (`2026-10-18`, `2026-11-01`).
- Undisclosed salaries (`80.34%`) are stored as `NaN`, never `0.0`.
- Recruiter PII (`6,662` emails, `11,172` Indian phones) is scrubbed in `data/interim/pii_redacted/` with `0` remaining patterns.
