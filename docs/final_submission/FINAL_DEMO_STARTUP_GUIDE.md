# SKILLPULSE – FINAL DEMO STARTUP GUIDE

## 1. Exact Startup Commands (Windows PowerShell)

**Terminal 1 — Flask ML Backend (`http://127.0.0.1:5000`):**
```powershell
cd C:\Projects\SkillPulse
.\scripts\start_backend.ps1
```
*(Automatically activates `C:\Projects\SkillPulse\.venv\Scripts\python.exe`, sets `FLASK_DEBUG=false` and `LOKY_MAX_CPU_COUNT=4`, and starts `python -m backend.app`.)*

**Terminal 2 — React + Vite Dashboard (`http://127.0.0.1:5173`):**
```powershell
cd C:\Projects\SkillPulse\frontend
npm run dev
```

## 2. Environment Variables (Optional Overrides, Zero Secrets Required)
- `FLASK_DEBUG=false` (default)
- `SKILLPULSE_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173` (default)
- `VITE_API_BASE_URL=http://127.0.0.1:5000` (default)
- `LOKY_MAX_CPU_COUNT=4` (recommended on Windows for scikit-learn/joblib)

## 3. Quick API Availability Checks
```powershell
Invoke-RestMethod http://127.0.0.1:5000/api/health
Invoke-RestMethod http://127.0.0.1:5000/api/ml/models/status
```

## 4. Verified Demonstration Examples
- **Salary Estimator (`/salaries`):** `Data Engineer`, `Bangalore`, `3–6 yrs`, `Hybrid`, `Python, SQL, AWS` → Expected **`₹14.08 LPA`** (`₹8.91 – ₹22.90 LPA`, `XGBRegressor_Tuned v1.1.0`).
- **Role Recommender (`/roles`):** `Python, SQL, Machine Learning, Pandas, TensorFlow, AWS`, `2–3 yrs`, `Hybrid` → Expected **#1 `Data Scientist` (`86.8%`)**, **#2 `ML / AI Engineer` (`10.7%`)**, **#3 `Other Tech` (`1.6%`)** (`LGBMClassifier_Balanced v1.0.0`).

## 5. Known Limitations (State Transparently to Faculty)
- Only `2` Jobspiq snapshot dates exist (`18 Oct 2026` & `1 Nov 2026`, `14` days apart); SARIMAX forecasting and emerging-skill prediction remain gated until `18` consistent monthly observations are collected.
- Salary predictions reflect the `19.66%` (`6,376`) disclosed-salary subset.
- `work_mode_classifier` is marked `experimental` and not deployed (`Remote-F1 = 0.2188`).
