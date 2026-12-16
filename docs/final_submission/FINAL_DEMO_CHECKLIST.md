# SKILLPULSE – FINAL FACULTY DEMO CHECKLIST

Use this 5-minute verification checklist immediately before demonstrating SkillPulse to faculty:

## Pre-Flight Checks
- [ ] Terminal 1 running Flask backend: `.\scripts\start_backend.ps1` → `http://127.0.0.1:5000/api/health` returns `200 OK`.
- [ ] Terminal 2 running React frontend: `cd frontend; npm run dev` → opens cleanly at `http://127.0.0.1:5173/`.
- [ ] Automated test baseline green: `$env:LOKY_MAX_CPU_COUNT="4"; .\.venv\Scripts\python.exe -m pytest tests/ -v` → **27 / 27 passed**.

## 10-Step Live Faculty Demonstration Flow
1. **Overview (`/`):** Show minimal 3-item landing bar, `"TECHNICAL SKILLS ANALYZED THROUGH DATA*"`, 32,438 cleaned job records, 18,468 project-normalized skill records, 3D Skill Universe, and `Geocoded City Distribution`.
2. **Skill Explorer (`/explorer`):** Search `Python` or `AWS` to inspect normalized demand share, domain, and co-occurring skills.
3. **K-Means Clusters (`/clustering`):** Show `K = 5`, **Silhouette = `0.2549`**, **ARI = `0.9755`**, `1,350` skills clustered (exact match with Overview and ML Models).
4. **Live Salary Estimator (`/salaries`):** Enter `Data Engineer`, `Bangalore`, `3–6 yrs`, `Hybrid`, skills `Python, SQL, AWS` → click **Predict Salary (LPA)** → live output **`₹14.08 LPA`** (`80% Calibrated Band: ₹8.91 – ₹22.90 LPA`, `XGBRegressor_Tuned v1.1.0`, `Test MAE ₹3.773 LPA`, `R² 0.6114`).
5. **Live Skill-to-Role Recommender (`/roles`):** Enter skills `Python, SQL, Machine Learning, Pandas, TensorFlow, AWS`, `2–3 yrs`, `Hybrid` → click **Recommend Roles** → live Top-3: **#1 `Data Scientist` (`86.8%`)**, **#2 `ML / AI Engineer` (`10.7%`)**, **#3 `Other Tech` (`1.6%`)** (labeled `Model Score`, zero job-title leakage).
6. **Model Performance (`/models`):** Show live disk-verified registry (`3 trained`, `1 experimental work_mode_classifier`, `1 blocked skill_forecaster`), algorithm comparison tables, Top 12 Salary Features, and all 19 Per-Role F1 rows (including rare `Product Manager` `n=9`).
7. **Forecasting (`/forecasting`):** Explain the honest `2 snapshot dates available (18 October 2026 – 1 November 2026, 14-day interval)` vs `18 consistent monthly observations required` gate.
8. **Geography (`/geography`):** Show `Geocoded City Distribution` across 304 verified Indian cities.
9. **Data Sources (`/sources`):** Point out dataset provenance, licenses (`ESCO v1.1.1`, `Jobspiq CC BY 4.0`, `MIT`), and PII governance.
10. **Q&A:** Refer to `docs/final_submission/SKILLPULSE_VIVA_QUESTIONS.md`.
