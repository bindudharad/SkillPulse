"""
SkillPulse — Phase 8: Genuine K-Means Skill Clustering & Evaluation.

Builds a skill-level feature matrix from deduplicated skill_features.csv
(eligible skills with job_count >= 25), scales numerical features using
StandardScaler (without filling missing salary with zero), evaluates K=2..8
via Silhouette Score and Inertia (Elbow Method), fits the optimal K-Means model,
saves artifacts under models/saved_models/kmeans/, and writes cluster assignments
and evaluation report.

Outputs:
- data/processed/skill_features/skill_clustering_features.csv
- data/processed/skill_features/skill_clusters.csv
- models/saved_models/kmeans/kmeans_model.pkl
- models/saved_models/kmeans/scaler.pkl
- models/saved_models/kmeans/evaluation_metrics.json
- docs/KMEANS_EVALUATION_REPORT.md
"""

from __future__ import annotations

import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.impute import SimpleImputer
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent

FEAT_PATH = ROOT / "data/processed/skill_features/skill_features.csv"
SKILLS_PATH = ROOT / "data/processed/normalized_skills/skills_normalized.csv"

OUT_FEATURES = ROOT / "data/processed/skill_features/skill_clustering_features.csv"
OUT_CLUSTERS = ROOT / "data/processed/skill_features/skill_clusters.csv"
MODEL_DIR = ROOT / "models/saved_models/kmeans"
REPORT_PATH = ROOT / "docs/KMEANS_EVALUATION_REPORT.md"

MIN_JOB_COUNT = 25
CLUSTER_FEATURE_COLS = [
    "log_job_count",
    "demand_pct",
    "role_breadth",
    "city_breadth",
    "median_salary_lpa",
    "mean_min_experience",
    "fresher_share_pct",
    "remote_hybrid_share_pct",
]


def prepare_clustering_features(feat_df: pd.DataFrame, skills_df: pd.DataFrame, min_jobs: int = MIN_JOB_COUNT) -> pd.DataFrame:
    """Filter eligible skills and build clean numerical features without filling missing salary with zero."""
    df = feat_df[feat_df["job_count"] >= min_jobs].copy()
    if "domain" in skills_df.columns:
        df = df.merge(
            skills_df[["canonical_skill_id", "domain", "normalization_source"]].drop_duplicates("canonical_skill_id"),
            on="canonical_skill_id",
            how="left",
        )
    else:
        df["domain"] = "Other Technical"
        df["normalization_source"] = "normalized_text"

    df["log_job_count"] = np.log1p(df["job_count"].astype(float)).round(4)
    # Only retain median_salary_lpa when at least 5 disclosed salaries exist; leave NaN otherwise (never 0)
    df["has_reliable_salary"] = (df["disclosed_salary_count"] >= 5) & df["median_salary_lpa"].notna()
    df["median_salary_lpa"] = np.where(df["has_reliable_salary"], df["median_salary_lpa"], np.nan)
    return df.reset_index(drop=True)


def assign_centroid_labels(centroids_df: pd.DataFrame) -> dict[int, str]:
    """Assign human-readable labels based on observed cluster centroids."""
    labels: dict[int, str] = {}
    ranked = centroids_df.sort_values("demand_pct", ascending=False).reset_index(drop=True)
    used_names = set()
    for idx, row in ranked.iterrows():
        cid = int(row["cluster_id"])
        if idx == 0:
            name = "Core High-Demand Skills"
        elif row["median_salary_lpa"] == ranked["median_salary_lpa"].max() and "High-Compensation Specialist Skills" not in used_names:
            name = "High-Compensation Specialist Skills"
        elif row["fresher_share_pct"] == ranked["fresher_share_pct"].max() and "Entry-Level & Fresher-Accessible Skills" not in used_names:
            name = "Entry-Level & Fresher-Accessible Skills"
        elif row["role_breadth"] >= ranked["role_breadth"].median() and "Widely Used Cross-Role Skills" not in used_names:
            name = "Widely Used Cross-Role Skills"
        else:
            name = f"Specialized / Niche Skills (Group {cid + 1})"
        used_names.add(name)
        labels[cid] = name
    return labels


