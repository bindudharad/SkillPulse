# SKILLPULSE – COMPLETE DATASET INVENTORY

**Audit Date:** 2026-12-14  
**Repository:** `c:\Projects\SkillPulse`  
**Machine-Readable Companion:** `SKILLPULSE_DATASET_INVENTORY.csv`  

## 1. High-Level Inventory Summary

- **Total Structured Data / Artifact Files Discovered:** **129**
- **Total Storage Size:** **824.27 MB** (864,310,125 bytes)
- **Archive Files (`.zip`, `.tar`, `.gz`, `.tgz`, `.bz2`) Found:** **0**

### Breakdown by Data Layer

| Layer | File Count | Total Size (MB) |
|---|---:|---:|
| `raw` | 70 | 334.26 |
| `derived` | 36 | 223.46 |
| `processed` | 8 | 103.55 |
| `interim` | 7 | 162.93 |
| `artifact_or_report` | 6 | 0.03 |
| `backup` | 1 | 0.02 |
| `other` | 1 | 0.02 |

### Breakdown by File Format

| Format | File Count | Total Size (MB) |
|---|---:|---:|
| `CSV` | 108 | 711.54 |
| `JSON` | 13 | 1.02 |
| `XLSX` | 5 | 111.69 |
| `PKL` | 2 | 0.01 |
| `JOBLIB` | 1 | 0.01 |

## 2. Dataset Content Coverage Matrix (Key Tabular Datasets)

| ID | Path | Rows | Title | Desc | Skills | Salary | Exp | Company | Geo | WorkMode | Date | ESCO |
|---|---|---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| DS-004 | `data/interim/duplicate_analysis/skill_duplicates.csv` | 1,847 | Yes | - | Yes | Yes | Yes | Yes | Yes | Yes | - | Yes |
| DS-005 | `data/interim/pii_redacted/india_jobs_cleaned_redacted.csv` | 97,105 | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | - |
| DS-006 | `data/interim/pii_redacted/indian_job_market_2025_redacted.xlsx` | 1,000 | Yes | Yes | Yes | Yes | Yes | Yes | Yes | - | Yes | - |
| DS-007 | `data/interim/pii_redacted/indian_tech_jobs_2026_redacted.csv` | 23,201 | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | - |
| DS-008 | `data/interim/pii_redacted/tech_jobs_cleaned_redacted.csv` | 32,438 | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | - |
| DS-009 | `data/processed/cleaned_jobs/jobs_cleaned.csv` | 32,438 | Yes | - | - | Yes | Yes | Yes | Yes | Yes | Yes | - |
| DS-010 | `data/processed/cleaned_jobs/data_jobs_analysis/data_analytics_roles_cleaned.csv` | 3,255 | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | - |
| DS-011 | `data/processed/cleaned_jobs/india_job_market_intelligence/companies.csv` | 18,328 | - | - | - | - | - | Yes | - | - | - | - |
| DS-012 | `data/processed/cleaned_jobs/india_job_market_intelligence/jobs.csv` | 97,682 | Yes | - | - | Yes | Yes | Yes | Yes | Yes | Yes | - |
| DS-013 | `data/processed/cleaned_jobs/india_tech_job_market_excel/Excel_Data_Analytics_Project.xlsx` | 23,201 | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | - |
| DS-014 | `data/processed/cleaned_jobs/india_tech_talent_intelligence/india_jobs_cleaned.csv` | 97,105 | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | - |
| DS-015 | `data/processed/cleaned_jobs/india_tech_talent_intelligence/tech_jobs_cleaned.csv` | 32,438 | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | - |
| DS-017 | `data/processed/extracted_skills/extracted_job_skills.csv` | 66,230 | - | - | Yes | - | - | - | - | - | - | Yes |
| DS-018 | `data/processed/extracted_skills/unmatched_skills.csv` | 17,943 | - | - | Yes | - | - | - | - | - | - | Yes |
| DS-020 | `data/processed/geographic_analysis/city_coordinates_clean.csv` | 3,793 | - | - | - | - | - | - | Yes | - | - | - |
| DS-021 | `data/processed/geographic_analysis/city_reference_clean.csv` | 3,793 | - | - | - | - | - | - | Yes | - | - | - |
| DS-022 | `data/processed/geographic_analysis/city_skill_demand.csv` | 56,067 | - | - | Yes | - | - | - | Yes | - | - | Yes |
| DS-023 | `data/processed/geographic_analysis/geocoded_jobs.csv` | 32,438 | - | - | - | - | - | - | Yes | - | - | - |
| DS-024 | `data/processed/geographic_analysis/state_skill_demand.csv` | 43,612 | - | - | Yes | - | - | - | Yes | - | - | Yes |
| DS-025 | `data/processed/geographic_analysis/unmatched_cities.csv` | 101 | - | - | - | - | - | - | Yes | - | - | - |
| DS-029 | `data/processed/job_skills/job_skill_relationships.csv` | 239,262 | Yes | - | Yes | Yes | Yes | - | Yes | Yes | - | Yes |
| DS-030 | `data/processed/job_skills/india_job_market_intelligence/job_skills.csv` | 30,650 | - | - | Yes | - | - | - | - | - | - | - |
| DS-031 | `data/processed/monthly_skill_demand/jobspiq_snapshots.csv` | 152 | - | - | Yes | - | - | - | - | - | Yes | - |
| DS-032 | `data/processed/normalized_skills/skill_job_relationships_deduplicated.csv` | 239,262 | Yes | - | Yes | Yes | Yes | Yes | Yes | Yes | - | Yes |
| DS-034 | `data/processed/normalized_skills/skills_normalized.csv` | 18,468 | - | - | Yes | Yes | Yes | - | - | - | - | Yes |
| DS-036 | `data/processed/normalized_skills/india_tech_talent_intelligence/skills_exploded.csv` | 241,109 | Yes | - | Yes | Yes | Yes | Yes | Yes | Yes | - | - |
| DS-037 | `data/processed/normalized_skills/india_tech_talent_intelligence/skills_for_powerbi.csv` | 241,109 | Yes | - | Yes | Yes | - | - | - | - | - | - |
| DS-038 | `data/processed/role_analysis/role_skill_demand.csv` | 35,197 | Yes | - | Yes | - | - | - | - | - | - | Yes |
| DS-039 | `data/processed/role_analysis/role_skill_matrix.csv` | 487 | Yes | - | Yes | - | - | - | - | - | - | - |
| DS-042 | `data/processed/salary_analysis/city_salary_summary.csv` | 304 | - | - | - | Yes | - | - | Yes | - | - | - |
| DS-045 | `data/processed/salary_analysis/skill_salary_summary.csv` | 9,575 | - | - | Yes | Yes | Yes | - | - | - | - | Yes |
| DS-046 | `data/processed/skill_clusters/skill_cluster_assignments.csv` | 1,350 | Yes | - | Yes | Yes | Yes | - | Yes | Yes | - | Yes |
| DS-048 | `data/processed/skill_features/skill_clustering_features.csv` | 1,350 | Yes | - | Yes | Yes | Yes | - | Yes | Yes | - | Yes |
| DS-049 | `data/processed/skill_features/skill_clusters.csv` | 1,350 | Yes | - | Yes | Yes | Yes | - | Yes | Yes | - | Yes |
| DS-050 | `data/processed/skill_features/skill_cooccurrence.csv` | 500 | - | - | Yes | - | - | - | - | - | - | - |
| DS-051 | `data/processed/skill_features/skill_features.csv` | 18,468 | Yes | - | Yes | Yes | Yes | - | Yes | Yes | - | Yes |

