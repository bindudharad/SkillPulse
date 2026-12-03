"""
SkillPulse — Phase 15 Complete Automated Backend, NLP & ML Test Suite.

Covers all 13 required backend/ML/privacy test areas:
1. Dataset loading & cache integrity
2. Duplicate job-skill relationship prevention
3. Email & Indian phone PII redaction
4. Skill normalization & ESCO mapping
5. NLP skill extraction & domain classification
6. Job-demand percentage calculations
7. City demand denominators
8. Role demand denominators
9. Salary missing-value handling
10. K-Means feature preparation & saved model artifacts
11. Forecast availability scientific gate
12. All 17 Flask API JSON responses, query filters, CORS & error handling
13. End-to-end API privacy protection (zero emails / Indian phones)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.deduplicate_skill_relationships import deduplicate_dataframe
from scripts.redact_pii import EMAIL_PATTERN, INDIAN_PHONE_PATTERN, redact_text
from scripts.normalize_city_coordinates import geocode_job_record, normalize_city_name, validate_coordinates
from scripts.run_preprocessing_pipeline import compute_demand_pct
from scripts.extract_skills_nlp import compile_lexicon_matchers, evaluate_on_gold_sample, classify_domain
from scripts.train_kmeans import prepare_clustering_features
from backend.app import create_app
from backend.data_loader import DataStore, safe_float, safe_int


def test_01_dataset_loading():
    DataStore.clear_cache()
    store = DataStore.load_all()
    assert len(store["jobs"]) == 32438
    assert len(store["skills"]) > 10000
    assert len(store["relationships"]) == 239262
    assert len(store["skill_clusters"]) > 100
    assert len(store["jobspiq_snapshots"]) == 152


def test_02_duplicate_job_skill_prevention():
    esco_fixture = {
        "python": ("ESCO-PY", "Python (computer programming)"),
        "microsoft office": ("ESCO-MSO", "Microsoft Office"),
    }
    df = pd.DataFrame([
        {"jobId": "101", "skill": "Python"},
        {"jobId": "101", "skill": "Python"},
        {"jobId": "101", "skill": "M.S Office"},
        {"jobId": "101", "skill": "MS Office"},
        {"jobId": "102", "skill": "Python"},
    ])
    dedup, dups, summary = deduplicate_dataframe(df, esco_fixture)
    assert len(dedup) == 3
    assert len(dups) == 2
    assert summary["exact_row_duplicates_removed"] == 1
    assert summary["canonical_alias_duplicates_removed"] == 1
    assert dedup.duplicated(subset=["job_id", "canonical_skill_id"]).sum() == 0


def test_03_pii_redaction_emails_and_indian_phones():
    sample = (
        "Email hr.team+india@acme-corp.co.in or call +919876543210, +91 98765 43210, "
        "9876543210, 987-654-3210. Job ID 270925008041, Pin 560001."
    )
    redacted, ec, pc = redact_text(sample)
    assert ec == 1 and pc == 4
    assert "270925008041" in redacted and "560001" in redacted
    assert not EMAIL_PATTERN.search(redacted)
    assert not INDIAN_PHONE_PATTERN.search(redacted)


def test_04_city_normalization_and_coordinates():
    assert normalize_city_name("Bengaluru") == "bangalore"
    assert normalize_city_name("Gurugram(Cyber City)") == "gurgaon"
    assert validate_coordinates(12.9716, 77.5946) is True
    assert validate_coordinates(95.0, 77.5946) is False
    city_index = {
        "aurangabad": [
            {"state": "Maharashtra", "latitude": 19.87, "longitude": 75.34},
            {"state": "Bihar", "latitude": 24.75, "longitude": 84.37},
        ]
    }
    assert geocode_job_record("Aurangabad", "Aurangabad(Waluj)", city_index)[4] == "ambiguous"
    assert geocode_job_record("Aurangabad", "Aurangabad, Maharashtra", city_index)[4] == "matched"


def test_05_nlp_extraction_and_domain_classification():
    matchers = compile_lexicon_matchers()
    res = evaluate_on_gold_sample(matchers)
    assert res["precision"] >= 0.9
    assert res["recall"] >= 0.9
    assert classify_domain("Python") == "Programming Languages"
    assert classify_domain("Kubernetes") == "DevOps"
    assert classify_domain("Generative AI") == "Artificial Intelligence"


def test_06_demand_percentage_and_denominators():
    assert compute_demand_pct(pd.Series([25, 50, 0]), 200).tolist() == [12.5, 25.0, 0.0]
    assert compute_demand_pct(pd.Series([25]), 0).tolist() == [0.0]
    store = DataStore.load_all()
    cs = store["city_skills"].head(50)
    assert np.allclose(cs["city_skill_demand_pct"], (cs["job_count"] / cs["city_total_jobs"] * 100.0).round(4), atol=1e-3)
    rs = store["role_skills"].head(50)
    assert np.allclose(rs["role_skill_demand_pct"], (rs["job_count"] / rs["role_total_jobs"] * 100.0).round(4), atol=1e-3)


def test_07_salary_missing_value_handling():
    assert safe_float(None) is None and safe_float(float("nan")) is None
    assert safe_int(None) == 0
    jobs = DataStore.load_all()["jobs"]
    undisclosed = jobs[jobs["salary_disclosed"] == False]
    assert undisclosed["salary_lpa"].isna().all()


def test_08_kmeans_features_and_artifacts():
    feat_fixture = pd.DataFrame([
        {"canonical_skill_id": "S1", "canonical_skill_name": "Python", "job_count": 500, "demand_pct": 15.0, "role_breadth": 10, "city_breadth": 50, "disclosed_salary_count": 100, "median_salary_lpa": 14.0, "mean_min_experience": 3.5, "fresher_share_pct": 20.0, "remote_hybrid_share_pct": 15.0},
        {"canonical_skill_id": "S2", "canonical_skill_name": "RareTech", "job_count": 30, "demand_pct": 0.1, "role_breadth": 2, "city_breadth": 5, "disclosed_salary_count": 2, "median_salary_lpa": 8.0, "mean_min_experience": 2.0, "fresher_share_pct": 10.0, "remote_hybrid_share_pct": 5.0},
    ])
    prep = prepare_clustering_features(feat_fixture, pd.DataFrame(), min_jobs=25)
    assert pd.isna(prep.loc[prep["canonical_skill_id"] == "S2", "median_salary_lpa"].iloc[0])
    assert (ROOT / "models/saved_models/kmeans/kmeans_model.pkl").exists()
    assert (ROOT / "models/saved_models/kmeans/scaler.pkl").exists()
    assert (ROOT / "models/saved_models/kmeans/evaluation_metrics.json").exists()


@pytest.fixture(scope="module")
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def test_09_all_17_flask_endpoints_cors_and_privacy(client):
    endpoints = [
        "/api/health",
        "/api/metadata",
        "/api/overview",
        "/api/filters",
        "/api/skills/top?limit=10",
        "/api/skills/trends?limit=10",
        "/api/skills/emerging?limit=10",
        "/api/skills/profile?skill=python",
        "/api/geography/overview?limit=10",
        "/api/geography/skills?city=bangalore&limit=10",
        "/api/roles",
        "/api/roles/skills?role=Software%20Engineer&limit=10",
        "/api/roles/matrix",
        "/api/salaries?limit=10",
        "/api/clusters",
        "/api/forecast/status",
        "/api/forecast",
    ]
    for ep in endpoints:
        resp = client.get(ep, headers={"Origin": "http://localhost:5173"})
        assert resp.status_code == 200, f"{ep} -> {resp.status_code}"
        payload = resp.get_json()
        assert isinstance(payload, dict)
        assert resp.headers.get("Access-Control-Allow-Origin") == "http://localhost:5173"
        body = json.dumps(payload)
        assert not EMAIL_PATTERN.search(body), f"Email leaked in {ep}"
        assert not INDIAN_PHONE_PATTERN.search(body), f"Phone leaked in {ep}"

    # Verify disallowed CORS origin is rejected
    bad_cors = client.get("/api/health", headers={"Origin": "https://untrusted.example.com"})
    assert bad_cors.headers.get("Access-Control-Allow-Origin") is None

    # Verify scientific forecast readiness gate
    fstatus = client.get("/api/forecast/status").get_json()
    assert fstatus["available"] is False
    assert fstatus["observations_available"] == 2
    assert fstatus["required_observations"] == 18

    # Verify error handling
    assert client.get("/api/skills/top?limit=invalid").status_code == 400
    assert client.get("/api/skills/profile").status_code == 400
    assert client.get("/api/skills/profile?skill=nonexistent_xyz_999").status_code == 404

    # Regression test for BUG-02: Overview top_skills must respect city/role filters & empty sets
    ov_filtered = client.get("/api/overview?city=bangalore").get_json()
    ov_all = client.get("/api/overview").get_json()
    assert ov_filtered["kpis"]["total_tech_jobs"] < ov_all["kpis"]["total_tech_jobs"]
    assert ov_filtered["top_skills"][0]["job_count"] < ov_all["top_skills"][0]["job_count"]
    ov_empty = client.get("/api/overview?city=nonexistent_xyz_city").get_json()
    assert ov_empty["kpis"]["total_tech_jobs"] == 0
    assert ov_empty["top_skills"] == []
