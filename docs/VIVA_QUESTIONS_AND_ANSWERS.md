# SkillPulse — Academic Viva Questions & Answers (42 Q&As)

All answers below are grounded strictly in the actual implemented codebase, datasets, saved ML model, and QA test results inside `C:\Projects\SkillPulse`.

---

## 1. Project Overview
1. **What is SkillPulse and what problem does it solve?**  
   SkillPulse is a Data Science, NLP, Machine Learning, and full-stack web analytics platform that analyzes technical skill demand across `32,438` cleaned Indian technology job postings (`19` roles, `304` geocoded cities), helping students and analysts make data-driven skill decisions instead of relying on anecdotes.
2. **What is the end-to-end architecture of SkillPulse?**  
   Immutable raw sources (`sources/`) → Python preprocessing, PII redaction, ESCO normalization & deduplication (`scripts/`) → canonical processed CSVs (`data/processed/`) + fitted K-Means `.joblib` pipeline (`models/saved_models/`) → 19-route Flask REST API (`backend/`) → React 18 + Vite 5 light-neumorphic SPA (`frontend/`).
3. **Why did you keep `sources/` separate from `data/processed/`?**  
   To preserve immutable provenance and reproducibility. `scripts/verify_storage.py` verifies all `166` original files in `sources/` and `39/39` canonical SHA-256 hashes so raw data is never altered.

## 2. Problem Statement
4. **What are the biggest data-quality challenges in Indian job-portal data?**  
   Duplicate job–skill links (`1,847` removed), recruiter PII inside descriptions (`6,662` emails, `11,172` Indian phones), malformed city coordinates, `80.34%` undisclosed salaries, and inconsistent skill naming.
5. **How does SkillPulse differ from a static Kaggle notebook?**  
   SkillPulse adds automated PII redaction, ESCO taxonomy normalization, SHA-256 governance, a persisted `scikit-learn` inference pipeline with error handling, a 19-route REST API, an interactive responsive dashboard, and `17` automated pytest checks.

## 3. Dataset Sources
6. **Which datasets power SkillPulse?**  
   Primary corpus: `32,438` Naukri Indian tech postings (`jobs_cleaned.csv`). Benchmarks: two Jobspiq India snapshots (`2026-10-18`, `2026-11-01`, CC BY 4.0). Taxonomy: EU Commission ESCO v1.1.1 (`98,319` labels). Geography: `india-edu-cities-data` (`city-coords.json`, `india_cities.csv`, MIT).
7. **Why are Jobspiq and Naukri datasets NOT combined?**  
   Naukri is posting-level microdata (`32,438` individual jobs), whereas Jobspiq provides aggregate multi-board skill summaries (`76` benchmark skills). Combining them would corrupt the denominator and double-count postings.
8. **Why wasn't the supplementary 23,201-row 2026 Data/AI dataset merged into the primary corpus?**  
   It covers only 6 Data/AI roles, whereas the primary Naukri corpus covers 19 broad technology roles. Merging them would artificially over-represent Data/AI skills relative to software, QA, and cloud roles.

## 4. Data Preprocessing
9. **How do you handle duplicate skills?**  
   `scripts/deduplicate_skill_relationships.py` deduplicates on `(job_id, canonical_skill_id)` after alias/ESCO normalization, reducing `241,109` raw links to `239,262` unique job–skill relationships (`0` duplicates remaining).
10. **How do you guarantee pipeline reproducibility?**  
    Fixed random seeds (`random_state=42`), deterministic scripts, SHA-256 dataset fingerprints logged inside `skill_demand_model_metadata.json`, and `scripts/verify_storage.py`.

## 5. NLP and ESCO
11. **Why is NLP described as rule-based extraction rather than a trained neural network?**  
    `scripts/extract_skills_nlp.py` uses deterministic phrase/dictionary matching, word-boundary regexes, alias mapping, and ESCO v1.1.1 lookup (`66,230` mentions across `18,563` jobs). Calling it a trained deep-learning NER model would be scientifically dishonest.
12. **What is ESCO and what was your match rate?**  
    ESCO (European Skills, Competences, Qualifications and Occupations, v1.1.1) is the European Commission's multilingual skill taxonomy. `56,020` of `239,262` links (**`23.41%`**) matched ESCO directly; unmatched modern tech tools (e.g., newer frameworks) were preserved as clean canonical tokens rather than dropped.
