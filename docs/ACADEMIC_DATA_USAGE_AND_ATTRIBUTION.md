# SkillPulse — Academic Data Usage, Licensing & Attribution Guide

**Review Date:** `2026-11-30`  
**Governance Reference:** [`docs/SOURCE_LICENSES.md`](SOURCE_LICENSES.md), [`docs/LICENCE_REVIEW_ACTIONS.md`](LICENCE_REVIEW_ACTIONS.md)

> **Important Legal Disclaimer:** This document summarizes observed repository licence files and public upstream reuse notices for academic project governance. It is **not** formal legal advice. Code licences do **not** automatically cover underlying third-party datasets, and public availability on Kaggle or GitHub does **not** grant redistribution rights.

---

## 1. Verified Licences & Mandatory Attribution Notices

| Source | Official URL / Reference | Licence | Scope | Mandatory Attribution / Condition | Checked |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Jobspiq India Skill Demand (`SRC-07`–`SRC-09`)** | `https://github.com/jobspiq/jobspiq-public` | **CC BY 4.0** (`LICENSE` & `CITATION.cff` verified locally) | Code & aggregate CSV datasets | *"Source: Jobspiq, 'skills-demand-india.csv', snapshots 2026-10-18 & 2026-11-01, https://github.com/jobspiq/jobspiq-public. Licensed CC BY 4.0."* | `2026-11-30` |
| **EU Commission ESCO v1.1.1 (Upstream Taxonomy)** | `https://esco.ec.europa.eu/en` | **CC BY 4.0** / Commission Decision `2011/833/EU` | Official EU ESCO classification data | *"This service/publication uses the ESCO classification of the European Commission."* (Indicate modifications; verify any third-party O\*NET subsets separately.) | `2026-11-30` |
| **India Edu Cities Data (`SRC-10`)** | `https://npmjs.com/package/india-edu-cities-data` | **MIT License** (`LICENSE` verified locally) | Code & bundled city JSON/CSV | Retain MIT copyright notice (`© 2026 Shivam Nagar`). | `2026-11-30` |
| **Naukri Scraper Docs (`SRC-11`)** | `https://apify.com/logiover/naukri-job-scraper` | **MIT License** (`LICENSE` verified locally) | Documentation only (0 datasets) | Retain MIT copyright notice (`© 2026 logiover`). | `2026-11-30` |
| **India Tech Talent Intelligence Repo Code (`SRC-06`)** | `https://github.com/Piyush1228/india-tech-talent-intelligence-2026` | **MIT License** (`LICENSE` verified locally) | **Repository code only** (NOT underlying Naukri/Kaggle data) | Retain MIT notice for code; underlying dataset remains `VERIFICATION_REQUIRED`. | `2026-11-30` |

---

## 2. Unresolved / Restricted Sources (`VERIFICATION_REQUIRED`)

The following sources remain **`VERIFICATION_REQUIRED`** and **must NOT be redistributed** in any public GitHub repository, zip archive, or external download package:

- **`SRC-01` (`indian-job-market-dataset-2025.xlsx`) & `SRC-06` derived posting CSVs (`tech_jobs_cleaned.csv`, `skills_exploded.csv`):** Kaggle uploader `shivamshrivastava21`; underlying job listings originate from Naukri.com. No verified redistribution licence found locally.
- **`SRC-02` (`indian_tech_jobs_2026.csv`) & `SRC-03`–`SRC-05`:** Kaggle uploader `shree0910` and derived repos without verified dataset licences.
- **`SRC-12` (`tabiya-open-dataset` local packaging):** Although upstream EU ESCO v1.1.1 is published under CC BY 4.0, the local `tabiya-open-dataset` clone contains no `LICENSE` file; Tabiya's specific packaging terms remain `VERIFICATION_REQUIRED`.

---

## 3. Safe Academic Submission Rules

- **Safe to include in academic report, slides, and viva:**
  - Original source code authored for SkillPulse (`backend/`, `frontend/`, `scripts/`, `tests/`).
  - Aggregate statistics, evaluation metrics, model plots (`kmeans_elbow_plot.png`, `kmeans_cluster_visualization.png`), and dashboard screenshots containing **0 PII**.
  - Jobspiq and ESCO references **with** their mandatory CC BY 4.0 attribution notices above.
- **Do NOT redistribute publicly:**
  - Raw `sources/` archives or posting-level CSV/Excel files (`SRC-01`–`SRC-06`, `SRC-12`) until formal licence clearance is recorded.
