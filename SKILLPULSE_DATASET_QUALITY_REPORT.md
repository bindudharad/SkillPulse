# SKILLPULSE – DATASET QUALITY ANALYSIS REPORT

**Audit Date:** 2026-12-14  
**Scope:** Read-only quality audit across all 129 discovered data files (`824.27 MB`), with deep-dive profiling on the core processed ML datasets (`jobs_cleaned.csv`, `job_skill_relationships.csv`, `skills_normalized.csv`, `skill_features.csv`, `jobspiq_snapshots.csv`, and secondary raw/interim tables).

---

## 1. Missing Values Audit

### 1.1 Primary Curated Table: `data/processed/cleaned_jobs/jobs_cleaned.csv` (`32,438` rows × `24` cols)
| Column | Missing Count | Missing % | Quality Assessment |
|---|---:|---:|---|
| `salary_lpa` / `salary_inr` | `26,062` | `80.34%` | Expected non-disclosure on Indian job boards (`6,376` valid disclosed rows). Never impute with `0`. |
| `state`, `latitude`, `longitude` | `1,597` | `4.92%` | Corresponds to `geocode_status` in `{unmatched: 1,436, ambiguous: 161}`. Handled transparently. |
| `company_rating` *(Hidden Missing)* | `9,474` as `0.0` | `29.21%` | **CRITICAL FINDING:** Zero nulls reported, but exactly `9,474` rows contain `0.0` (sentinel for unrated company). Must convert `0.0 -> NaN` + binary flag `has_company_rating` before ML training. |
| `company_reviews_count` *(Hidden Missing)* | `9,474` as `0.0` | `29.21%` | Matches the exact same `9,474` unrated companies. Use `log1p` + `has_company_rating`. |
| All other 18 columns | `0` | `0.00%` | Complete (`job_id`, `normalized_title`, `role_category`, `company_name`, `work_mode`, `min_experience_yrs`, `max_experience_yrs`, etc.). |

### 1.2 Skill & Feature Tables
- `data/processed/job_skills/job_skill_relationships.csv` (`239,262` rows): `salary_lpa` missing in `192,172` rows (`80.32%`); `state`/`latitude`/`longitude` missing in `11,828` rows (`4.94%`). `0` missing in `job_id`, `canonical_skill_id`, `canonical_skill_name`.
- `data/processed/normalized_skills/skills_normalized.csv` (`18,468` rows) & `skill_features.csv` (`18,468` rows): `median_salary_lpa` missing in `8,893` skills (`48.15%`, properly preserved as `NaN` when disclosed salary count is `0`).

---

## 2. Duplicate Records & Storage Redundancy

### 2.1 Exact File-Level Duplication Across Repository
A substantial portion of the `824.27 MB` total storage comes from **redundant mirror copies** across `sources/`, `data/raw/`, `data/interim/`, and `data/processed/`:
- `india_jobs_cleaned.csv` (`97,105` rows, `~83.4 MB` each) exists **3 times** (`sources/repositories/india-tech-talent-intelligence-2026/...`, `data/processed/cleaned_jobs/india_tech_talent_intelligence/...`, and `data/interim/pii_redacted/india_jobs_cleaned_redacted.csv`).
- `tech_jobs_cleaned.csv` (`32,438` rows, `~36.0 MB` each) exists **3 times** across the same layers.
- `skills_exploded.csv` (`241,109` rows, `~41.55 MB` each) exists **2 times**.
- `indian-job-market-dataset-2025.xlsx` (`97,929` rows, `~30.24 MB` each) exists **3 times** (`sources/`, `data/raw/`, `data/interim/`).
- `jobspiq-public-main` exists in **3 byte-identical copies** (`version_1`, `version_2`, `version_3`) plus `data/raw/`.
- `skill_job_relationships_deduplicated.csv` (`239,262` rows, `43.66 MB`) and `job_skill_relationships.csv` (`239,262` rows, `43.57 MB`) have the same row count and represent the same deduplicated link table with 3 extra geographic/mode columns in the latter.

### 2.2 Record-Level Near-Duplicates (Train/Test Contamination Risk)
In `jobs_cleaned.csv` (`32,438` unique `job_id`s):
| Duplicate Key Subset | Rows in Duplicate Groups | Extra Duplicate Rows | Extra Rows in Salary Subset (`n=6,376`) |
|---|---:|---:|---:|
| `(normalized_title, company_name, normalized_city)` | `10,068` | `8,329` | `286` |
| `(normalized_title, company_name, normalized_city, min_experience_yrs, max_experience_yrs)` | `8,016` | `6,628` | `101` |
| `(normalized_title, company_name, normalized_city, min_experience_yrs, salary_lpa)` | `8,330` | `6,864` | `97` |

