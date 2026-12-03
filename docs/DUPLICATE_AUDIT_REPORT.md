# SkillPulse — 5-Level Duplicate Audit Report

**Workspace:** `C:\Projects\SkillPulse`  
**Downloads Inspected (Read-Only):** `%USERPROFILE%\Downloads`  
**Audit Date:** 2026-11-30  
**Verification Scripts:** `scripts/calculate_hashes.py`, `scripts/verify_storage.py`

> **Governance Policy:** No source file or duplicate repository has been deleted. Every original repository and archive is preserved under `sources/`, while `data/` holds only **one canonical copy** of each unique dataset (preventing duplicate inflation in analytics and ML pipelines).

---

## 1. Level 1 — Exact File Duplicates (SHA-256)

Across all **12 extracted source folders** (166 total files, 298,560,525 bytes), SHA-256 hashing identified **14 exact duplicate hash groups** accounting for **30 redundant file copies** (**99,482 bytes / 97.15 KB**).

| # | File Name | Size (Bytes) | Copies | SHA-256 (Prefix) | Byte-Identical Locations |
|---|---|---|---|---|---|
| 1 | `ReadME.md` / `Readme.md` | 1 | 5 | `01ba4719c80b6fe9` | `India-Job-Market-Intelligence` (`Dashboard/`, `data/processed/`, `Docs/`, `Python/`, `SQL/`) — 5 empty 1-byte files |
| 2 | `.gitkeep` | 6 | 3 | `2e08d1f6000aef54` | `india-tech-talent-intelligence-2026` (`assets/`, `outputs/charts/`, `outputs/tables/`) |
| 3 | `CITATION.cff` | 392 | 3 | `753ca5470be69a89` | `jobspiq/version_1`, `version_2`, `version_3` |
| 4 | `LICENSE` | 18,657 | 3 | `9ba9550ad48438d0` | `jobspiq/version_1`, `version_2`, `version_3` |
| 5 | `README.md` | 2,407 | 3 | `6c69f9a4121b964e` | `jobspiq/version_1`, `version_2`, `version_3` (root README) |
| 6 | `snapshot.yml` | 927 | 3 | `f3aa249c9c782c2d` | `jobspiq/version_1`, `version_2`, `version_3` (`.github/workflows/`) |
| 7 | `README.md` | 1,281 | 3 | `55ac3bb47b84ace3` | `jobspiq/version_1`, `version_2`, `version_3` (`data/README.md`) |
| 8 | `skills-demand-india.csv` (2026-10-18) | 9,008 | 3 | `41e3f8797f82f623` | `jobspiq/version_1`, `version_2`, `version_3` (`data/2026-10-18/`) |
| 9 | `tech-salaries-stated-india.csv` (2026-10-18) | 2,593 | 3 | `b332fd324f3ba37f` | `jobspiq/version_1`, `version_2`, `version_3` (`data/2026-10-18/`) |
| 10 | `skills-demand-india.csv` (2026-11-01) | 9,036 | 3 | `edd3c33babbad7b7` | `jobspiq/version_1`, `version_2`, `version_3` (`data/2026-11-01/`) |
| 11 | `tech-salaries-stated-india.csv` (2026-11-01) | 2,681 | 3 | `757b50284cdc447b` | `jobspiq/version_1`, `version_2`, `version_3` (`data/2026-11-01/`) |
| 12 | `discovery-speed.md` | 964 | 3 | `e114f22bc19e5771` | `jobspiq/version_1`, `version_2`, `version_3` (`methods/`) |
| 13 | `matching-evaluation.md` | 901 | 3 | `e9f60aeaf2e8fcb8` | `jobspiq/version_1`, `version_2`, `version_3` (`methods/`) |
| 14 | `stated-salaries.md` | 886 | 3 | `b5f4f99e2aa5fd06` | `jobspiq/version_1`, `version_2`, `version_3` (`methods/`) |

**Key finding:** Zero exact file duplicates exist across *different* repositories; all 12 cross-folder exact duplicates come solely from the 3 identical copies of `jobspiq-public-main`.

---

## 2. Level 2 — Similar / Identical Filenames With Different Contents

These files share filenames across directories or snapshots but have **different SHA-256 hashes** and are **NOT duplicates**:

