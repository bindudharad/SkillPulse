"""Clustering service serving the saved joblib K-Means pipeline, profiles, and assignments."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List

import joblib
import numpy as np
import pandas as pd

from backend.config import Config
from backend.data_loader import DataStore, safe_float, safe_int


@lru_cache(maxsize=1)
def load_saved_kmeans_pipeline(model_path: str = str(Config.SKILL_KMEANS_JOBLIB_PATH)):
    """Load fitted scikit-learn Pipeline from disk with safe missing/corrupted handling."""
    p = Path(model_path)
    if not p.exists():
        raise FileNotFoundError(f"Saved model file not found: {p.name}")
    try:
        model = joblib.load(p)
    except Exception as exc:
        raise RuntimeError(f"Failed to load saved K-Means model: {exc}") from exc
    if not hasattr(model, "predict"):
        raise RuntimeError("Loaded object does not implement predict().")
    return model


def predict_skill_cluster(feature_row: Dict[str, Any], model_path: str = str(Config.SKILL_KMEANS_JOBLIB_PATH)) -> dict:
    """Run safe inference on a single skill feature dictionary using the saved Pipeline."""
    meta = json.loads(Config.SKILL_KMEANS_META_PATH.read_text(encoding="utf-8")) if Config.SKILL_KMEANS_META_PATH.exists() else {}
    feature_cols: List[str] = meta.get("feature_columns", [])
    if not feature_cols:
        raise RuntimeError("Model metadata feature_columns missing.")

    vals = []
    for col in feature_cols:
        raw = feature_row.get(col, np.nan)
        try:
            v = float(raw) if raw is not None and str(raw).strip() != "" else np.nan
            if np.isinf(v):
                raise ValueError(f"Infinite value for feature '{col}'")
            vals.append(v)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Invalid numeric value for feature '{col}'") from exc

    pipeline = load_saved_kmeans_pipeline(model_path)
    X = pd.DataFrame([vals], columns=feature_cols)
    cid = int(pipeline.predict(X)[0])
    label = meta.get("cluster_labels", {}).get(str(cid), f"Cluster {cid}")
    return {"cluster_id": cid, "cluster_label": label}


def get_clusters_payload(cluster_id: int | None = None, domain: str = "", limit: int = 300) -> dict:
    """Unified payload for both GET /api/ml/skill-clusters and GET /api/clusters."""
    assign_path = Config.SKILL_CLUSTER_ASSIGN_PATH
    profiles_path = Config.SKILL_CLUSTER_PROFILES_PATH
    eval_path = Config.SKILL_KMEANS_EVAL_PATH
    meta_path = Config.SKILL_KMEANS_META_PATH

    if not assign_path.exists() or not profiles_path.exists():
        # Graceful fallback if model artifacts not yet generated
        return {"available": False, "error": "Trained K-Means model artifacts are not available.", "clusters": [], "skills": []}

    pipeline_ready = False
    try:
        load_saved_kmeans_pipeline()
        pipeline_ready = True
    except Exception:
        pipeline_ready = False

    df = pd.read_csv(assign_path, low_memory=False)
    prof_df = pd.read_csv(profiles_path, low_memory=False)
    eval_data = json.loads(eval_path.read_text(encoding="utf-8")) if eval_path.exists() else {}
    meta_data = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}

    sub = df.copy()
    if cluster_id is not None:
        sub = sub[sub["cluster_id"] == cluster_id].sort_values("job_count", ascending=False)
        selected_rows = sub.head(limit)
    else:
        if domain:
            sub = sub[sub["domain"].fillna("").str.lower() == domain.lower()]
        # Stratified top-N per cluster by job_count so all 5 clusters appear on initial scatter render
        per_cluster = max(1, limit // max(1, sub["cluster_id"].nunique()))
        selected_rows = (
            sub.sort_values("job_count", ascending=False)
            .groupby("cluster_id", group_keys=False)
            .head(per_cluster)
            .sort_values("job_count", ascending=False)
            .head(limit)
        )
    if cluster_id is not None and domain:
        selected_rows = selected_rows[selected_rows["domain"].fillna("").str.lower() == domain.lower()]

    skills_list = [
        {
            "canonical_skill_id": r["canonical_skill_id"],
            "skill": r["canonical_skill_name"],
            "domain": r.get("domain", "Other Technical"),
            "normalization_source": r.get("normalization_source", "normalized_text"),
            "cluster_id": safe_int(r["cluster_id"]),
            "cluster_label": r["cluster_label"],
            "job_count": safe_int(r["job_count"]),
            "demand_pct": safe_float(r["demand_pct"]),
            "role_breadth": safe_int(r["role_breadth"]),
            "role_coverage_pct": safe_float(r.get("role_coverage_pct")),
            "city_breadth": safe_int(r["city_breadth"]),
            "city_coverage_pct": safe_float(r.get("city_coverage_pct")),
            "disclosed_salary_count": safe_int(r.get("disclosed_salary_count")),
            "median_salary_lpa": safe_float(r.get("median_salary_lpa")),
            "mean_min_experience": safe_float(r.get("mean_min_experience")),
            "fresher_share_pct": safe_float(r.get("fresher_share_pct")),
            "pca_pc1": safe_float(r.get("pca_pc1")),
            "pca_pc2": safe_float(r.get("pca_pc2")),
        }
        for r in selected_rows.to_dict("records")
    ]

    profiles = [
        {
            "cluster_id": safe_int(r["cluster_id"]),
            "cluster_label": r["cluster_label"],
            "skill_count": safe_int(r["skill_count"]),
            "avg_job_count": safe_float(r["avg_job_count"]),
            "demand_pct": safe_float(r["avg_demand_pct"]),
            "avg_demand_pct": safe_float(r["avg_demand_pct"]),
            "role_breadth": safe_float(r["avg_role_breadth"]),
            "avg_role_coverage_pct": safe_float(r["avg_role_coverage_pct"]),
            "avg_city_breadth": safe_float(r["avg_city_breadth"]),
            "avg_city_coverage_pct": safe_float(r["avg_city_coverage_pct"]),
            "skills_with_reliable_salary": safe_int(r["skills_with_reliable_salary"]),
            "median_salary_lpa": safe_float(r.get("median_salary_lpa")),
            "avg_min_experience": safe_float(r["avg_min_experience"]),
            "fresher_share_pct": safe_float(r["avg_fresher_share_pct"]),
            "avg_remote_hybrid_share_pct": safe_float(r["avg_remote_hybrid_share_pct"]),
            "representative_skills": r["representative_skills"],
        }
        for r in prof_df.to_dict("records")
    ]

    return {
        "available": True,
        "pipeline_loaded_from_disk": pipeline_ready,
        "selected_k": eval_data.get("selected_k"),
        "silhouette_score": eval_data.get("selected_silhouette_score"),
        "inertia": eval_data.get("selected_inertia"),
        "stability_ari_mean": eval_data.get("stability_ari_mean"),
        "eligible_skills_clustered": int(len(df)),
        "k_evaluation": eval_data.get("k_evaluation", []),
        "pca_explained_variance": eval_data.get("pca_visualization_explained_variance_ratio", []),
        "centroids": profiles,
        "cluster_profiles": profiles,
        "skills": skills_list,
        "assignments": skills_list,
        "metadata": {
            "model_name": meta_data.get("model_name"),
            "model_type": meta_data.get("model_type"),
            "training_timestamp_utc": meta_data.get("training_timestamp_utc"),
            "random_state": meta_data.get("random_state"),
            "feature_columns": meta_data.get("feature_columns", []),
        },
    }
