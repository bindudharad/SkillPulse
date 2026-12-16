"""Flask ML inference service for Model 2: Skill-to-Role Multi-Class Classifier."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List

import joblib
import numpy as np

from backend.data_loader import DataStore
from ml.config import ROLE_EVAL_JSON, ROLE_META_PATH, ROLE_MODEL_PATH
from ml.data_pipeline import build_reference_maps
from ml.features import build_single_role_inference_row


@lru_cache(maxsize=1)
def load_role_artifact(model_path: str = str(ROLE_MODEL_PATH)) -> Dict[str, Any]:
    p = Path(model_path)
    if not p.exists():
        raise FileNotFoundError(f"Saved role classifier not found: {p.name}")
    try:
        obj = joblib.load(p)
    except Exception as exc:
        raise RuntimeError(f"Failed to load role classifier: {exc}") from exc
    if not isinstance(obj, dict) or "pipeline" not in obj:
        raise RuntimeError("Invalid role classifier artifact format.")
    return obj


@lru_cache(maxsize=1)
def load_role_metadata(meta_path: str = str(ROLE_META_PATH)) -> Dict[str, Any]:
    p = Path(meta_path)
    if not p.exists():
        raise FileNotFoundError(f"Role classifier metadata not found: {p.name}")
    return json.loads(p.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _get_reference_maps() -> Dict[str, Any]:
    store = DataStore.load_all()
    return build_reference_maps(store["jobs"], store["skills"])


def get_role_model_metrics() -> Dict[str, Any]:
    if not ROLE_EVAL_JSON.exists():
        return {"available": False, "error": "Role classifier evaluation report not found."}
    data = json.loads(ROLE_EVAL_JSON.read_text(encoding="utf-8"))
    return {"available": True, **data}


def predict_role(payload: Dict[str, Any], model_path: str = str(ROLE_MODEL_PATH)) -> Dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValueError("JSON request body is required.")

    skills = payload.get("skills")
    if not isinstance(skills, list) or len([s for s in skills if str(s).strip()]) == 0:
        raise ValueError("'skills' must be a non-empty list of technical skill names or IDs.")

    try:
        min_exp = float(payload.get("min_experience_yrs", 2.0))
        max_exp = float(payload.get("max_experience_yrs", max(min_exp, min_exp + 2.0)))
    except (TypeError, ValueError) as exc:
        raise ValueError("'min_experience_yrs' and 'max_experience_yrs' must be numeric.") from exc

    if np.isnan(min_exp) or np.isnan(max_exp) or min_exp < 0 or max_exp < min_exp or max_exp > 45:
        raise ValueError("Invalid experience range: require 0 <= min_experience_yrs <= max_experience_yrs <= 45.")

    meta = load_role_metadata()
    valid_work_modes = set(meta.get("valid_work_modes", ["Onsite", "Hybrid", "Remote"]))
    work_mode = str(payload.get("work_mode", "Onsite")).strip()
    if work_mode not in valid_work_modes:
        raise ValueError(f"Invalid 'work_mode'. Allowed: {sorted(valid_work_modes)}.")

    ref_maps = _get_reference_maps()
    X_row, matched_ids, unmatched = build_single_role_inference_row(
        {
            "skills": skills,
            "min_experience_yrs": min_exp,
            "max_experience_yrs": max_exp,
            "work_mode": work_mode,
        },
        meta,
        ref_maps,
    )
    if len(matched_ids) == 0:
        raise ValueError("None of the provided skills matched supported ESCO canonical skills. Try standard technical skills (e.g. Python, SQL, React, AWS).")

    art = load_role_artifact(model_path)
    pipe = art["pipeline"]
    classes: List[str] = art["classes"]
    uses_le: bool = bool(art.get("uses_label_encoder", False))

    top_predictions = []
    if hasattr(pipe, "predict_proba"):
        probs = pipe.predict_proba(X_row)[0]
        if uses_le:
            class_labels = classes
        else:
            class_labels = [str(c) for c in pipe.classes_]
        order = np.argsort(probs)[::-1][:3]
        score_key = "calibrated_probability" if meta.get("probabilities_calibrated") else "model_score"
        for rank, idx in enumerate(order, 1):
            top_predictions.append({
                "rank": rank,
                "role_category": class_labels[idx],
                score_key: round(float(probs[idx]), 4),
            })
    else:
        pred_raw = pipe.predict(X_row)[0]
        pred_label = art["label_encoder"].inverse_transform([pred_raw])[0] if uses_le else str(pred_raw)
        top_predictions.append({"rank": 1, "role_category": pred_label})

    eval_data = get_role_model_metrics()
    test_m = eval_data.get("test_metrics", {})

    return {
        "top_roles": top_predictions,
        "probabilities_calibrated": bool(meta.get("probabilities_calibrated", False)),
        "matched_skill_count": len(matched_ids),
        "unmatched_skills": unmatched,
        "model_version": meta.get("model_version"),
        "best_algorithm": meta.get("best_algorithm"),
        "test_macro_f1": test_m.get("macro_f1"),
        "test_weighted_f1": test_m.get("weighted_f1"),
        "test_top1_accuracy": test_m.get("top1_accuracy"),
        "test_top3_accuracy": test_m.get("top3_accuracy"),
        "recommendation_note": (
            "Role suggestions are data-driven recommendations learned from ESCO technical skills (excluding job titles) "
            "and do not guarantee hiring eligibility."
        ),
    }