| Filename | Distinct Files & Context | Status |
|---|---|---|
| `skills-demand-india.csv` | `2026-10-18` (`41e3f8797f82`) vs `2026-11-01` (`edd3c33babba`) | Distinct dated snapshots — both preserved in dated subfolders |
| `tech-salaries-stated-india.csv` | `2026-10-18` (`b332fd324f3b`) vs `2026-11-01` (`757b50284cdc`) | Distinct dated snapshots — both preserved in dated subfolders |
| `README.md` | Present across all 10 repositories + subfolders | Distinct repository documentation |
| `LICENSE` | `india-tech-talent-intelligence-2026` (MIT), `india-edu-cities-data` (MIT), `naukri-job-scraper` (MIT), `jobspiq` (CC BY 4.0) | Distinct copyright holders & licence texts |
| `Dashboard.png` / `dashboard.png` | `India-Job-Market-Intelligence` vs `India_Tech_Job_Market_2026` | Distinct dashboard screenshots |
| `.gitignore` | `india-tech-talent-intelligence-2026`, `india-edu-cities-data`, `naukri-job-scraper` | Distinct project ignore rules |

---

## 3. Level 3 — Repository-Level Comparison (`jobspiq-public-main` × 3)

| Metric | `jobspiq/version_1` (`jobspiq-public-main`) | `jobspiq/version_2` (`jobspiq-public-main (1)`) | `jobspiq/version_3` (`jobspiq-public-main (2)`) |
|---|---|---|---|
| Matching Downloads ZIP | `jobspiq-public-main.zip` | `jobspiq-public-main (1).zip` | `jobspiq-public-main (2).zip` |
| ZIP Size & SHA-256 | 18,027 B (`a60892b6b5285d68...`) | 18,027 B (`a60892b6b5285d68...`) | 18,027 B (`a60892b6b5285d68...`) |
| Extracted File Count | 12 files | 12 files | 12 files |
| Extracted Total Size | 49,337 B | 49,337 B | 49,337 B |
| Snapshot Folders | `2026-10-18`, `2026-11-01` | `2026-10-18`, `2026-11-01` | `2026-10-18`, `2026-11-01` |
| Git Metadata (`.git/`) | None (GitHub ZIP download) | None (GitHub ZIP download) | None (GitHub ZIP download) |
| Byte-Identical Match | **Canonical** | **100% Identical to `version_1`** | **100% Identical to `version_1`** |

**Conclusion:** All three Jobspiq folders are **exact duplicate downloads of the same commit/archive**, not different versions or additional snapshots. Only `version_1` is copied into `data/raw/historical_demand/jobspiq/` and `data/raw/salary/jobspiq/`.

---

## 4. Duplicate ZIP Archives in `%USERPROFILE%\Downloads` (Read-Only Inspection)

All 12 downloaded ZIP archives were hashed in place without modification:

| ZIP Archive | Size (Bytes) | SHA-256 (Prefix) | Duplicate Status |
|---|---|---|---|
| `jobspiq-public-main.zip` | 18,027 | `a60892b6b5285d68` | Canonical ZIP |
| `jobspiq-public-main (1).zip` | 18,027 | `a60892b6b5285d68` | **Exact duplicate ZIP** |
| `jobspiq-public-main (2).zip` | 18,027 | `a60892b6b5285d68` | **Exact duplicate ZIP** |
| `archive.zip` | 31,677,092 | `852be27d4ab48408` | Unique |
| `archive (1).zip` | 2,830,251 | `bb8879f0c2146c7e` | Unique |
| `Data-Jobs-Analysis-India-main.zip` | 530,666 | `65b6c0ff1d897e6f` | Unique |
| `India_Tech_Job_Market_2026-main.zip` | 11,251,959 | `748fd2ef8f8e0343` | Unique |
| `india-edu-cities-data-main.zip` | 232,065 | `f419fc49c572a8b2` | Unique |
| `India-Job-Market-Intelligence-main.zip` | 3,769,360 | `66746e61643fcf7d` | Unique |
| `india-tech-talent-intelligence-2026-main.zip` | 46,567,128 | `aaf4bc8ee570f259` | Unique |
| `naukri-job-scraper-main.zip` | 10,159 | `147af7253d453815` | Unique |
| `tabiya-open-dataset-main.zip` | 4,049,981 | `1ffac414296a3486` | Unique |

---

## 5. Level 4 — Dataset-Level Duplicate & Overlap Detection

