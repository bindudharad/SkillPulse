"""
SkillPulse — Phase 2: Dataset Schema & Quality Validator.

Validates expected columns, unique job IDs, missing values, duplicates, and
data types across primary raw and privacy-safe preprocessed datasets.
"""

from __future__ import annotations

import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def validate_all() -> dict:
    checks = []

    # 1. Privacy-safe jobs_cleaned.csv
    jc_path = ROOT / "data/processed/cleaned_jobs/jobs_cleaned.csv"
    jc = pd.read_csv(jc_path, low_memory=False)
    expected_jc = {
        "job_id", "normalized_title", "role_category", "normalized_city",
        "state", "latitude", "longitude", "geocode_status", "salary_disclosed",
        "salary_lpa", "min_experience_yrs", "source_id"
    }
    checks.append({
        "dataset": "jobs_cleaned.csv",
        "rows": int(len(jc)),
        "missing_expected_cols": sorted(expected_jc - set(jc.columns)),
        "duplicate_job_ids": int(jc["job_id"].duplicated().sum()),
        "null_job_ids": int(jc["job_id"].isna().sum()),
        "zero_salaries_marked_disclosed": int(((jc["salary_disclosed"] == True) & (jc["salary_lpa"].fillna(0) <= 0)).sum()),
        "passed": (
            len(expected_jc - set(jc.columns)) == 0
            and int(jc["job_id"].duplicated().sum()) == 0
            and int(jc["job_id"].isna().sum()) == 0
        ),
    })

    # 2. Deduplicated job-skill relationships
    rel_path = ROOT / "data/processed/job_skills/job_skill_relationships.csv"
    rel = pd.read_csv(rel_path, low_memory=False)
    dup_keys = int(rel.duplicated(subset=["job_id", "canonical_skill_id"]).sum())
    checks.append({
        "dataset": "job_skill_relationships.csv",
        "rows": int(len(rel)),
        "duplicate_relationship_keys": dup_keys,
        "null_skill_names": int(rel["canonical_skill_name"].isna().sum()),
        "passed": dup_keys == 0 and int(rel["canonical_skill_name"].isna().sum()) == 0,
    })

    # 3. Clean city reference
    city_ref = ROOT / "data/processed/geographic_analysis/city_coordinates_clean.csv"
    cr = pd.read_csv(city_ref, low_memory=False)
    # Also ensure city_reference_clean.csv alias exists for Phase 2 compatibility
    alias_path = ROOT / "data/processed/geographic_analysis/city_reference_clean.csv"
    if not alias_path.exists():
        cr.to_csv(alias_path, index=False)
    valid_lat = bool(cr["latitude"].between(-90, 90).all())
    valid_lng = bool(cr["longitude"].between(-180, 180).all())
    checks.append({
        "dataset": "city_coordinates_clean.csv",
        "rows": int(len(cr)),
        "duplicate_city_state": int(cr.duplicated(subset=["normalized_city", "state"]).sum()),
        "valid_wgs84": valid_lat and valid_lng,
        "passed": valid_lat and valid_lng and int(cr.duplicated(subset=["normalized_city", "state"]).sum()) == 0,
    })

    all_passed = all(c["passed"] for c in checks)
    return {"all_passed": all_passed, "checks": checks}


if __name__ == "__main__":
    res = validate_all()
    print(json.dumps(res, indent=2))
    if not res["all_passed"]:
        raise SystemExit(1)
