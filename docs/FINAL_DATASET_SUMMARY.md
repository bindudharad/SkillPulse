# SkillPulse — Final Dataset Summary

**Project:** SkillPulse – AI-Powered Job Skill Demand Analysis and Trend Forecasting for the Indian Technology Job Market  
**Workspace:** `C:\Projects\SkillPulse`  
**Verification Status:** 100% SHA-256 verified via `scripts/verify_storage.py`

---

## Key Quantitative Metrics

1. **Total repositories / source folders inspected:** **12** (10 GitHub repositories + 2 raw dataset archives; plus 12 matching ZIP archives verified read-only in `%USERPROFILE%\Downloads`).
2. **Total dataset files identified:** **39 unique canonical dataset files** organized under `data/` (49 total dataset files in `sources/` including 8 duplicate Jobspiq CSV copies and 2 Node.js config JSONs).
3. **Total CSV datasets:** **32 unique CSV files** in `data/` (40 CSV files in `sources/` including Jobspiq duplicates; 2 of the 32 are pipe-delimited `|` Power BI exports).
4. **Total Excel datasets:** **2 unique `.xlsx` workbooks** (`indian-job-market-dataset-2025.xlsx` [1 sheet] and `Excel_Data_Analytics_Project.xlsx` [6 sheets]).
5. **Total JSON datasets:** **5 unique data JSON files** in `data/` (`city-coords.json`, `cities.json`, `colleges.json`, `schools.json`, `project_summary.json`; plus `package.json` & `package-lock.json` in `sources/`).
6. **Total text / PDF / image / video files (in `sources/`):**
   - **Text & Docs:** 36 `.md`, 3 `.docx`, 2 `.txt`, 3 `.cff`, 4 `.yml` (48 files)
   - **PDF:** 1 `.pdf` (`Data_job_Market_dashboard.pdf`, 233.5 KB)
   - **Images:** 27 `.png` + 7 `.svg` (34 image files)
   - **Video:** 0 `.mp4` files
   - *(Code/BI/Other: 6 `.ipynb`, 4 `.py`, 7 `.sql`, 1 `.pbix`, 1 `.js`, 1 `.mjs`, 1 `.ts`, 13 extensionless files such as `LICENSE`, `.gitignore`, `.gitkeep`, `.gitattributes`.)*
7. **Total storage size:**
   - **Preserved `sources/` (all 12 folders, 166 files):** **298,560,525 bytes (284.73 MB)**
   - **Organized canonical `data/` (39 dataset files):** **285,961,613 bytes (272.71 MB)**
8. **Number of exact duplicate files:** **30 redundant file copies** across **14 SHA-256 hash groups** inside `sources/` (99,482 bytes), plus **2 duplicate ZIPs** in Downloads (36,054 bytes). Zero duplicate dataset copies exist in `data/`.
9. **Number of duplicate repository copies:** **2 exact duplicate repository copies** (`sources/repositories/jobspiq/version_2/` and `version_3/`, both 100% byte-identical to `version_1/`).
10. **Number of overlapping job records (measured):**
    - Within 2025 Naukri lineage: **97,104** shared `jobId`s (`jobs.csv` ∩ `india_jobs_cleaned.csv`); **32,438** (100%) for `tech_jobs_cleaned.csv`.
    - Within 2026 Naukri lineage: **3,255** (100%) for `data_analytics_roles_cleaned.csv` ∩ `indian_tech_jobs_2026.csv`; **23,201** mirrored in `Excel_Data_Analytics_Project.xlsx [Raw_data]`.
    - Across 2025 vs. 2026 Naukri scrapes: **68** overlapping Naukri `jobId`s (from `job_url`) and **233** overlapping `(title, company, normalized_city)` tuples.
    - Within-file duplicates: 247 rows in `indian-job-market-dataset-2025.xlsx`; 768 rows in `skills_exploded.csv` / `skills_for_powerbi.csv`; 1 row in `jobs.csv`.

---

## Recommended Canonical Datasets

