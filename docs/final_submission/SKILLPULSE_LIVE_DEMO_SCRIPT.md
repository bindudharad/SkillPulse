# SKILLPULSE – LIVE FACULTY DEMO SCRIPT (5–7 MINUTES)

## Pre-Demo Startup (30 Seconds Before Presentation)
Open two PowerShell terminals in `C:\Projects\SkillPulse`:

**Terminal 1 — Start Flask ML Backend (`http://127.0.0.1:5000`):**
```powershell
.\scripts\start_backend.ps1
```

**Terminal 2 — Start React + Vite Frontend (`http://127.0.0.1:5173`):**
```powershell
cd frontend
npm run dev
```

*(Optional verification before entering the room: `$env:LOKY_MAX_CPU_COUNT="4"; .\.venv\Scripts\python.exe -m pytest tests/ -v` → **27 passed**.)*

---

## Minute-by-Minute Demo Walkthrough

### Minute 0:00–1:00 — Overview & Data Foundation (`http://127.0.0.1:5173/`)
1. Open `/` and highlight the clean landing header (`HOW I KNOW IT WORKS`, `STATUS`, `TRY IT ↓`) and animated hero (`32,438` jobs, `18,468` ESCO skills, `304` Indian cities).
2. Scroll smoothly past the archival showcase cards, 6-step pipeline grid, and interactive **3D Skill Universe** (hover/tilt to show live 3D interaction) to the live KPI cards (`32,438` postings, `19.66%` disclosed salary rate, `95.08%` geocode match rate).

### Minute 1:00–2:30 — Live ML Model 1: AI Tech Salary Estimator (`/salaries`)
1. Click **Salaries** in the workspace navbar (note how the inner navbar cleanly displays all workspaces without Overview).
2. Point out the **Disclosure & Selection Bias Caveat** (`6,376` disclosed jobs).
3. In the **AI Tech Salary Estimator**, select:
   - Role: `Data Engineer` · City: `Bangalore` · Exp: `3–6 yrs` · Mode: `Hybrid` · Skills: `Python`, `SQL`, `AWS`.
4. Click **"Predict Salary (LPA)"** → show the live Flask response:
   - **`₹17.34 LPA`** with **80% Calibrated Conformal Band `₹10.96 – ₹27.64 LPA`**, `LGBMRegressor_Tuned v1.0.0`, `Test MAE ₹3.6631 LPA`, `R² 0.6273`, `Matched ESCO Skills: 3`.
5. Explain to faculty: *"This is live `.joblib` inference — not static lookup — trained with `log1p/expm1` and `GroupKFold` so reposted jobs never leak across train and test."*

### Minute 2:30–3:45 — Live ML Model 2: Skill-to-Role Recommender (`/roles`)
1. Click **Roles** in the navbar.
2. In the **Skill-to-Role Recommender**, keep `Python`, `SQL`, `AWS`, `Spark` (`2–5 yrs`, `Hybrid`) and click **"Recommend Roles"**.
3. Show live Top-3 output: **#1 `Data Engineer` (`59.5%`)**, **#2 `Software Engineer` (`16.5%`)**, **#3 `Other Tech` (`10.7%`)** (`Top-3 Accuracy = 91.3%`, `Macro-F1 = 0.5663`).
4. Emphasize: *"Job titles were strictly excluded from training to prevent rule-based target leakage."*

### Minute 3:45–4:45 — Live ML Model 3: K-Means Skill Clustering (`/clustering`)
1. Click **Clusters** in the navbar.
2. Show the 5-cluster scatter plot (`K=5`, `Silhouette = 0.2549`, `Multi-seed ARI = 0.9755`, `1,350` skills) and click any cluster row (`Core Broad-Market Skills`, `Higher-Compensation Specialized Skills`, `Entry-Level Accessible Skills`) to filter live.

### Minute 4:45–5:45 — Model Performance, Registry & Honesty (`/models` & `/forecasting`)
1. Click **ML Models** (`/models`): show the dynamic disk-verified Model Registry (`3 trained`, `1 experimental work_mode_classifier`, `1 blocked skill_forecaster`), both algorithm comparison tables, Top 12 Salary Features, and transparent Per-Role F1 table (explicitly pointing out `Product Manager` `n=9` `F1=0.00`).
2. Click **Forecast** (`/forecasting`): show the honest `2 / 18` monthly snapshot gate and explain why SkillPulse refuses to fabricate SARIMAX forecasts without genuine longitudinal history.

### Minute 5:45–6:15 — Wrap-Up
- Summarize: 3 deployed models, 27/27 automated tests passing, full scientific transparency, ready for Q&A.
