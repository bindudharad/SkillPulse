# SkillPulse — Complete Dataset Storage, Audit & ML Suitability Report

**Project:** SkillPulse – AI-Powered Job Skill Demand Analysis and Trend Forecasting for the Indian Technology Job Market  
**Workspace:** `C:\Projects\SkillPulse`  
**Audit Date:** 2026-11-30  
**Governance Scripts:** `scripts/audit_datasets.py`, `scripts/calculate_hashes.py`, `scripts/verify_storage.py`

---

## 1. Executive Summary

All **12 downloaded folders** (10 GitHub repositories and 2 dataset archives; **166 total files**, **298,560,525 bytes / 284.73 MB**) and their **12 matching ZIP archives** in `%USERPROFILE%\Downloads` have been inspected, SHA-256 hashed, duplicate-audited across 5 levels, and reorganized into a reproducible Data Science architecture inside `C:\Projects\SkillPulse`.

- **Original Preservation:** 100% of original repository and archive contents are preserved unmodified under `sources/repositories/` and `sources/archives/`. Zero files were deleted.
- **Curated Data Collection:** **39 unique canonical dataset files** (32 CSV, 2 Excel `.xlsx`, 5 JSON; **285,961,613 bytes / 272.71 MB**) are organized under `data/raw/` and `data/processed/` and verified bit-for-bit via SHA-256.
- **Key Audit Findings:**
  1. `jobspiq-public-main`, `jobspiq-public-main (1)`, and `jobspiq-public-main (2)` (and their 3 Downloads ZIPs) are **100% byte-identical copies**. Only `version_1` is copied into `data/raw/`.
  2. `tabiya-open-dataset` provides the full **ESCO v1.1.1 skill & occupation taxonomy** (8 CSVs, **13,896 skills**, 3,007 occupations, 123,788 occupation-skill relations).
  3. `india-edu-cities-data` provides **4,242 Indian cities** across all 36 states/UTs (`india_cities.csv`) and **3,697 geocoded coordinates** (`city-coords.json`, joining to 3,694 cities). Note: `india_city_coords.csv` has unquoted commas starting at line 122 — use `city-coords.json`.
  4. `naukri-job-scraper` is **documentation only** for an external Apify Actor; it contains **no datasets and no local scraping code**.
  5. **SARIMAX Forecasting Gap:** Current datasets do **not** yet contain sufficient longitudinal monthly history for SARIMAX forecasting (Naukri datasets are short snapshots; Jobspiq has only 2 overlapping snapshots 14 days apart).
  6. **PII Governance:** `jobDescription` in the Naukri 2025 dataset contains embedded recruiter emails and phone numbers requiring regex redaction before NLP processing.

---

## 2. All 12 Original Folders & Identified Repositories