11. **Recommended canonical job-posting dataset:** `tech_jobs_cleaned.csv` (32,438 tech postings, 19 roles, 428 cities, 6,376 disclosed salaries, 719-char mean JD), backed by raw `indian-job-market-dataset-2025.xlsx` (97,929 rows); supplemented by `indian_tech_jobs_2026.csv` (23,201 Data/AI postings).
12. **Recommended historical demand dataset:** `jobspiq` `skills-demand-india.csv` (`2026-10-18` and `2026-11-01`, CC BY 4.0) — **best future longitudinal source**, though currently only 2 snapshots (14 days apart) exist.
13. **Recommended ESCO taxonomy dataset:** `tabiya-open-dataset` ESCO v1.1.1 (`skills.csv` with 13,896 skills + `skillGroups.csv`, `skills_hierarchy.csv`, `occupations.csv`, `occupation_skill_relations.csv`).
14. **Recommended geographic dataset:** `india_cities.csv` (4,242 cities across 36 states/UTs) joined with `city-coords.json` (3,697 `{lat, lng}` coordinates; 3,694 direct matches).
15. **Recommended salary dataset:** `tech_jobs_cleaned.csv` (6,376 disclosed Naukri tech salaries) cross-validated against `jobspiq` `tech-salaries-stated-india.csv` (`2026-11-01`, employer-stated quartiles with `n >= 25`).

---

## 16. Main Limitations
- **SARIMAX Forecasting Not Yet Supported:** Current snapshots lack multi-month longitudinal depth (≥18–24 monthly periods required).
- **Recruiter PII in `jobDescription`:** Must scrub emails and phone numbers before NLP/API usage.
- **90-Char JD Truncation in 2026 Dataset:** Restricts `indian_tech_jobs_2026.csv` to structured tag/role analysis, not full-text NLP.
- **Malformed CSV (`india_city_coords.csv`):** Unquoted commas at line 122; use `city-coords.json`.
- **Unverified Licences:** 6 of 12 sources lack local `LICENSE` files and require verification prior to external publication.
- **`naukri-job-scraper` Contains No Data/Code:** Documentation-only repository for an external Apify Actor.

---

## 17. Exact File Paths for Primary Datasets

- **Primary Raw Job Postings:** `C:\Projects\SkillPulse\data\raw\job_postings\india_job_market\indian-job-market-dataset-2025.xlsx`
- **Primary Working Tech Postings:** `C:\Projects\SkillPulse\data\processed\cleaned_jobs\india_tech_talent_intelligence\tech_jobs_cleaned.csv`
- **Supplementary Data/AI Postings:** `C:\Projects\SkillPulse\data\raw\job_postings\india_tech_job_market\indian_tech_jobs_2026.csv`
- **Skill Co-Occurrence / Clustering:** `C:\Projects\SkillPulse\data\processed\normalized_skills\india_tech_talent_intelligence\skills_exploded.csv`
- **Historical Demand Benchmarks (CC BY 4.0):**
  - `C:\Projects\SkillPulse\data\raw\historical_demand\jobspiq\2026-10-18\skills-demand-india.csv`
  - `C:\Projects\SkillPulse\data\raw\historical_demand\jobspiq\2026-11-01\skills-demand-india.csv`
- **Salary Validation Benchmarks (CC BY 4.0):**
  - `C:\Projects\SkillPulse\data\raw\salary\jobspiq\2026-10-18\tech-salaries-stated-india.csv`
  - `C:\Projects\SkillPulse\data\raw\salary\jobspiq\2026-11-01\tech-salaries-stated-india.csv`
- **ESCO v1.1.1 Skill Taxonomy:** `C:\Projects\SkillPulse\data\raw\skill_taxonomy\esco\skills.csv` (and 7 companion CSVs in the same folder)
- **Geographic Reference (Cities & Coords):**
  - `C:\Projects\SkillPulse\data\raw\geographic\india_cities\india_cities.csv`
  - `C:\Projects\SkillPulse\data\raw\geographic\india_cities\city-coords.json`
