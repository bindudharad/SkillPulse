# SkillPulse — Data Dictionary

Field-level definitions, expected data types, and data-quality notes for every major dataset in SkillPulse.

---

## 1. Primary Raw Job Postings (`data/raw/job_postings/india_job_market/indian-job-market-dataset-2025.xlsx`)
*97,929 rows × 17 columns | Naukri.com India Job Market 2025-26 (All industries)*

| Column | Type | Meaning | Quality Notes |
|---|---|---|---|
| `jobId` | `int64`/`str` | Naukri job listing ID | 247 exact duplicate rows + 3 non-unique `jobId`s in raw sheet. |
| `title` | `str` | Raw job title | 55,000+ unique titles across IT & non-IT. |
| `companyName`, `companyId` | `str`, `int64` | Hiring company name & ID | 4 missing `companyName`; maps to `companies.csv`. |
| `tagsAndSkills` | `str` (CSV) | Employer skill tags (≤8 tags) | 571 missing; requires ESCO normalization. |
| `jobDescription` | `str` | Free-text job description | Mean 719 chars (max 17,298 in tech). **Contains recruiter PII — redact before NLP.** |
| `experience`, `minimumExperience`, `maximumExperience` | `str`, `float64` | Required experience in years | 2,105 missing `experience`; 571 missing numeric bounds. |
| `salary`, `minimumSalary`, `maximumSalary`, `currency` | `str`, `float64` | Annual salary (INR) | `0.0` = undisclosed (not zero pay); 571 nulls. |
| `location` | `str` | Raw location string | 10,066+ unique strings; multi-city & locality suffixes. |
| `jobUploaded` | `str` | Relative posting age (`"6 Days Ago"`) | Not a calendar date (~3-week crawl window). |
| `ReviewsCount`, `AggregateRating` | `float64` | Company review count & rating (0–5) | 35,252 missing (36.0%). |

---

## 2. Primary Canonical Tech Dataset (`data/processed/cleaned_jobs/india_tech_talent_intelligence/tech_jobs_cleaned.csv`)
*32,438 rows × 28 columns | Tech-filtered, deduplicated derivation of `indian-job-market-dataset-2025.xlsx`*

Inherits all 17 raw fields (`jobId` 100% unique, 0 duplicate rows) plus:

| Column | Type | Meaning |
|---|---|---|
| `is_tech_role` | `bool` | Tech role flag (`True` for all 32,438 rows; regex classifier v3, ~90% precision). |
| `role_category` | `str` | 19 standardized tech role categories (`Software Engineer`, `Technical Lead / Architect`, `Data Engineer`, `DevOps / Cloud Engineer`, etc.). |
| `primary_city`, `city_tier_group`, `metro_region` | `str` | Normalized city (428 cities), tier group, and metro region. |
| `work_mode` | `str` | `Onsite`, `Hybrid`, or `Remote`. |
| `skills_list` | `str` (list) | Parsed skill list from `tagsAndSkills`. |
| `salary_midpoint`, `salary_lpa` | `float64` | Midpoint salary in INR and LPA (`> 0` for 6,376 rows = 19.66% disclosed; 9 nulls). |
| `has_company_rating`, `fresher_eligible` | `bool` | Company rating presence; `minimumExperience <= 2` (6,556 rows = 20.21%). |

---

## 3. Supplementary Raw Data/AI Roles (`data/raw/job_postings/india_tech_job_market/indian_tech_jobs_2026.csv`)
*23,201 rows × 32 columns | Naukri.com 6 Data/AI/Python roles*

| Key Columns | Type | Meaning & Caveats |
|---|---|---|
| `job_id` | `int64` | Sequential PK (`1`–`23201`), 0 nulls, 0 duplicates. |
| `job_title`, `role_category` | `str` | 6 roles only (`Data Scientist`, `Data Analyst`, `Business Analyst`, `ML Engineer`, `Data Engineer`, `Python Developer`). |
| `company_name`, `company_rating`, `company_size_bucket` | `str`, `float64` | 6,993 companies with size tier. |
| `location`, `scraped_city`, `primary_city`, `work_mode` | `str` | 198 cities; >80% `On-site`. |
| `experience_raw`, `experience_min_yrs`, `experience_max_yrs`, `experience_tier`, `is_senior`, `is_fresher_friendly` | `str`, `float64`, `bool` | Pre-engineered experience features. |
| `salary_raw`, `salary_min_lpa`, `salary_max_lpa`, `salary_midpoint_lpa`, `salary_disclosed`, `salary_tier`, `salary_negotiable` | `str`, `float64`, `bool` | 11.93% disclosed (2,768 rows); `0.0` = undisclosed. |
| `skills_required`, `skills_count`, `skill_domain` | `str`, `int64` | Comma-separated tags (non-null for all rows). |
| `job_description` | `str` | **Hard-truncated at 90 characters (mean 86.4).** Not suitable for deep NLP. |
| `posted_date_raw`, `days_since_posted`, `scraped_at`, `job_url`, `data_source` | `str`, `float64`, `date` | Constant `scraped_at = 2025-06-10`; 53 missing `job_url`; `data_source = naukri.com`. |

