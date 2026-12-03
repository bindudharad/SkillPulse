"""
SkillPulse — Phase 3: Deduplicate Job-Skill Relationships & ESCO Normalization.

Reads data/processed/normalized_skills/india_tech_talent_intelligence/skills_exploded.csv
(read-only, unmodified) and normalizes skills against ESCO v1.1.1
(data/raw/skill_taxonomy/esco/skills.csv) plus conservative, unambiguous
technology aliases. Deduplicates on (job_id, canonical_skill_id).

Outputs:
- data/interim/duplicate_analysis/skill_duplicates.csv
- data/interim/duplicate_analysis/duplicate_summary.csv
- data/processed/normalized_skills/skill_job_relationships_deduplicated.csv
"""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SKILLS_INPUT = ROOT / "data/processed/normalized_skills/india_tech_talent_intelligence/skills_exploded.csv"
ESCO_SKILLS = ROOT / "data/raw/skill_taxonomy/esco/skills.csv"

DUP_OUT = ROOT / "data/interim/duplicate_analysis/skill_duplicates.csv"
SUMMARY_OUT = ROOT / "data/interim/duplicate_analysis/duplicate_summary.csv"
DEDUP_OUT = ROOT / "data/processed/normalized_skills/skill_job_relationships_deduplicated.csv"

# Conservative, unambiguous Indian-tech alias map (never merges distinct technologies)
CONSERVATIVE_ALIASES: dict[str, str] = {
    "m.s office": "microsoft office",
    "ms office": "microsoft office",
    "ms-office": "microsoft office",
    "ms excel": "microsoft excel",
    "m.s excel": "microsoft excel",
    "ms word": "microsoft word",
    "ms powerpoint": "microsoft powerpoint",
    "ms sql": "microsoft sql server",
    "ms sql server": "microsoft sql server",
    "mssql": "microsoft sql server",
    "postgres": "postgresql",
    "postgre sql": "postgresql",
    "amazon web services": "aws",
    "aws cloud": "aws",
    "google cloud platform": "gcp",
    "google cloud": "gcp",
    "ms azure": "microsoft azure",
    "azure cloud": "microsoft azure",
    "azure": "microsoft azure",
    "node js": "node.js",
    "nodejs": "node.js",
    "react js": "react",
    "reactjs": "react",
    "vue js": "vue.js",
    "vuejs": "vue.js",
    "angular js": "angularjs",
    "next js": "next.js",
    "nextjs": "next.js",
    "express js": "express.js",
    "expressjs": "express.js",
    "powerbi": "power bi",
    "power-bi": "power bi",
    "ci / cd": "ci/cd",
    "ci cd": "ci/cd",
    "cicd": "ci/cd",
    "k8s": "kubernetes",
    "genai": "generative ai",
    "gen ai": "generative ai",
    "ml": "machine learning",
    "ai": "artificial intelligence",
    "nlp": "natural language processing",
    "js": "javascript",
    "ts": "typescript",
    "c sharp": "c#",
    "c-sharp": "c#",
    "dot net": ".net",
    "dotnet": ".net",
    "rest api": "restful api",
    "rest apis": "restful api",
    "restful apis": "restful api",
    "html 5": "html5",
    "css 3": "css3",
    "spring-boot": "spring boot",
    "springboot": "spring boot",
    "scikit learn": "scikit-learn",
    "sklearn": "scikit-learn",
    "py spark": "pyspark",
}


def normalize_skill_text(raw: str) -> str:
    """Unicode-normalize, trim, collapse whitespace, and apply conservative aliases."""
    if raw is None or (isinstance(raw, float) and pd.isna(raw)):
        return ""
    text = unicodedata.normalize("NFKC", str(raw)).strip()
    text = re.sub(r"\s+", " ", text)
    key = text.lower()
    if key in CONSERVATIVE_ALIASES:
        key = CONSERVATIVE_ALIASES[key]
    return key


def slugify_skill(text: str) -> str:
    slug = re.sub(r"[^a-z0-9+#./-]+", "_", text.lower()).strip("_")
    return slug or "unknown"


def load_esco_lookup(esco_path: Path = ESCO_SKILLS) -> dict[str, tuple[str, str]]:
    """Build mapping from normalized label -> (esco_id, preferred_label)."""
    lookup: dict[str, tuple[str, str]] = {}
    if not esco_path.exists():
        return lookup
    df = pd.read_csv(esco_path, usecols=["ID", "PREFERREDLABEL", "ALTLABELS"], low_memory=False)
    # First pass: preferred labels (higher priority)
    for esco_id, pref in zip(df["ID"], df["PREFERREDLABEL"]):
        if pd.isna(pref):
            continue
        norm = normalize_skill_text(str(pref))
        if norm and norm not in lookup:
            lookup[norm] = (str(esco_id), str(pref).strip())
    # Second pass: alternative labels
    for esco_id, pref, alts in zip(df["ID"], df["PREFERREDLABEL"], df["ALTLABELS"]):
        if pd.isna(alts) or pd.isna(pref):
            continue
        for alt in re.split(r"[\r\n|]+", str(alts)):
            norm = normalize_skill_text(alt)
            if norm and norm not in lookup:
                lookup[norm] = (str(esco_id), str(pref).strip())
    return lookup