| # | Original Folder | Organized Source Path | Type | Files | Size | Primary Content | Licence |
|---|---|---|---|---|---|---|---|
| 1 | `archive` | `sources/archives/archive/` | Raw Archive | 1 | 30.24 MB | Raw Kaggle Naukri 2025-26 dataset (`indian-job-market-dataset-2025.xlsx`, 97,929×17) | Licence not found – verification required. |
| 2 | `archive (1)` | `sources/archives/archive_1/` | Raw Archive | 1 | 13.36 MB | Raw Kaggle India Tech 2026 dataset (`indian_tech_jobs_2026.csv`, 23,201×32) | Licence not found – verification required. |
| 3 | `Data-Jobs-Analysis-India-main` | `sources/repositories/Data-Jobs-Analysis-India/` | GitHub Repo | 14 | 2.09 MB | 3,255-row filtered data/analytics subset + 5 summary CSVs + scripts + PDF dashboard | Licence not found – verification required. |
| 4 | `India_Tech_Job_Market_2026-main` | `sources/repositories/India_Tech_Job_Market_2026/` | GitHub Repo | 4 | 10.93 MB | 6-sheet Excel analytics workbook (`Excel_Data_Analytics_Project.xlsx`) + dashboard PNG | Licence not found – verification required. |
| 5 | `India-Job-Market-Intelligence-main` | `sources/repositories/India-Job-Market-Intelligence/` | GitHub Repo | 22 | 22.46 MB | Relational star schema (`jobs.csv`, `companies.csv`, `job_skills.csv`) + SQL + DOCX | Licence not found – verification required. |
| 6 | `india-tech-talent-intelligence-2026-main` | `sources/repositories/india-tech-talent-intelligence-2026/` | GitHub Repo | 50 | 187.95 MB | 32,438 tech jobs, 241,109 exploded skills, FOI table, 5 notebooks, 25 charts, PBIX | MIT (code); Kaggle data unverified |
| 7 | `jobspiq-public-main` | `sources/repositories/jobspiq/version_1/` | GitHub Repo (Canonical) | 12 | 48.18 KB | 2 dated snapshots (`2026-10-18`, `2026-11-01`) of India tech skill demand & stated salaries | CC BY 4.0 |
| 8 | `jobspiq-public-main (1)` | `sources/repositories/jobspiq/version_2/` | GitHub Repo (Dup) | 12 | 48.18 KB | 100% byte-identical duplicate of `version_1` | CC BY 4.0 |
| 9 | `jobspiq-public-main (2)` | `sources/repositories/jobspiq/version_3/` | GitHub Repo (Dup) | 12 | 48.18 KB | 100% byte-identical duplicate of `version_1` | CC BY 4.0 |
| 10 | `india-edu-cities-data-main` | `sources/repositories/india-edu-cities-data/` | GitHub Repo | 23 | 853.95 KB | 4,242 Indian cities (36 states/UTs), 3,697 lat/lng coords, 1,203 colleges, 247 schools (CSV & JSON) | MIT |
| 11 | `naukri-job-scraper-main` | `sources/repositories/naukri-job-scraper/` | Docs-Only Repo | 7 | 19.63 KB | Apify Actor documentation & API/CLI markdown examples (0 datasets, 0 local scraper code) | MIT |
| 12 | `tabiya-open-dataset-main` | `sources/repositories/tabiya-open-dataset/` | GitHub Repo | 11 | 17.09 MB | ESCO v1.1.1 taxonomy in 8 CSVs (13,896 skills, 3,007 occupations, 123,788 relations) | Licence not found – verification required. |

---

## 3. Dataset Inventory Summary (39 Unique Datasets in `data/`)

Full row-level metadata, SHA-256 hashes, and date ranges are stored in [DATASET_INVENTORY.csv](DATASET_INVENTORY.csv).

- **Raw Job Postings (`data/raw/job_postings/`):**
  - `india_job_market/indian-job-market-dataset-2025.xlsx` — 97,929 × 17 (30.24 MB, 75,468 missing cells, 247 duplicate rows, relative dates only)
  - `india_tech_job_market/indian_tech_jobs_2026.csv` — 23,201 × 32 (13.36 MB, 53 missing `job_url`, 0 duplicates, single snapshot `2025-06-10`, 90-char truncated JDs)
- **Historical Demand Benchmarks (`data/raw/historical_demand/jobspiq/`):**
  - `2026-10-18/skills-demand-india.csv` & `2026-11-01/skills-demand-india.csv` — 76 × 8 each (aggregate counts, 30-day rolling windows, 0 missing)
- **Salary Benchmarks (`data/raw/salary/jobspiq/`):**
  - `2026-10-18/tech-salaries-stated-india.csv` (25 × 9) & `2026-11-01/tech-salaries-stated-india.csv` (26 × 9) — aggregate employer-stated salary quartiles (`n >= 25`, 90-day windows)
- **ESCO v1.1.1 Skill Taxonomy (`data/raw/skill_taxonomy/esco/`):**
  - `skills.csv` (13,896 × 10), `skillGroups.csv` (640 × 8), `skills_hierarchy.csv` (20,649 × 4), `skill_skill_relations.csv` (5,898 × 3), `occupations.csv` (3,007 × 13), `occupations_hierarchy.csv` (3,616 × 4), `occupation_skill_relations.csv` (123,788 × 4), `ISCOGroups.csv` (619 × 7) — 0 duplicate rows across all 8 files.