## 3. Complete Repository Dataset Inventory (All 129 Files)

> **Note on `DS-006` (`indian_job_market_2025_redacted.xlsx`):** Streaming `openpyxl` reported `ws.max_row=None` on this 29.71 MB file, so `rows=1000` reflects the profiled sample size; it is the PII-redacted counterpart of `DS-059`/`DS-083` (`97,929` rows). All other row counts are exact.

| Dataset ID | Filename | Full Path | Layer | Format | Size (MB) | Rows | Cols | Missing Cells | Dup Rows | Date Range | Source | License | Status |
|---|---|---|---|---|---:|---:|---:|---:|---:|---|---|---|---|
| DS-001 | `DATASET_INVENTORY.csv` | `backups/pre_fixes_2026-11-30/docs/DATASET_INVENTORY.csv` | `backup` | CSV | 0.0226 | 39 | 23 | 65 | 0 | has_date: 5 unique (e.g. Relative only, Single snapshot, Sna | Internal / Unattributed | Internal / Unknown | OK |
| DS-002 | `nlp_manual_eval_template_200.csv` | `data/interim/nlp_manual_eval_template_200.csv` | `interim` | CSV | 0.0002 | 0 | 11 | 0 | 0 | None | Internal / Unattributed | Internal / Unknown | OK |
| DS-003 | `duplicate_summary.csv` | `data/interim/duplicate_analysis/duplicate_summary.csv` | `interim` | CSV | 0.0003 | 1 | 13 | 0 | 0 | None | Internal / Unattributed | Internal / Unknown | OK |
| DS-004 | `skill_duplicates.csv` | `data/interim/duplicate_analysis/skill_duplicates.csv` | `interim` | CSV | 0.3546 | 1,847 | 17 | 0 | 6 | None | Internal / Unattributed | Internal / Unknown | OK |
| DS-005 | `india_jobs_cleaned_redacted.csv` | `data/interim/pii_redacted/india_jobs_cleaned_redacted.csv` | `interim` | CSV | 83.4937 | 97,105 | 22 | 71,541 | 0 | jobUploaded: 15 unique (e.g. 6 Days Ago, Few Hours Ago, Just | Internal / Unattributed | Internal / Unknown | OK |
| DS-006 | `indian_job_market_2025_redacted.xlsx` | `data/interim/pii_redacted/indian_job_market_2025_redacted.xlsx` | `interim` | XLSX | 29.7092 | 1,000 | 17 | 816 | 2 | jobUploaded: 15 unique (e.g. 6 Days Ago, Few Hours Ago, Just | SRC-01 (Kaggle Naukri 2025-26) | Licence not found – verification required. | OK |
| DS-007 | `indian_tech_jobs_2026_redacted.csv` | `data/interim/pii_redacted/indian_tech_jobs_2026_redacted.csv` | `interim` | CSV | 13.3797 | 23,201 | 32 | 53 | 0 | posted_date_raw: 47 unique (e.g. 3+ weeks ago, Not Available | SRC-02 / SRC-04 (Kaggle India Tech 2026) | Licence not found – verification required. | OK |
| DS-008 | `tech_jobs_cleaned_redacted.csv` | `data/interim/pii_redacted/tech_jobs_cleaned_redacted.csv` | `interim` | CSV | 35.9920 | 32,438 | 28 | 9 | 0 | jobUploaded: 13 unique (e.g. 6 Days Ago, 4 Days Ago, 1 Day A | Internal / Unattributed | Internal / Unknown | OK |
| DS-009 | `jobs_cleaned.csv` | `data/processed/cleaned_jobs/jobs_cleaned.csv` | `processed` | CSV | 7.4937 | 32,438 | 24 | 56,915 | 0 | posted_relative: 13 unique (e.g. 6 Days Ago, 4 Days Ago, 1 D | SRC-06 (india-tech-talent-intelligence-2026) | MIT (repo code); underlying Kaggle dataset unverified | OK |
| DS-010 | `data_analytics_roles_cleaned.csv` | `data/processed/cleaned_jobs/data_jobs_analysis/data_analytics_roles_cleaned.csv` | `derived` | CSV | 1.8507 | 3,255 | 32 | 21 | 0 | posted_date_raw: 22 unique (e.g. 3+ weeks ago, Not Available | SRC-03 (Data-Jobs-Analysis-India) | Licence not found – verification required. | OK |
| DS-011 | `companies.csv` | `data/processed/cleaned_jobs/india_job_market_intelligence/companies.csv` | `derived` | CSV | 0.7550 | 18,328 | 4 | 15,034 | 0 | None | SRC-05 (India-Job-Market-Intelligence) | Licence not found – verification required. | OK |
| DS-012 | `jobs.csv` | `data/processed/cleaned_jobs/india_job_market_intelligence/jobs.csv` | `derived` | CSV | 20.3525 | 97,682 | 20 | 197,050 | 1 | posting_date: 2025-10-05 to 2025-10-15 | SRC-05 (India-Job-Market-Intelligence) | Licence not found – verification required. | OK |
| DS-013 | `Excel_Data_Analytics_Project.xlsx` | `data/processed/cleaned_jobs/india_tech_job_market_excel/Excel_Data_Analytics_Project.xlsx` | `derived` | XLSX | 10.7490 | 23,201 | 32 | 0 | 0 | posted_date_raw: 14 unique (e.g. 3+ weeks ago, Not Available | SRC-02 / SRC-04 (Kaggle India Tech 2026) | Licence not found – verification required. | OK |
| DS-014 | `india_jobs_cleaned.csv` | `data/processed/cleaned_jobs/india_tech_talent_intelligence/india_jobs_cleaned.csv` | `derived` | CSV | 83.3961 | 97,105 | 22 | 71,541 | 0 | jobUploaded: 15 unique (e.g. 6 Days Ago, Few Hours Ago, Just | SRC-06 (india-tech-talent-intelligence-2026) | MIT (repo code); underlying Kaggle dataset unverified | OK |
| DS-015 | `tech_jobs_cleaned.csv` | `data/processed/cleaned_jobs/india_tech_talent_intelligence/tech_jobs_cleaned.csv` | `derived` | CSV | 35.9631 | 32,438 | 28 | 9 | 0 | jobUploaded: 13 unique (e.g. 6 Days Ago, 4 Days Ago, 1 Day A | SRC-06 (india-tech-talent-intelligence-2026) | MIT (repo code); underlying Kaggle dataset unverified | OK |
| DS-016 | `tech_jobs_for_powerbi.csv` | `data/processed/cleaned_jobs/india_tech_talent_intelligence/tech_jobs_for_powerbi.csv` | `derived` | CSV | 4.9735 | - | - | - | - | None | SRC-06 (india-tech-talent-intelligence-2026) | MIT (repo code); underlying Kaggle dataset unverified | ERROR: ParserError: Error tokenizing data. C error: Expected 1 fields in line 6, saw 3
 |
| DS-017 | `extracted_job_skills.csv` | `data/processed/extracted_skills/extracted_job_skills.csv` | `processed` | CSV | 4.0075 | 66,230 | 5 | 0 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-018 | `unmatched_skills.csv` | `data/processed/extracted_skills/unmatched_skills.csv` | `processed` | CSV | 1.0708 | 17,943 | 5 | 0 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-019 | `ambiguous_cities.csv` | `data/processed/geographic_analysis/ambiguous_cities.csv` | `derived` | CSV | 0.0010 | 20 | 4 | 0 | 0 | candidate_states: 17 unique (e.g. Bihar; Maharashtra, Rajast | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-020 | `city_coordinates_clean.csv` | `data/processed/geographic_analysis/city_coordinates_clean.csv` | `derived` | CSV | 0.2095 | 3,793 | 6 | 0 | 0 | None | SRC-10 (india-edu-cities-data) | MIT License | OK |
| DS-021 | `city_reference_clean.csv` | `data/processed/geographic_analysis/city_reference_clean.csv` | `derived` | CSV | 0.2095 | 3,793 | 6 | 0 | 0 | None | SRC-10 (india-edu-cities-data) | MIT License | OK |
| DS-022 | `city_skill_demand.csv` | `data/processed/geographic_analysis/city_skill_demand.csv` | `derived` | CSV | 4.6711 | 56,067 | 9 | 0 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-023 | `geocoded_jobs.csv` | `data/processed/geographic_analysis/geocoded_jobs.csv` | `processed` | CSV | 2.1733 | 32,438 | 7 | 4,791 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-024 | `state_skill_demand.csv` | `data/processed/geographic_analysis/state_skill_demand.csv` | `derived` | CSV | 2.4361 | 43,612 | 6 | 0 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-025 | `unmatched_cities.csv` | `data/processed/geographic_analysis/unmatched_cities.csv` | `derived` | CSV | 0.0025 | 101 | 3 | 0 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-026 | `fresher_friendly_by_city.csv` | `data/processed/geographic_analysis/data_jobs_analysis/fresher_friendly_by_city.csv` | `derived` | CSV | 0.0003 | 19 | 2 | 0 | 0 | None | SRC-03 (Data-Jobs-Analysis-India) | Licence not found – verification required. | OK |
| DS-027 | `jobs_by_city.csv` | `data/processed/geographic_analysis/data_jobs_analysis/jobs_by_city.csv` | `derived` | CSV | 0.0008 | 45 | 2 | 0 | 0 | None | SRC-03 (Data-Jobs-Analysis-India) | Licence not found – verification required. | OK |
| DS-028 | `city_foi_scores.csv` | `data/processed/geographic_analysis/india_tech_talent_intelligence/city_foi_scores.csv` | `derived` | CSV | 0.0033 | 20 | 12 | 0 | 0 | None | SRC-06 (india-tech-talent-intelligence-2026) | MIT (repo code); underlying Kaggle dataset unverified | OK |
| DS-029 | `job_skill_relationships.csv` | `data/processed/job_skills/job_skill_relationships.csv` | `processed` | CSV | 43.5679 | 239,262 | 19 | 227,656 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-030 | `job_skills.csv` | `data/processed/job_skills/india_job_market_intelligence/job_skills.csv` | `derived` | CSV | 0.7222 | 30,650 | 2 | 0 | 0 | None | SRC-05 (India-Job-Market-Intelligence) | Licence not found – verification required. | OK |
| DS-031 | `jobspiq_snapshots.csv` | `data/processed/monthly_skill_demand/jobspiq_snapshots.csv` | `processed` | CSV | 0.0358 | 152 | 12 | 0 | 0 | as_of: 2026-10-18 to 2026-11-01 | SRC-07 (Jobspiq Open Data) | CC BY 4.0 | OK |
| DS-032 | `skill_job_relationships_deduplicated.csv` | `data/processed/normalized_skills/skill_job_relationships_deduplicated.csv` | `processed` | CSV | 43.6617 | 239,262 | 16 | 0 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-033 | `skill_taxonomy_mapping.csv` | `data/processed/normalized_skills/skill_taxonomy_mapping.csv` | `derived` | CSV | 0.0072 | 87 | 6 | 56 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-034 | `skills_normalized.csv` | `data/processed/normalized_skills/skills_normalized.csv` | `processed` | CSV | 1.5386 | 18,468 | 9 | 8,893 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-035 | `top_skills.csv` | `data/processed/normalized_skills/data_jobs_analysis/top_skills.csv` | `derived` | CSV | 0.0003 | 15 | 2 | 0 | 0 | None | SRC-03 (Data-Jobs-Analysis-India) | Licence not found – verification required. | OK |
| DS-036 | `skills_exploded.csv` | `data/processed/normalized_skills/india_tech_talent_intelligence/skills_exploded.csv` | `derived` | CSV | 41.5545 | 241,109 | 15 | 0 | 768 | None | SRC-06 (india-tech-talent-intelligence-2026) | MIT (repo code); underlying Kaggle dataset unverified | OK |
| DS-037 | `skills_for_powerbi.csv` | `data/processed/normalized_skills/india_tech_talent_intelligence/skills_for_powerbi.csv` | `derived` | CSV | 10.8978 | 241,109 | 1 | 0 | 768 | None | SRC-06 (india-tech-talent-intelligence-2026) | MIT (repo code); underlying Kaggle dataset unverified | OK |
| DS-038 | `role_skill_demand.csv` | `data/processed/role_analysis/role_skill_demand.csv` | `derived` | CSV | 2.2463 | 35,197 | 6 | 0 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-039 | `role_skill_matrix.csv` | `data/processed/role_analysis/role_skill_matrix.csv` | `derived` | CSV | 0.0210 | 487 | 5 | 0 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-040 | `jobs_by_experience.csv` | `data/processed/role_analysis/data_jobs_analysis/jobs_by_experience.csv` | `derived` | CSV | 0.0001 | 5 | 2 | 0 | 0 | None | SRC-03 (Data-Jobs-Analysis-India) | Licence not found – verification required. | OK |
| DS-041 | `role_category_distribution.csv` | `data/processed/role_analysis/data_jobs_analysis/role_category_distribution.csv` | `derived` | CSV | 0.0001 | 6 | 2 | 0 | 0 | None | SRC-03 (Data-Jobs-Analysis-India) | Licence not found – verification required. | OK |
| DS-042 | `city_salary_summary.csv` | `data/processed/salary_analysis/city_salary_summary.csv` | `derived` | CSV | 0.0103 | 304 | 8 | 272 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-043 | `experience_salary_summary.csv` | `data/processed/salary_analysis/experience_salary_summary.csv` | `derived` | CSV | 0.0004 | 5 | 8 | 0 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-044 | `role_salary_summary.csv` | `data/processed/salary_analysis/role_salary_summary.csv` | `derived` | CSV | 0.0011 | 19 | 8 | 4 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-045 | `skill_salary_summary.csv` | `data/processed/salary_analysis/skill_salary_summary.csv` | `derived` | CSV | 0.5697 | 9,575 | 8 | 0 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-046 | `skill_cluster_assignments.csv` | `data/processed/skill_clusters/skill_cluster_assignments.csv` | `derived` | CSV | 0.2235 | 1,350 | 20 | 431 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-047 | `skill_cluster_profiles.csv` | `data/processed/skill_clusters/skill_cluster_profiles.csv` | `derived` | CSV | 0.0013 | 5 | 15 | 0 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-048 | `skill_clustering_features.csv` | `data/processed/skill_features/skill_clustering_features.csv` | `derived` | CSV | 0.1917 | 1,350 | 17 | 431 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-049 | `skill_clusters.csv` | `data/processed/skill_features/skill_clusters.csv` | `derived` | CSV | 0.2043 | 1,350 | 18 | 431 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-050 | `skill_cooccurrence.csv` | `data/processed/skill_features/skill_cooccurrence.csv` | `derived` | CSV | 0.0186 | 500 | 4 | 0 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-051 | `skill_features.csv` | `data/processed/skill_features/skill_features.csv` | `derived` | CSV | 1.2169 | 18,468 | 11 | 8,893 | 0 | None | SkillPulse Pipeline (derived from SRC-06/10/12) | Derived internal | OK |
| DS-052 | `project_summary.json` | `data/processed/skill_features/india_tech_talent_intelligence/project_summary.json` | `derived` | JSON | 0.0003 | 9 | 1 | - | - | None | SRC-06 (india-tech-talent-intelligence-2026) | MIT (repo code); underlying Kaggle dataset unverified | OK |
| DS-053 | `cities.json` | `data/raw/geographic/india_cities/cities.json` | `raw` | JSON | 0.0466 | 36 | 1 | - | - | None | Internal / Unattributed | Internal / Unknown | OK |
| DS-054 | `city-coords.json` | `data/raw/geographic/india_cities/city-coords.json` | `raw` | JSON | 0.2318 | 3,697 | 1 | - | - | None | Internal / Unattributed | Internal / Unknown | OK |
| DS-055 | `india_cities.csv` | `data/raw/geographic/india_cities/india_cities.csv` | `raw` | CSV | 0.0875 | 4,242 | 2 | 0 | 0 | None | Internal / Unattributed | Internal / Unknown | OK |
| DS-056 | `india_city_coords.csv` | `data/raw/geographic/india_cities/india_city_coords.csv` | `raw` | CSV | 0.1084 | - | - | - | - | None | Internal / Unattributed | Internal / Unknown | ERROR: ParserError: Error tokenizing data. C error: Expected 3 fields in line 122, saw 4
 |
| DS-057 | `skills-demand-india.csv` | `data/raw/historical_demand/jobspiq/2026-10-18/skills-demand-india.csv` | `raw` | CSV | 0.0086 | 76 | 8 | 0 | 0 | as_of: 2026-10-18 to 2026-10-18 | SRC-07 (Jobspiq Open Data) | CC BY 4.0 | OK |
| DS-058 | `skills-demand-india.csv` | `data/raw/historical_demand/jobspiq/2026-11-01/skills-demand-india.csv` | `raw` | CSV | 0.0086 | 76 | 8 | 0 | 0 | as_of: 2026-11-01 to 2026-11-01 | SRC-07 (Jobspiq Open Data) | CC BY 4.0 | OK |
| DS-059 | `indian-job-market-dataset-2025.xlsx` | `data/raw/job_postings/india_job_market/indian-job-market-dataset-2025.xlsx` | `raw` | XLSX | 30.2404 | 97,929 | 17 | 816 | 2 | jobUploaded: 15 unique (e.g. 6 Days Ago, Few Hours Ago, Just | Internal / Unattributed | Internal / Unknown | OK |
| DS-060 | `indian_tech_jobs_2026.csv` | `data/raw/job_postings/india_tech_job_market/indian_tech_jobs_2026.csv` | `raw` | CSV | 13.3579 | 23,201 | 32 | 53 | 0 | posted_date_raw: 47 unique (e.g. 3+ weeks ago, Not Available | SRC-02 / SRC-04 (Kaggle India Tech 2026) | Licence not found – verification required. | OK |
| DS-061 | `colleges.json` | `data/raw/other/india_education/colleges.json` | `raw` | JSON | 0.2030 | 1,203 | 8 | 1,466 | 0 | None | Internal / Unattributed | Internal / Unknown | OK |
| DS-062 | `india_colleges.csv` | `data/raw/other/india_education/india_colleges.csv` | `raw` | CSV | 0.0906 | 1,203 | 8 | 1,466 | 0 | None | Internal / Unattributed | Internal / Unknown | OK |
| DS-063 | `india_schools.csv` | `data/raw/other/india_education/india_schools.csv` | `raw` | CSV | 0.0136 | 247 | 5 | 0 | 0 | None | Internal / Unattributed | Internal / Unknown | OK |
| DS-064 | `schools.json` | `data/raw/other/india_education/schools.json` | `raw` | JSON | 0.0246 | 247 | 5 | 0 | 0 | None | Internal / Unattributed | Internal / Unknown | OK |
| DS-065 | `tech-salaries-stated-india.csv` | `data/raw/salary/jobspiq/2026-10-18/tech-salaries-stated-india.csv` | `raw` | CSV | 0.0025 | 25 | 9 | 0 | 0 | as_of: 2026-10-18 to 2026-10-18 | SRC-07 (Jobspiq Open Data) | CC BY 4.0 | OK |
| DS-066 | `tech-salaries-stated-india.csv` | `data/raw/salary/jobspiq/2026-11-01/tech-salaries-stated-india.csv` | `raw` | CSV | 0.0026 | 26 | 9 | 0 | 0 | as_of: 2026-11-01 to 2026-11-01 | SRC-07 (Jobspiq Open Data) | CC BY 4.0 | OK |
| DS-067 | `ISCOGroups.csv` | `data/raw/skill_taxonomy/esco/ISCOGroups.csv` | `raw` | CSV | 0.8798 | 619 | 7 | 619 | 0 | None | SRC-12 (Tabiya ESCO v1.1.1) | Licence not found – verification required. | OK |
| DS-068 | `occupation_skill_relations.csv` | `data/raw/skill_taxonomy/esco/occupation_skill_relations.csv` | `raw` | CSV | 5.1813 | 123,788 | 4 | 0 | 0 | None | SRC-12 (Tabiya ESCO v1.1.1) | Licence not found – verification required. | OK |
| DS-069 | `occupations.csv` | `data/raw/skill_taxonomy/esco/occupations.csv` | `raw` | CSV | 2.4783 | 3,007 | 13 | 5,703 | 0 | None | SRC-12 (Tabiya ESCO v1.1.1) | Licence not found – verification required. | OK |
| DS-070 | `occupations_hierarchy.csv` | `data/raw/skill_taxonomy/esco/occupations_hierarchy.csv` | `raw` | CSV | 0.1521 | 3,616 | 4 | 0 | 0 | None | SRC-12 (Tabiya ESCO v1.1.1) | Licence not found – verification required. | OK |
| DS-071 | `skillGroups.csv` | `data/raw/skill_taxonomy/esco/skillGroups.csv` | `raw` | CSV | 0.2490 | 640 | 8 | 1,197 | 0 | None | SRC-12 (Tabiya ESCO v1.1.1) | Licence not found – verification required. | OK |
| DS-072 | `skill_skill_relations.csv` | `data/raw/skill_taxonomy/esco/skill_skill_relations.csv` | `raw` | CSV | 0.1562 | 5,898 | 3 | 0 | 0 | None | SRC-12 (Tabiya ESCO v1.1.1) | Licence not found – verification required. | OK |
| DS-073 | `skills.csv` | `data/raw/skill_taxonomy/esco/skills.csv` | `raw` | CSV | 7.3081 | 13,896 | 10 | 27,766 | 0 | None | SRC-12 (Tabiya ESCO v1.1.1) | Licence not found – verification required. | OK |
| DS-074 | `skills_hierarchy.csv` | `data/raw/skill_taxonomy/esco/skills_hierarchy.csv` | `raw` | CSV | 0.6633 | 20,649 | 4 | 0 | 0 | None | SRC-12 (Tabiya ESCO v1.1.1) | Licence not found – verification required. | OK |
| DS-075 | `DATASET_INVENTORY.csv` | `docs/DATASET_INVENTORY.csv` | `other` | CSV | 0.0226 | 39 | 23 | 65 | 0 | has_date: 5 unique (e.g. Relative only, Single snapshot, Sna | Internal / Unattributed | Internal / Unknown | OK |
| DS-076 | `skill_demand_kmeans.joblib` | `models/saved_models/skill_demand_kmeans.joblib` | `artifact_or_report` | JOBLIB | 0.0076 | - | - | - | - | None | Internal / Unattributed | Internal / Unknown | BINARY_ARTIFACT |
| DS-077 | `skill_demand_model_metadata.json` | `models/saved_models/skill_demand_model_metadata.json` | `artifact_or_report` | JSON | 0.0013 | 11 | 1 | - | - | None | Internal / Unattributed | Internal / Unknown | OK |
| DS-078 | `evaluation_metrics.json` | `models/saved_models/kmeans/evaluation_metrics.json` | `artifact_or_report` | JSON | 0.0029 | 8 | 1 | - | - | None | Internal / Unattributed | Internal / Unknown | OK |
| DS-079 | `kmeans_model.pkl` | `models/saved_models/kmeans/kmeans_model.pkl` | `artifact_or_report` | PKL | 0.0061 | - | - | - | - | None | Internal / Unattributed | Internal / Unknown | BINARY_ARTIFACT |
| DS-080 | `scaler.pkl` | `models/saved_models/kmeans/scaler.pkl` | `artifact_or_report` | PKL | 0.0013 | - | - | - | - | None | Internal / Unattributed | Internal / Unknown | BINARY_ARTIFACT |
| DS-081 | `kmeans_evaluation.json` | `reports/ml/kmeans_evaluation.json` | `artifact_or_report` | JSON | 0.0082 | 10 | 1 | - | - | None | Internal / Unattributed | Internal / Unknown | OK |
| DS-082 | `source_manifest.csv` | `sources/source_manifest.csv` | `raw` | CSV | 0.0040 | 12 | 11 | 0 | 0 | None | Internal / Unattributed | Internal / Unknown | OK |
| DS-083 | `indian-job-market-dataset-2025.xlsx` | `sources/archives/archive/indian-job-market-dataset-2025.xlsx` | `raw` | XLSX | 30.2404 | 97,929 | 17 | 816 | 2 | jobUploaded: 15 unique (e.g. 6 Days Ago, Few Hours Ago, Just | SRC-01 (sources/archives/archive) | Licence not found – verification required. | OK |
| DS-084 | `indian_tech_jobs_2026.csv` | `sources/archives/archive_1/indian_tech_jobs_2026.csv` | `raw` | CSV | 13.3579 | 23,201 | 32 | 53 | 0 | posted_date_raw: 47 unique (e.g. 3+ weeks ago, Not Available | SRC-01 (sources/archives/archive) | Licence not found – verification required. | OK |
| DS-085 | `data_analytics_roles_cleaned.csv` | `sources/repositories/Data-Jobs-Analysis-India/Data-Jobs-Analysis-India-main/data_analytics_roles_cleaned.csv` | `raw` | CSV | 1.8507 | 3,255 | 32 | 21 | 0 | posted_date_raw: 22 unique (e.g. 3+ weeks ago, Not Available | SRC-03 (sources/repositories/Data-Jobs-Analysis-India) | Licence not found – verification required. | OK |
| DS-086 | `fresher_friendly_by_city.csv` | `sources/repositories/Data-Jobs-Analysis-India/Data-Jobs-Analysis-India-main/fresher_friendly_by_city.csv` | `raw` | CSV | 0.0003 | 19 | 2 | 0 | 0 | None | SRC-03 (sources/repositories/Data-Jobs-Analysis-India) | Licence not found – verification required. | OK |
| DS-087 | `jobs_by_city.csv` | `sources/repositories/Data-Jobs-Analysis-India/Data-Jobs-Analysis-India-main/jobs_by_city.csv` | `raw` | CSV | 0.0008 | 45 | 2 | 0 | 0 | None | SRC-03 (sources/repositories/Data-Jobs-Analysis-India) | Licence not found – verification required. | OK |
| DS-088 | `jobs_by_experience.csv` | `sources/repositories/Data-Jobs-Analysis-India/Data-Jobs-Analysis-India-main/jobs_by_experience.csv` | `raw` | CSV | 0.0001 | 5 | 2 | 0 | 0 | None | SRC-03 (sources/repositories/Data-Jobs-Analysis-India) | Licence not found – verification required. | OK |
| DS-089 | `role_category_distribution.csv` | `sources/repositories/Data-Jobs-Analysis-India/Data-Jobs-Analysis-India-main/role_category_distribution.csv` | `raw` | CSV | 0.0001 | 6 | 2 | 0 | 0 | None | SRC-03 (sources/repositories/Data-Jobs-Analysis-India) | Licence not found – verification required. | OK |
| DS-090 | `top_skills.csv` | `sources/repositories/Data-Jobs-Analysis-India/Data-Jobs-Analysis-India-main/top_skills.csv` | `raw` | CSV | 0.0003 | 15 | 2 | 0 | 0 | None | SRC-03 (sources/repositories/Data-Jobs-Analysis-India) | Licence not found – verification required. | OK |
| DS-091 | `companies.csv` | `sources/repositories/India-Job-Market-Intelligence/India-Job-Market-Intelligence-main/data/processed/companies.csv` | `raw` | CSV | 0.7550 | 18,328 | 4 | 15,034 | 0 | None | SRC-05 (sources/repositories/India-Job-Market-Intelligence) | Licence not found – verification required. | OK |
| DS-092 | `job_skills.csv` | `sources/repositories/India-Job-Market-Intelligence/India-Job-Market-Intelligence-main/data/processed/job_skills.csv` | `raw` | CSV | 0.7222 | 30,650 | 2 | 0 | 0 | None | SRC-05 (sources/repositories/India-Job-Market-Intelligence) | Licence not found – verification required. | OK |
| DS-093 | `jobs.csv` | `sources/repositories/India-Job-Market-Intelligence/India-Job-Market-Intelligence-main/data/processed/jobs.csv` | `raw` | CSV | 20.3525 | 97,682 | 20 | 197,050 | 1 | posting_date: 2025-10-05 to 2025-10-15 | SRC-05 (sources/repositories/India-Job-Market-Intelligence) | Licence not found – verification required. | OK |
| DS-094 | `Excel_Data_Analytics_Project.xlsx` | `sources/repositories/India_Tech_Job_Market_2026/India_Tech_Job_Market_2026-main/Excel_Data_Analytics_Project.xlsx` | `raw` | XLSX | 10.7490 | 23,201 | 32 | 0 | 0 | posted_date_raw: 14 unique (e.g. 3+ weeks ago, Not Available | SRC-04 (sources/repositories/India_Tech_Job_Market_2026) | Licence not found – verification required. | OK |
| DS-095 | `india_cities.csv` | `sources/repositories/india-edu-cities-data/india-edu-cities-data-main/india_cities.csv` | `raw` | CSV | 0.0875 | 4,242 | 2 | 0 | 0 | None | SRC-10 (sources/repositories/india-edu-cities-data) | MIT License | OK |
| DS-096 | `india_city_coords.csv` | `sources/repositories/india-edu-cities-data/india-edu-cities-data-main/india_city_coords.csv` | `raw` | CSV | 0.1084 | - | - | - | - | None | SRC-10 (sources/repositories/india-edu-cities-data) | MIT License | ERROR: ParserError: Error tokenizing data. C error: Expected 3 fields in line 122, saw 4
 |
| DS-097 | `india_colleges.csv` | `sources/repositories/india-edu-cities-data/india-edu-cities-data-main/india_colleges.csv` | `raw` | CSV | 0.0906 | 1,203 | 8 | 1,466 | 0 | None | SRC-10 (sources/repositories/india-edu-cities-data) | MIT License | OK |
| DS-098 | `india_schools.csv` | `sources/repositories/india-edu-cities-data/india-edu-cities-data-main/india_schools.csv` | `raw` | CSV | 0.0136 | 247 | 5 | 0 | 0 | None | SRC-10 (sources/repositories/india-edu-cities-data) | MIT License | OK |
| DS-099 | `cities.json` | `sources/repositories/india-edu-cities-data/india-edu-cities-data-main/src/cities.json` | `raw` | JSON | 0.0466 | 36 | 1 | - | - | None | SRC-10 (sources/repositories/india-edu-cities-data) | MIT License | OK |
| DS-100 | `city-coords.json` | `sources/repositories/india-edu-cities-data/india-edu-cities-data-main/src/city-coords.json` | `raw` | JSON | 0.2318 | 3,697 | 1 | - | - | None | SRC-10 (sources/repositories/india-edu-cities-data) | MIT License | OK |
| DS-101 | `colleges.json` | `sources/repositories/india-edu-cities-data/india-edu-cities-data-main/src/colleges.json` | `raw` | JSON | 0.2030 | 1,203 | 8 | 1,466 | 0 | None | SRC-10 (sources/repositories/india-edu-cities-data) | MIT License | OK |
| DS-102 | `schools.json` | `sources/repositories/india-edu-cities-data/india-edu-cities-data-main/src/schools.json` | `raw` | JSON | 0.0246 | 247 | 5 | 0 | 0 | None | SRC-10 (sources/repositories/india-edu-cities-data) | MIT License | OK |
| DS-103 | `india_jobs_cleaned.csv` | `sources/repositories/india-tech-talent-intelligence-2026/india-tech-talent-intelligence-2026-main/data/processed/india_jobs_cleaned.csv` | `raw` | CSV | 83.3961 | 97,105 | 22 | 71,541 | 0 | jobUploaded: 15 unique (e.g. 6 Days Ago, Few Hours Ago, Just | SRC-06 (sources/repositories/india-tech-talent-intelligence-2026) | MIT License (repo code); underlying Kaggle dataset: Licence not found – verification required. | OK |
| DS-104 | `project_summary.json` | `sources/repositories/india-tech-talent-intelligence-2026/india-tech-talent-intelligence-2026-main/data/processed/project_summary.json` | `raw` | JSON | 0.0003 | 9 | 1 | - | - | None | SRC-06 (sources/repositories/india-tech-talent-intelligence-2026) | MIT License (repo code); underlying Kaggle dataset: Licence not found – verification required. | OK |
| DS-105 | `skills_exploded.csv` | `sources/repositories/india-tech-talent-intelligence-2026/india-tech-talent-intelligence-2026-main/data/processed/skills_exploded.csv` | `raw` | CSV | 41.5545 | 241,109 | 15 | 0 | 768 | None | SRC-06 (sources/repositories/india-tech-talent-intelligence-2026) | MIT License (repo code); underlying Kaggle dataset: Licence not found – verification required. | OK |
| DS-106 | `skills_for_powerbi.csv` | `sources/repositories/india-tech-talent-intelligence-2026/india-tech-talent-intelligence-2026-main/data/processed/skills_for_powerbi.csv` | `raw` | CSV | 10.8978 | 241,109 | 1 | 0 | 768 | None | SRC-06 (sources/repositories/india-tech-talent-intelligence-2026) | MIT License (repo code); underlying Kaggle dataset: Licence not found – verification required. | OK |
| DS-107 | `tech_jobs_cleaned.csv` | `sources/repositories/india-tech-talent-intelligence-2026/india-tech-talent-intelligence-2026-main/data/processed/tech_jobs_cleaned.csv` | `raw` | CSV | 35.9631 | 32,438 | 28 | 9 | 0 | jobUploaded: 13 unique (e.g. 6 Days Ago, 4 Days Ago, 1 Day A | SRC-06 (sources/repositories/india-tech-talent-intelligence-2026) | MIT License (repo code); underlying Kaggle dataset: Licence not found – verification required. | OK |
| DS-108 | `tech_jobs_for_powerbi.csv` | `sources/repositories/india-tech-talent-intelligence-2026/india-tech-talent-intelligence-2026-main/data/processed/tech_jobs_for_powerbi.csv` | `raw` | CSV | 4.9735 | - | - | - | - | None | SRC-06 (sources/repositories/india-tech-talent-intelligence-2026) | MIT License (repo code); underlying Kaggle dataset: Licence not found – verification required. | ERROR: ParserError: Error tokenizing data. C error: Expected 1 fields in line 6, saw 3
 |
| DS-109 | `city_foi_scores.csv` | `sources/repositories/india-tech-talent-intelligence-2026/india-tech-talent-intelligence-2026-main/outputs/tables/city_foi_scores.csv` | `raw` | CSV | 0.0033 | 20 | 12 | 0 | 0 | None | SRC-06 (sources/repositories/india-tech-talent-intelligence-2026) | MIT License (repo code); underlying Kaggle dataset: Licence not found – verification required. | OK |
| DS-110 | `skills-demand-india.csv` | `sources/repositories/jobspiq/version_1/jobspiq-public-main/data/2026-10-18/skills-demand-india.csv` | `raw` | CSV | 0.0086 | 76 | 8 | 0 | 0 | as_of: 2026-10-18 to 2026-10-18 | SRC-07 (sources/repositories/jobspiq/version_1) | CC BY 4.0 | OK |
| DS-111 | `tech-salaries-stated-india.csv` | `sources/repositories/jobspiq/version_1/jobspiq-public-main/data/2026-10-18/tech-salaries-stated-india.csv` | `raw` | CSV | 0.0025 | 25 | 9 | 0 | 0 | as_of: 2026-10-18 to 2026-10-18 | SRC-07 (sources/repositories/jobspiq/version_1) | CC BY 4.0 | OK |
| DS-112 | `skills-demand-india.csv` | `sources/repositories/jobspiq/version_1/jobspiq-public-main/data/2026-11-01/skills-demand-india.csv` | `raw` | CSV | 0.0086 | 76 | 8 | 0 | 0 | as_of: 2026-11-01 to 2026-11-01 | SRC-07 (sources/repositories/jobspiq/version_1) | CC BY 4.0 | OK |
| DS-113 | `tech-salaries-stated-india.csv` | `sources/repositories/jobspiq/version_1/jobspiq-public-main/data/2026-11-01/tech-salaries-stated-india.csv` | `raw` | CSV | 0.0026 | 26 | 9 | 0 | 0 | as_of: 2026-11-01 to 2026-11-01 | SRC-07 (sources/repositories/jobspiq/version_1) | CC BY 4.0 | OK |
| DS-114 | `skills-demand-india.csv` | `sources/repositories/jobspiq/version_2/jobspiq-public-main/data/2026-10-18/skills-demand-india.csv` | `raw` | CSV | 0.0086 | 76 | 8 | 0 | 0 | as_of: 2026-10-18 to 2026-10-18 | SRC-08 (sources/repositories/jobspiq/version_2) | CC BY 4.0 | OK |
| DS-115 | `tech-salaries-stated-india.csv` | `sources/repositories/jobspiq/version_2/jobspiq-public-main/data/2026-10-18/tech-salaries-stated-india.csv` | `raw` | CSV | 0.0025 | 25 | 9 | 0 | 0 | as_of: 2026-10-18 to 2026-10-18 | SRC-08 (sources/repositories/jobspiq/version_2) | CC BY 4.0 | OK |
| DS-116 | `skills-demand-india.csv` | `sources/repositories/jobspiq/version_2/jobspiq-public-main/data/2026-11-01/skills-demand-india.csv` | `raw` | CSV | 0.0086 | 76 | 8 | 0 | 0 | as_of: 2026-11-01 to 2026-11-01 | SRC-08 (sources/repositories/jobspiq/version_2) | CC BY 4.0 | OK |
| DS-117 | `tech-salaries-stated-india.csv` | `sources/repositories/jobspiq/version_2/jobspiq-public-main/data/2026-11-01/tech-salaries-stated-india.csv` | `raw` | CSV | 0.0026 | 26 | 9 | 0 | 0 | as_of: 2026-11-01 to 2026-11-01 | SRC-08 (sources/repositories/jobspiq/version_2) | CC BY 4.0 | OK |
| DS-118 | `skills-demand-india.csv` | `sources/repositories/jobspiq/version_3/jobspiq-public-main/data/2026-10-18/skills-demand-india.csv` | `raw` | CSV | 0.0086 | 76 | 8 | 0 | 0 | as_of: 2026-10-18 to 2026-10-18 | SRC-09 (sources/repositories/jobspiq/version_3) | CC BY 4.0 | OK |
| DS-119 | `tech-salaries-stated-india.csv` | `sources/repositories/jobspiq/version_3/jobspiq-public-main/data/2026-10-18/tech-salaries-stated-india.csv` | `raw` | CSV | 0.0025 | 25 | 9 | 0 | 0 | as_of: 2026-10-18 to 2026-10-18 | SRC-09 (sources/repositories/jobspiq/version_3) | CC BY 4.0 | OK |
| DS-120 | `skills-demand-india.csv` | `sources/repositories/jobspiq/version_3/jobspiq-public-main/data/2026-11-01/skills-demand-india.csv` | `raw` | CSV | 0.0086 | 76 | 8 | 0 | 0 | as_of: 2026-11-01 to 2026-11-01 | SRC-09 (sources/repositories/jobspiq/version_3) | CC BY 4.0 | OK |
| DS-121 | `tech-salaries-stated-india.csv` | `sources/repositories/jobspiq/version_3/jobspiq-public-main/data/2026-11-01/tech-salaries-stated-india.csv` | `raw` | CSV | 0.0026 | 26 | 9 | 0 | 0 | as_of: 2026-11-01 to 2026-11-01 | SRC-09 (sources/repositories/jobspiq/version_3) | CC BY 4.0 | OK |
| DS-122 | `ISCOGroups.csv` | `sources/repositories/tabiya-open-dataset/tabiya-open-dataset-main/tabiya-esco-v1.1.1/csv/ISCOGroups.csv` | `raw` | CSV | 0.8798 | 619 | 7 | 619 | 0 | None | SRC-12 (sources/repositories/tabiya-open-dataset) | Licence not found – verification required. | OK |
| DS-123 | `occupation_skill_relations.csv` | `sources/repositories/tabiya-open-dataset/tabiya-open-dataset-main/tabiya-esco-v1.1.1/csv/occupation_skill_relations.csv` | `raw` | CSV | 5.1813 | 123,788 | 4 | 0 | 0 | None | SRC-12 (sources/repositories/tabiya-open-dataset) | Licence not found – verification required. | OK |
| DS-124 | `occupations.csv` | `sources/repositories/tabiya-open-dataset/tabiya-open-dataset-main/tabiya-esco-v1.1.1/csv/occupations.csv` | `raw` | CSV | 2.4783 | 3,007 | 13 | 5,703 | 0 | None | SRC-12 (sources/repositories/tabiya-open-dataset) | Licence not found – verification required. | OK |
| DS-125 | `occupations_hierarchy.csv` | `sources/repositories/tabiya-open-dataset/tabiya-open-dataset-main/tabiya-esco-v1.1.1/csv/occupations_hierarchy.csv` | `raw` | CSV | 0.1521 | 3,616 | 4 | 0 | 0 | None | SRC-12 (sources/repositories/tabiya-open-dataset) | Licence not found – verification required. | OK |
| DS-126 | `skillGroups.csv` | `sources/repositories/tabiya-open-dataset/tabiya-open-dataset-main/tabiya-esco-v1.1.1/csv/skillGroups.csv` | `raw` | CSV | 0.2490 | 640 | 8 | 1,197 | 0 | None | SRC-12 (sources/repositories/tabiya-open-dataset) | Licence not found – verification required. | OK |
| DS-127 | `skill_skill_relations.csv` | `sources/repositories/tabiya-open-dataset/tabiya-open-dataset-main/tabiya-esco-v1.1.1/csv/skill_skill_relations.csv` | `raw` | CSV | 0.1562 | 5,898 | 3 | 0 | 0 | None | SRC-12 (sources/repositories/tabiya-open-dataset) | Licence not found – verification required. | OK |
| DS-128 | `skills.csv` | `sources/repositories/tabiya-open-dataset/tabiya-open-dataset-main/tabiya-esco-v1.1.1/csv/skills.csv` | `raw` | CSV | 7.3081 | 13,896 | 10 | 27,766 | 0 | None | SRC-12 (sources/repositories/tabiya-open-dataset) | Licence not found – verification required. | OK |
| DS-129 | `skills_hierarchy.csv` | `sources/repositories/tabiya-open-dataset/tabiya-open-dataset-main/tabiya-esco-v1.1.1/csv/skills_hierarchy.csv` | `raw` | CSV | 0.6633 | 20,649 | 4 | 0 | 0 | None | SRC-12 (sources/repositories/tabiya-open-dataset) | Licence not found – verification required. | OK |

## 4. Exact Column Schemas of Core Processed & Primary Raw Datasets

### DS-007: `data/interim/pii_redacted/indian_tech_jobs_2026_redacted.csv`
- **Shape:** 23,201 rows × 32 columns | **Size:** 13.38 MB
- **Columns:** `job_id | job_title | company_name | company_rating | location | scraped_city | role_category | experience_raw | experience_min_yrs | experience_max_yrs | salary_raw | salary_min_lpa | salary_max_lpa | salary_disclosed | skills_required | skills_count | job_description | posted_date_raw | work_mode | company_size_bucket | job_url | data_source | scraped_at | salary_tier | experience_tier | is_senior | primary_city | skill_domain | salary_midpoint_lpa | days_since_posted | is_fresher_friendly | salary_negotiable`
- **Data Types:** `job_id:int64, job_title:object, company_name:object, company_rating:float64, location:object, scraped_city:object, role_category:object, experience_raw:object, experience_min_yrs:float64, experience_max_yrs:float64, salary_raw:object, salary_min_lpa:float64, salary_max_lpa:float64, salary_disclosed:bool, skills_required:object, skills_count:int64, job_description:object, posted_date_raw:object, work_mode:object, company_size_bucket:object (+12 more)`
- **Date Range:** posted_date_raw: 47 unique (e.g. 3+ weeks ago, Not Available, 6 days ago); scraped_at: 2025-06-10 to 2025-06-10

### DS-009: `data/processed/cleaned_jobs/jobs_cleaned.csv`
- **Shape:** 32,438 rows × 24 columns | **Size:** 7.49 MB
- **Columns:** `job_id | normalized_title | role_category | company_name | primary_city | normalized_city | state | latitude | longitude | geocode_status | city_tier_group | metro_region | work_mode | min_experience_yrs | max_experience_yrs | fresher_eligible | salary_disclosed | salary_lpa | salary_inr | company_rating | company_reviews_count | posted_relative | source_id | source_dataset`
- **Data Types:** `job_id:int64, normalized_title:object, role_category:object, company_name:object, primary_city:object, normalized_city:object, state:object, latitude:float64, longitude:float64, geocode_status:object, city_tier_group:object, metro_region:object, work_mode:object, min_experience_yrs:float64, max_experience_yrs:float64, fresher_eligible:bool, salary_disclosed:bool, salary_lpa:float64, salary_inr:float64, company_rating:float64 (+4 more)`
- **Date Range:** posted_relative: 13 unique (e.g. 6 Days Ago, 4 Days Ago, 1 Day Ago)

### DS-012: `data/processed/cleaned_jobs/india_job_market_intelligence/jobs.csv`
- **Shape:** 97,682 rows × 20 columns | **Size:** 20.35 MB
- **Columns:** `jobId | title | standardized_role | companyName | companyId | location | primary_location | is_hybrid | min_experience | max_experience | experience_group | min_salary | max_salary | avg_salary | currency | posting_date | posting_year | posting_month | posting_week | is_future_start`
- **Data Types:** `jobId:int64, title:object, standardized_role:object, companyName:object, companyId:int64, location:object, primary_location:object, is_hybrid:bool, min_experience:float64, max_experience:float64, experience_group:object, min_salary:float64, max_salary:float64, avg_salary:float64, currency:object, posting_date:object, posting_year:float64, posting_month:float64, posting_week:float64, is_future_start:bool`
- **Date Range:** posting_date: 2025-10-05 to 2025-10-15

### DS-022: `data/processed/geographic_analysis/city_skill_demand.csv`
- **Shape:** 56,067 rows × 9 columns | **Size:** 4.67 MB
- **Columns:** `normalized_city | state | canonical_skill_id | canonical_skill_name | job_count | latitude | longitude | city_total_jobs | city_skill_demand_pct`
- **Data Types:** `normalized_city:object, state:object, canonical_skill_id:object, canonical_skill_name:object, job_count:int64, latitude:float64, longitude:float64, city_total_jobs:int64, city_skill_demand_pct:float64`
- **Date Range:** None

### DS-023: `data/processed/geographic_analysis/geocoded_jobs.csv`
- **Shape:** 32,438 rows × 7 columns | **Size:** 2.17 MB
- **Columns:** `job_id | original_city | normalized_city | state | latitude | longitude | geocode_status`
- **Data Types:** `job_id:int64, original_city:object, normalized_city:object, state:object, latitude:float64, longitude:float64, geocode_status:object`
- **Date Range:** None

### DS-024: `data/processed/geographic_analysis/state_skill_demand.csv`
- **Shape:** 43,612 rows × 6 columns | **Size:** 2.44 MB
- **Columns:** `state | canonical_skill_id | canonical_skill_name | job_count | state_total_jobs | state_skill_demand_pct`
- **Data Types:** `state:object, canonical_skill_id:object, canonical_skill_name:object, job_count:int64, state_total_jobs:int64, state_skill_demand_pct:float64`
- **Date Range:** None

### DS-029: `data/processed/job_skills/job_skill_relationships.csv`
- **Shape:** 239,262 rows × 19 columns | **Size:** 43.57 MB
- **Columns:** `job_id | original_skill | normalized_skill | canonical_skill_id | canonical_skill_name | normalization_source | role_category | normalized_city | state | latitude | longitude | geocode_status | work_mode | min_experience_yrs | fresher_eligible | salary_disclosed | salary_lpa | source_id | is_flexible_mode`
- **Data Types:** `job_id:int64, original_skill:object, normalized_skill:object, canonical_skill_id:object, canonical_skill_name:object, normalization_source:object, role_category:object, normalized_city:object, state:object, latitude:float64, longitude:float64, geocode_status:object, work_mode:object, min_experience_yrs:float64, fresher_eligible:bool, salary_disclosed:bool, salary_lpa:float64, source_id:object, is_flexible_mode:bool`
- **Date Range:** None

### DS-031: `data/processed/monthly_skill_demand/jobspiq_snapshots.csv`
- **Shape:** 152 rows × 12 columns | **Size:** 0.04 MB
- **Columns:** `rank | skill | active_jobs | share_of_tech_jobs_pct | page_url | as_of | window_days | attribution | source | methodology_version | denominator_note | collected_at`
- **Data Types:** `rank:int64, skill:object, active_jobs:int64, share_of_tech_jobs_pct:float64, page_url:object, as_of:object, window_days:int64, attribution:object, source:object, methodology_version:object, denominator_note:object, collected_at:object`
- **Date Range:** as_of: 2026-10-18 to 2026-11-01

### DS-034: `data/processed/normalized_skills/skills_normalized.csv`
- **Shape:** 18,468 rows × 9 columns | **Size:** 1.54 MB
- **Columns:** `canonical_skill_id | canonical_skill_name | normalization_source | job_count | disclosed_salary_count | median_salary_lpa | avg_min_experience | demand_pct | domain`
- **Data Types:** `canonical_skill_id:object, canonical_skill_name:object, normalization_source:object, job_count:int64, disclosed_salary_count:int64, median_salary_lpa:float64, avg_min_experience:float64, demand_pct:float64, domain:object`
- **Date Range:** None

### DS-046: `data/processed/skill_clusters/skill_cluster_assignments.csv`
- **Shape:** 1,350 rows × 20 columns | **Size:** 0.22 MB
- **Columns:** `canonical_skill_id | canonical_skill_name | domain | normalization_source | cluster_id | cluster_label | job_count | demand_pct | role_breadth | role_coverage_pct | city_breadth | city_coverage_pct | disclosed_salary_count | median_salary_lpa | has_reliable_salary | mean_min_experience | fresher_share_pct | remote_hybrid_share_pct | pca_pc1 | pca_pc2`
- **Data Types:** `canonical_skill_id:object, canonical_skill_name:object, domain:object, normalization_source:object, cluster_id:int64, cluster_label:object, job_count:int64, demand_pct:float64, role_breadth:int64, role_coverage_pct:float64, city_breadth:int64, city_coverage_pct:float64, disclosed_salary_count:int64, median_salary_lpa:float64, has_reliable_salary:bool, mean_min_experience:float64, fresher_share_pct:float64, remote_hybrid_share_pct:float64, pca_pc1:float64, pca_pc2:float64`
- **Date Range:** None

### DS-051: `data/processed/skill_features/skill_features.csv`
- **Shape:** 18,468 rows × 11 columns | **Size:** 1.22 MB
- **Columns:** `canonical_skill_id | canonical_skill_name | job_count | role_breadth | city_breadth | disclosed_salary_count | median_salary_lpa | mean_min_experience | fresher_share_pct | remote_hybrid_share_pct | demand_pct`
- **Data Types:** `canonical_skill_id:object, canonical_skill_name:object, job_count:int64, role_breadth:int64, city_breadth:int64, disclosed_salary_count:int64, median_salary_lpa:float64, mean_min_experience:float64, fresher_share_pct:float64, remote_hybrid_share_pct:float64, demand_pct:float64`
- **Date Range:** None
