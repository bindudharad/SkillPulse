"""
SkillPulse — Phase 7: Reproducible, Idempotent Data Preprocessing Pipeline.

Inputs (privacy-safe & curated only — never mutates raw/source files):
- data/interim/pii_redacted/tech_jobs_cleaned_redacted.csv
- data/processed/normalized_skills/skill_job_relationships_deduplicated.csv
- data/processed/geographic_analysis/geocoded_jobs.csv
- data/raw/historical_demand/jobspiq/2026-11-01/skills-demand-india.csv (benchmark only)

Outputs:
- data/processed/cleaned_jobs/jobs_cleaned.csv
- data/processed/normalized_skills/skills_normalized.csv
- data/processed/job_skills/job_skill_relationships.csv
- data/processed/skill_features/skill_features.csv
- data/processed/geographic_analysis/city_skill_demand.csv
- data/processed/role_analysis/role_skill_demand.csv
- data/processed/salary_analysis/skill_salary_summary.csv
- docs/DATA_PREPROCESSING_REPORT.md
"""

from __future__ import annotations

import re
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

REDACTED_TECH = ROOT / "data/interim/pii_redacted/tech_jobs_cleaned_redacted.csv"
DEDUP_SKILLS = ROOT / "data/processed/normalized_skills/skill_job_relationships_deduplicated.csv"
GEOCODED_JOBS = ROOT / "data/processed/geographic_analysis/geocoded_jobs.csv"

OUT_JOBS = ROOT / "data/processed/cleaned_jobs/jobs_cleaned.csv"
OUT_SKILLS = ROOT / "data/processed/normalized_skills/skills_normalized.csv"
OUT_REL = ROOT / "data/processed/job_skills/job_skill_relationships.csv"
OUT_FEAT = ROOT / "data/processed/skill_features/skill_features.csv"
OUT_CITY_SKILL = ROOT / "data/processed/geographic_analysis/city_skill_demand.csv"
OUT_ROLE_SKILL = ROOT / "data/processed/role_analysis/role_skill_demand.csv"
OUT_SALARY = ROOT / "data/processed/salary_analysis/skill_salary_summary.csv"
REPORT_PATH = ROOT / "docs/DATA_PREPROCESSING_REPORT.md"

EMAIL_CHECK_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


def normalize_job_title(title: str) -> str:
    if title is None or (isinstance(title, float) and pd.isna(title)):
        return "Unknown"
    s = re.sub(r"\s+", " ", str(title)).strip()
    return s


def compute_demand_pct(count: pd.Series, denominator: pd.Series | int) -> pd.Series:
    """Compute demand percentage safely with zero-division guard."""
    if isinstance(denominator, (int, float)):
        if denominator <= 0:
            return pd.Series(0.0, index=count.index)
        return (count / denominator * 100.0).round(4)
    denom = denominator.replace(0, np.nan)
    return (count / denom * 100.0).fillna(0.0).round(4)