- **Geographic Reference (`data/raw/geographic/india_cities/`):**
  - `india_cities.csv` (4,242 × 2, 0 missing), `cities.json` (36 states/UTs), `city-coords.json` (3,697 cities with `{lat, lng}`), `india_city_coords.csv` (malformed CSV at line 122 — preserved raw only).
- **Other Reference (`data/raw/other/india_education/`):**
  - `india_colleges.csv` / `colleges.json` (1,203 rows), `india_schools.csv` / `schools.json` (247 rows) — out of scope for core job analytics.
- **Processed Datasets (`data/processed/`):**
  - `cleaned_jobs/`: `tech_jobs_cleaned.csv` (32,438 × 28 — **Recommended Primary Working Dataset**), `india_jobs_cleaned.csv` (97,105 × 22), `tech_jobs_for_powerbi.csv` (32,438 × 18, pipe-delimited `|`), `jobs.csv` (97,682 × 20), `companies.csv` (18,328 × 4), `data_analytics_roles_cleaned.csv` (3,255 × 32), `Excel_Data_Analytics_Project.xlsx` (6 sheets).
  - `normalized_skills/`: `skills_exploded.csv` (241,109 × 15, 768 dups), `skills_for_powerbi.csv` (241,109 × 4, pipe-delimited `|`, 768 dups), `top_skills.csv` (15 × 2).
  - `job_skills/`: `job_skills.csv` (30,650 × 2, 28 controlled skills).
  - `geographic_analysis/`: `city_foi_scores.csv` (20 × 12), `jobs_by_city.csv` (45 × 2), `fresher_friendly_by_city.csv` (19 × 2).
  - `role_analysis/`: `role_category_distribution.csv` (6 × 2), `jobs_by_experience.csv` (5 × 2).
  - `skill_features/`: `project_summary.json` (1 × 9 keys).

---

## 4. Recommended Datasets & Mapping to All 12 SkillPulse Operations