def train_and_evaluate() -> dict:
    feat_df = pd.read_csv(FEAT_PATH, low_memory=False)
    skills_df = pd.read_csv(SKILLS_PATH, low_memory=False)

    df = prepare_clustering_features(feat_df, skills_df, min_jobs=MIN_JOB_COUNT)
    assert len(df) >= 20, f"Too few eligible skills ({len(df)}) for K-Means clustering."

    X_raw = df[CLUSTER_FEATURE_COLS].values
    imputer = SimpleImputer(strategy="median")
    X_imp = imputer.fit_transform(X_raw)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X_imp)

    # Evaluate K=2..8
    k_results = []
    max_k = min(8, len(df) - 1)
    for k in range(2, max_k + 1):
        km = KMeans(n_clusters=k, random_state=42, n_init=20)
        preds = km.fit_predict(X_scaled)
        sil = float(silhouette_score(X_scaled, preds))
        k_results.append({
            "k": k,
            "inertia": round(float(km.inertia_), 2),
            "silhouette_score": round(sil, 4),
        })

    # Choose optimal K >= 3 by highest silhouette score (for analytical segmentation), documenting K=2 transparently
    candidates = [r for r in k_results if r["k"] >= 3]
    best = max(candidates, key=lambda r: r["silhouette_score"]) if candidates else max(k_results, key=lambda r: r["silhouette_score"])
    best_k = best["k"]

    final_km = KMeans(n_clusters=best_k, random_state=42, n_init=20)
    df["cluster_id"] = final_km.fit_predict(X_scaled)
    final_sil = round(float(silhouette_score(X_scaled, df["cluster_id"])), 4)

    centroids = df.groupby("cluster_id", as_index=False).agg(
        skill_count=("canonical_skill_id", "count"),
        avg_job_count=("job_count", "mean"),
        demand_pct=("demand_pct", "mean"),
        role_breadth=("role_breadth", "mean"),
        city_breadth=("city_breadth", "mean"),
        median_salary_lpa=("median_salary_lpa", "median"),
        mean_min_experience=("mean_min_experience", "mean"),
        fresher_share_pct=("fresher_share_pct", "mean"),
        remote_hybrid_share_pct=("remote_hybrid_share_pct", "mean"),
    ).round(2)

    cluster_labels = assign_centroid_labels(centroids)
    centroids["cluster_label"] = centroids["cluster_id"].map(cluster_labels)
    df["cluster_label"] = df["cluster_id"].map(cluster_labels)

    # Save artifacts
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    OUT_FEATURES.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(OUT_FEATURES, index=False)
    out_cols = [
        "canonical_skill_id", "canonical_skill_name", "domain", "normalization_source",
        "cluster_id", "cluster_label", "job_count", "demand_pct", "role_breadth",
        "city_breadth", "median_salary_lpa", "has_reliable_salary",
        "mean_min_experience", "fresher_share_pct", "remote_hybrid_share_pct"
    ]
    df[out_cols].sort_values(["cluster_id", "job_count"], ascending=[True, False]).to_csv(OUT_CLUSTERS, index=False)

    joblib.dump(final_km, MODEL_DIR / "kmeans_model.pkl")
    joblib.dump({"imputer": imputer, "scaler": scaler, "features": CLUSTER_FEATURE_COLS}, MODEL_DIR / "scaler.pkl")

    metrics = {
        "eligible_skills_clustered": int(len(df)),
        "min_job_count_threshold": MIN_JOB_COUNT,
        "features_used": CLUSTER_FEATURE_COLS,
        "k_evaluation": k_results,
        "selected_k": best_k,
        "selected_silhouette_score": final_sil,
        "selected_inertia": round(float(final_km.inertia_), 2),
        "centroids": centroids.to_dict("records"),
    }
    (MODEL_DIR / "evaluation_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    # Write KMEANS_EVALUATION_REPORT.md
    k_table = "\n".join(f"| {r['k']} | {r['inertia']:,.2f} | {r['silhouette_score']:.4f} |" for r in k_results)
    c_table = "\n".join(
        f"| {r['cluster_id']} | {r['cluster_label']} | {r['skill_count']} | {r['avg_job_count']:.1f} | "
        f"{r['demand_pct']:.2f}% | {r['role_breadth']:.1f} | {r['city_breadth']:.1f} | "
        f"{'₹' + str(r['median_salary_lpa']) + ' LPA' if pd.notna(r['median_salary_lpa']) else 'N/A'} | {r['fresher_share_pct']:.1f}% |"
        for r in centroids.to_dict("records")
    )
    report = f"""# SkillPulse — K-Means Skill Clustering Evaluation Report

**Script:** `scripts/train_kmeans.py`  
**Saved Model Artifacts:** `models/saved_models/kmeans/` (`kmeans_model.pkl`, `scaler.pkl`, `evaluation_metrics.json`)  
**Eligible Skills Clustered:** {len(df):,} deduplicated canonical skills (`job_count >= {MIN_JOB_COUNT}`)

## 1. Feature Engineering & Missing-Value Handling
- Features: `{', '.join(CLUSTER_FEATURE_COLS)}`
- Missing salaries (`disclosed_salary_count < 5`) are **never** filled with zero; they are preserved as `NaN` in `skill_clusters.csv` and median-imputed strictly inside the `StandardScaler` matrix prior to distance computation.

## 2. K-Value Evaluation (Elbow Inertia & Silhouette Score, K = 2..{max_k})

| K | Inertia (Elbow) | Silhouette Score |
|---:|---:|---:|
{k_table}

- **Selected K:** **{best_k}** (highest Silhouette Score among multi-segment `K >= 3`: **{final_sil:.4f}**).

## 3. Observed Cluster Centroids & Interpretation

| Cluster | Interpretation Label | Skills | Avg Jobs | Avg Demand % | Avg Role Breadth | Avg City Breadth | Median Salary | Fresher Share |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
{c_table}
"""
    REPORT_PATH.write_text(report, encoding="utf-8")
    return metrics


if __name__ == "__main__":
    m = train_and_evaluate()
    print(f"K-Means trained: skills={m['eligible_skills_clustered']}, selected_k={m['selected_k']}, silhouette={m['selected_silhouette_score']}")