**Impact:** Standard random `train_test_split` would leak near-identical reposts across train and test folds. **All supervised ML splits MUST deduplicate exact feature-target rows and use `GroupShuffleSplit` / `GroupKFold`.**

### 2.3 Canonical Skill ID Uniqueness Issue
In `skills_normalized.csv` (`18,468` rows):
- `canonical_skill_name` has `18,468` unique values, but `canonical_skill_id` has **`18,454` unique values**.
- **`14` IDs (`26` rows)** collide due to punctuation normalization (`&` vs space), e.g., `NORM:ai_ml` maps to both `ai&ml` and `ai ml`, and `NORM:design_development` maps to both `design development` and `design & development`.
- **Mitigation:** Always deduplicate on `canonical_skill_id` before joining `domain` metadata.

---

## 3. Salary Distribution, Units & Outliers

| Metric | `jobs_cleaned.csv` (`salary_lpa`) |
|---|---:|
| Valid Disclosed Rows | `6,376` (`19.66%`) |
| Invalid (`<= 0`) | `0` |
| Sub-1 LPA (`< 1.0`) | `6` (min = `0.09` LPA — likely internship stipends or monthly-value parsing artifacts) |
| Upper Tail (`> 50 LPA`) | `32` (`1` extreme outlier at `250.0` LPA) |
| Percentiles (`p05 / p25 / p50 / p75 / p95 / p99`) | `2.12 / 4.25 / 9.00 / 18.00 / 30.00 / 45.00` LPA |
| Mean / Std | `12.06` / `10.27` LPA |
| Skewness (Raw vs `log1p`) | **`3.33`** (raw) → **`0.05`** (`log1p`) |

**Unit Consistency Across Datasets:**
- `jobs_cleaned.csv` uses **LPA** (`salary_lpa`) and **INR** (`salary_inr`), consistent (`1 LPA = 100,000 INR`).
- `india_job_market_intelligence/jobs.csv` uses raw **INR** (`avg_salary`, e.g., `300000.0`).
- `indian_tech_jobs_2026_redacted.csv` & `data_analytics_roles_cleaned.csv` use `0.0` for undisclosed salaries (`salary_midpoint_lpa = 0.0` when `salary_disclosed == False`) — **must filter `salary_disclosed == True` and `> 0`** if ever used!

---

## 4. Experience, Dates, Geography & Class Imbalance

- **Experience Validity (`jobs_cleaned.csv`):** `0` rows have `min_experience_yrs < 0` or `max_experience_yrs < min_experience_yrs`. Clean.
- **Temporal Validity:**
  - `jobs_cleaned.csv`: Only relative strings (`posted_relative` = `Just Now` to `10 Days Ago`, 13 unique values).
  - `india_job_market_intelligence/jobs.csv` (same underlying SRC-01 scrape): `posting_date` spans `2025-09-25` to `2025-10-15` (`97,109` rows in `2025-10`, `2` rows in `2025-09`).
  - `indian_tech_jobs_2026_redacted.csv` (SRC-02): Single scrape timestamp `2025-06-10`.
  - `jobspiq_snapshots.csv` (SRC-07): Only `2` snapshot dates (`2026-10-18` and `2026-11-01`).
- **Geographic Quality:** `30,841` (`95.1%`) jobs matched to `304` Indian cities (`matched`); `1,436` (`4.4%`) `unmatched` (e.g., `"not specified"` = 266 in salary subset); `161` (`0.5%`) `ambiguous`.
- **Severe Class Imbalance:**
  - `role_category` (19 classes): `Software Engineer` = `16,676` (`51.4%`) vs. `Product Manager` = `45` (`0.14%`) and `AI Trainer / Data Labeler` = `89` (`0.27%`).
  - `work_mode` (3 classes): `Onsite` = `27,939` (`86.1%`), `Hybrid` = `3,578` (`11.0%`), `Remote` = `921` (`2.8%`).

---

## 5. Target Leakage Summary

| Potential Task | Leakage Vector Identified | Required Safeguard |
|---|---|---|
| **Salary Prediction** | Precomputed `skill_salary_summary.csv` / `role_salary_summary.csv` / `salary_inr` | Exclude `salary_inr` and all full-dataset salary aggregates; compute any target encoding strictly inside CV folds. |
| **Role Classification** | `normalized_title` was used via regex rules to create `role_category` | **Completely exclude `normalized_title`**; predict strictly from ESCO skills + experience + work mode. |
| **Fresher Eligibility** | `fresher_eligible` is deterministically derived from `min_experience_yrs` | Do not treat as an ML classification task. |
