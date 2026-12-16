# SKILLPULSE – FINAL SYSTEM & ML ARCHITECTURE

## 1. End-to-End System Architecture

```mermaid
flowchart LR
    subgraph DATA["1. Curated Data & Taxonomies"]
        JOBS["jobs_cleaned.csv\n(32,438 jobs | 6,376 salaries)"]
        RELS["job_skill_relationships.csv\n(239,262 ESCO links)"]
        TAX["skills_normalized.csv +\nskill_taxonomy_mapping.csv"]
        SNAPS["jobspiq_snapshots.csv\n(2 dates | CC BY 4.0)"]
        SRC02["SRC-02 External Holdout\n(2,653 June 2025 salaries)"]
    end

    subgraph ML["2. Reusable ML Engine (ml/ & scripts/)"]
        FE["ml/data_pipeline.py +\nml/features.py"]
        M1["train_salary_model.py\nLGBMRegressor_Tuned (log1p)"]
        M2["train_role_classifier.py\nLGBMClassifier_Balanced"]
        M3["train_skill_clustering.py\nKMeans Pipeline (k=5)"]
        M4["train_work_mode_model.py\nExperimental (Held Back)"]
        FC["ml/forecasting.py +\nemerging_skills.py (Gated)"]
    end

    subgraph ART["3. Saved Artifacts & Registry"]
        J1["salary_predictor.joblib"]
        J2["role_classifier.joblib"]
        J3["skill_demand_kmeans.joblib"]
        REG["model_registry.json +\nreports/ml/*.json"]
    end

    subgraph API["4. Flask REST API (22 Endpoints)"]
        S1["POST /api/ml/predict-salary\nGET /api/ml/salary-model/metrics"]
        S2["POST /api/ml/predict-role\nGET /api/ml/role-model/metrics"]
        S3["GET /api/ml/skill-clusters"]
        S4["GET /api/ml/models/status\nGET /api/forecast/status"]
        S5["15 Analytics Endpoints\n(Overview/Skills/Geo/Roles/Salaries)"]
    end

    subgraph UI["5. React + Vite Dashboard (11 Pages)"]
        P1["Overview + 3D Skill Universe"]
        P2["SalaryInsights + AI Estimator"]
        P3["RoleAnalysis + Role Recommender"]
        P4["Clustering + ModelPerformance"]
        P5["Forecasting Gate + Geography"]
    end

    JOBS --> FE
    RELS --> FE
    TAX --> FE
    FE --> M1 --> J1 --> S1 --> P2
    FE --> M2 --> J2 --> S2 --> P3
    FE --> M3 --> J3 --> S3 --> P4
    FE --> M4 --> REG
    SRC02 -. "External Validation" .-> M1
    SNAPS --> FC --> S4 --> P5
    REG --> S4 --> P4
    JOBS --> S5 --> P1
```

## 2. Live Inference Request Flow (Salary & Role APIs)

```mermaid
sequenceDiagram
    participant User as React UI (SalaryInsights / RoleAnalysis)
    participant Flask as Flask Route (backend/routes/ml_models.py)
    participant Svc as ML Service (@lru_cache)
    participant Feat as Shared ml/features.py
    participant Model as Saved .joblib Pipeline

    User->>Flask: POST /api/ml/predict-salary (skills, role, city, exp, mode)
    Flask->>Svc: Validate JSON schema, experience bounds, work_mode
    Svc->>Feat: Resolve skill aliases (ESCO) + city coords + domain counts
    Feat-->>Svc: Exact 1-row DataFrame matching training schema
    Svc->>Model: model.predict(X_row) -> inverse expm1(log1p)
    Model-->>Svc: Predicted LPA + 80% calibrated conformal band
    Svc-->>Flask: JSON (prediction, band, MAE, R², version, caveat)
    Flask-->>User: HTTP 200 JSON -> Render live prediction card
```

## 3. Complete Flask API Inventory (22 Endpoints)
| Blueprint | Endpoint | Method | Purpose |
|---|---|---|---|
| `health` | `/api/health`, `/api/metadata`, `/api/filters` | GET | Server health, dataset metadata, filter options |
| `overview` | `/api/overview` | GET | Filtered KPIs, top skills, domain & role summaries |
| `skills` | `/api/skills/top`, `/trends`, `/emerging`, `/profile` | GET | ESCO skill analytics & Jobspiq snapshot deltas |
| `geography` | `/api/geography/overview`, `/skills` | GET | 304 matched cities, state demand, WGS84 coordinates |
| `roles` | `/api/roles`, `/roles/skills`, `/roles/matrix` | GET | 19 role families & role-skill demand matrix |
| `salaries` | `/api/salaries` | GET | Disclosed salary quartiles by skill/role/city/exp |
| `clustering` | `/api/ml/skill-clusters`, `/api/clusters` | GET | Saved K-Means (`k=5`) profiles & assignments |
| `forecasting` | `/api/forecast/status`, `/api/forecast` | GET | Enforced 18-month longitudinal readiness gate |
| **`ml_models`** | **`/api/ml/models/status`** | **GET** | **Dynamic disk-verified model registry status** |
| **`ml_models`** | **`/api/ml/predict-salary`** | **POST** | **Live Salary Predictor inference (`LGBMRegressor_Tuned`)** |
| **`ml_models`** | **`/api/ml/salary-model/metrics`** | **GET** | **Real CV comparison, test metrics & feature importances** |
| **`ml_models`** | **`/api/ml/predict-role`** | **POST** | **Live Top-3 Role Recommender (`LGBMClassifier_Balanced`)** |
| **`ml_models`** | **`/api/ml/role-model/metrics`** | **GET** | **Real CV comparison, per-role F1 & confusion matrix** |
