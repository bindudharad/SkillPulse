# SkillPulse — Documentation Source of Truth & Audit Registry

**Audit Date:** `2026-11-30`  
**Project Root:** `C:\Projects\SkillPulse`

This document establishes which files represent the **authoritative final project state** and which files are preserved as **historical development snapshots**.

---

## 1. Documentation Audit Summary (Discrepancies Identified & Resolved)

| Discrepancy Found | Older / Historical Value | Verified Final Source-of-Truth Value | Resolution |
| :--- | :--- | :--- | :--- |
| **Frontend UI Design** | Dark-mode dashboard (`FINAL_PROJECT_REPORT.md`, `DEVELOPMENT_BASELINE.md`) | Light-neumorphic React 18 + Vite 5 UI (`#e9eef5`, blue/violet/mint, Manrope/DM Sans, 3D orbital hero) | Rewrote `FINAL_PROJECT_REPORT.md`; tagged `DEVELOPMENT_BASELINE.md` as historical |
| **Flask API Route Count** | `17` endpoints (`FINAL_PROJECT_REPORT.md`, `TESTING_REPORT.md`) | **`19` unique registered Flask API routes** (verified via `app.url_map`; `22` API test scenarios) | Updated all authoritative docs; tagged `TESTING_REPORT.md` as historical |
| **K-Means Script & Model Artifact** | `scripts/train_kmeans.py` → `models/saved_models/kmeans/` (`KMEANS_EVALUATION_REPORT.md`) | **`scripts/train_skill_clustering.py` → `models/saved_models/skill_demand_kmeans.joblib`** | Updated authoritative docs; tagged `KMEANS_EVALUATION_REPORT.md` as historical prototype |
| **K-Means Silhouette & Cluster Sizes** | Silhouette `0.2525`; sizes `215 / 245 / 229 / 35 / 626` | **Silhouette `0.2549`**, Calinski-Harabasz `391.18`, Davies-Bouldin `1.2431`, Inertia `4,992.21`, Mean ARI `0.9755`; sizes **`C0=216, C1=242, C2=637, C3=35, C4=220`** (total `1,350`) | Recalculated directly from `.joblib` + `skill_cluster_assignments.csv`; reconciled across all docs |
| **Automated Test Count** | `9` tests (`TESTING_REPORT.md`) | **`17` automated pytest tests** (`8` in `test_skill_clustering.py` + `9` in `test_skillpulse.py`) | Updated across all final reports |
| **Frontend Build & Mobile QA** | Blocked by uninstalled `node_modules` (`TESTING_REPORT.md`); `BUG-07` partial (`430px`/`375px`) | `npm run lint` (`0` errors), `vite build` (`PASSED`), **`10/10` viewports PASS** (`320×640` through `1920×1080`) | Documented in `FINAL_DEMONSTRATION_READINESS_REPORT.md` & `UI_UX_AND_RESPONSIVENESS_REPORT.md` |
| **PDF / Excel Export Claims** | Generic "Print / PDF Export" (`TEST_CASES.md`) | **Browser Print / Save as PDF** (`@media print`) = **IMPLEMENTED**; Dedicated downloadable PDF & Excel `.xlsx` exports = **NOT IMPLEMENTED** | Reconciled in `TEST_CASES.md`, `PROJECT_FEATURE_INVENTORY.md`, `KNOWN_LIMITATIONS.md` |

---

## 2. Authoritative Final Documents (Use These for Submission & Viva)

| Document | Purpose |
| :--- | :--- |
| [`docs/FINAL_PROJECT_REPORT.md`](FINAL_PROJECT_REPORT.md) | Master 37-section university-level project report |
| [`docs/FINAL_SUBMISSION_READINESS_REPORT.md`](FINAL_SUBMISSION_READINESS_REPORT.md) | Final submission sign-off & verified status |
| [`docs/ABSTRACT_AND_KEYWORDS.md`](ABSTRACT_AND_KEYWORDS.md) | Formal academic abstract and keywords |
| [`docs/ACADEMIC_PROJECT_EXPLANATION.md`](ACADEMIC_PROJECT_EXPLANATION.md) | Student-friendly technical walkthrough |
| [`docs/VIVA_QUESTIONS_AND_ANSWERS.md`](VIVA_QUESTIONS_AND_ANSWERS.md) | 40+ examiner viva Q&As grounded in actual code & data |
| [`docs/DEMO_GUIDE.md`](DEMO_GUIDE.md) | Exact Windows setup, startup, and health-check guide |
| [`docs/PROJECT_DEMO_SCRIPT.md`](PROJECT_DEMO_SCRIPT.md) | 7–10 minute live academic demonstration script |
| [`docs/KNOWN_LIMITATIONS.md`](KNOWN_LIMITATIONS.md) | Transparent scope boundaries and methodological caveats |
| [`docs/ACADEMIC_DATA_USAGE_AND_ATTRIBUTION.md`](ACADEMIC_DATA_USAGE_AND_ATTRIBUTION.md) | Licensing, attribution, and redistribution governance |
| [`docs/FINAL_SUBMISSION_CHECKLIST.md`](FINAL_SUBMISSION_CHECKLIST.md) | Submission verification checklist |
| [`docs/ml/MODEL_DEVELOPMENT_REPORT.md`](ml/MODEL_DEVELOPMENT_REPORT.md) | Authoritative K-Means ML training, evaluation & cluster report |
| [`docs/qa/FINAL_DEMONSTRATION_READINESS_REPORT.md`](qa/FINAL_DEMONSTRATION_READINESS_REPORT.md) | Final QA readiness & 10-viewport verification |
| [`reports/SkillPulse_Academic_Presentation.pptx`](../reports/SkillPulse_Academic_Presentation.pptx) | 14-slide academic presentation deck with speaker notes |

---

## 3. Historical Snapshots (Preserved for Audit Trail — Superseded)

- [`docs/DEVELOPMENT_BASELINE.md`](DEVELOPMENT_BASELINE.md) — Early pre-transformation baseline.
- [`docs/TESTING_REPORT.md`](TESTING_REPORT.md) — Earlier 9-test backend snapshot prior to `npm install`.
- [`docs/KMEANS_EVALUATION_REPORT.md`](KMEANS_EVALUATION_REPORT.md) — Earlier Phase 8 prototype clustering run (`0.2525`).
- [`docs/qa/SECURITY_AND_PERFORMANCE_REPORT.md`](qa/SECURITY_AND_PERFORMANCE_REPORT.md) & [`docs/qa/UI_UX_AUDIT.md`](qa/UI_UX_AUDIT.md) — Earlier QA pass, superseded by `SECURITY_REPORT.md`, `PERFORMANCE_REPORT.md`, and `UI_UX_AND_RESPONSIVENESS_REPORT.md`.