13. **Your NLP report mentions F1 = 1.0000 on 12 descriptions—does that prove 100% accuracy?**  
    No. That 12-description test is strictly a small pilot sanity check, not proof of universal 100% precision or recall. We created a blank template (`data/interim/nlp_manual_eval_template_200.csv`) for future 200+ description human annotation.

## 6. Skill Demand Calculation
14. **How is Skill Demand Share (%) calculated?**  
    `(Unique relevant jobs mentioning the skill / Total relevant jobs in the active filter scope) × 100`. For Python globally: `4,959 / 32,438 = 15.29%`.
15. **Why don't skill demand percentages sum to 100%?**  
    Because a single job posting typically requires multiple skills (e.g., Python + SQL + AWS simultaneously).
16. **What happens to the denominator when a user filters by City = Bangalore?**  
    The denominator dynamically switches to Bangalore's `9,415` tech jobs so demand percentages stay mathematically valid for that city.

## 7. Geographic Analysis
17. **How did you map Indian cities to coordinates?**  
    `scripts/normalize_city_coordinates.py` normalized aliases (e.g., `Bengaluru -> bangalore`) against `city-coords.json` + `india_cities.csv`, matching `30,841 / 32,438` postings (**`95.08%`**) across `304` cities.
18. **What happened to the remaining 4.92% of postings?**  
    `161` ambiguous multi-state city names and `1,436` unmatched strings were excluded from map markers rather than assigned guessed coordinates.

## 8. Salary Analysis
19. **Why are missing salaries NOT converted to zero?**  
    Zero implies an unpaid job, which would severely drag down means, medians, and K-Means centroids. Missing salaries are strictly preserved as `NaN` in all tables and imputed only inside the fitted `SimpleImputer(strategy="median")` step of the K-Means pipeline.
20. **What does the 19.66% salary disclosure rate imply?**  
    Only `6,376` of `32,438` postings disclose salary (median `₹9.0 LPA`). Because `80.34%` are undisclosed, salary insights reflect the disclosed subset and may carry employer self-selection bias; therefore, SkillPulse always displays disclosure sample counts (`n`).
21. **Why do you require `disclosed_salary_count >= 5` per skill for K-Means salary features?**  
    To avoid noisy medians computed from 1–4 postings; `431` of `1,350` clustered skills have `< 5` disclosed salaries and retain `NaN` prior to pipeline median imputation.

## 9. K-Means Clustering
22. **Why did you use K-Means?**  
    Skill demand segmentation has no ground-truth labels, making it an unsupervised learning problem. K-Means is fast, scalable, deterministic with fixed `random_state=42` and `n_init=20`, and yields directly interpretable centroids across our 8 standardized numerical features.
23. **What is the unit of observation in your K-Means model?**  
    One eligible canonical skill (`1,350` skills appearing in at least `25` distinct job postings).
24. **What are the 8 features used to train K-Means?**  
    `log_job_count`, `demand_pct`, `role_coverage_pct`, `city_coverage_pct`, `median_salary_lpa`, `mean_min_experience`, `fresher_share_pct`, and `remote_hybrid_share_pct`.
25. **Why did you apply `log1p` to `job_count` and `StandardScaler` to all features?**  
    `job_count` is heavily right-skewed (`25` to `4,959`), so `log_job_count` compresses extreme volume outliers. `StandardScaler` ensures Euclidean K-Means distances are not dominated by larger-scale features like percentages vs experience years.
26. **Did you train K-Means on PCA coordinates?**  
    No. K-Means was trained on the full 8-dimensional standardized feature space. 2D PCA (`64.93%` variance explained) is used strictly for 2D plotting.

## 10. Model Evaluation
27. **Why did you choose 5 clusters when K=2 has a higher Silhouette Score (`0.3238` vs `0.2549`)?**  
    $K=2$ creates only a coarse binary split (`308` vs `1,042` skills) that lumps together core languages, high-paying niche AI tools, and fresher skills. Among multi-segment solutions ($K \ge 3$), $K=5$ achieves the local Silhouette peak (`0.2549`), sits at the inertia elbow (`4,992.21`), avoids micro-clusters (`min = 35`), and yields 5 actionable market segments with `0.9755` multi-seed stability.
28. **What does a Silhouette Score of `0.2549` mean?**  
    Silhouette ranges from `-1` to `+1`. On naturally continuous, overlapping real-world job-market data, `0.2549` indicates moderate, meaningful cluster structure rather than artificially separated islands, corroborated by Calinski-Harabasz (`391.18`), Davies-Bouldin (`1.2431`), and `0.9755` ARI stability.
