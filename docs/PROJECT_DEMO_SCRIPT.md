# SkillPulse — 7–10 Minute Live Academic Demo Script

**Live URL:** `http://127.0.0.1:5173/` (Backend: `http://127.0.0.1:5000/`)

---

### Minute 0:00 – 1:00 | 1. Introduction & Overview (`/`)
- Open `http://127.0.0.1:5173/`.
- Point out the headline KPIs verified from the cleaned corpus: **`32,438` tech jobs**, **`18,468` canonical skills**, **`239,262` deduplicated job–skill relationships**, **`304` geocoded Indian cities**, and **`₹9.0 LPA`** median disclosed salary.
- Hover/click a node in the interactive **3D Skill Universe** hero (`Python`, `TensorFlow`, `AWS`) and apply the **City filter** (`Bangalore` → updates live to **`9,415` tech jobs**).

### Minute 1:00 – 2:15 | 2. Skill Explorer (`/explorer` or `/skills`)
- Navigate to **Skill Explorer** (`/explorer`, or demonstrate the `/skills` alias).
- Show **Python**: **`4,959` job postings (`15.29%` demand share)** and **`₹18.0 LPA`** median disclosed salary.
- Search for **`Docker`** → updates live to **`666` postings (`₹17.0 LPA`)**. Emphasize that skill extraction uses **rule-based + ESCO v1.1.1 normalization**, clearly separate from the ML model.

### Minute 2:15 – 3:15 | 3. Skill Trends (`/trends`)
- Open **Skill Trends** (`/trends`) and toggle **`Docker`** to compare skills across the two Jobspiq benchmark snapshots (`2026-10-18` and `2026-11-01`).
- Note that Jobspiq aggregate benchmarks are kept strictly separate from Naukri posting-level counts so denominators are never mixed.

### Minute 3:15 – 4:15 | 4. Geographic Analysis (`/geography` or `/cities`)
- Open **Geographic Analysis** (`/geography`).
- Highlight **`30,841` geocoded postings (`95.08%` match rate)** across `304` Indian cities (`Bangalore`, `Hyderabad`, `Pune`, `Chennai`, `Mumbai`, `Delhi NCR`) and explain that `161` ambiguous and `1,436` unmatched records are transparently excluded rather than invented.

### Minute 4:15 – 5:15 | 5. Role Analysis (`/roles`)
- Open **Role Analysis** (`/roles`) and select **`ML / AI Engineer`** among the `19` technology role categories to show role-specific skill demand rankings.

### Minute 5:15 – 6:15 | 6. Salary Insights (`/salaries`)
- Open **Salary Insights** (`/salaries`).
- Emphasize scientific rigor: only **`6,376` of `32,438` postings (`19.66%`)** disclose salary. Missing salaries are **never converted to `0`**, and every salary statistic reports its sample size.

### Minute 6:15 – 8:00 | 7. Trained K-Means Clustering Model (`/clustering`)
- Open **Skill Clustering** (`/clustering`), served live from `GET /api/ml/skill-clusters` backed by the saved `skill_demand_kmeans.joblib` pipeline.
- Walk through the verified evaluation metrics:
  - **`1,350` eligible canonical skills** (`job_count >= 25`) across **8 engineered features**
  - **Selected $K = 5$** (evaluated $K = 2 \dots 10$)
  - **Silhouette Score = `0.2549`**, **Inertia = `4,992.21`**, **Multi-Seed Stability ARI = `0.9755`**
- Show all **5 cross-sectional cluster labels** in the interactive scatter plot legend and click **`C3: Core Broad-Market Skills`** (`35` skills: Python, Java, SQL, CSS, C#, JavaScript) vs **`C0: Higher-Compensation Specialized Skills`** (`216` skills, `₹18.0 LPA` median: airflow, generative ai, pytorch) vs **`C4: Entry-Level Accessible Skills`** (`220` skills, `51.49%` fresher share).

### Minute 8:00 – 9:00 | 8. Honest Forecasting Readiness (`/forecasting`) & Data Sources (`/sources`)
- Open **Forecasting** (`/forecasting`): explain why SARIMAX is **intentionally unavailable** — only 2 snapshots (`2026-10-18`, `2026-11-01`) exist, and fabricating historical months would violate data-science integrity.
- Briefly show **Data Sources** (`/sources`) and mention **browser Print / Save as PDF** (`@media print`) while noting that dedicated server-side PDF/Excel export is future work.

### Minute 9:00 – 10:00 | 9. Conclusion & Q&A
- Summarize verified engineering quality: `17/17` automated pytest tests passing, `0` PII in all 19 API endpoints, `39/39` SHA-256 dataset hashes verified, and full cross-device responsiveness.
