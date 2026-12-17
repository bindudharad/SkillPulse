# SkillPulse

**AI-Powered Job Skill Demand Analysis & Trend Forecasting – India Tech Market**

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0%2B-000000?logo=flask&logoColor=white)
![React](https://img.shields.io/badge/React-18.3.1-61DAFB?logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-5.4.9-646CFF?logo=vite&logoColor=white)
![Machine Learning](https://img.shields.io/badge/ML-XGBoost%20%7C%20LightGBM%20%7C%20scikit--learn-FF6F00)

SkillPulse is an end-to-end Data Engineering, Natural Language Processing (NLP), Machine Learning, Flask REST API, and React Web Dashboard platform designed to analyze technical skill demand, compensation patterns, role requirements, and geographic hiring hubs across the Indian technology job market.

---

## Project Overview

Navigating India's technology job market requires understanding which skills drive compensation, how skills cluster across roles, and where hiring demand is concentrated. Raw job postings are noisy, unstructured, and often contain personally identifiable information (PII) or duplicate listings.

SkillPulse solves this by transforming raw Indian tech job postings into a structured, privacy-safe analytical and predictive platform combining:

- **Data Engineering**: Idempotent deduplication, PII redaction, and city coordinate normalization.
- **Natural Language Processing**: Automated skill extraction and mapping against the ESCO v1.1.1 taxonomy.
- **Machine Learning**: Leakage-free salary regression, skill-to-role classification, and unsupervised K-Means skill clustering.
- **Statistical Analysis**: Skill co-occurrence matrices, city-level demand breakdowns, and compensation distributions.
- **Flask REST API**: 24 endpoints serving analytical aggregations and real-time ML inference.
- **React Web Dashboard**: Interactive visualizations, Indian city maps, and live ML prediction widgets.

---

## Key Features

### Trained & Deployed Features
- **Technical Skill Exploration**: Browse and filter 18,468 project-normalized skills across 13 domains.
- **Skill Demand & Co-occurrence Analysis**: Identify top in-demand skills and frequently paired competencies.
- **Skill-to-Role Recommendation**: Predict the top matching technology roles (19 categories) from a user's skill set, experience, and work mode using `LGBMClassifier_Balanced`.
- **Salary Prediction**: Estimate expected compensation in LPA (Lakhs Per Annum) with prediction intervals using `XGBRegressor_Tuned` (`v1.1.0`).
- **K-Means Skill Clustering**: Explore 5 distinct skill clusters across 1,350 eligible skills based on demand characteristics.
- **Geographic Skill Intelligence**: Interactive India city map and city-level hiring comparisons across 304 matched Indian cities.
- **Salary Analytics**: Compensation distributions by role, experience, city, and work mode.
- **Model Performance Dashboard**: Live inspection of model registry status, evaluation metrics, and validation reports.
- **Dataset Source Tracking & Privacy**: Immutable source verification (SHA-256) and automated PII redaction.

### Experimental (Not Deployed)
- **Work Mode Classification** (`LGBMClassifier_Balanced`, `v1.0.0-exp`): Trained to classify Onsite/Hybrid/Remote roles, but held back from deployment due to severe class imbalance (86.1% Onsite, 11.0% Hybrid, 2.8% Remote) and weak Remote-class F1 (`0.2188`).

### Gated / Data-Blocked Features
- **Future Skill Demand Forecasting**: Pipeline infrastructure (`ml/forecasting.py`) is implemented and tested, but forecasting is currently gated because only **2 monthly snapshot dates** (`2026-10-18` and `2026-11-01`) are available. At least **18 consistent monthly observations** are required to unlock time-series forecasting.
- **Emerging Skill ML Prediction**: Requires at least **8 consistent monthly snapshots** to compute leakage-free 6-month forward growth labels.

---

## Screenshots & Model Visualizations

The repository includes generated machine learning evaluation plots in `reports/ml/`:

| Salary: Actual vs. Predicted | Salary: Feature Importance |
| :---: | :---: |
| ![Salary Actual vs Predicted](reports/ml/salary_actual_vs_predicted.png) | ![Salary Feature Importance](reports/ml/salary_feature_importance.png) |

| Role Classifier: Confusion Matrix | K-Means Skill Clusters (PCA) |
| :---: | :---: |
| ![Role Confusion Matrix](reports/ml/role_confusion_matrix.png) | ![K-Means Cluster Visualization](reports/ml/kmeans_cluster_visualization.png) |

### Dashboard Screenshots to Capture
Live UI screenshots are not currently committed in the repository. Recommended captures for future documentation:
- Overview Dashboard (`/`)
- Salary Insights & Live Estimator (`/salaries`)
- Role Analysis & Skill-to-Role Recommender (`/roles`)
- Geographic Intelligence Map (`/geography`)
- Model Performance Dashboard (`/model-performance`)

---

## System Architecture

```mermaid
flowchart LR
    A[Job Market Data Sources] --> B[Data Collection]
    B --> C[Data Cleaning & PII Redaction]
    C --> D[NLP Skill Extraction]
    D --> E[ESCO v1.1.1 Normalization]
    E --> F[Feature Engineering]
    F --> G[ML Model Training]
    G --> H[Model Evaluation]
    H --> I[Saved Models & Registry]
    I --> J[Flask REST API]
    J --> K[React Dashboard]
```

---

## Technology Stack

### Backend
- **Python** (`3.11+`)
- **Flask** (`>=3.0.0`) & **Flask-CORS** (`>=4.0.0`)

### Machine Learning & Data Science
- **pandas** (`>=2.1.0`), **NumPy** (`>=1.26.0`), **SciPy** (`>=1.11.0`)
- **scikit-learn** (`>=1.4.0`) — Preprocessing, GroupKFold, K-Means, Ridge, ElasticNet, Random Forest
- **XGBoost** (`>=2.0.0`) — Tuned Salary Regressor
- **LightGBM** (`>=4.1.0`) — Balanced Role & Work-Mode Classifiers
- **statsmodels** (`>=0.14.0`), **joblib** (`>=1.4.0`)
- **matplotlib** (`>=3.8.0`), **seaborn** (`>=0.13.0`), **plotly** (`>=5.18.0`)

### Frontend
- **React** (`18.3.1`) & **React Router DOM** (`6.27.0`)
- **Vite** (`5.4.9`)
- **Recharts** (`2.13.0`) — Analytical charts
- **d3-geo** (`3.1.2`) & **topojson-client** (`3.1.0`) — Interactive India geographic map
- **Axios** (`1.7.7`) & **Lucide React** (`0.454.0`)

### Testing & Linting
- **pytest** (`>=8.0.0`), **pytest-asyncio** (`>=0.24.0`)
- **ESLint** (`9.13.0`)

---

## Dataset Information

SkillPulse processes historical Indian technology job-market observations (not a live job feed):

| Metric | Verified Count |
|---|---:|
| Cleaned Job Records | **32,438** |
| Job–Skill Relationships | **239,262** |
| Project-Normalized Skill Records | **18,468** |
| Skill Domains | **13** |
| Matched Indian Cities | **304** |
| Initially Disclosed Salary Records | **6,376** |

- **Taxonomy Mapping**: The 18,468 project-normalized skill records are mapped against **ESCO v1.1.1** where applicable (not all 18,468 records are official ESCO skills).
- **Licensing & Redistribution**: Raw third-party datasets whose licenses prohibit redistribution are excluded from public tracking. Source licenses are documented in `docs/SOURCE_LICENSES.md`.

---

## Machine Learning Models

### 1. Salary Prediction (`salary_predictor` — `v1.1.0`)
- **Problem**: Regression (Target: `salary_lpa`)
- **Algorithm**: `XGBRegressor_Tuned`
- **Input Features**: Extracted technical skills, experience years, normalized city, company/role attributes, and work mode.
- **Validation**: Outer 80/20 `GroupShuffleSplit` + Inner 5-fold `GroupKFold` grouped by `(company_name, normalized_title, normalized_city)` (`group_overlap_count = 0`). Trained on 5,032 clean records (1–60 LPA) after exact deduplication (`6,304` from `6,376` disclosed).

| Metric | Held-Out Test Result (`n = 1,253`) |
|---|---:|
| **MAE** | **3.773 LPA** |
| **RMSE** | **6.169 LPA** |
| **R²** | **0.6114** |
| **Median Absolute Error (MdAE)** | **1.975 LPA** |
| **Within ±3 LPA Rate** | **61.61%** |
| **Prediction Interval Coverage** | **78.93%** |

> **Limitation**: Only 6,376 of 32,438 job postings disclose salary, introducing selection bias toward roles and companies that publish compensation.

---

### 2. Skill-to-Role Classification (`role_classifier` — `v1.0.0`)
- **Problem**: Multi-class Classification (19 `role_category` classes)
- **Algorithm**: `LGBMClassifier_Balanced`
- **Input Features**: Skill-based features, experience, and work-mode features. `normalized_title` is strictly excluded to prevent target leakage.
- **Validation**: Outer 80/20 `StratifiedGroupKFold` + Inner 4-fold `StratifiedGroupKFold` grouped by `(company_name, normalized_title)` (`25,961` train / `6,477` test, `0` group overlap).

| Metric | Held-Out Test Result (`n = 6,477`) |
|---|---:|
| **Macro-F1** | **0.5663** |
| **Weighted-F1** | **0.6723** |
| **Top-1 Accuracy** | **65.96%** |
| **Top-3 Accuracy** | **91.29%** |

> **Limitation**: Class imbalance across the 19 role categories leads to stronger performance on high-support roles and weaker F1 on rare roles.

---

### 3. K-Means Skill Clustering
- **Problem**: Unsupervised Learning
- **Algorithm**: `KMeans` (`k = 5`)
- **Scope**: 1,350 eligible skills

| Metric | Result |
|---|---:|
| **Clusters (`k`)** | **5** |
| **Silhouette Score** | **0.2549** |
| **Stability ARI (mean across seeds)** | **0.9755** |
| **Inertia** | **4,992.21** |

Clustering groups skills with similar demand, salary, and co-occurrence profiles into 5 interpretable market tiers.

---

### 4. Experimental & Gated Models
- **Work Mode Classifier (`v1.0.0-exp`)**: `LGBMClassifier_Balanced` achieved `0.5189` Macro-F1 and `0.2188` Remote-class F1 on `6,488` test records. Marked **EXPERIMENTAL** and **not deployed**.
- **Demand Forecasting**: **Gated** (`2` snapshot dates: `2026-10-18`, `2026-11-01`; requires `>= 18` monthly snapshots).

---

## Training and Evaluation Methodology

SkillPulse follows a strict, leakage-free ML pipeline:
1. **Dataset Selection & Cleaning**: Filter valid records and redact PII.
2. **Duplicate Handling**: Exact deduplication prior to splitting.
3. **Feature Engineering**: Build skill vectors, domain aggregations, and experience/location encodings.
4. **Grouped Splitting**: Split by `(company_name, normalized_title, ...)` so identical/near-identical postings never appear in both train and test sets.
5. **Cross-Validation & Tuning**: Use `GroupKFold` / `StratifiedGroupKFold` for hyperparameter tuning and model comparison.
6. **Evaluation & Serialization**: Evaluate on held-out test sets, log metrics to `reports/ml/`, and serialize artifacts via `joblib` to `models/saved_models/`.

**Key Concepts Used**:
- **Data Leakage Prevention**: Excluding `normalized_title` from role classification and grouping splits by company/title prevents the model from memorizing postings.
- **MAE / RMSE / R²**: Measure average error (LPA), large-error sensitivity, and explained variance for salary regression.
- **Macro-F1 & Top-3 Accuracy**: Measure balanced performance across rare/common roles and whether the true role appears in the top 3 recommendations.
- **Silhouette Score**: Measures how well-separated the 5 skill clusters are.

---

## Application Architecture and API

The Flask backend (`backend/app.py`) loads serialized models from `models/saved_models/` via `backend/services/model_registry_service.py` and serves 24 REST endpoints to the React frontend (`frontend/src/api/client.js`):

| Category | Method | Endpoint | Description |
|---|---|---|---|
| Health | `GET` | `/api/health` | Service health check |
| Overview | `GET` | `/api/metadata`, `/api/filters`, `/api/overview` | Dataset metadata, filters, KPIs |
| Skills | `GET` | `/api/skills/top`, `/api/skills/trends`, `/api/skills/emerging`, `/api/skills/profile` | Skill demand & profiles |
| Roles | `GET` | `/api/roles`, `/api/roles/skills`, `/api/roles/matrix` | Role analytics & skill matrix |
| Salaries | `GET` | `/api/salaries` | Compensation analytics |
| Geography | `GET` | `/api/geography`, `/api/geography/overview`, `/api/geography/skills` | City-level hiring intelligence |
| Clustering | `GET` | `/api/clusters`, `/api/ml/skill-clusters` | K-Means skill clusters |
| Forecasting | `GET` | `/api/forecast`, `/api/forecast/status` | Forecasting readiness status |
| ML Models | `GET` | `/api/ml/models/status`, `/api/ml/salary-model/metrics`, `/api/ml/role-model/metrics` | Model registry & metrics |
| ML Inference | `POST` | `/api/ml/predict-salary`, `/api/ml/predict-role` | Live salary & role predictions |

---

## Installation and Setup (Windows PowerShell)

### Prerequisites
- **Python 3.11+**
- **Node.js 18+** & **npm**

### 1. Backend Setup
```powershell
cd C:\Projects\SkillPulse
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
.\scripts\start_backend.ps1
```
The Flask API runs at `http://127.0.0.1:5000`.

### 2. Frontend Setup
```powershell
cd C:\Projects\SkillPulse\frontend
Copy-Item .env.example .env -ErrorAction SilentlyContinue
npm install
npm run dev
```
The React dashboard runs at `http://127.0.0.1:5173`.

### Troubleshooting
- **Port already in use**: Ensure no other process is bound to `5000` or `5173`.
- **Missing model artifacts**: Verify `models/saved_models/salary_predictor.joblib` and `role_classifier.joblib` exist.

---

## Testing

All automated checks have been verified:
- **Python Test Suite**: **27 / 27 passed** (`tests/test_ml_pipeline.py`, `tests/test_skill_clustering.py`, `tests/test_skillpulse.py`).
- **Frontend Linting**: **ESLint passed** (`0` errors, `1` warning).
- **Production Build**: **`npm run build` passed** (`vite build` bundled all 11 pages).
- **Live Browser E2E**: Verified end-to-end across dashboard pages and ML prediction widgets.

Run tests locally:
```powershell
# Backend & ML tests
pytest -v

# Frontend lint & build
cd C:\Projects\SkillPulse\frontend
npm run lint
npm run build
```

---

## Project Structure

```text
SkillPulse/
├── backend/                # Flask app, REST routes, and ML inference services
├── data/                   # Cleaned & processed datasets (gitignored where restricted)
├── docs/                   # Architecture, data dictionary, and submission docs
├── frontend/               # React + Vite dashboard, charts, and ML widgets
├── ml/                     # Modular ML pipeline, features, evaluation, registry
├── models/saved_models/    # Serialized .joblib models and metadata JSONs
├── reports/ml/             # Evaluation JSONs, CSV comparisons, and PNG plots
├── scripts/                # Training, evaluation, and startup PowerShell scripts
├── sources/                # Source verification and license metadata
├── tests/                  # Pytest unit, API, and ML pipeline tests
├── requirements.txt        # Python dependencies
└── README.md               # Project documentation
```

---

## Limitations and Future Scope

### Current Limitations
- **Salary Selection Bias**: Only `6,376` of `32,438` postings disclose salary; senior executive (`13+ yrs`) data is sparse.
- **Role Class Imbalance**: Rare job roles have lower F1 scores than dominant roles.
- **Experimental Work-Mode Model**: Not deployed due to severe Onsite skew (`86.1%`).
- **Longitudinal Data Gap**: Only `2` monthly Jobspiq snapshots exist, gating time-series forecasting (`>= 18` needed) and emerging-skill ML (`>= 8` needed).

### Future Scope
- Automated monthly job-market snapshot ingestion to unlock validated demand forecasting and emerging-skill prediction.
- Class-imbalance mitigation (focal loss / targeted sampling) for minority roles and Remote work mode.
- Independent external validation on newly collected Indian tech job postings.
- Containerized production deployment and drift monitoring.

---

## Contributors and Project Information

- **Repository Maintainer**: `bindudharad` ([GitHub](https://github.com/bindudharad/SkillPulse))

---

## License and Acknowledgements

- **License**: A root `LICENSE` file has not yet been specified for this repository.
- **Acknowledgements**: Skill taxonomy normalization references **ESCO v1.1.1** (European Skills, Competences, Qualifications and Occupations) where applicable.
