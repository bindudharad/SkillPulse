"""Central ML paths, constants, and SHA-256 data fingerprinting."""

from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
MODELS_DIR = ROOT / "models" / "saved_models"
REPORTS_ML_DIR = ROOT / "reports" / "ml"

# Curated datasets
JOBS_CLEANED_PATH = DATA_DIR / "processed/cleaned_jobs/jobs_cleaned.csv"
JOB_SKILL_REL_PATH = DATA_DIR / "processed/job_skills/job_skill_relationships.csv"
SKILLS_NORMALIZED_PATH = DATA_DIR / "processed/normalized_skills/skills_normalized.csv"
CITY_COORDS_PATH = DATA_DIR / "processed/geographic_analysis/city_coordinates_clean.csv"
JOBSPIQ_SNAPSHOTS_PATH = DATA_DIR / "processed/monthly_skill_demand/jobspiq_snapshots.csv"
EXTERNAL_SRC02_PATH = DATA_DIR / "interim/pii_redacted/indian_tech_jobs_2026_redacted.csv"

# Model artifact paths
KMEANS_MODEL_PATH = MODELS_DIR / "skill_demand_kmeans.joblib"
KMEANS_META_PATH = MODELS_DIR / "skill_demand_model_metadata.json"

SALARY_MODEL_PATH = MODELS_DIR / "salary_predictor.joblib"
SALARY_META_PATH = MODELS_DIR / "salary_predictor_metadata.json"
SALARY_EVAL_JSON = REPORTS_ML_DIR / "salary_model_evaluation.json"
SALARY_COMP_CSV = REPORTS_ML_DIR / "salary_model_comparison.csv"
SALARY_PLOT_AVP = REPORTS_ML_DIR / "salary_actual_vs_predicted.png"
SALARY_PLOT_IMP = REPORTS_ML_DIR / "salary_feature_importance.png"

ROLE_MODEL_PATH = MODELS_DIR / "role_classifier.joblib"
ROLE_META_PATH = MODELS_DIR / "role_classifier_metadata.json"
ROLE_EVAL_JSON = REPORTS_ML_DIR / "role_classifier_evaluation.json"
ROLE_COMP_CSV = REPORTS_ML_DIR / "role_classifier_comparison.csv"
ROLE_PLOT_CM = REPORTS_ML_DIR / "role_confusion_matrix.png"

WORKMODE_MODEL_PATH = MODELS_DIR / "work_mode_classifier.joblib"
WORKMODE_META_PATH = MODELS_DIR / "work_mode_classifier_metadata.json"
WORKMODE_EVAL_JSON = REPORTS_ML_DIR / "work_mode_evaluation.json"
WORKMODE_COMP_CSV = REPORTS_ML_DIR / "work_mode_comparison.csv"

REGISTRY_PATH = MODELS_DIR / "model_registry.json"

RANDOM_STATE = 42
REQUIRED_FORECAST_OBSERVATIONS = 18


def sha256_file(path: Path) -> str:
    """Compute SHA-256 hex digest of a file for reproducible data lineage."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()