### A. Within-Dataset Duplicate Rows
- `indian-job-market-dataset-2025.xlsx [Sheet1]`: **247 exact duplicate rows** (plus 3 non-unique `jobId` records after row deduplication).
- `skills_exploded.csv` & `skills_for_powerbi.csv`: **768 exact duplicate rows** inside each file (must deduplicate before frequency/clustering analysis).
- `jobs.csv`: **1 exact duplicate row** (and 3 non-unique `jobId`s).
- `indian_tech_jobs_2026.csv`, `tech_jobs_cleaned.csv`, `india_jobs_cleaned.csv`, all 8 ESCO CSVs, and `india_cities.csv`: **0 exact duplicate rows**.

### B. Cross-Dataset Record Overlaps (Lineage & Cross-Scrape)
| Comparison | Overlap Metric | Measured Overlap | Interpretation |
|---|---|---|---|
| `jobs.csv` (97,682) vs `india_jobs_cleaned.csv` (97,105) | Shared `jobId` | **97,104** | Both derived from `indian-job-market-dataset-2025.xlsx` |
| `tech_jobs_cleaned.csv` (32,438) vs `india_jobs_cleaned.csv` | Shared `jobId` | **32,438 (100%)** | Tech-filtered subset of `india_jobs_cleaned.csv` |
| `tech_jobs_cleaned.csv` (32,438) vs `jobs.csv` | Shared `jobId` | **32,438 (100%)** | Tech-filtered subset of same 2025 Naukri scrape |
| `data_analytics_roles_cleaned.csv` (3,255) vs `indian_tech_jobs_2026.csv` (23,201) | Shared `job_id` | **3,255 (100%)** | Filtered subset of `indian_tech_jobs_2026.csv` |
| `Excel_Data_Analytics_Project.xlsx [Raw_data]` vs `indian_tech_jobs_2026.csv` | Schema & Row Count | **23,201 × 32 (100% mirror)** | Same Kaggle 23K dataset stored in Excel vs CSV |
| `india_jobs_cleaned.csv` (2025 Naukri) vs `indian_tech_jobs_2026.csv` (2026 Naukri) | Extracted Naukri URL `jobId` | **68 shared postings** | Minimal repost overlap (~0.3% of 21,056 parsed URL IDs) |
| `tech_jobs_cleaned.csv` (2025) vs `indian_tech_jobs_2026.csv` (2026) | `(title, company, normalized_city)` | **233 shared tuples** | Distinct scrapes; do **not** naively concatenate |
| `india_cities.csv` (4,242) vs `city-coords.json` (3,697) | Case-insensitive city match | **3,694 matched cities** | Clean joinable geographic reference |

---

## 6. Level 5 — Classification, Space Savings & Recommendations

| Category | Count / Details | Action Taken |
|---|---|---|
| **1. Exact duplicate files** | 30 redundant file copies across 14 hash groups (99,482 B) | Preserved in `sources/`; excluded from `data/` |
| **2. Exact duplicate repositories** | 2 duplicate repo copies (`jobspiq/version_2`, `version_3`) + 2 duplicate ZIPs in Downloads (36,054 B) | Preserved in `sources/repositories/jobspiq/`; only `version_1` copied to `data/raw/` |
| **3. Different versions of same repository** | 0 (all 3 Jobspiq copies are identical) | Documented |
| **4. Overlapping job records** | 97,104 within 2025 lineage; 3,255 & 23,201 within 2026 lineage; 68 `jobId`s across 2025 vs 2026 | Separated by source & lineage; use `tech_jobs_cleaned.csv` as primary canonical table |
| **5. Similar files requiring manual review** | `india_city_coords.csv` (malformed CSV line 122) vs `city-coords.json` (clean JSON); `skills_exploded.csv` (768 dups) vs `job_skills.csv` (28 controlled skills) | Flagged for manual verification; prefer `city-coords.json` and deduplicated `skills_exploded.csv` |
| **6. Non-duplicate datasets** | 39 unique dataset files organized under `data/` | Hash-verified 100% |

- **Potential Space Savings (if user later chooses to remove confirmed redundant copies):**
  - Removing `jobspiq/version_2` + `version_3` extracted copies: **98,674 bytes (96.36 KB)**.
  - Removing the 2 duplicate Jobspiq ZIPs from Downloads: **36,054 bytes (35.21 KB)**.
  - Removing redundant derived BI/subset CSVs if only raw + canonical working tables were kept (optional future cleanup, not recommended until pipeline is complete): ~128 MB (`india_jobs_cleaned.csv`, `jobs.csv`, `skills_for_powerbi.csv`, `tech_jobs_for_powerbi.csv`, `Excel_Data_Analytics_Project.xlsx`, `data_analytics_roles_cleaned.csv`).
