"""
SkillPulse — Phases 4-7: Build Enriched Geographic, Role, Co-Occurrence & Salary Tables.

Generates:
- data/processed/geographic_analysis/state_skill_demand.csv
- data/processed/role_analysis/role_skill_matrix.csv
- data/processed/skill_features/skill_cooccurrence.csv
- data/processed/salary_analysis/role_salary_summary.csv
- data/processed/salary_analysis/city_salary_summary.csv
- data/processed/salary_analysis/experience_salary_summary.csv
"""

from __future__ import annotations

from collections import Counter
from itertools import combinations
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

JOBS_PATH = ROOT / "data/processed/cleaned_jobs/jobs_cleaned.csv"
REL_PATH = ROOT / "data/processed/job_skills/job_skill_relationships.csv"
SKILLS_PATH = ROOT / "data/processed/normalized_skills/skills_normalized.csv"

OUT_STATE = ROOT / "data/processed/geographic_analysis/state_skill_demand.csv"
OUT_ROLE_MATRIX = ROOT / "data/processed/role_analysis/role_skill_matrix.csv"
OUT_COOC = ROOT / "data/processed/skill_features/skill_cooccurrence.csv"
OUT_ROLE_SAL = ROOT / "data/processed/salary_analysis/role_salary_summary.csv"
OUT_CITY_SAL = ROOT / "data/processed/salary_analysis/city_salary_summary.csv"
OUT_EXP_SAL = ROOT / "data/processed/salary_analysis/experience_salary_summary.csv"


def main() -> None:
    jobs = pd.read_csv(JOBS_PATH, low_memory=False)
    rels = pd.read_csv(REL_PATH, low_memory=False)
    skills = pd.read_csv(SKILLS_PATH, low_memory=False)

    # 1. State-level skill demand (using state-specific denominator!)
    matched_jobs = jobs[jobs["geocode_status"] == "matched"].copy()
    state_totals = matched_jobs.groupby("state", as_index=False).agg(state_total_jobs=("job_id", "nunique"))

    matched_rels = rels[rels["geocode_status"] == "matched"].copy()
    state_skill = matched_rels.groupby(
        ["state", "canonical_skill_id", "canonical_skill_name"], as_index=False
    ).agg(job_count=("job_id", "nunique"))
    state_skill = state_skill.merge(state_totals, on="state", how="inner")
    state_skill["state_skill_demand_pct"] = (state_skill["job_count"] / state_skill["state_total_jobs"] * 100.0).round(4)
    state_skill = state_skill.sort_values(["state_total_jobs", "job_count"], ascending=[False, False])
    state_skill.to_csv(OUT_STATE, index=False)

    # 2. Role-skill matrix (top 30 skills across all roles, tidy + demand %)
    top30_ids = set(skills.head(30)["canonical_skill_id"])
    role_totals = jobs.groupby("role_category", as_index=False).agg(total_role_jobs=("job_id", "nunique"))
    rs = rels[rels["canonical_skill_id"].isin(top30_ids)].groupby(
        ["role_category", "canonical_skill_name"], as_index=False
    ).agg(job_count=("job_id", "nunique"))
    rs = rs.merge(role_totals, on="role_category", how="inner")
    rs["demand_percentage"] = (rs["job_count"] / rs["total_role_jobs"] * 100.0).round(2)
    rs = rs.rename(columns={"role_category": "role", "canonical_skill_name": "skill"})
    rs.sort_values(["total_role_jobs", "job_count"], ascending=[False, False]).to_csv(OUT_ROLE_MATRIX, index=False)

    # 3. Skill co-occurrence (top 100 skills to keep matrix crisp & meaningful)
    top100_names = set(skills.head(100)["canonical_skill_name"])
    sub_rel = rels[rels["canonical_skill_name"].isin(top100_names)][["job_id", "canonical_skill_name"]].drop_duplicates()
    skill_freq = sub_rel["canonical_skill_name"].value_counts().to_dict()
    pair_counts: Counter = Counter()
    for _, grp in sub_rel.groupby("job_id")["canonical_skill_name"]:
        uniq = sorted(set(grp))
        if len(uniq) >= 2:
            for a, b in combinations(uniq, 2):
                pair_counts[(a, b)] += 1
    cooc_rows = []
    for (a, b), cnt in pair_counts.most_common(500):
        union = skill_freq[a] + skill_freq[b] - cnt
        jaccard = round(cnt / union, 4) if union > 0 else 0.0
        cooc_rows.append({
            "skill_a": a,
            "skill_b": b,
            "cooccurrence_jobs": cnt,
            "jaccard_similarity": jaccard,
        })
    pd.DataFrame(cooc_rows).to_csv(OUT_COOC, index=False)

    # 4. Salary summaries (disclosed > 0 only, with sample size & disclosure rate!)
    def build_sal_summary(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
        tot = df.groupby(group_col, as_index=False).agg(total_jobs=("job_id", "nunique"))
        disc = df[df["salary_disclosed"] & df["salary_lpa"].notna()]
        s = disc.groupby(group_col, as_index=False).agg(
            disclosed_jobs=("job_id", "nunique"),
            p25_salary_lpa=("salary_lpa", lambda x: round(float(x.quantile(0.25)), 2)),
            median_salary_lpa=("salary_lpa", lambda x: round(float(x.median()), 2)),
            p75_salary_lpa=("salary_lpa", lambda x: round(float(x.quantile(0.75)), 2)),
            mean_salary_lpa=("salary_lpa", lambda x: round(float(x.mean()), 2)),
        )
        m = tot.merge(s, on=group_col, how="left")
        m["disclosed_jobs"] = m["disclosed_jobs"].fillna(0).astype(int)
        m["disclosure_rate_pct"] = (m["disclosed_jobs"] / m["total_jobs"] * 100.0).round(2)
        return m.sort_values("total_jobs", ascending=False)

    build_sal_summary(jobs, "role_category").to_csv(OUT_ROLE_SAL, index=False)
    build_sal_summary(matched_jobs, "normalized_city").to_csv(OUT_CITY_SAL, index=False)

    # Experience bands
    bins = [-0.1, 2, 5, 8, 12, 100]
    labels = ["0-2 yrs (Fresher/Junior)", "3-5 yrs (Mid)", "6-8 yrs (Senior)", "9-12 yrs (Lead)", "13+ yrs (Principal/Arch)"]
    jobs["experience_band"] = pd.cut(jobs["min_experience_yrs"], bins=bins, labels=labels).astype(str)
    build_sal_summary(jobs[jobs["experience_band"] != "nan"], "experience_band").to_csv(OUT_EXP_SAL, index=False)

    print(f"Analytics tables built: state_skill={len(state_skill):,}, role_matrix={len(rs):,}, cooc={len(cooc_rows)}")


if __name__ == "__main__":
    main()
