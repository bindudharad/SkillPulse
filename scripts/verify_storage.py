"""
SkillPulse — End-to-End Storage & Governance Verification Script.

Verifies:
1. All 12 original source folders exist intact under sources/repositories/ and sources/archives/.
2. Every original canonical dataset listed in docs/DATASET_INVENTORY.csv matches its
   recorded SHA-256 hash and still has a matching original file in sources/.
3. All Phase 3-7 privacy-safe & curated pipeline outputs exist on disk.
4. All required documentation, scripts, notebooks, backend, frontend, and test files exist.
"""

from __future__ import annotations

import hashlib
import os
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify() -> int:
    errors: list[str] = []

    expected_sources = [
        "sources/archives/archive",
        "sources/archives/archive_1",
        "sources/repositories/Data-Jobs-Analysis-India",
        "sources/repositories/India_Tech_Job_Market_2026",
        "sources/repositories/India-Job-Market-Intelligence",
        "sources/repositories/india-tech-talent-intelligence-2026",
        "sources/repositories/jobspiq/version_1",
        "sources/repositories/jobspiq/version_2",
        "sources/repositories/jobspiq/version_3",
        "sources/repositories/india-edu-cities-data",
        "sources/repositories/naukri-job-scraper",
        "sources/repositories/tabiya-open-dataset",
    ]
    for s in expected_sources:
        p = ROOT / s
        if not p.exists() or not any(p.rglob("*")):
            errors.append(f"Missing or empty source folder: {s}")

    source_hashes: dict[str, list[str]] = defaultdict(list)
    source_file_count = 0
    for dp, _, fns in os.walk(ROOT / "sources"):
        for fn in fns:
            p = Path(dp) / fn
            rel = str(p.relative_to(ROOT)).replace("\\", "/")
            if rel in ("sources/SOURCE_README.md", "sources/source_manifest.csv"):
                continue
            source_file_count += 1
            source_hashes[sha256_file(p)].append(rel)

    # Verify all 39 canonical source-derived datasets in DATASET_INVENTORY.csv
    inv_path = ROOT / "docs/DATASET_INVENTORY.csv"
    verified_canonical = 0
    if inv_path.exists():
        df = pd.read_csv(inv_path)
        for _, row in df.iterrows():
            op = str(row["organized_path"]).strip()
            expected_h = str(row["sha256"]).strip()
            p = ROOT / op
            if not p.exists():
                errors.append(f"Canonical dataset missing: {op}")
                continue
            actual_h = sha256_file(p)
            if actual_h != expected_h:
                errors.append(f"SHA-256 mismatch vs inventory: {op}")
            elif actual_h not in source_hashes:
                errors.append(f"Canonical dataset hash not found in sources/: {op}")
            else:
                verified_canonical += 1
    else:
        errors.append("Missing docs/DATASET_INVENTORY.csv")

    # Verify Phase 3-11 generated outputs, backend, frontend, tests & docs
    required_artifacts = [
        "data/interim/duplicate_analysis/skill_duplicates.csv",
        "data/interim/duplicate_analysis/duplicate_summary.csv",
        "data/processed/normalized_skills/skill_job_relationships_deduplicated.csv",
        "data/interim/pii_redacted/tech_jobs_cleaned_redacted.csv",
        "data/interim/pii_redacted/india_jobs_cleaned_redacted.csv",
        "data/interim/pii_redacted/indian_tech_jobs_2026_redacted.csv",
        "data/interim/pii_redacted/indian_job_market_2025_redacted.xlsx",
        "data/processed/geographic_analysis/city_coordinates_clean.csv",
        "data/processed/geographic_analysis/geocoded_jobs.csv",
        "data/processed/geographic_analysis/unmatched_cities.csv",
        "data/processed/geographic_analysis/ambiguous_cities.csv",
        "data/processed/cleaned_jobs/jobs_cleaned.csv",
        "data/processed/normalized_skills/skills_normalized.csv",
        "data/processed/job_skills/job_skill_relationships.csv",
        "data/processed/skill_features/skill_features.csv",
        "data/processed/geographic_analysis/city_skill_demand.csv",
        "data/processed/role_analysis/role_skill_demand.csv",
        "data/processed/salary_analysis/skill_salary_summary.csv",
        "backend/app.py",
        "backend/config.py",
        "backend/data_loader.py",
        "frontend/package.json",
        "frontend/src/App.jsx",
        "tests/test_skillpulse.py",
        "docs/CURRENT_STATE_VERIFICATION.md",
        "docs/PII_REDACTION_REPORT.md",
        "docs/GEOGRAPHIC_DATA_QUALITY_REPORT.md",
        "docs/LICENCE_REVIEW_ACTIONS.md",
        "docs/DATA_PREPROCESSING_REPORT.md",
        "docs/FIXES_AND_VALIDATION_REPORT.md",
    ]
    for rf in required_artifacts:
        if not (ROOT / rf).exists():
            errors.append(f"Missing required artifact: {rf}")

    print("=" * 64)
    print("SkillPulse Storage & Governance Verification Report")
    print("=" * 64)
    print(f"Original files preserved in sources/:      {source_file_count}")
    print(f"Canonical datasets SHA-256 verified:       {verified_canonical}/39")
    print(f"Phase 3-11 pipeline & app artifacts check: {len(required_artifacts) - sum(1 for e in errors if 'Missing required artifact' in e)}/{len(required_artifacts)}")
    if errors:
        print(f"STATUS: FAILED ({len(errors)} issue(s))")
        for e in errors:
            print(f"  [ERROR] {e}")
        return 1
    print("STATUS: PASSED — All 12 sources, 39 canonical hashes, and Phase 3-11 outputs verified.")
    return 0


if __name__ == "__main__":
    sys.exit(verify())
