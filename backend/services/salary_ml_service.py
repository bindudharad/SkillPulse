"""Flask ML inference service for Model 1: Job-Level Salary Prediction."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict

import joblib
import numpy as np

from backend.data_loader import DataStore
from ml.config import SALARY_EVAL_JSON, SALARY_META_PATH, SALARY_MODEL_PATH
from ml.data_pipeline import build_reference_maps
from ml.features import build_single_salary_inference_row


@lru_cache(maxsize=1)
def load_salary_model(model_path: str = str(SALARY_MODEL_PATH)):
    p = Path(model_path)
    if not p.exists():
        raise FileNotFoundError(f"Saved salary model not found: {p.name}")
    try:
        model = joblib.load(p)
    except Exception as exc:
        raise RuntimeError(f"Failed to load salary model: {exc}") from exc
    if not hasattr(model, "predict"):
        raise RuntimeError("Loaded salary model does not implement predict().")
    return model


@lru_cache(maxsize=1)
def load_salary_metadata(meta_path: str = str(SALARY_META_PATH)) -> Dict[str, Any]:
    p = Path(meta_path)
    if not p.exists():
        raise FileNotFoundError(f"Salary model metadata not found: {p.name}")
    return json.loads(p.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _get_reference_maps() -> Dict[str, Any]:
    store = DataStore.load_all()
    return build_reference_maps(store["jobs"], store["skills"])


def get_salary_model_metrics() -> Dict[str, Any]:
    if not SALARY_EVAL_JSON.exists():
        return {"available": False, "error": "Salary model evaluation report not found."}
    data = json.loads(SALARY_EVAL_JSON.read_text(encoding="utf-8"))
    return {"available": True, **data}


def predict_salary(payload: Dict[str, Any], model_path: str = str(SALARY_MODEL_PATH)) -> Dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValueError("JSON request body is required.")

    # Validate required fields
    skills = payload.get("skills")
    if not isinstance(skills, list) or len([s for s in skills if str(s).strip()]) == 0:
        raise ValueError("'skills' must be a non-empty list of technical skill names or IDs.")

    try:
        min_exp = float(payload.get("min_experience_yrs", 0))
        max_exp = float(payload.get("max_experience_yrs", min_exp + 2))
    except (TypeError, ValueError) as exc:
        raise ValueError("'min_experience_yrs' and 'max_experience_yrs' must be numeric.") from exc

    if np.isnan(min_exp) or np.isnan(max_exp) or min_exp < 0 or max_exp < min_exp or max_exp > 45:
        raise ValueError("Invalid experience range: require 0 <= min_experience_yrs <= max_experience_yrs <= 45.")

    role = str(payload.get("role_category", "")).strip()
    if not role:
        raise ValueError("'role_category' is required.")

    meta = load_salary_metadata()
    valid_work_modes = set(meta.get("valid_work_modes", ["Onsite", "Hybrid", "Remote"]))
    work_mode = str(payload.get("work_mode", "Onsite")).strip()
    if work_mode not in valid_work_modes:
        raise ValueError(f"Invalid 'work_mode'. Allowed: {sorted(valid_work_modes)}.")

    # Optional company rating validation
    raw_rating = payload.get("company_rating")
    if raw_rating is not None and str(raw_rating).strip() != "":
        r_val = float(raw_rating)
        if r_val < 0 or r_val > 5.0:
            raise ValueError("'company_rating' must be between 0 and 5.")

    ref_maps = _get_reference_maps()
    X_row, matched_ids, unmatched = build_single_salary_inference_row(
        {
            "min_experience_yrs": min_exp,
            "max_experience_yrs": max_exp,
            "role_category": role,
            "work_mode": work_mode,
            "city": payload.get("city", "other"),
            "skills": skills,
            "company_rating": raw_rating,
            "company_reviews_count": payload.get("company_reviews_count"),
        },
        meta,
        ref_maps,
    )

    model = load_salary_model(model_path)
    pred = float(np.clip(model.predict(X_row)[0], 0.5, 250.0))

    eval_data = get_salary_model_metrics()
    test_m = eval_data.get("test_metrics", {})

    result: Dict[str, Any] = {
        "predicted_salary_lpa": round(pred, 2),
        "model_version": meta.get("model_version"),
        "best_algorithm": meta.get("best_algorithm"),
        "test_mae_lpa": test_m.get("mae_lpa"),
        "test_rmse_lpa": test_m.get("rmse_lpa"),
        "test_r2": test_m.get("r2"),
        "matched_skill_count": len(matched_ids),
        "unmatched_skills": unmatched,
        "disclosure_caveat": meta.get("disclosure_caveat"),
    }

    # Include calibrated 80% prediction interval only if verified calibrated during evaluation
    cal = meta.get("interval_calibration", {})
    if cal.get("calibrated"):
        q_low = float(cal["log_residual_q10"])
        q_high = float(cal["log_residual_q90"])
        result["lower_lpa"] = round(float(np.clip(np.expm1(np.log1p(pred) + q_low), 0.5, 250.0)), 2)
        result["upper_lpa"] = round(float(np.clip(np.expm1(np.log1p(pred) + q_high), 0.5, 250.0)), 2)
        result["interval_nominal_coverage_pct"] = cal.get("nominal_coverage_pct")
        result["interval_empirical_test_coverage_pct"] = cal.get("empirical_test_coverage_pct")

    return result
