"""Comprehensive automated tests for SkillPulse ML engine, trained models, forecasting gate, and Flask ML APIs."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app import create_app
from backend.services.role_ml_service import predict_role
from backend.services.salary_ml_service import predict_salary
from ml.config import (
    JOBSPIQ_SNAPSHOTS_PATH,
    ROLE_EVAL_JSON,
    ROLE_META_PATH,
    ROLE_MODEL_PATH,
    SALARY_EVAL_JSON,
    SALARY_META_PATH,
    SALARY_MODEL_PATH,
)
from ml.data_pipeline import build_group_key, build_job_skill_aggregations, get_sorted_domains, load_core_datasets
from ml.emerging_skills import generate_emerging_skill_labels
from ml.features import prepare_role_dataframe, prepare_salary_dataframe
from ml.forecasting import evaluate_forecast_series, ingest_snapshot_file, validate_snapshot_dataframe


# ---------------------------------------------------------------------
# 1. DATA ENGINEERING & LEAKAGE PREVENTION TESTS
# ---------------------------------------------------------------------

def test_data_loading_and_skill_id_deduplication():
    jobs, rels, skills = load_core_datasets()
    assert len(jobs) == 32438
    assert jobs["job_id"].duplicated().sum() == 0
    assert skills["canonical_skill_id"].duplicated().sum() == 0
    assert rels.duplicated(subset=["job_id", "canonical_skill_id"]).sum() == 0


def test_salary_feature_engineering_hidden_zero_sentinel_and_no_leakage():
    jobs, rels, skills = load_core_datasets()
    domains = get_sorted_domains(skills)
    agg, dom_cols = build_job_skill_aggregations(rels, skills, domains)
    sample = jobs.head(200).copy()
    df, _ = prepare_salary_dataframe(sample, agg, dom_cols)

    # Sentinel company_rating == 0 must become NaN with has_company_rating == 0
    zero_mask = sample["company_rating"] == 0
    if zero_mask.any():
        assert df.loc[zero_mask, "company_rating_clean"].isna().all()
        assert (df.loc[zero_mask, "has_company_rating"] == 0.0).all()

    # Non-negative experience span
    assert (df["experience_span"] >= 0).all()


def test_role_features_exclude_normalized_title_and_zero_group_overlap():
    meta = json.loads(ROLE_META_PATH.read_text(encoding="utf-8"))
    all_feats = (
        meta["feature_schema"]["numeric_columns"]
        + meta["feature_schema"]["categorical_columns"]
        + meta["feature_schema"]["text_columns"]
    )
    assert "normalized_title" not in all_feats

    sal_eval = json.loads(SALARY_EVAL_JSON.read_text(encoding="utf-8"))
    assert sal_eval["data_summary"]["group_overlap_count"] == 0

    role_eval = json.loads(ROLE_EVAL_JSON.read_text(encoding="utf-8"))
    assert role_eval["data_summary"]["group_overlap_count"] == 0


# ---------------------------------------------------------------------
# 2. MODEL 1 (SALARY PREDICTOR) ARTIFACT & INFERENCE TESTS
# ---------------------------------------------------------------------

def test_salary_model_artifacts_and_fresh_load():
    assert SALARY_MODEL_PATH.exists() and SALARY_MODEL_PATH.stat().st_size > 1000
    assert SALARY_META_PATH.exists()
    assert SALARY_EVAL_JSON.exists()
    mdl = joblib.load(SALARY_MODEL_PATH)
    assert hasattr(mdl, "predict")


def test_salary_inference_valid_unknown_city_unseen_skills():
    res = predict_salary({
        "skills": ["Python", "SQL", "AWS", "TotallyFakeSkillXYZ999"],
        "role_category": "Data Engineer",
        "city": "UnknownSmallTown123",
        "min_experience_yrs": 3,
        "max_experience_yrs": 6,
        "work_mode": "Hybrid",
    })
    assert 0.5 <= res["predicted_salary_lpa"] <= 250.0
    assert res["matched_skill_count"] >= 3
    assert "TotallyFakeSkillXYZ999" in res["unmatched_skills"]
    assert res["test_mae_lpa"] is not None
    assert res["test_r2"] is not None
    assert res["disclosure_caveat"]


def test_salary_inference_rejects_invalid_inputs():
    with pytest.raises(ValueError):
        predict_salary({"skills": [], "role_category": "Data Engineer", "min_experience_yrs": 2, "max_experience_yrs": 4})
    with pytest.raises(ValueError):
        predict_salary({"skills": ["Python"], "role_category": "Data Engineer", "min_experience_yrs": 8, "max_experience_yrs": 3})
    with pytest.raises(ValueError):
        predict_salary({"skills": ["Python"], "role_category": "Data Engineer", "min_experience_yrs": -1, "max_experience_yrs": 2})
    with pytest.raises(ValueError):
        predict_salary({"skills": ["Python"], "role_category": "Data Engineer", "min_experience_yrs": 2, "max_experience_yrs": 4, "work_mode": "Mars"})


# ---------------------------------------------------------------------
# 3. MODEL 2 (ROLE CLASSIFIER) ARTIFACT & INFERENCE TESTS
# ---------------------------------------------------------------------

def test_role_classifier_artifacts_and_top3_prediction():
    assert ROLE_MODEL_PATH.exists() and ROLE_MODEL_PATH.stat().st_size > 1000
    assert ROLE_META_PATH.exists()
    assert ROLE_EVAL_JSON.exists()

    res = predict_role({
        "skills": ["Python", "PyTorch", "TensorFlow", "Machine Learning"],
        "min_experience_yrs": 3,
        "max_experience_yrs": 6,
        "work_mode": "Hybrid",
    })
    assert len(res["top_roles"]) == 3
    assert res["top_roles"][0]["rank"] == 1
    assert res["test_macro_f1"] is not None
    assert res["test_top3_accuracy"] is not None


def test_role_classifier_rejects_unrecognized_only_skills():
    with pytest.raises(ValueError):
        predict_role({"skills": ["CompletelyNonexistentSkillABC123"]})


# ---------------------------------------------------------------------
# 4. FORECASTING GATE & EMERGING-SKILL INFRASTRUCTURE TESTS
# ---------------------------------------------------------------------

def test_snapshot_validation_and_strict_18_month_gate(tmp_path):
    snaps = pd.read_csv(JOBSPIQ_SNAPSHOTS_PATH)
    val = validate_snapshot_dataframe(snaps)
    assert val["valid"] is True
    assert val["distinct_dates"] == 2
    assert val["ready_for_forecasting"] is False
    assert val["observation_deficit"] == 16

    # Forecasting evaluator must refuse < 18 points
    py_series = snaps[snaps["skill"] == "Python"]["share_of_tech_jobs_pct"]
    fc_res = evaluate_forecast_series(py_series)
    assert fc_res["available"] is False
    assert fc_res["status"] == "blocked_insufficient_history"

    # Emerging skill label generator must refuse 2 dates
    em_res = generate_emerging_skill_labels(snaps)
    assert em_res["available"] is False
    assert em_res["status"] == "blocked_insufficient_history"

    # Reject duplicate (as_of, skill) in incoming snapshot
    bad_df = pd.DataFrame([
        {"as_of": "2026-12-01", "skill": "Python", "active_jobs": 1000, "share_of_tech_jobs_pct": 25.0},
        {"as_of": "2026-12-01", "skill": "Python", "active_jobs": 1000, "share_of_tech_jobs_pct": 25.0},
    ])
    bad_val = validate_snapshot_dataframe(bad_df)
    assert bad_val["valid"] is False

    # Valid ingestion into temp target file
    in_csv = tmp_path / "new_snap.csv"
    target_csv = tmp_path / "combined.csv"
    pd.DataFrame([
        {"as_of": "2026-12-01", "skill": "Python", "active_jobs": 1200, "share_of_tech_jobs_pct": 26.5},
    ]).to_csv(in_csv, index=False)
    ing_res = ingest_snapshot_file(in_csv, target_csv=target_csv)
    assert ing_res["valid"] is True
    assert ing_res["distinct_dates"] == 1
    assert "target_sha256" in ing_res


# ---------------------------------------------------------------------
# 5. FLASK ML REST API ENDPOINT TESTS
# ---------------------------------------------------------------------

def test_flask_ml_endpoints_end_to_end():
    app = create_app()
    client = app.test_client()

    # 1. Model registry status
    r_stat = client.get("/api/ml/models/status")
    assert r_stat.status_code == 200
    models = {m["name"]: m for m in r_stat.get_json()["models"]}
    assert models["salary_predictor"]["status"] == "trained"
    assert models["salary_predictor"]["deployed"] is True
    assert models["role_classifier"]["status"] == "trained"
    assert models["role_classifier"]["deployed"] is True
    assert models["skill_demand_kmeans"]["status"] == "trained"
    assert models["skill_forecaster"]["status"] == "blocked_insufficient_history"
    assert models["skill_forecaster"]["deployed"] is False

    # 2. Salary prediction valid & invalid
    r_sal = client.post("/api/ml/predict-salary", json={
        "skills": ["Python", "SQL", "AWS"],
        "role_category": "Data Engineer",
        "city": "bangalore",
        "min_experience_yrs": 4,
        "max_experience_yrs": 7,
        "work_mode": "Hybrid",
    })
    assert r_sal.status_code == 200
    sal_json = r_sal.get_json()
    assert sal_json["predicted_salary_lpa"] > 0
    assert sal_json["test_mae_lpa"] > 0

    r_sal_bad = client.post("/api/ml/predict-salary", json={"skills": []})
    assert r_sal_bad.status_code == 400

    # 3. Salary metrics
    r_sal_m = client.get("/api/ml/salary-model/metrics")
    assert r_sal_m.status_code == 200
    assert r_sal_m.get_json()["available"] is True

    # 4. Role prediction valid & invalid
    r_role = client.post("/api/ml/predict-role", json={
        "skills": ["React", "TypeScript", "JavaScript", "CSS"],
        "min_experience_yrs": 2,
        "max_experience_yrs": 5,
        "work_mode": "Remote",
    })
    assert r_role.status_code == 200
    role_json = r_role.get_json()
    assert len(role_json["top_roles"]) == 3

    r_role_bad = client.post("/api/ml/predict-role", json={"skills": []})
    assert r_role_bad.status_code == 400

    # 5. Role metrics
    r_role_m = client.get("/api/ml/role-model/metrics")
    assert r_role_m.status_code == 200
    assert r_role_m.get_json()["available"] is True
