"""Automated verification & unit tests for the SkillPulse K-Means Skill Demand Clustering model."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

from backend.app import create_app
from backend.config import Config
from backend.services.clustering_service import (
    load_saved_kmeans_pipeline,
    predict_skill_cluster,
)

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def flask_client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_required_ml_artifacts_exist_and_non_empty():
    expected_paths = [
        Config.SKILL_KMEANS_JOBLIB_PATH,
        Config.SKILL_KMEANS_META_PATH,
        Config.SKILL_CLUSTER_ASSIGN_PATH,
        Config.SKILL_CLUSTER_PROFILES_PATH,
        Config.SKILL_KMEANS_EVAL_PATH,
        ROOT / "reports" / "ml" / "kmeans_elbow_plot.png",
        ROOT / "reports" / "ml" / "kmeans_cluster_visualization.png",
    ]
    for path in expected_paths:
        assert path.exists(), f"Missing ML artifact: {path}"
        assert path.stat().st_size > 0, f"Empty ML artifact: {path}"


def test_fresh_process_model_loading_matches_saved_assignments():
    """Load the saved .joblib pipeline in an isolated Python subprocess and verify 100% prediction match."""
    script = (
        "import json, joblib, numpy as np, pandas as pd; "
        f"meta = json.loads(open(r'{Config.SKILL_KMEANS_META_PATH}', encoding='utf-8').read()); "
        f"pipe = joblib.load(r'{Config.SKILL_KMEANS_JOBLIB_PATH}'); "
        f"df = pd.read_csv(r'{Config.SKILL_CLUSTER_ASSIGN_PATH}', low_memory=False); "
        "df['log_job_count'] = np.log1p(df['job_count']); "
        "preds = pipe.predict(df[meta['feature_columns']]); "
        "matches = int((preds == df['cluster_id'].to_numpy()).sum()); "
        "print(json.dumps({'total': len(df), 'matches': matches, 'steps': list(pipe.named_steps.keys())}))"
    )
    proc = subprocess.run(
        [sys.executable, "-c", script],
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    )
    result = json.loads(proc.stdout.strip())
    assert result["total"] == 1350
    assert result["matches"] == result["total"]
    assert result["steps"] == ["imputer", "scaler", "kmeans"]


def test_valid_single_skill_inference_and_nan_salary_imputation():
    sample_complete = {
        "log_job_count": 7.5,
        "demand_pct": 6.0,
        "role_coverage_pct": 89.5,
        "city_coverage_pct": 20.0,
        "median_salary_lpa": 16.0,
        "mean_min_experience": 5.2,
        "fresher_share_pct": 14.0,
        "remote_hybrid_share_pct": 18.0,
    }
    res_complete = predict_skill_cluster(sample_complete)
    assert isinstance(res_complete["cluster_id"], int)
    assert 0 <= res_complete["cluster_id"] <= 4
    assert isinstance(res_complete["cluster_label"], str) and len(res_complete["cluster_label"]) > 0

    # Missing salary (None) must be handled cleanly by SimpleImputer inside the Pipeline
    sample_missing_salary = dict(sample_complete)
    sample_missing_salary["median_salary_lpa"] = None
    res_missing = predict_skill_cluster(sample_missing_salary)
    assert 0 <= res_missing["cluster_id"] <= 4


def test_inference_error_handling_invalid_and_infinite_inputs():
    bad_string = {
        "log_job_count": "not-a-number",
        "demand_pct": 1.0,
        "role_coverage_pct": 20.0,
        "city_coverage_pct": 5.0,
        "median_salary_lpa": 10.0,
        "mean_min_experience": 3.0,
        "fresher_share_pct": 20.0,
        "remote_hybrid_share_pct": 10.0,
    }
    with pytest.raises(ValueError):
        predict_skill_cluster(bad_string)

    inf_val = dict(bad_string)
    inf_val["log_job_count"] = float("inf")
    with pytest.raises(ValueError):
        predict_skill_cluster(inf_val)


def test_missing_and_corrupted_model_file_handling(tmp_path):
    missing_path = tmp_path / "does_not_exist.joblib"
    with pytest.raises(FileNotFoundError):
        load_saved_kmeans_pipeline(str(missing_path))

    corrupted_path = tmp_path / "corrupted.joblib"
    corrupted_path.write_bytes(b"not a valid joblib pickle stream")
    with pytest.raises(RuntimeError):
        load_saved_kmeans_pipeline(str(corrupted_path))


def test_cluster_assignments_data_integrity_and_label_neutrality():
    df = pd.read_csv(Config.SKILL_CLUSTER_ASSIGN_PATH, low_memory=False)
    assert len(df) == 1350
    assert df["canonical_skill_id"].nunique() == 1350
    assert set(df["cluster_id"].unique()) == {0, 1, 2, 3, 4}

    # Missing salaries must remain NaN, never encoded as 0.0
    non_null_sal = df["median_salary_lpa"].dropna()
    assert (non_null_sal > 0).all()
    assert df["median_salary_lpa"].isna().sum() == 431

    # Labels must be cross-sectional, never temporal growth claims
    forbidden = ("emerging", "high-growth", "future-proof", "declining")
    for label in df["cluster_label"].dropna().unique():
        low = str(label).lower()
        for word in forbidden:
            assert word not in low, f"Forbidden temporal word '{word}' found in cluster label '{label}'"


def test_flask_ml_skill_clusters_endpoint(flask_client):
    for endpoint in ("/api/ml/skill-clusters", "/api/clusters"):
        resp = flask_client.get(endpoint)
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["available"] is True
        assert data["pipeline_loaded_from_disk"] is True
        assert data["selected_k"] == 5
        assert data["eligible_skills_clustered"] == 1350
        assert 0.0 < data["silhouette_score"] < 1.0
        assert 0.9 <= data["stability_ari_mean"] <= 1.0
        assert len(data["cluster_profiles"]) == 5
        assert len(data["assignments"]) > 0
        assert data["metadata"]["model_name"] == "skill_demand_kmeans"
        assert len(data["metadata"]["feature_columns"]) == 8


def test_flask_graceful_fallback_when_model_artifacts_missing(flask_client, monkeypatch, tmp_path):
    """Missing ML artifacts must return graceful available=False JSON and never break unrelated routes."""
    monkeypatch.setattr(Config, "SKILL_CLUSTER_ASSIGN_PATH", tmp_path / "missing_assignments.csv")
    monkeypatch.setattr(Config, "SKILL_CLUSTER_PROFILES_PATH", tmp_path / "missing_profiles.csv")

    resp = flask_client.get("/api/ml/skill-clusters")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["available"] is False
    assert "error" in data and len(data["error"]) > 0

    # Unrelated dashboard route must remain 100% healthy
    overview_resp = flask_client.get("/api/overview")
    assert overview_resp.status_code == 200
    overview_data = overview_resp.get_json()
    assert overview_data["kpis"]["total_tech_jobs"] == 32438

