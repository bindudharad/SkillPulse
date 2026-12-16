# SKILLPULSE – DATASET RELATIONSHIPS & LINEAGE ARCHITECTURE

**Audit Date:** 2026-12-14  
**Scope:** Primary/foreign key analysis, parent-derived lineage, duplicate mirrors, and dataset joinability across all 129 repository data files.

---

## 1. Key Identifiers & Join Relationships

| Join Key | Parent Table | Child / Related Tables | Cardinality & Notes |
|---|---|---|---|
| `job_id` (`int64`, `32,438` unique) | `data/processed/cleaned_jobs/jobs_cleaned.csv` | `data/processed/job_skills/job_skill_relationships.csv` (`239,262` rows), `data/processed/geographic_analysis/geocoded_jobs.csv` | **1:N** (1 to 8 skills per job, 100% referential coverage: all `32,438` jobs have >=1 skill). |
| `canonical_skill_id` (`18,454` unique) | `data/processed/normalized_skills/skills_normalized.csv` | `job_skill_relationships.csv`, `skill_features.csv`, `skill_cluster_assignments.csv` (`1,350` eligible skills), `skill_salary_summary.csv` | **1:N** (deduplicate 14 colliding IDs in `skills_normalized.csv` before joining `domain`). |
| `normalized_city` / `state` | `data/processed/geographic_analysis/city_coordinates_clean.csv` (from SRC-10 `india-edu-cities-data`) | `jobs_cleaned.csv`, `city_skill_demand.csv`, `state_skill_demand.csv`, `city_salary_summary.csv` | **1:N** (`304` matched cities, `30` states/UTs; `95.1%` geocode match rate). |
| `role_category` (`19` unique) | `jobs_cleaned.csv` | `role_skill_demand.csv`, `role_skill_matrix.csv`, `role_salary_summary.csv` | **1:N** (`19` standardized tech role buckets). |
| `skill` (string, `76` unique) | `data/processed/monthly_skill_demand/jobspiq_snapshots.csv` (SRC-07) | `skills_normalized.csv` (via case-insensitive name mapping) | **Independent External Benchmark** (CC BY 4.0); 2 dates (`2026-10-18`, `2026-11-01`). |
| `jobId` (`97,682` / `97,105`) | `SRC-01` (`indian-job-market-dataset-2025.xlsx`) | `SRC-05` (`india_job_market_intelligence/jobs.csv`) & `SRC-06` (`india_jobs_cleaned.csv` → `tech_jobs_cleaned.csv` → `jobs_cleaned.csv`) | **Common Upstream Ancestor:** SRC-01, SRC-05, and SRC-06 all originate from the same Naukri.com Sept–Oct 2025 scrape! **Do NOT union them as independent data.** |

---

## 2. Independent vs. Overlapping Source Families

A critical finding of this audit is that the 12 cataloged sources collapse into **4 truly independent data families** (plus 2 reference taxonomies):

1. **Family A — Naukri.com India Sept–Oct 2025 Scrape (`SRC-01`, `SRC-05`, `SRC-06`):**
   - All-industry parent: `97,929` raw rows (`SRC-01`) → `97,105` cleaned (`SRC-06`) → **`32,438` tech jobs (`jobs_cleaned.csv`)**.
   - **Rule:** Never merge `SRC-01`/`SRC-05` with `jobs_cleaned.csv` as "extra rows" — they are the same underlying postings.
2. **Family B — Kaggle India Tech Job Market June 2025/2026 (`SRC-02`, `SRC-03`, `SRC-04`):**
   - Raw `23,201` rows (`indian_tech_jobs_2026_redacted.csv`, scraped `2025-06-10`, 6 data/Python roles, `2,768` disclosed salaries).
   - `SRC-03` (`data_analytics_roles_cleaned.csv`, `3,255` rows) and `SRC-04` (`Excel_Data_Analytics_Project.xlsx`, `22,654` cleaned rows) are derived subsets of `SRC-02`.
   - **Rule:** Independent from Family A; can be used as an **external out-of-time / domain-shift validation set** (or combined carefully after ESCO normalization + schema alignment + deduplication).
3. **Family C — Jobspiq Open Market Snapshots (`SRC-07`, `SRC-08`, `SRC-09`):**
   - `version_1`, `version_2`, `version_3` are 100% byte-identical duplicates.
   - Aggregate-level counts for `76` skills across `2` dates (`2026-10-18`, `2026-11-01`) + stated salary quartiles.
4. **Reference Taxonomies (`SRC-10` & `SRC-12`):**
   - `SRC-10` (`india-edu-cities-data`): `4,242` Indian cities & `3,697` lat/lng coordinates.
   - `SRC-12` (`tabiya-open-dataset`): ESCO v1.1.1 (`13,896` skills, `3,007` occupations, `123,788` occupation-skill links).

---

## 3. End-to-End Dataset Lineage Diagram

```mermaid
flowchart TD
    subgraph RAW["Raw Sources (sources/ & data/raw/)"]
        SRC01["SRC-01: Naukri 2025-26 Raw\n(97,929 rows, XLSX)"]
        SRC02["SRC-02: Kaggle India Tech 2026\n(23,201 rows, CSV)"]
        SRC06["SRC-06: India Tech Talent 2026\n(32,438 tech jobs)"]
        SRC07["SRC-07: Jobspiq Snapshots\n(2 dates x 76 skills, CC BY 4.0)"]
        SRC10["SRC-10: India Cities & Coords\n(4,242 cities, MIT)"]
        SRC12["SRC-12: Tabiya ESCO v1.1.1\n(13,896 skills, 3,007 occupations)"]
    end

    subgraph INTERIM["Interim Privacy Layer (data/interim/)"]
        PII1["pii_redacted/*.csv & *.xlsx\n(Email/Phone/URL scrubbed)"]
        DUP["duplicate_analysis/\n(duplicate_summary, skill_duplicates)"]
    end

    subgraph PROCESSED["Primary Curated Tables (data/processed/)"]
        JOBS["jobs_cleaned.csv\n(32,438 jobs | 6,376 disclosed salaries)"]
        RELS["job_skill_relationships.csv\n(239,262 deduplicated links)"]
        SKILLS["skills_normalized.csv\n(18,468 canonical skills)"]
        GEO["city_coordinates_clean.csv\n(304 matched cities)"]
        SNAPS["jobspiq_snapshots.csv\n(152 rows | 2 dates)"]
    end

    subgraph DERIVED["ML Features, Clusters & Analytics"]
        SFEAT["skill_features.csv\n(18,468 skills -> 1,350 eligible)"]
        CLUST["skill_cluster_assignments.csv\n(K-Means k=5 -> joblib)"]
        ANALYTICS["Salary / Role / Geo / Co-occurrence\nSummary CSVs"]
    end

    subgraph SERVING["Serving Layer"]
        FLASK["Flask REST API (17 endpoints)"]
        REACT["React + Vite Dashboard (10 pages)"]
    end

    SRC01 --> SRC06
    SRC06 --> PII1
    SRC02 --> PII1
    PII1 --> JOBS
    SRC10 --> GEO
    GEO --> JOBS
    SRC12 --> SKILLS
    JOBS --> RELS
    SKILLS --> RELS
    RELS --> DUP
    RELS --> SFEAT
    SFEAT --> CLUST
    JOBS --> ANALYTICS
    RELS --> ANALYTICS
    SRC07 --> SNAPS
    CLUST --> FLASK
    ANALYTICS --> FLASK
    SNAPS --> FLASK
    FLASK --> REACT
```
