# SkillPulse — Final Academic Submission Checklist

**Verification Date:** `2026-11-30`

## 1. Core Application & ML Artifacts
- [x] `sources/` preserved untouched (`166` original files; verified by `scripts/verify_storage.py`)
- [x] `data/` canonical hashes verified (`39/39` SHA-256 matched)
- [x] PII redaction verified (`6,662` emails, `11,172` phones redacted; `0` PII in all 19 API routes)
- [x] Saved K-Means pipeline verified (`models/saved_models/skill_demand_kmeans.joblib` + `skill_demand_model_metadata.json`)
- [x] Fresh-process `.joblib` load verified (`1,350/1,350` exact match; `K=5`, `Silhouette=0.2549`, `CH=391.18`, `DB=1.2431`, `ARI=0.9755`)
- [x] Flask backend operational (`19/19` routes HTTP 200, `FLASK_DEBUG=false`, graceful missing-model fallback)
- [x] React frontend operational (`0` ESLint errors, clean `vite build`, `10/10` viewports PASS, `0` console/network errors)
- [x] Automated tests passing (`17/17` pytest tests in `tests/test_skill_clustering.py` + `tests/test_skillpulse.py`)

## 2. Academic Submission Documents
- [x] [`docs/FINAL_PROJECT_REPORT.md`](FINAL_PROJECT_REPORT.md) (37-section authoritative report — fill in `[Student Name]`, `[Roll Number]`, `[University Name]`, `[Supervisor Name]` before printing)
- [x] [`docs/ABSTRACT_AND_KEYWORDS.md`](ABSTRACT_AND_KEYWORDS.md)
- [x] [`docs/DOCUMENTATION_SOURCE_OF_TRUTH.md`](DOCUMENTATION_SOURCE_OF_TRUTH.md)
- [x] [`docs/ACADEMIC_PROJECT_EXPLANATION.md`](ACADEMIC_PROJECT_EXPLANATION.md)
- [x] [`docs/ACADEMIC_DATA_USAGE_AND_ATTRIBUTION.md`](ACADEMIC_DATA_USAGE_AND_ATTRIBUTION.md)
- [x] [`docs/VIVA_QUESTIONS_AND_ANSWERS.md`](VIVA_QUESTIONS_AND_ANSWERS.md) (`42` Q&As)
- [x] [`docs/DEMO_GUIDE.md`](DEMO_GUIDE.md)
- [x] [`docs/PROJECT_DEMO_SCRIPT.md`](PROJECT_DEMO_SCRIPT.md)
- [x] [`docs/KNOWN_LIMITATIONS.md`](KNOWN_LIMITATIONS.md)
- [x] [`docs/FINAL_SUBMISSION_READINESS_REPORT.md`](FINAL_SUBMISSION_READINESS_REPORT.md)
- [x] [`reports/SkillPulse_Academic_Presentation.pptx`](../reports/SkillPulse_Academic_Presentation.pptx) (`14` slides with speaker notes)
- [x] [`data/interim/nlp_manual_eval_template_200.csv`](../data/interim/nlp_manual_eval_template_200.csv) (blank future annotation template)

## 3. Pre-Submission Governance Checks
- [x] Jobspiq CC BY 4.0 and EU Commission ESCO v1.1.1 attribution statements included
- [x] `VERIFICATION_REQUIRED` raw/derived datasets excluded from public redistribution
- [x] Forecasting honestly documented as unavailable (2 snapshots)
- [x] Browser Print / Save as PDF clearly distinguished from unimplemented downloadable PDF/Excel exports
