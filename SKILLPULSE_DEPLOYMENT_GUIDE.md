# SKILLPULSE – LOCAL & PRODUCTION DEPLOYMENT GUIDE

## 1. Python Virtual Environment (`.venv`)
A project-local virtual environment is configured at `c:\Projects\SkillPulse\.venv` (`pyarrow 25.0.1`, `pytest-asyncio 1.5.0`, preserving `numpy 2.2.6`, `pandas 2.3.3`, `scikit-learn 1.7.2`, `lightgbm 4.1.0`, `xgboost 2.0.3`, `Flask 3.0.3`).

To recreate from scratch:
```powershell
python -m venv .venv --system-site-packages
.\.venv\Scripts\python.exe -m pip install --upgrade "pyarrow>=18.0.0" "pytest-asyncio>=0.24.0"
```

## 2. Retraining ML Models (Reproducible, Seed = 42)
```powershell
$env:LOKY_MAX_CPU_COUNT="4"
.\.venv\Scripts\python.exe scripts/train_salary_model.py
.\.venv\Scripts\python.exe scripts/train_role_classifier.py
.\.venv\Scripts\python.exe scripts/train_work_mode_model.py
```
*(Existing K-Means clustering `models/saved_models/skill_demand_kmeans.joblib` is preserved untouched.)*

## 3. Running Backend & Frontend
**Terminal 1 — Flask API (`http://127.0.0.1:5000`):**
```powershell
.\.venv\Scripts\python.exe -m backend.app
```

**Terminal 2 — React + Vite Dashboard (`http://127.0.0.1:5173`):**
```powershell
cd frontend
npm run dev
```

## 4. Verification Commands
```powershell
# All 27 backend, data, K-Means, and supervised ML tests
$env:LOKY_MAX_CPU_COUNT="4"
.\.venv\Scripts\python.exe -m pytest tests/ -v

# Frontend lint & production build
cd frontend
npm run lint
npm run build
```