def map_skill_to_canonical(raw_skill: str, esco_lookup: dict[str, tuple[str, str]]) -> tuple[str, str, str, str]:
    """Return (normalized_skill, canonical_skill_id, canonical_skill_name, source)."""
    norm = normalize_skill_text(raw_skill)
    if not norm:
        return ("", "", "", "empty")
    if norm in esco_lookup:
        esco_id, pref = esco_lookup[norm]
        return (norm, esco_id, pref, "esco")
    return (norm, f"NORM:{slugify_skill(norm)}", norm, "normalized_text")


def deduplicate_dataframe(df: pd.DataFrame, esco_lookup: dict[str, tuple[str, str]]) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Core idempotent deduplication logic (testable on small fixtures)."""
    work = df.copy()
    job_col = "jobId" if "jobId" in work.columns else "job_id"
    skill_col = "skill" if "skill" in work.columns else "original_skill"

    total_before = len(work)
    missing_job_ids = int(work[job_col].isna().sum())
    missing_skills = int(work[skill_col].isna().sum() + (work[skill_col].astype(str).str.strip() == "").sum())
    orig_unique_jobs = int(work[job_col].dropna().nunique())

    # Drop invalid rows if any
    valid = work[work[job_col].notna()].copy()
    valid["job_id"] = valid[job_col].astype(str).str.strip()
    valid["original_skill"] = valid[skill_col].fillna("").astype(str).str.strip()

    # Exact row duplicates before normalization
    exact_dup_mask = valid.duplicated(keep="first")
    exact_dup_count = int(exact_dup_mask.sum())

    # Map unique raw skills once for speed
    unique_raw = valid["original_skill"].unique()
    skill_map = {s: map_skill_to_canonical(s, esco_lookup) for s in unique_raw}

    valid["normalized_skill"] = valid["original_skill"].map(lambda s: skill_map[s][0])
    valid["canonical_skill_id"] = valid["original_skill"].map(lambda s: skill_map[s][1])
    valid["canonical_skill_name"] = valid["original_skill"].map(lambda s: skill_map[s][2])
    valid["normalization_source"] = valid["original_skill"].map(lambda s: skill_map[s][3])

    valid = valid[valid["canonical_skill_id"] != ""].copy()

    # Identify duplicate (job_id, canonical_skill_id) relationships
    key_dup_mask = valid.duplicated(subset=["job_id", "canonical_skill_id"], keep="first")
    dups_df = valid[key_dup_mask].copy()
    dups_df["duplicate_reason"] = exact_dup_mask[key_dup_mask].map(
        lambda is_exact: "exact_row_duplicate" if is_exact else "canonical_key_duplicate"
    )

    dedup_df = valid[~key_dup_mask].copy()

    # Assertions
    assert dedup_df.duplicated(subset=["job_id", "canonical_skill_id"]).sum() == 0, "Duplicate keys remain!"
    assert dedup_df["job_id"].isna().sum() == 0, "Missing job_id in deduplicated output!"
    assert (dedup_df["canonical_skill_name"].str.strip() == "").sum() == 0, "Empty canonical skill name!"
    assert dedup_df["job_id"].nunique() == orig_unique_jobs, "Lost original job IDs during deduplication!"

    alias_dup_count = int((dups_df["duplicate_reason"] == "canonical_key_duplicate").sum())
    esco_matched_rows = int((dedup_df["normalization_source"] == "esco").sum())

    summary = {
        "rows_before": total_before,
        "rows_after": len(dedup_df),
        "total_duplicates_removed": len(dups_df),
        "exact_row_duplicates_removed": exact_dup_count,
        "canonical_alias_duplicates_removed": alias_dup_count,
        "missing_job_ids": missing_job_ids,
        "missing_skills": missing_skills,
        "unique_job_ids_before": orig_unique_jobs,
        "unique_job_ids_after": int(dedup_df["job_id"].nunique()),
        "unique_raw_skills_before": int(work[skill_col].nunique(dropna=True)),
        "unique_canonical_skills_after": int(dedup_df["canonical_skill_id"].nunique()),
        "esco_matched_relationships": esco_matched_rows,
        "esco_match_rate_pct": round(esco_matched_rows / max(len(dedup_df), 1) * 100, 2),
    }
    return dedup_df, dups_df, summary


def main() -> None:
    print("Loading ESCO v1.1.1 taxonomy lookup...")
    esco_lookup = load_esco_lookup()
    print(f"Loaded {len(esco_lookup):,} normalized ESCO labels.")

    print(f"Reading {SKILLS_INPUT} (read-only)...")
    df = pd.read_csv(SKILLS_INPUT, low_memory=False)
    dedup_df, dups_df, summary = deduplicate_dataframe(df, esco_lookup)

    # Reorder columns cleanly
    preferred_cols = [
        "job_id", "original_skill", "normalized_skill", "canonical_skill_id",
        "canonical_skill_name", "normalization_source", "title", "role_category",
        "primary_city", "city_tier_group", "metro_region", "work_mode",
        "minimumExperience", "maximumExperience", "salary_lpa", "companyName"
    ]
    out_cols = [c for c in preferred_cols if c in dedup_df.columns]

    DUP_OUT.parent.mkdir(parents=True, exist_ok=True)
    DEDUP_OUT.parent.mkdir(parents=True, exist_ok=True)

    dups_df[out_cols + ["duplicate_reason"]].to_csv(DUP_OUT, index=False)
    pd.DataFrame([summary]).to_csv(SUMMARY_OUT, index=False)
    dedup_df[out_cols].to_csv(DEDUP_OUT, index=False)

    print("Deduplication complete & verified:")
    for k, v in summary.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