29. **What is the difference between ARI and classification accuracy?**  
    Classification accuracy compares predictions against external ground-truth labels (which do not exist in unsupervised clustering). Adjusted Rand Index (ARI) measures agreement between two clusterings; our `0.9755` mean ARI across 4 random seeds (`7, 21, 99, 123`) proves the 5 clusters are highly reproducible.
30. **Why are your cluster labels cross-sectional instead of "Emerging" or "Future-Proof"?**  
    Because the primary Naukri dataset is cross-sectional. Temporal labels like "emerging" or "future-proof" would be scientifically invalid without multi-month longitudinal data.
31. **How did you verify that the saved `.joblib` model works outside the training script?**  
    `tests/test_skill_clustering.py` spawns an isolated Python subprocess that loads `models/saved_models/skill_demand_kmeans.joblib` and asserts `1,350 / 1,350` (`100%`) exact prediction agreement with `skill_cluster_assignments.csv`.

## 11. Flask Backend
32. **How does Flask communicate with React?**  
    Flask serves `19` JSON REST endpoints on `http://127.0.0.1:5000/api/*` (with restricted localhost CORS). React uses Axios (`frontend/src/api/client.js`) through Vite's `/api` proxy on `http://127.0.0.1:5173`.
33. **What happens if the saved `.joblib` model file or cluster CSVs are missing or corrupted?**  
    `load_saved_kmeans_pipeline()` raises explicit `FileNotFoundError` / `RuntimeError`, and `GET /api/ml/skill-clusters` returns graceful `HTTP 200 {available: false, error: ...}` so React renders an `EmptyState` without crashing Flask or breaking `/api/overview`.
34. **How fast is the backend under load?**  
    Warm responses across all `19` routes range from `4.0 ms` to `102.2 ms`, and a 10-thread simultaneous request test returned `10/10` `HTTP 200`.

## 12. React Frontend
35. **How did you optimize frontend performance and responsiveness?**  
    All 8 secondary routes are lazy-loaded (`React.lazy`), global filters share state via `FilterContext`, reduced-motion preferences are respected (`@media (prefers-reduced-motion: reduce)`), and all `10` viewports (`320×640` through `1920×1080`) pass with `0px` horizontal overflow.
36. **Does SkillPulse support PDF or Excel export?**  
    It supports **Browser Print / Save as PDF** via a dedicated `@media print` stylesheet and topbar Print button. Dedicated server-generated downloadable PDF and Excel `.xlsx` exports are honestly documented as not implemented.

## 13. Security & Privacy
37. **How did you verify no personal data (PII) leaks to the frontend?**  
    First, `scripts/redact_pii.py` scrubbed all `6,662` emails and `11,172` Indian phones from interim files. Second, automated regex scans confirmed **`0` PII hits** across all `19` live Flask API responses.
38. **What licensing restrictions apply to your datasets?**  
    Jobspiq (`CC BY 4.0`), EU ESCO v1.1.1 (`CC BY 4.0`), and MIT packages are properly attributed. Primary Naukri/Kaggle datasets and local Tabiya packaging remain `VERIFICATION_REQUIRED` and are strictly excluded from public redistribution.

## 14. Forecasting Limitations
39. **Why is SARIMAX forecasting currently unavailable?**  
    Only `2` Jobspiq snapshots exist (`2026-10-18` and `2026-11-01`, 14 days apart). Fitting SARIMAX or Prophet on 2 points would be statistically invalid; SkillPulse therefore enforces `available: false` until `12–24+` consistent monthly snapshots are collected.
40. **How would you evaluate SARIMAX once sufficient monthly data is collected?**  
    Using strict chronological train/validation splits (no random shuffling) evaluated by Mean Absolute Error (MAE), Root Mean Squared Error (RMSE), and naive-baseline comparison.

## 15. Future Enhancements
41. **What are the top three engineering improvements planned next?**  
    (1) Scheduled monthly Jobspiq snapshot ingestion via `scripts/import_jobspiq_snapshot.py` to unlock SARIMAX forecasting, (2) 200+ description manual NLP benchmark and domain-adapted NER, and (3) dedicated downloadable PDF/Excel export endpoints.
42. **What makes SkillPulse ready for academic demonstration today?**  
    Every statistic, ML cluster, API response, and UI view is traced to verified real data, passes `17/17` automated pytest tests, `0` ESLint errors, clean Vite build, and `10/10` viewport checks with zero critical/high/medium defects.