| # | SkillPulse Operation | Best Primary Dataset | Supporting Dataset(s) | Required Columns | Sufficient? | Limitations & Additional Data Needed |
|---|---|---|---|---|---|---|
| 1 | **NLP Skill Extraction** | `data/processed/cleaned_jobs/india_tech_talent_intelligence/tech_jobs_cleaned.csv` (from `indian-job-market-dataset-2025.xlsx`) | `data/raw/skill_taxonomy/esco/skills.csv` | `jobId`, `title`, `jobDescription`, `tagsAndSkills` | **Yes (after PII redaction)** | Mean JD 719 chars; must scrub recruiter emails/phones first. Do **not** use `indian_tech_jobs_2026.csv` (90-char truncation). |
| 2 | **Skill Normalization using ESCO** | `data/raw/skill_taxonomy/esco/skills.csv` | `skillGroups.csv`, `skills_hierarchy.csv`, `skill_skill_relations.csv`, `skills_exploded.csv` | `ID`, `PREFERREDLABEL`, `ALTLABELS`, `SKILLTYPE`, `skill` | **Yes** | ESCO is EU-origin; add a small Indian-tech alias table (e.g., `GenAI`, `Power BI`, `PyTorch`) in `data/external/`. |
| 3 | **Skill Classification** | `data/raw/skill_taxonomy/esco/skills.csv` + `skillGroups.csv` | `tech_jobs_cleaned.csv`, `jobspiq/2026-11-01/skills-demand-india.csv`, `job_skills.csv` | `SKILLTYPE`, `REUSELEVEL`, `PREFERREDLABEL`, `role_category`, `jobDescription` | **Yes** | Combine ESCO hierarchy with supervised/embedding classifier over PII-redacted postings. |
| 4 | **Top Skill Demand Analysis** | `tech_jobs_cleaned.csv` / deduplicated `skills_exploded.csv` (Naukri) | `data/raw/historical_demand/jobspiq/2026-11-01/skills-demand-india.csv` (multi-board benchmark) | `skill`, `jobId`, `share_of_tech_jobs_pct`, `active_jobs` | **Yes** | Report Naukri and Jobspiq side-by-side; never pool denominators. |
| 5 | **Monthly Skill Trend Analysis** | `data/raw/historical_demand/jobspiq/` (future monthly archive) | None currently sufficient | `as_of`, `skill`, `share_of_tech_jobs_pct` | **No (Data Gap)** | Only 2 snapshots (14 days apart) exist; need ≥12 consecutive monthly snapshots. |
| 6 | **Emerging Skill Identification** | `data/raw/historical_demand/jobspiq/` (multi-month) | `tech_jobs_cleaned.csv` (current baseline) | `as_of`, `skill`, `share_of_tech_jobs_pct` | **No (Needs History)** | Current 14-day delta (`2026-10-18` → `2026-11-01`) overlaps heavily and reflects index growth. |
| 7 | **Geographic Skill Comparisons** | `tech_jobs_cleaned.csv` (428 cities) + `india_cities.csv` + `city-coords.json` | `indian_tech_jobs_2026.csv` (198 cities), `city_foi_scores.csv` | `primary_city`, `state`, `lat`, `lng`, `skill`, `metro_region` | **Yes** | Normalize city aliases (`Bengaluru`/`Bangalore`, `Gurugram`/`Gurgaon`); use `city-coords.json` (not malformed `india_city_coords.csv`). |
| 8 | **Job-Role-Based Skill Analysis** | `tech_jobs_cleaned.csv` (19 broad tech roles) | `indian_tech_jobs_2026.csv` (6 Data/AI roles), ESCO `occupations.csv` & `occupation_skill_relations.csv` | `role_category`, `title`, `skill`, `OCCUPATIONID`, `SKILLID` | **Yes** | Keep broad tech (19 roles) separate from Data/AI niche (6 roles). |
| 9 | **Salary Analysis** | `tech_jobs_cleaned.csv` (6,376 disclosed tech salaries) | `data/raw/salary/jobspiq/2026-11-01/tech-salaries-stated-india.csv` (benchmark) | `salary_lpa`, `minimumExperience`, `role_category`, `primary_city`, `median_lpa` | **Yes (with bias caveat)** | 80.3% undisclosed in Naukri tech; always filter `salary_lpa > 0` and report disclosure rate. |
| 10 | **K-Means Clustering** | Deduplicated `skills_exploded.csv` + `tech_jobs_cleaned.csv` | ESCO `skills.csv` + `city_foi_scores.csv` | ESCO-normalized skill vectors, `role_category`, `primary_city`, `salary_lpa`, `minimumExperience` | **Yes** | Deduplicate 768 rows in `skills_exploded.csv` and canonicalize 18,702 raw tags first. |
| 11 | **SARIMAX Demand Forecasting** | Future longitudinal `jobspiq` monthly snapshots (`data/processed/monthly_skill_demand/`) | External multi-year monthly job-market time series (to be acquired) | Monthly `date`, `skill`, `share_of_tech_jobs_pct` | **No — Do Not Fit Yet** | **Requires ≥18–24 consecutive monthly observations** with consistent methodology. Never fit SARIMAX on a single snapshot or 2 snapshots 14 days apart. |
| 12 | **Model Evaluation (MAE & RMSE)** | Holdout split of future monthly demand series (for SARIMAX) or disclosed salary regression (`tech_jobs_cleaned.csv`) | `jobspiq` salary quartiles (external calibration check) | Actual vs. predicted demand share or salary LPA | **Ready for Salary; Blocked for SARIMAX** | Time-series walk-forward MAE/RMSE requires ≥18–24 monthly points. |

---

## 5. Key Limitations & Governance Risks

1. **Forecasting Data Deficit:** Longitudinal monthly snapshots must be collected before SARIMAX forecasting can run legitimately.
2. **PII Compliance:** Recruiter contact details in Naukri `jobDescription` must be scrubbed before NLP/API serving.
3. **Unverified Licences:** 6 sources (including both Kaggle raw archives and Tabiya ESCO repo) lack local `LICENSE` files; verify before public/commercial release (see [SOURCE_LICENSES.md](SOURCE_LICENSES.md)).
4. **Malformed CSV (`india_city_coords.csv`):** Unquoted commas break standard parsers at line 122; always load `data/raw/geographic/india_cities/city-coords.json`.
5. **Single-Board Bias:** Individual posting records come solely from Naukri.com; cross-validate macro rankings with multi-board Jobspiq benchmarks.
