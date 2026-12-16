# SKILLPULSE – FACULTY VIVA QUESTIONS & ANSWERS (32 Q&As)

### Project Motivation & ML Core
1. **Why did you choose SkillPulse?**  
   Indian tech students and hiring teams face noisy job portals and hype-driven skill advice. SkillPulse turns `32,438` real Indian tech postings into standardized ESCO intelligence and live ML predictions.
2. **What makes this a genuine Machine Learning project rather than just a BI dashboard?**  
   Three trained, saved `.joblib` pipelines (`LGBMRegressor_Tuned` for salary regression, `LGBMClassifier_Balanced` for 19-class role recommendation, and `KMeans(k=5)` for skill segmentation) perform real-time inference via Flask POST/GET endpoints, backed by leakage-free `GroupKFold` CV, algorithm comparisons, and held-out test metrics.
3. **Why did you use these specific datasets?**  
   `SRC-06` (`jobs_cleaned.csv`, `32,438` jobs) provides broad coverage across 19 Indian tech roles and `6,376` disclosed salaries; `SRC-12` (Tabiya ESCO v1.1.1) standardizes skills; `SRC-10` provides WGS84 Indian city coordinates; `SRC-02` (`2,653` June 2025 salaries) serves as an independent external domain-shift test set; and `SRC-07` (Jobspiq CC BY 4.0) anchors longitudinal benchmarks.
4. **Why didn't you merge `SRC-01`, `SRC-05`, and `SRC-06` for more rows?**  
   Our lineage audit proved they originate from the exact same Sept–Oct 2025 Naukri scrape. Merging them would create massive data duplication and train/test leakage.

### Data Engineering & NLP
5. **What is ESCO v1.1.1 and why did you use it?**  
   ESCO (European Skills, Competences, Qualifications and Occupations) is an open international taxonomy (`13,896` skills). Mapping raw tags (e.g., `"python3"`, `"Python"`, `"core java"`) to canonical IDs prevents fragmentation across synonyms.
6. **How did you ensure training and inference use identical skill mappings?**  
   `ml/data_pipeline.py` resolves `14` colliding `canonical_skill_id`s and indexes all aliases from `skill_taxonomy_mapping.csv`, so user inputs like `"Python"` resolve to `key_12387` identically to training.
7. **What hidden data quality issue did you discover in `company_rating`?**  
   `9,474` rows (`29.2%`) had `company_rating == 0.0` alongside `company_reviews_count == 0`—a sentinel for unrated companies, not a 0-star rating. We converted `0 -> NaN` and added an explicit `has_company_rating` binary indicator.
8. **How did you protect privacy (PII)?**  
   `scripts/redact_pii.py` scrubbed emails, Indian phone numbers, and URLs into `data/interim/pii_redacted/`, and the Flask backend serves only curated, non-PII tables.
9. **What feature engineering did you perform?**  
   Experience midpoint/span/fresher indicator, WGS84 coordinates + city tiers, `log1p` company reviews, skill counts, 13 ESCO domain counts/shares, and TF-IDF canonical skill vectors (`ColumnTransformer`).

### Salary Prediction (Model 1)
10. **Why did you use `log1p` / `expm1` target transformation for salary?**  
    Raw `salary_lpa` is heavily right-skewed (`skew = 3.33`, max `250 LPA`). Under `log1p`, skewness drops to `0.05` (nearly symmetric), stabilizing tree/linear loss and preventing extreme outliers from dominating RMSE.
11. **Why did LightGBM (`LGBMRegressor_Tuned`) win over Ridge, Random Forest, and XGBoost?**  
    Gradient-boosted leaf-wise trees naturally model non-linear interactions between sparse TF-IDF skills, experience, role, and city. It achieved the lowest 5-fold `GroupKFold` CV RMSE (`5.667 LPA`) and held-out test `R² = 0.6273`, `MAE = ₹3.6631 LPA`.
12. **What is `GroupKFold` / `GroupShuffleSplit` and why was it mandatory?**  
    Even with unique `job_id`s, `286` extra rows in the salary subset shared identical `(company_name, normalized_title, normalized_city)`. Grouping by that composite key ensures **0 group overlap** between train and test, preventing repost leakage.
13. **What are MAE, RMSE, MdAE, and R²?**  
    - **MAE (`₹3.66 LPA`):** Average absolute error in Lakhs/year.  
    - **RMSE (`₹6.04 LPA`):** Root mean squared error (penalizes large misses more heavily).  
    - **MdAE (`₹1.81 LPA`):** Median absolute error—half of test predictions are within `₹1.81 LPA`.  
    - **R² (`0.6273`):** Explains `62.73%` of variance in held-out Indian tech salaries.
14. **How did you compute the 80% salary prediction interval?**  
    Using out-of-fold CV log-space residual quantiles (`10th` and `90th` percentiles) inverted via `expm1`. On the untouched test set, empirical coverage was **`78.93%`** (well-calibrated to nominal `80%`).
15. **What happened when you tested the salary model without company features and on external `SRC-02`?**  
    Omitting company metadata (simulating live Estimator API) only changed test `R²` from `0.6273` to `0.6105` (`MAE 3.80 LPA`). On completely independent June 2025 `SRC-02` (`n=2,653`), Model 1A achieved `R² = 0.3837` (`MAE 5.27 LPA`), transparently quantifying cross-source domain shift.
