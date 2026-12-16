"""Lightweight ML Model Registry — verifies actual artifacts & metadata on disk."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd

from ml.config import (
    JOBSPIQ_SNAPSHOTS_PATH,
    KMEANS_META_PATH,
    KMEANS_MODEL_PATH,
    REGISTRY_PATH,
    REQUIRED_FORECAST_OBSERVATIONS,
    ROLE_EVAL_JSON,
    ROLE_META_PATH,
    ROLE_MODEL_PATH,
    SALARY_EVAL_JSON,
    SALARY_META_PATH,
    SALARY_MODEL_PATH,
    WORKMODE_EVAL_JSON,
    WORKMODE_META_PATH,
    WORKMODE_MODEL_PATH,
)


def _read_json(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def register_model_entry(entry: Dict[str, Any]) -> None:
    """Upsert a model entry into models/saved_models/model_registry.json."""
    REGISTRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    reg = _read_json(REGISTRY_PATH)
    models = reg.get("models", {})
    models[entry["name"]] = entry
    reg["updated_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    reg["models"] = models
    REGISTRY_PATH.write_text(json.dumps(reg, indent=2), encoding="utf-8")


def get_live_model_registry_status() -> Dict[str, Any]:
    """Dynamically inspect artifacts and metadata on disk (never hardcoded)."""
    entries: List[Dict[str, Any]] = []

    # 1. Salary Predictor
    sal_exists = SALARY_MODEL_PATH.exists() and SALARY_MODEL_PATH.stat().st_size > 0
    sal_meta = _read_json(SALARY_META_PATH)
    sal_eval = _read_json(SALARY_EVAL_JSON)
    entries.append({
        "name": "salary_predictor",
        "task": "Job-Level Salary Regression (LPA)",
        "status": "trained" if sal_exists and bool(sal_meta) else "not_trained",
        "deployed": bool(sal_exists and bool(sal_meta)),
        "version": sal_meta.get("model_version"),
        "algorithm": sal_meta.get("best_algorithm"),
        "trained_utc": sal_meta.get("training_timestamp_utc"),
        "training_records": sal_meta.get("training_records"),
        "artifact_path": "models/saved_models/salary_predictor.joblib" if sal_exists else None,
        "metrics": sal_eval.get("test_metrics") if sal_eval else None,
    })

    # 2. Skill-to-Role Classifier
    role_exists = ROLE_MODEL_PATH.exists() and ROLE_MODEL_PATH.stat().st_size > 0
    role_meta = _read_json(ROLE_META_PATH)
    role_eval = _read_json(ROLE_EVAL_JSON)
    entries.append({
        "name": "role_classifier",
        "task": "Skill-to-Role Multi-Class Classification (19 roles)",
        "status": "trained" if role_exists and bool(role_meta) else "not_trained",
        "deployed": bool(role_exists and bool(role_meta)),
        "version": role_meta.get("model_version"),
        "algorithm": role_meta.get("best_algorithm"),
        "trained_utc": role_meta.get("training_timestamp_utc"),
        "training_records": role_meta.get("training_records"),
        "artifact_path": "models/saved_models/role_classifier.joblib" if role_exists else None,
        "metrics": {
            k: role_eval.get("test_metrics", {}).get(k)
            for k in ("macro_f1", "weighted_f1", "top1_accuracy", "top3_accuracy")
        } if role_eval.get("test_metrics") else None,
    })

    # 3. Existing Preserved K-Means Clustering (authoritative source: reports/ml/kmeans_evaluation.json)
    km_exists = KMEANS_MODEL_PATH.exists() and KMEANS_MODEL_PATH.stat().st_size > 0
    km_meta = _read_json(KMEANS_META_PATH)
    km_eval = _read_json(KMEANS_MODEL_PATH.parent.parent.parent / "reports/ml/kmeans_evaluation.json")
    entries.append({
        "name": "skill_demand_kmeans",
        "task": "Unsupervised Skill Demand Segmentation (k=5)",
        "status": "trained" if km_exists and bool(km_meta) else "not_trained",
        "deployed": bool(km_exists and bool(km_meta)),
        "version": "1.0.0",
        "algorithm": km_meta.get("model_type"),
        "trained_utc": km_meta.get("training_timestamp_utc"),
        "training_records": km_meta.get("data_summary", {}).get("eligible_skills_clustered"),
        "artifact_path": "models/saved_models/skill_demand_kmeans.joblib" if km_exists else None,
        "metrics": {
            "selected_k": km_eval.get("selected_k", km_meta.get("selected_k")),
            "silhouette_score": km_eval.get("selected_silhouette_score"),
            "inertia": km_eval.get("selected_inertia"),
            "stability_ari_mean": km_eval.get("stability_ari_mean"),
        } if km_meta else None,
    })

    # 4. Optional Work-Mode Classifier (only marked deployed if validated & saved)
    wm_eval = _read_json(WORKMODE_EVAL_JSON)
    wm_meta = _read_json(WORKMODE_META_PATH)
    wm_exists = WORKMODE_MODEL_PATH.exists() and WORKMODE_MODEL_PATH.stat().st_size > 0
    wm_deployed = bool(wm_exists and wm_meta.get("deployment_recommended", False))
    entries.append({
        "name": "work_mode_classifier",
        "task": "Work Mode Classification (Onsite / Hybrid / Remote)",
        "status": (
            "trained" if wm_deployed else ("experimental" if bool(wm_eval) else "not_trained")
        ),
        "deployed": wm_deployed,
        "version": wm_meta.get("model_version"),
        "algorithm": wm_eval.get("best_algorithm"),
        "trained_utc": wm_eval.get("training_timestamp_utc"),
        "training_records": wm_eval.get("training_records"),
        "artifact_path": "models/saved_models/work_mode_classifier.joblib" if wm_exists else None,
        "metrics": {
            k: wm_eval.get("test_metrics", {}).get(k)
            for k in ("macro_f1", "weighted_f1", "top1_accuracy")
        } if wm_eval.get("test_metrics") else None,
        "note": wm_eval.get("deployment_decision_reason"),
    })

    # 5. Skill Forecaster (strictly gated by real observation count)
    n_obs = 0
    if JOBSPIQ_SNAPSHOTS_PATH.exists():
        try:
            snaps = pd.read_csv(JOBSPIQ_SNAPSHOTS_PATH)
            n_obs = int(snaps["as_of"].nunique()) if "as_of" in snaps.columns else 0
        except Exception:
            n_obs = 0
    fc_ready = n_obs >= REQUIRED_FORECAST_OBSERVATIONS
    entries.append({
        "name": "skill_forecaster",
        "task": "Future Skill Demand Time-Series Forecasting (SARIMAX)",
        "status": "ready_to_train" if fc_ready else "blocked_insufficient_history",
        "deployed": False,
        "observations_available": n_obs,
        "required_observations": REQUIRED_FORECAST_OBSERVATIONS,
        "note": f"Requires >= {REQUIRED_FORECAST_OBSERVATIONS} monthly snapshots; currently {n_obs} available.",
    })

    return {
        "checked_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "models": entries,
    }
