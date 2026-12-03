# SkillPulse — Licence Review Actions

This checklist tracks required legal verification actions before any public release, external data sharing, or commercial deployment of SkillPulse.

| Priority | Source(s) | Current Status | Required Verification Action | Owner |
|---|---|---|---|---|
| **P0 (Critical)** | `SRC-01` (`indian-job-market-dataset-2025.xlsx`) & `SRC-06` derived datasets (`tech_jobs_cleaned.csv`, `skills_exploded.csv`) | `VERIFICATION_REQUIRED` | Inspect the Kaggle dataset page (`shivamshrivastava21/indian-job-market-dataset-2025-2026`) for its declared licence and assess Naukri.com Terms of Service restrictions on scraped job postings. Keep dataset local/academic-only until cleared. | Project Lead |
| **P0 (Critical)** | `SRC-02` (`indian_tech_jobs_2026.csv`) | `VERIFICATION_REQUIRED` | Inspect the Kaggle dataset page (`shree0910/india-tech-job-market-2026-23k-records`) to confirm permitted academic vs. commercial reuse. | Project Lead |
| **P1 (High)** | `SRC-12` (`tabiya-open-dataset` / ESCO v1.1.1) | `VERIFICATION_REQUIRED` | Check the upstream Tabiya GitHub repository licence and the European Commission's official ESCO v1.1.1 reuse notice (`https://esco.ec.europa.eu/en/use-esco/download`) and archive the official licence text in `docs/`. | Project Lead |
| **P2 (Medium)** | `SRC-03` (`Data-Jobs-Analysis-India`), `SRC-04` (`India_Tech_Job_Market_2026`), `SRC-05` (`India-Job-Market-Intelligence`) | `VERIFICATION_REQUIRED` | Confirm no code or derived CSVs from these three repositories are redistributed externally (SkillPulse relies on `SRC-01`/`SRC-06`/`SRC-07`/`SRC-10`/`SRC-12` for core pipelines). | Project Lead |
| **Complete** | `SRC-07` (`jobspiq-public`) | `VERIFIED` | Maintain required CC BY 4.0 attribution line in all dashboard footnotes, API metadata, and reports. | Automated |
| **Complete** | `SRC-10` (`india-edu-cities-data`), `SRC-11` (`naukri-job-scraper`) | `VERIFIED` | Preserve original MIT `LICENSE` files inside `sources/repositories/`. | Automated |