16. **Why does the salary page display a disclosure caveat?**  
    Only `19.66%` (`6,376 / 32,438`) of postings disclose salary, creating selection bias (senior/FAANG packages are often undisclosed).

### Skill-to-Role Classification (Model 2)
17. **Why did you exclude `normalized_title` from the Role Classifier?**  
    `role_category` was originally derived from job titles via keyword rules. Including `normalized_title` would be 100% target leakage. Excluding it forces the model to learn real skill-to-role patterns.
18. **Why is Macro-F1 your primary metric instead of Accuracy?**  
    `Software Engineer` alone is `51.4%` of all jobs (`DummyClassifier` gets `51.4%` accuracy with `0.0357` Macro-F1!). Macro-F1 weights all 19 roles equally so minority roles cannot be hidden.
19. **How well does the Skill-to-Role Recommender perform?**  
    `LGBMClassifier_Balanced` achieved held-out **Macro-F1 `0.5663`**, **Weighted-F1 `0.6723`**, **Top-1 `65.96%`**, and **Top-3 `91.29%`** across 19 roles without ever seeing job titles.
20. **Why is `Product Manager` F1 equal to `0.00`?**  
    Only `45` total postings (`9` in the held-out test set) exist in the dataset, and PM postings lack a unique technical-skill fingerprint. We surface this transparently in `/models` rather than hiding it.

### K-Means & Work Mode (Models 3 & 4)
21. **Why use K-Means clustering on skills?**  
    Unsupervised K-Means (`k=5`, `1,350` eligible skills) discovers natural market archetypes (Core Broad-Market, Cross-Role Generalist, Higher-Compensation Specialized, Entry-Level Accessible, Domain-Specific) without manual thresholds.
22. **Why is Silhouette `0.2549` acceptable, and how did you verify stability?**  
    Real labor-market skill features form continuous gradients rather than isolated islands. Multi-seed **Adjusted Rand Index (ARI) = `0.9755`** confirms the 5 clusters are highly reproducible across random seeds.
23. **What leakage did you catch in the Work Mode Classifier, and why wasn't it deployed?**  
    Initially `Remote-F1` was `0.9973` because Naukri encodes Remote jobs' city as `"Remote"`. After removing location leakage, `Remote-F1` dropped to `0.2188` (`Macro-F1 = 0.5189`), below our `0.55 / 0.30` gate. We documented it as `experimental` instead of deploying a weak model.

### Forecasting & Emerging Skills
24. **Why is SARIMAX forecasting gated instead of showing predicted charts?**  
    `jobspiq_snapshots.csv` currently has only `2` dates (`2026-10-18`, `2026-11-01`). Fitting SARIMAX on 2 points is statistically invalid. We enforce an `18`-month minimum gate and built `ml/forecasting.py` to validate & ingest future monthly snapshots automatically.
25. **Why didn't you train an Emerging Skill Classifier?**  
    Emerging skills require genuine forward growth labels (`demand(t+6m) / demand(t)`). Fabricating labels from a 20-day cross-section would be dishonest; `ml/emerging_skills.py` is implemented and tested to unlock once `>= 8` monthly snapshots exist.

### Full-Stack Architecture & Testing
26. **How does Flask communicate with React?**  
    React (`axios` in `frontend/src/api/client.js`) sends `GET`/`POST` JSON requests to `http://127.0.0.1:5000/api/*` with restricted CORS (`localhost:5173` / `127.0.0.1:5173`).
27. **How are live predictions generated without reloading models on every request?**  
    `salary_ml_service.py`, `role_ml_service.py`, and `clustering_service.py` use `@lru_cache(maxsize=1)` to load `.joblib` pipelines once into memory and validate every request payload before inference.
28. **How does `/api/ml/models/status` work?**  
    `ml/registry.py` dynamically inspects `.joblib` files, metadata JSONs, evaluation reports, and snapshot row counts on disk—never returning hardcoded statuses.
29. **What dependency issue did you solve in the Python environment?**  
    `pyarrow 14.0.2` was compiled against NumPy 1.x and crashed under `numpy 2.2.6`, while `pytest-asyncio 0.23.3` conflicted with `pytest 8.4.2`. We created a project-local `.venv` and upgraded only `pyarrow 25.0.1` and `pytest-asyncio 1.5.0`.
30. **How did you test the complete system?**  
    `27 / 27` automated `pytest` tests (data engineering, leakage checks, fresh-process model loading, API endpoints, forecasting gate), `0` ESLint errors, clean Vite production build, and live full-stack browser E2E verification across all pages.
31. **How did you prevent unseen cities or skills from crashing live API predictions?**  
    `OneHotEncoder(handle_unknown="ignore")` and `TfidfVectorizer` gracefully ignore unseen tokens; unknown cities map to `"other"` with median-imputed coordinates; unmatched skills are returned transparently in `unmatched_skills`.
32. **What is the single highest-impact next step after this semester?**  
    Automate monthly collection of Jobspiq CC BY 4.0 snapshots via `ml/forecasting.py::ingest_snapshot_file()` for 16 months to unlock SARIMAX forecasting and supervised emerging-skill classification.
