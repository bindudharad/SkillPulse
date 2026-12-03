# SkillPulse — Known Limitations & Scope Boundaries

**Last Verified:** `2026-11-30`

1. **Insufficient Historical Data for Time-Series Forecasting (SARIMAX / Prophet):**
   - Only `2` Jobspiq India snapshots exist (`2026-10-18` and `2026-11-01`, 14 days apart, overlapping rolling windows).
   - No SARIMAX/Prophet model is trained; `/forecasting`, `/api/forecast`, and `/api/forecast/status` truthfully report this limitation. Collecting `12–24+` consistent monthly snapshots is required to enable forecasting.
2. **Salary Disclosure Sample Bias:**
   - Only `6,376` of `32,438` tech job postings (`19.66%`) disclose salary (`431` of `1,350` clustered skills have `< 5` disclosed salaries and rely on median imputation inside `SimpleImputer`). Disclosed figures may not generalize uniformly across non-disclosing employers.
3. **Unmatched & Ambiguous Geographic Records:**
   - `30,841` of `32,438` postings (`95.08%`) matched canonical Indian coordinates; `161` ambiguous and `1,436` unmatched city strings are excluded from map markers rather than assigned invented coordinates.
4. **Cross-Sectional & Unsupervised Nature of K-Means Clusters:**
   - K-Means (`K=5`, `Silhouette=0.2549`, `ARI=0.9755`) segments static cross-sectional demand profiles; it does not predict future growth and has no ground-truth classification accuracy metric.
5. **Rule-Based Skill Extraction vs Trained NLP:**
   - Skill extraction (`scripts/extract_skills_nlp.py`) uses deterministic dictionary matching + ESCO v1.1.1 normalization (`23.41%` direct match), not a fine-tuned neural NER model.
6. **Export Capabilities:**
   - **Supported:** Browser Print / Save as PDF via the built-in `@media print` stylesheet and topbar Print button.
   - **Not Implemented:** Dedicated application-generated downloadable PDF reports and dedicated Excel (`.xlsx`) export endpoints.
7. **Dataset Source & Licensing:**
   - Datasets are curated from public GitHub/Kaggle academic sources preserved untouched under `sources/` with original licenses documented in [`docs/SOURCE_LICENSES.md`](file:///C:/Projects/SkillPulse/docs/SOURCE_LICENSES.md) for academic demonstration use.
8. **Frontend Bundle Size:**
   - The main Vite entry chunk (`index-*.js`, `~652 kB` / `194 kB` gzip) exceeds Vite's default `500 kB` advisory warning due to bundled charting libraries; all 9 route pages are already lazy-loaded.
