# SkillPulse — PII Redaction Report

**Script:** `scripts/redact_pii.py`  
**Output Directory:** `data/interim/pii_redacted/`  
**Original Raw Files Modified:** None (0 — strictly read-only)

## 1. Redaction Summary

| Source File | Redacted Output | Rows | Column Processed | Emails Redacted | Phones Redacted | Remaining Emails | Remaining Phones |
|---|---|---|---|---|---|---|---|
| `data/processed/cleaned_jobs/india_tech_talent_intelligence/tech_jobs_cleaned.csv` | `data/interim/pii_redacted/tech_jobs_cleaned_redacted.csv` | 32,438 | `jobDescription` | 617 | 468 | 0 | 0 |
| `data/processed/cleaned_jobs/india_tech_talent_intelligence/india_jobs_cleaned.csv` | `data/interim/pii_redacted/india_jobs_cleaned_redacted.csv` | 97,105 | `jobDescription` | 3,003 | 5,338 | 0 | 0 |
| `data/raw/job_postings/india_tech_job_market/indian_tech_jobs_2026.csv` | `data/interim/pii_redacted/indian_tech_jobs_2026_redacted.csv` | 23,201 | `job_description` | 21 | 10 | 0 | 0 |
| `data/raw/job_postings/india_job_market/indian-job-market-dataset-2025.xlsx` | `data/interim/pii_redacted/indian_job_market_2025_redacted.xlsx` | 97,929 | `jobDescription` | 3,021 | 5,356 | 0 | 0 |

**Total Redactions Across All 4 Datasets:** **6,662 email addresses** and **11,172 Indian mobile phone numbers** replaced with `[EMAIL_REDACTED]` and `[PHONE_REDACTED]`. **0 remaining patterns detected** in post-redaction verification.

## 2. Direct Contact Columns Check

- Inspected all schemas for direct personal contact columns (`email`, `phone`, `phone_number`, `mobile`, `recruiter_contact`, `contact_number`, `contact_email`). **0 direct contact columns** were present in any of the 4 datasets.

## 3. Validation & Known Limitations

- **Boundary Protection:** Negative lookbehind/lookahead assertions `(?<![\d/])` and `(?!\d)` prevent corrupting 12-digit Naukri `jobId`s, URL slugs, or salary figures.
- **Readability Preserved:** Only matched contact tokens are substituted; surrounding job description text remains intact for NLP.
- **Known Limitations:** Obfuscated contact strings (e.g., `name [at] company [dot] com` or spelled-out digits) and landline numbers with arbitrary STD codes may not be captured by standard regexes. All APIs and dashboards serve aggregated/structured analytics rather than raw free-text descriptions.