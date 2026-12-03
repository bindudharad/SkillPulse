"""SkillPulse Flask Backend Configuration (upgraded for Phases 3-10)."""

from __future__ import annotations

import os
from pathlib import Path


class Config:
    PROJECT_ROOT = Path(__file__).resolve().parent.parent
    DATA_DIR = PROJECT_ROOT / "data"
    MODELS_DIR = PROJECT_ROOT / "models/saved_models"

    # Privacy-safe curated datasets ONLY (never unredacted descriptions)
    JOBS_CLEANED_PATH = DATA_DIR / "processed/cleaned_jobs/jobs_cleaned.csv"
    SKILLS_NORMALIZED_PATH = DATA_DIR / "processed/normalized_skills/skills_normalized.csv"
    SKILL_TAXONOMY_PATH = DATA_DIR / "processed/normalized_skills/skill_taxonomy_mapping.csv"
    JOB_SKILL_REL_PATH = DATA_DIR / "processed/job_skills/job_skill_relationships.csv"
    SKILL_FEATURES_PATH = DATA_DIR / "processed/skill_features/skill_features.csv"
    SKILL_CLUSTERS_PATH = DATA_DIR / "processed/skill_features/skill_clusters.csv"
    SKILL_COOC_PATH = DATA_DIR / "processed/skill_features/skill_cooccurrence.csv"
    CITY_SKILL_DEMAND_PATH = DATA_DIR / "processed/geographic_analysis/city_skill_demand.csv"
    STATE_SKILL_DEMAND_PATH = DATA_DIR / "processed/geographic_analysis/state_skill_demand.csv"
    ROLE_SKILL_DEMAND_PATH = DATA_DIR / "processed/role_analysis/role_skill_demand.csv"
    ROLE_SKILL_MATRIX_PATH = DATA_DIR / "processed/role_analysis/role_skill_matrix.csv"
    SKILL_SALARY_SUMMARY_PATH = DATA_DIR / "processed/salary_analysis/skill_salary_summary.csv"
    ROLE_SALARY_SUMMARY_PATH = DATA_DIR / "processed/salary_analysis/role_salary_summary.csv"
    CITY_SALARY_SUMMARY_PATH = DATA_DIR / "processed/salary_analysis/city_salary_summary.csv"
    EXP_SALARY_SUMMARY_PATH = DATA_DIR / "processed/salary_analysis/experience_salary_summary.csv"
    KMEANS_METRICS_PATH = MODELS_DIR / "kmeans/evaluation_metrics.json"
    SKILL_KMEANS_JOBLIB_PATH = MODELS_DIR / "skill_demand_kmeans.joblib"
    SKILL_KMEANS_META_PATH = MODELS_DIR / "skill_demand_model_metadata.json"
    SKILL_CLUSTER_ASSIGN_PATH = DATA_DIR / "processed/skill_clusters/skill_cluster_assignments.csv"
    SKILL_CLUSTER_PROFILES_PATH = DATA_DIR / "processed/skill_clusters/skill_cluster_profiles.csv"
    SKILL_KMEANS_EVAL_PATH = PROJECT_ROOT / "reports/ml/kmeans_evaluation.json"
    JOBSPIQ_SNAPSHOTS_PATH = DATA_DIR / "processed/monthly_skill_demand/jobspiq_snapshots.csv"

    # Independent Jobspiq CC BY 4.0 benchmarks
    JOBSPIQ_SKILLS_OCT = DATA_DIR / "raw/historical_demand/jobspiq/2026-10-18/skills-demand-india.csv"
    JOBSPIQ_SKILLS_NOV = DATA_DIR / "raw/historical_demand/jobspiq/2026-11-01/skills-demand-india.csv"
    JOBSPIQ_SALARIES_NOV = DATA_DIR / "raw/salary/jobspiq/2026-11-01/tech-salaries-stated-india.csv"

    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    ALLOWED_ORIGINS = [
        o.strip()
        for o in os.getenv("SKILLPULSE_ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
        if o.strip()
    ]
    DATA_COVERAGE_PERIOD = "2025-09-25 to 2025-10-15 (Naukri ~3-week snapshot); Jobspiq benchmarks 2026-10-18 & 2026-11-01"
