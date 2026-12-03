# SkillPulse — Source Methodology & Cross-Dataset Compatibility

This document compares collection methodologies, observation windows, granularity, units, and denominators across all SkillPulse data sources to prevent invalid cross-source joins or fabricated time series.

---

## 1. Source Methodology Matrix

| Source / Dataset | Granularity | Collection Method | Observation Window | Geographic Scope | Role Scope | Salary Unit & Disclosure |
|---|---|---|---|---|---|---|
| **`indian-job-market-dataset-2025.xlsx`** (`archive`) & derived `tech_jobs_cleaned.csv` / `jobs.csv` | Individual job postings (97,929 raw; 32,438 tech) | Naukri.com scrape (single crawl window) | ~3 weeks (relative `jobUploaded`; reconstructed Sept 25 – Oct 15, 2025) | India (428 tech cities) | All industries (raw); 19 tech roles (`tech_jobs_cleaned.csv`) | Annual INR / LPA; **19.66%** disclosed in tech (6,376 rows), **33.92%** all-industry |
| **`indian_tech_jobs_2026.csv`** (`archive_1`) & derived Excel/Data-Jobs files | Individual job postings (23,201 raw) | Naukri.com keyword scrape | Single snapshot (`scraped_at = 2025-06-10`; relative `posted_date_raw`) | India (198 cities) | **6 Data/AI/Python roles only** (`Data Scientist`, `Data Analyst`, `Business Analyst`, `ML Engineer`, `Data Engineer`, `Python Developer`) | LPA; **11.93%** disclosed (2,768 rows) |
| **`jobspiq-public`** (`skills-demand-india.csv`, `tech-salaries-stated-india.csv`) | **Aggregate statistics only** (76 skills; 25–26 salary groups) | Multi-board crawler (LinkedIn, Naukri, remote boards, direct ATS career pages; deduplicated) | 2 snapshots: `2026-10-18` and `2026-11-01` (30-day rolling window for skills; 90-day for salaries) | India + remote open to India (no city breakdown) | All active India tech postings | LPA quartiles (Q1, Median, Q3) from **employer-stated salaries only** (`n >= 25` per group; ~0.74% overall disclosure rate) |
| **`tabiya-open-dataset`** (ESCO v1.1.1) | Reference ontology (13,896 skills; 3,007 occupations) | Official European Commission ESCO v1.1.1 taxonomy packaged by Tabiya | Static taxonomy release (v1.1.1) | International / EU standard (adapted globally) | Cross-sector occupations & skills | N/A |
| **`india-edu-cities-data`** | Geographic & education reference (4,242 cities; 3,697 coords) | Curated Indian cities/states & geocoded coordinates | Static reference (2026) | India (all 36 states & UTs) | N/A | Placement LPA for colleges only (out of scope) |
| **`naukri-job-scraper`** | **Documentation only** (0 datasets) | External Apify Actor documentation | N/A | N/A | N/A | N/A |

---

## 2. Critical Compatibility Rules

1. **Do Not Pool Naukri 2025 (`indian-job-market-dataset-2025.xlsx`) and Naukri 2026 (`indian_tech_jobs_2026.csv`) Into One Trend Series:**
   - The 2025 dataset covers **all 19 tech role families** (dominated by Software Engineers at 51%), whereas the 2026 dataset is **keyword-filtered to 6 Data/AI/Python roles**.
   - Pooling them would artificially inflate Python/ML/Data Science share and distort city/salary distributions.
   - Only 68 Naukri `jobId`s overlap between them.
2. **Do Not Mix Individual Postings With Jobspiq Aggregate Counts:**
   - Jobspiq's denominator is *all deduplicated active India tech postings across LinkedIn, Naukri, remote boards, and direct ATS pages* over a 30-day rolling window.
   - Naukri's denominator is *a single-portal point-in-time scrape*.
   - Use Jobspiq as an **independent multi-board validation benchmark**, never as a row-level append.
3. **Use Percentage Share, Not Raw Counts, Across Jobspiq Snapshots:**
   - Between `2026-10-18` and `2026-11-01`, Jobspiq's `active_jobs` for Python more than doubled (20,331 → 41,714) due to crawler index expansion, whereas `share_of_tech_jobs_pct` moved from 29.4% to 33.4%. Raw count changes are confounded by index growth.
4. **SARIMAX Forecasting Constraint:**
   - Neither Naukri snapshot nor the 2 overlapping Jobspiq snapshots (14 days apart) constitute a monthly time series.
   - SARIMAX requires **at least 18–24 consecutive monthly observations** collected under a consistent methodology and denominator (e.g., accumulating Jobspiq's monthly `1st-of-month` GitHub Actions snapshots into `data/processed/monthly_skill_demand/`).
5. **Salary Interpretation:**
   - Both Naukri and Jobspiq exhibit strong salary disclosure selection bias (80–99% undisclosed). Always report disclosure rate and sample size (`n`) alongside median/quartile LPA figures.
