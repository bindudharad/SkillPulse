"""Overview, metadata, and global filter options service."""

from __future__ import annotations

import pandas as pd
from backend.config import Config
from backend.data_loader import DataStore, safe_float, safe_int


def get_metadata_payload() -> dict:
    store = DataStore.load_all()
    jobs = store["jobs"]
    skills = store["skills"]
    snaps = store["jobspiq_snapshots"]
    return {
        "project": "SkillPulse – AI-Powered Job Skill Demand Analysis and Trend Forecasting",
        "region": "India Technology Job Market",
        "data_coverage_period": Config.DATA_COVERAGE_PERIOD,
        "privacy_governance": "PII-redacted curated datasets only (emails & Indian phones scrubbed; 0 remaining).",
        "datasets": [
            {
                "name": "Naukri.com India Tech Job Market 2025 (Primary)",
                "records": int(len(jobs)),
                "scope": "19 broad technology role categories across 428 cities (~3-week crawl window)",
                "licence": "VERIFICATION_REQUIRED (Kaggle dataset; MIT covers analysis code only)",
            },
            {
                "name": "Jobspiq Open Data India Tech Benchmarks",
                "records": int(len(snaps)),
                "scope": "Multi-board aggregate skill demand (30d window) & stated salary quartiles (90d window); 2 snapshots (2026-10-18, 2026-11-01)",
                "licence": "CC BY 4.0 (Verified — Attribution: Jobspiq, https://jobspiq.in/data)",
            },
            {
                "name": "ESCO v1.1.1 Skill & Occupation Taxonomy (Tabiya)",
                "records": 13896,
                "scope": "Standardized skills, alt labels, skill groups, and occupation-skill relations",
                "licence": "VERIFICATION_REQUIRED (Verify Tabiya repo & EU Commission ESCO terms)",
            },
            {
                "name": "India Cities & Coordinates Reference (india-edu-cities-data)",
                "records": 3793,
                "scope": "Validated Indian city-state-coordinate reference from city-coords.json + india_cities.csv",
                "licence": "MIT License (Verified)",
            },
        ],
        "limitations": [
            "SARIMAX forecasting is disabled until 18-24+ consistent monthly snapshots are collected.",
            "Salary is disclosed in only 19.66% of primary tech postings; disclosed figures reflect a non-random subset.",
            "Primary posting dataset originates from a single portal (Naukri.com); Jobspiq serves as an independent multi-board benchmark.",
        ],
        "canonical_skills_count": int(len(skills)),
    }


def get_filters_payload() -> dict:
    store = DataStore.load_all()
    jobs = store["jobs"]
    skills = store["skills"]
    matched = jobs[jobs["geocode_status"] == "matched"]

    cities = (
        matched.groupby("normalized_city")["job_id"].nunique()
        .sort_values(ascending=False).head(50).index.tolist()
    )
    states = (
        matched.groupby("state")["job_id"].nunique()
        .sort_values(ascending=False).index.tolist()
    )
    roles = (
        jobs.groupby("role_category")["job_id"].nunique()
        .sort_values(ascending=False).index.tolist()
    )
    domains = (
        sorted(skills["domain"].dropna().unique().tolist())
        if "domain" in skills.columns else []
    )
    work_modes = sorted(jobs["work_mode"].dropna().unique().tolist()) if "work_mode" in jobs.columns else []
    experience_bands = [
        "0-2 yrs (Fresher/Junior)",
        "3-5 yrs (Mid)",
        "6-8 yrs (Senior)",
        "9-12 yrs (Lead)",
        "13+ yrs (Principal/Arch)",
    ]
    return {
        "cities": [{"value": c, "label": c.title()} for c in cities],
        "states": states,
        "roles": roles,
        "domains": domains,
        "work_modes": work_modes,
        "experience_bands": experience_bands,
        "date_filter_available": False,
        "date_filter_note": "Primary postings come from a single ~3-week snapshot; continuous date-range filtering is disabled.",
    }
