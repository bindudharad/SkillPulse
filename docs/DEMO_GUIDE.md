# SkillPulse — Windows Setup & Live Demonstration Guide

**Project Location:** `C:\Projects\SkillPulse`  
**Verified Environment:** Python `3.10.11`, Node.js `v24.22.3`, npm `11.19.1`, Windows 11 PowerShell

---

## 1. Prerequisites

- Python `3.10+` (`python --version`)
- Node.js `18+` and npm (`node -v`, `npm -v`)
- Two PowerShell terminals (one for Flask backend, one for React/Vite frontend)

---

## 2. Backend Setup & Startup (Terminal 1)

```powershell
# 1. Navigate to the project root
Set-Location "C:\Projects\SkillPulse"

# 2. (Optional) Create & activate a virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Verify raw/canonical dataset integrity and saved ML artifacts
python scripts/verify_storage.py

# 5. Start the Flask REST API (port 5000, debug off)
$env:FLASK_DEBUG="false"
python -m backend.app
```

**Expected Backend URL:** `http://127.0.0.1:5000`

### Backend Health & Model Artifact Checks (Optional Verification)

```powershell
# Health check
Invoke-RestMethod "http://127.0.0.1:5000/api/health"

# Verify trained K-Means pipeline loaded from disk
Invoke-RestMethod "http://127.0.0.1:5000/api/ml/skill-clusters" | Select-Object available, pipeline_loaded_from_disk, selected_k, silhouette_score, stability_ari_mean, eligible_skills_clustered
```

Expected values: `available=True`, `pipeline_loaded_from_disk=True`, `selected_k=5`, `silhouette_score=0.2549`, `stability_ari_mean=0.9755`, `eligible_skills_clustered=1350`.

---

## 3. Frontend Setup & Startup (Terminal 2)

```powershell
# 1. Navigate to the React frontend directory
Set-Location "C:\Projects\SkillPulse\frontend"

# 2. Install frontend dependencies (only needed once)
npm install

# 3. Start the Vite development server (port 5173)
npm run dev
```

**Expected Web App URL:** `http://127.0.0.1:5173/`  
*(Vite proxies `/api/*` requests directly to `http://127.0.0.1:5000`.)*

---

## 4. Running Automated Tests & Production Build

```powershell
# Backend + ML automated tests (17 tests, including fresh-process .joblib verification)
Set-Location "C:\Projects\SkillPulse"
python -m pytest -v tests/test_skill_clustering.py tests/test_skillpulse.py

# Frontend lint & production bundle
Set-Location "C:\Projects\SkillPulse\frontend"
npm run lint
npm run build
```

---

## 5. Common Startup Issues & Solutions

| Symptom | Cause | Solution |
| :--- | :--- | :--- |
| `Address already in use` on port `5000` or `5173` | A previous Flask or Vite process is still running | Close the existing terminal or run `Get-NetTCPConnection -LocalPort 5000` to identify and stop the stale process |
| PowerShell error `The token '&&' is not a valid statement separator` | Windows PowerShell 5.1 does not support `&&` | Run commands on separate lines or use `; if ($?) { ... }` |
| `/clustering` shows "Trained K-Means model outputs are not yet available" | Missing `models/saved_models/skill_demand_kmeans.joblib` or cluster CSVs | Regenerate artifacts cleanly with `python scripts/train_skill_clustering.py` and restart Flask |
| Frontend displays "Connecting API..." or network errors | Flask backend is not running on port `5000` | Start Terminal 1 (`python -m backend.app`) and click Retry |