def run_pipeline() -> dict:
    assert REDACTED_TECH.exists(), f"Missing privacy-safe input: {REDACTED_TECH}"
    assert DEDUP_SKILLS.exists(), f"Missing deduplicated skills: {DEDUP_SKILLS}"
    assert GEOCODED_JOBS.exists(), f"Missing geocoded jobs: {GEOCODED_JOBS}"

    jobs = pd.read_csv(REDACTED_TECH, low_memory=False)
    rels = pd.read_csv(DEDUP_SKILLS, low_memory=False)
    geo = pd.read_csv(GEOCODED_JOBS, low_memory=False)

    # 1. Schema validation & deduplication on job_id
    jobs["job_id"] = jobs["jobId"].astype(str).str.strip()
    jobs = jobs.drop_duplicates(subset=["job_id"], keep="first").copy()

    # Verify privacy safety (no emails in redacted description)
    rem_emails = int(jobs["jobDescription"].dropna().astype(str).str.contains(EMAIL_CHECK_RE, regex=True).sum())
    assert rem_emails == 0, f"Unredacted emails detected in input: {rem_emails}"

    # 2. Clean numeric salaries (0.0 -> NaN for undisclosed!)
    jobs["salary_lpa_raw"] = pd.to_numeric(jobs["salary_lpa"], errors="coerce")
    jobs["salary_disclosed"] = jobs["salary_lpa_raw"].notna() & (jobs["salary_lpa_raw"] > 0)
    jobs["salary_lpa_clean"] = np.where(jobs["salary_disclosed"], jobs["salary_lpa_raw"], np.nan)
    jobs["salary_inr_clean"] = np.where(jobs["salary_disclosed"], jobs["salary_lpa_raw"] * 100000.0, np.nan)

    jobs["min_experience_yrs"] = pd.to_numeric(jobs["minimumExperience"], errors="coerce")
    jobs["max_experience_yrs"] = pd.to_numeric(jobs["maximumExperience"], errors="coerce")
    jobs["normalized_title"] = jobs["title"].map(normalize_job_title)
    jobs["role_category"] = jobs["role_category"].fillna("Other Tech").astype(str).str.strip()
    jobs["work_mode"] = jobs["work_mode"].fillna("Unknown").astype(str).str.strip()
    jobs["fresher_eligible"] = jobs["fresher_eligible"].fillna(False).astype(bool)
    jobs["source_id"] = "SRC-06/SRC-01"
    jobs["source_dataset"] = "naukri_india_tech_2025"

    # 3. Join validated geographic coordinates
    geo["job_id"] = geo["job_id"].astype(str).str.strip()
    jobs = jobs.merge(
        geo[["job_id", "normalized_city", "state", "latitude", "longitude", "geocode_status"]],
        on="job_id",
        how="left",
    )

    jobs_out_cols = [
        "job_id", "normalized_title", "role_category", "companyName", "primary_city",
        "normalized_city", "state", "latitude", "longitude", "geocode_status",
        "city_tier_group", "metro_region", "work_mode", "min_experience_yrs",
        "max_experience_yrs", "fresher_eligible", "salary_disclosed",
        "salary_lpa_clean", "salary_inr_clean", "AggregateRating", "ReviewsCount",
        "jobUploaded", "source_id", "source_dataset"
    ]
    jobs_cleaned = jobs[jobs_out_cols].rename(columns={
        "companyName": "company_name",
        "salary_lpa_clean": "salary_lpa",
        "salary_inr_clean": "salary_inr",
        "AggregateRating": "company_rating",
        "ReviewsCount": "company_reviews_count",
        "jobUploaded": "posted_relative",
    })

    # 4. Build canonical job_skill_relationships.csv joined with clean job metadata
    rels["job_id"] = rels["job_id"].astype(str).str.strip()
    rels = rels.drop_duplicates(subset=["job_id", "canonical_skill_id"], keep="first").copy()
    job_meta = jobs_cleaned[[
        "job_id", "role_category", "normalized_city", "state", "latitude",
        "longitude", "geocode_status", "work_mode", "min_experience_yrs",
        "fresher_eligible", "salary_disclosed", "salary_lpa", "source_id"
    ]]
    rel_clean = rels[[
        "job_id", "original_skill", "normalized_skill", "canonical_skill_id",
        "canonical_skill_name", "normalization_source"
    ]].merge(job_meta, on="job_id", how="inner")

    assert rel_clean.duplicated(subset=["job_id", "canonical_skill_id"]).sum() == 0

    total_jobs = len(jobs_cleaned)

    # 5. skills_normalized.csv (skill catalog + demand & salary stats)
    skill_grp = rel_clean.groupby(
        ["canonical_skill_id", "canonical_skill_name", "normalization_source"], as_index=False
    ).agg(
        job_count=("job_id", "nunique"),
        disclosed_salary_count=("salary_disclosed", "sum"),
        median_salary_lpa=("salary_lpa", "median"),
        avg_min_experience=("min_experience_yrs", "mean"),
    )
    skill_grp["demand_pct"] = compute_demand_pct(skill_grp["job_count"], total_jobs)
    skill_grp["median_salary_lpa"] = skill_grp["median_salary_lpa"].round(2)
    skill_grp["avg_min_experience"] = skill_grp["avg_min_experience"].round(2)
    skill_grp = skill_grp.sort_values("job_count", ascending=False)

    # 6. skill_features.csv (ML-ready feature matrix for K-Means & classification)
    rel_clean["is_flexible_mode"] = rel_clean["work_mode"].str.lower().isin(["remote", "hybrid"])
    feat_grp = rel_clean.groupby(["canonical_skill_id", "canonical_skill_name"], as_index=False).agg(
        job_count=("job_id", "nunique"),
        role_breadth=("role_category", "nunique"),
        city_breadth=("normalized_city", "nunique"),
        disclosed_salary_count=("salary_disclosed", "sum"),
        median_salary_lpa=("salary_lpa", "median"),
        mean_min_experience=("min_experience_yrs", "mean"),
        fresher_share_pct=("fresher_eligible", lambda s: round(float(s.mean()) * 100.0, 2)),
        remote_hybrid_share_pct=("is_flexible_mode", lambda s: round(float(s.mean()) * 100.0, 2)),
    )
    feat_grp["demand_pct"] = compute_demand_pct(feat_grp["job_count"], total_jobs)
    feat_grp["median_salary_lpa"] = feat_grp["median_salary_lpa"].round(2)
    feat_grp["mean_min_experience"] = feat_grp["mean_min_experience"].round(2)
    feat_grp = feat_grp.sort_values("job_count", ascending=False)

    # 7. city_skill_demand.csv (strictly matched geocoded cities, city-level denominator!)
    matched_jobs = jobs_cleaned[jobs_cleaned["geocode_status"] == "matched"]
    city_totals = matched_jobs.groupby(
        ["normalized_city", "state", "latitude", "longitude"], as_index=False
    ).agg(city_total_jobs=("job_id", "nunique"))

    matched_rels = rel_clean[rel_clean["geocode_status"] == "matched"]
    city_skill = matched_rels.groupby(
        ["normalized_city", "state", "canonical_skill_id", "canonical_skill_name"], as_index=False
    ).agg(job_count=("job_id", "nunique"))
    city_skill = city_skill.merge(city_totals, on=["normalized_city", "state"], how="inner")
    city_skill["city_skill_demand_pct"] = compute_demand_pct(city_skill["job_count"], city_skill["city_total_jobs"])
    city_skill = city_skill.sort_values(["city_total_jobs", "job_count"], ascending=[False, False])

    # 8. role_skill_demand.csv (role-level denominator!)
    role_totals = jobs_cleaned.groupby("role_category", as_index=False).agg(
        role_total_jobs=("job_id", "nunique")
    )
    role_skill = rel_clean.groupby(
        ["role_category", "canonical_skill_id", "canonical_skill_name"], as_index=False
    ).agg(job_count=("job_id", "nunique"))
    role_skill = role_skill.merge(role_totals, on="role_category", how="inner")
    role_skill["role_skill_demand_pct"] = compute_demand_pct(role_skill["job_count"], role_skill["role_total_jobs"])
    role_skill = role_skill.sort_values(["role_total_jobs", "job_count"], ascending=[False, False])

    # 9. skill_salary_summary.csv (disclosed salaries > 0 only)
    disclosed_rels = rel_clean[rel_clean["salary_disclosed"] & rel_clean["salary_lpa"].notna()]
    sal_summary = disclosed_rels.groupby(
        ["canonical_skill_id", "canonical_skill_name"], as_index=False
    ).agg(
        disclosed_jobs=("job_id", "nunique"),
        p25_salary_lpa=("salary_lpa", lambda s: round(float(s.quantile(0.25)), 2)),
        median_salary_lpa=("salary_lpa", lambda s: round(float(s.median()), 2)),
        p75_salary_lpa=("salary_lpa", lambda s: round(float(s.quantile(0.75)), 2)),
        mean_salary_lpa=("salary_lpa", lambda s: round(float(s.mean()), 2)),
        avg_min_experience=("min_experience_yrs", lambda s: round(float(s.mean()), 2)),
    ).sort_values("disclosed_jobs", ascending=False)

    # Save all 7 outputs
    for p in [OUT_JOBS, OUT_SKILLS, OUT_REL, OUT_FEAT, OUT_CITY_SKILL, OUT_ROLE_SKILL, OUT_SALARY]:
        p.parent.mkdir(parents=True, exist_ok=True)

    jobs_cleaned.to_csv(OUT_JOBS, index=False)
    skill_grp.to_csv(OUT_SKILLS, index=False)
    rel_clean.to_csv(OUT_REL, index=False)
    feat_grp.to_csv(OUT_FEAT, index=False)
    city_skill.to_csv(OUT_CITY_SKILL, index=False)
    role_skill.to_csv(OUT_ROLE_SKILL, index=False)
    sal_summary.to_csv(OUT_SALARY, index=False)

    stats = {
        "jobs_cleaned_rows": len(jobs_cleaned),
        "skills_normalized_rows": len(skill_grp),
        "job_skill_relationships_rows": len(rel_clean),
        "skill_features_rows": len(feat_grp),
        "city_skill_demand_rows": len(city_skill),
        "role_skill_demand_rows": len(role_skill),
        "skill_salary_summary_rows": len(sal_summary),
        "disclosed_salary_jobs": int(jobs_cleaned["salary_disclosed"].sum()),
        "matched_geocoded_jobs": len(matched_jobs),
    }

    report = f"""# SkillPulse — Data Preprocessing Pipeline Report

**Script:** `scripts/run_preprocessing_pipeline.py`  
**Idempotent:** Yes (safe to re-run without creating duplicates or mutating raw/source files)

## 1. Input Provenance & Methodology Separation
- **Primary Posting Input:** `data/interim/pii_redacted/tech_jobs_cleaned_redacted.csv` (privacy-safe 2025 Naukri broad tech postings; 0 remaining emails).
- **Deduplicated Skill Input:** `data/processed/normalized_skills/skill_job_relationships_deduplicated.csv` (ESCO v1.1.1 normalized, unique `(job_id, canonical_skill_id)` keys).
- **Geographic Input:** `data/processed/geographic_analysis/geocoded_jobs.csv` (validated WGS84 coordinates, ambiguous cities not force-matched).
- **Methodology Safeguard:** The 2026 6-role Data/AI scrape (`indian_tech_jobs_2026.csv`) and multi-board Jobspiq aggregate snapshots are **never** merged or appended into `jobs_cleaned.csv`.

## 2. Generated Pipeline Outputs

| Output File | Rows | Key Granularity / Denominator |
|---|---:|---|
| `data/processed/cleaned_jobs/jobs_cleaned.csv` | {stats['jobs_cleaned_rows']:,} | 1 row per unique tech `job_id` (no raw PII; `salary_lpa` is `NaN` when undisclosed) |
| `data/processed/normalized_skills/skills_normalized.csv` | {stats['skills_normalized_rows']:,} | 1 row per canonical skill; `demand_pct` uses total tech postings ({stats['jobs_cleaned_rows']:,}) |
| `data/processed/job_skills/job_skill_relationships.csv` | {stats['job_skill_relationships_rows']:,} | Unique `(job_id, canonical_skill_id)` pairs joined with clean job metadata |
| `data/processed/skill_features/skill_features.csv` | {stats['skill_features_rows']:,} | ML-ready skill feature matrix for K-Means & classification |
| `data/processed/geographic_analysis/city_skill_demand.csv` | {stats['city_skill_demand_rows']:,} | City-skill counts with **city-specific** `city_total_jobs` denominator (`geocode_status == matched`) |
| `data/processed/role_analysis/role_skill_demand.csv` | {stats['role_skill_demand_rows']:,} | Role-skill counts with **role-specific** `role_total_jobs` denominator |
| `data/processed/salary_analysis/skill_salary_summary.csv` | {stats['skill_salary_summary_rows']:,} | Disclosed-only (`salary_lpa > 0`, {stats['disclosed_salary_jobs']:,} postings) quartiles per skill |
"""
    REPORT_PATH.write_text(report, encoding="utf-8")
    return stats


if __name__ == "__main__":
    s = run_pipeline()
    print("Preprocessing pipeline complete:")
    for k, v in s.items():
        print(f"  {k}: {v:,}")