---

## 4. Jobspiq Historical Demand & Stated Salaries (`data/raw/{historical_demand,salary}/jobspiq/<YYYY-MM-DD>/`)
*CC BY 4.0 | Aggregate statistics only (Snapshots: `2026-10-18`, `2026-11-01`)*

- **`skills-demand-india.csv`** (76 × 8): `rank` (`int64`), `skill` (`str`), `active_jobs` (`int64`), `share_of_tech_jobs_pct` (`float64` — preferred cross-snapshot metric), `page_url` (`str`), `as_of` (`date`), `window_days` (`int64` = 30), `attribution` (`str`).
- **`tech-salaries-stated-india.csv`** (25–26 × 9): `group_type` (`overall`/`experience`/`role_family`/`skill`), `group` (`str`), `stated_salaries` (`int64`, `>= 25`), `lower_quartile_lpa`, `median_lpa`, `upper_quartile_lpa` (`float64`), `as_of` (`date`), `window_days` (`int64` = 90), `attribution` (`str`).

---

## 5. ESCO v1.1.1 Skill & Occupation Taxonomy (`data/raw/skill_taxonomy/esco/`)
*8 relational CSVs from `tabiya-open-dataset` (0 duplicate rows)*

| File | Rows × Cols | Key Columns & Purpose |
|---|---|---|
| `skills.csv` | 13,896 × 10 | `ID` (PK), `ORIGINURI`, `SKILLTYPE` (`skill/competence` / `knowledge`), `REUSELEVEL`, `PREFERREDLABEL`, `ALTLABELS` (synonym list for normalization), `DESCRIPTION`, `DEFINITION`, `SCOPENOTE`. |
| `skillGroups.csv` | 640 × 8 | `ID`, `CODE`, `PREFERREDLABEL`, `ALTLABELS`, `DESCRIPTION` — high-level skill categories. |
| `skills_hierarchy.csv` | 20,649 × 4 | `PARENTOBJECTTYPE`, `PARENTID`, `CHILDID`, `CHILDOBJECTTYPE` — links skills to groups. |
| `skill_skill_relations.csv` | 5,898 × 3 | `REQUIRINGID`, `RELATIONTYPE`, `REQUIREDID` — prerequisite/related skill graph. |
| `occupations.csv` | 3,007 × 13 | `ID`, `ISCOGROUPCODE`, `CODE`, `PREFERREDLABEL`, `ALTLABELS`, `DESCRIPTION`, `OCCUPATIONTYPE`. |
| `occupations_hierarchy.csv` | 3,616 × 4 | `PARENTOBJECTTYPE`, `PARENTID`, `CHILDID`, `CHILDOBJECTTYPE`. |
| `occupation_skill_relations.csv` | 123,788 × 4 | `OCCUPATIONTYPE`, `OCCUPATIONID`, `RELATIONTYPE` (`essential`/`optional`), `SKILLID`. |
| `ISCOGroups.csv` | 619 × 7 | `ID`, `CODE`, `PREFERREDLABEL`, `ALTLABELS`, `DESCRIPTION`. |

---

## 6. India Geographic Reference (`data/raw/geographic/india_cities/`)
*MIT License | Source: `india-edu-cities-data`*

| File | Shape / Size | Schema & Notes |
|---|---|---|
| `india_cities.csv` | 4,242 × 2 | `state` (`str`, 36 states/UTs), `city` (`str`, 4,242 Indian cities). 0 missing, 0 duplicates. |
| `city-coords.json` | 3,697 keys | JSON object `{"mumbai": {"lat": 19.054999, "lng": 72.8692035}, ...}`. Matches 3,694 cities in `india_cities.csv`. **Preferred coordinate source.** |
| `cities.json` | 36 keys | JSON object mapping state name → array of city names. |
| `india_city_coords.csv` | 113,716 B | Raw CSV (`city,lat,lng`) with unquoted commas starting at line 122 — do not parse with default `pd.read_csv`; use `city-coords.json`. |
