"""Reusable dataset loading, validation, deduplication, and job-level skill aggregation."""

from __future__ import annotations

from typing import Dict, List, Tuple
import numpy as np
import pandas as pd

from ml.config import JOBS_CLEANED_PATH, JOB_SKILL_REL_PATH, SKILLS_NORMALIZED_PATH


def load_core_datasets() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load and validate core curated tables, deduplicating colliding canonical_skill_ids."""
    jobs = pd.read_csv(JOBS_CLEANED_PATH, low_memory=False)
    rels = pd.read_csv(JOB_SKILL_REL_PATH, low_memory=False)
    skills = pd.read_csv(SKILLS_NORMALIZED_PATH, low_memory=False)

    if jobs["job_id"].duplicated().any():
        raise ValueError("Duplicate job_id found in jobs_cleaned.csv")
    if rels.duplicated(subset=["job_id", "canonical_skill_id"]).any():
        rels = rels.drop_duplicates(subset=["job_id", "canonical_skill_id"]).reset_index(drop=True)

    # Deduplicate 14 known canonical_skill_id collisions (& vs space) keeping highest job_count
    skills = (
        skills.sort_values("job_count", ascending=False)
        .drop_duplicates(subset=["canonical_skill_id"], keep="first")
        .reset_index(drop=True)
    )
    return jobs, rels, skills


def get_sorted_domains(skills: pd.DataFrame) -> List[str]:
    return sorted(skills["domain"].dropna().astype(str).unique().tolist())


def _safe_domain_col(domain: str) -> str:
    cleaned = "".join(ch.lower() if ch.isalnum() else "_" for ch in domain)
    while "__" in cleaned:
        cleaned = cleaned.replace("__", "_")
    return f"dom_{cleaned.strip('_')}"


def build_job_skill_aggregations(
    rels: pd.DataFrame,
    skills: pd.DataFrame,
    domains: List[str] | None = None,
) -> Tuple[pd.DataFrame, List[str]]:
    """Aggregate job-skill relationships into one row per job_id with skill tokens & domain counts/shares."""
    if domains is None:
        domains = get_sorted_domains(skills)

    skill_dom = skills[["canonical_skill_id", "domain"]].drop_duplicates("canonical_skill_id")
    merged = rels[["job_id", "canonical_skill_id"]].merge(skill_dom, on="canonical_skill_id", how="left")
    merged["domain"] = merged["domain"].fillna("Other Technical")

    # Token string of canonical_skill_ids (space-separated, safe for TfidfVectorizer token_pattern=r"[^\s]+")
    tokens = (
        merged.groupby("job_id")["canonical_skill_id"]
        .agg(skill_tokens=lambda s: " ".join(sorted(set(s.astype(str)))), skill_count="nunique")
        .reset_index()
    )

    # Domain counts per job
    dom_piv = (
        merged.groupby(["job_id", "domain"])["canonical_skill_id"]
        .nunique()
        .unstack(fill_value=0)
    )
    dom_cols = []
    for d in domains:
        col = _safe_domain_col(d)
        dom_cols.append(col)
        if d in dom_piv.columns:
            dom_piv[col] = dom_piv[d].astype(float)
        else:
            dom_piv[col] = 0.0
    dom_piv = dom_piv[dom_cols].reset_index()

    agg = tokens.merge(dom_piv, on="job_id", how="left")
    # Also compute normalized domain shares (sum to 1 per job)
    denom = agg["skill_count"].clip(lower=1).astype(float)
    for col in dom_cols:
        agg[f"{col}_share"] = (agg[col] / denom).round(4)

    return agg, dom_cols


def build_group_key(df: pd.DataFrame) -> pd.Series:
    """Leakage-prevention grouping key: company + normalized_title + normalized_city."""
    return (
        df["company_name"].fillna("unknown").astype(str).str.lower().str.strip()
        + "||"
        + df["normalized_title"].fillna("unknown").astype(str).str.lower().str.strip()
        + "||"
        + df["normalized_city"].fillna("unknown").astype(str).str.lower().str.strip()
    )


def build_reference_maps(jobs: pd.DataFrame, skills: pd.DataFrame) -> Dict[str, dict]:
    """Build lightweight JSON-serializable lookup tables for inference-time normalization."""
    # City -> (state, city_tier_group, latitude, longitude)
    matched = jobs[jobs["geocode_status"] == "matched"].copy()
    city_map = {}
    for city, grp in matched.groupby("normalized_city"):
        city_map[str(city).lower().strip()] = {
            "state": str(grp["state"].mode().iloc[0]) if grp["state"].notna().any() else "Unknown",
            "city_tier_group": str(grp["city_tier_group"].mode().iloc[0]) if grp["city_tier_group"].notna().any() else "Other",
            "latitude": round(float(grp["latitude"].median()), 4) if grp["latitude"].notna().any() else np.nan,
            "longitude": round(float(grp["longitude"].median()), 4) if grp["longitude"].notna().any() else np.nan,
        }

    # Skill name (lower) -> canonical_skill_id (including taxonomy aliases like Python, Java, AWS, Golang)
    skill_name_to_id = {}
    skill_id_to_domain = {}
    for r in skills.itertuples(index=False):
        cid = str(r.canonical_skill_id)
        cname = str(r.canonical_skill_name)
        dom = str(r.domain)
        skill_id_to_domain[cid] = dom
        skill_name_to_id[cname.lower().strip()] = cid

    tax_path = SKILLS_NORMALIZED_PATH.parent / "skill_taxonomy_mapping.csv"
    if tax_path.exists():
        tax_df = pd.read_csv(tax_path, low_memory=False)
        for r in tax_df.itertuples(index=False):
            cid = str(r.canonical_skill_id).strip()
            dom = str(r.domain).strip() if pd.notna(r.domain) else "Other Technical"
            skill_id_to_domain.setdefault(cid, dom)
            for col_val in (getattr(r, "skill_name", None), getattr(r, "esco_preferred_label", None)):
                if pd.notna(col_val) and str(col_val).strip():
                    skill_name_to_id[str(col_val).lower().strip()] = cid
            raw_aliases = getattr(r, "aliases", None)
            if pd.notna(raw_aliases):
                for alias in str(raw_aliases).split(";"):
                    al = alias.strip().lower()
                    if al:
                        skill_name_to_id[al] = cid

    return {
        "city_map": city_map,
        "skill_name_to_id": skill_name_to_id,
        "skill_id_to_domain": skill_id_to_domain,
        "domains": get_sorted_domains(skills),
        "valid_roles": sorted(jobs["role_category"].dropna().astype(str).unique().tolist()),
        "valid_work_modes": sorted(jobs["work_mode"].dropna().astype(str).unique().tolist()),
    }
