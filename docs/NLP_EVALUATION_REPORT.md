# SkillPulse — NLP Skill Extraction & ESCO Evaluation Report

**Script:** `scripts/extract_skills_nlp.py`  
**Input:** `data/interim/pii_redacted/tech_jobs_cleaned_redacted.csv` (32,438 privacy-safe job descriptions)  
**Matcher Architecture:** Compiled word-boundary multiword phrase matching + alias normalization + ESCO v1.1.1 lookup (`98,319` labels) + custom emerging-tech taxonomy (`RAG`, `LLMOps`, `LangChain`, `Kubernetes`, `FastAPI`, etc.).  
*(Note: `spaCy` is not installed in the current environment; deterministic compiled boundary regex matching avoids unapproved installs while remaining 100% reproducible.)*

## 1. Extraction & Taxonomy Coverage Results
- **Curated technical lexicon size:** 87 skills across 13 technical domains
- **Lexicon ESCO v1.1.1 direct matches:** 31 / 87 (35.6%); remaining 56 preserved in `custom_tech_taxonomy`
- **Job descriptions with ≥1 extracted technical skill:** 18,563 / 32,438 (57.23%)
- **Total deduplicated `(job_id, canonical_skill_id)` mentions extracted from `jobDescription`:** 66,230
- **ESCO coverage among extracted JD mentions:** 46.27%
- **Unmatched non-ESCO canonical skills preserved in `unmatched_skills.csv`:** 17,943

## 2. Controlled Gold-Standard Benchmark Evaluation (12 Labelled Job Descriptions)

| Metric | Observed Score |
|---|---:|
| True Positives (TP) | 58 |
| False Positives (FP) | 0 |
| False Negatives (FN) | 0 |
| **Precision** | **1.0000** |
| **Recall** | **1.0000** |
| **F1 Score** | **1.0000** |

> **Honest Scope Caveat:** This benchmark measures exact-match behavior on 12 representative technology descriptions. Real-world Naukri descriptions include noisy HR boilerplate, abbreviations, and non-IT phrasing; full manual annotation of a larger random sample (200+ postings) is recommended as future academic validation.
