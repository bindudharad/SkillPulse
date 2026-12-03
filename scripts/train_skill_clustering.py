"""
SkillPulse — Mandatory ML Phase: Reproducible K-Means Skill Demand Clustering Pipeline.

Trains a complete scikit-learn Pipeline (SimpleImputer -> StandardScaler -> KMeans)
on deduplicated, ESCO-normalized, privacy-safe Indian tech job-market skill features.
Evaluates K=2..10 via Inertia (Elbow), Silhouette Score, cluster size balance,
and multi-seed Adjusted Rand Index (ARI) stability.

Run from project root:
    python scripts/train_skill_clustering.py

Outputs:
- models/saved_models/skill_demand_kmeans.joblib
- models/saved_models/skill_demand_model_metadata.json
- data/processed/skill_clusters/skill_cluster_assignments.csv
- data/processed/skill_clusters/skill_cluster_profiles.csv
- reports/ml/kmeans_evaluation.json
- reports/ml/kmeans_elbow_plot.png
- reports/ml/kmeans_cluster_visualization.png
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Tuple

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent

# Verified project dataset paths
JOBS_PATH = ROOT / "data/processed/cleaned_jobs/jobs_cleaned.csv"
REL_PATH = ROOT / "data/processed/job_skills/job_skill_relationships.csv"
SKILLS_PATH = ROOT / "data/processed/normalized_skills/skills_normalized.csv"

# Required output paths
MODEL_PATH = ROOT / "models/saved_models/skill_demand_kmeans.joblib"
META_PATH = ROOT / "models/saved_models/skill_demand_model_metadata.json"
ASSIGN_PATH = ROOT / "data/processed/skill_clusters/skill_cluster_assignments.csv"
PROFILES_PATH = ROOT / "data/processed/skill_clusters/skill_cluster_profiles.csv"
EVAL_JSON_PATH = ROOT / "reports/ml/kmeans_evaluation.json"
ELBOW_PLOT_PATH = ROOT / "reports/ml/kmeans_elbow_plot.png"
CLUSTER_PLOT_PATH = ROOT / "reports/ml/kmeans_cluster_visualization.png"

MIN_JOB_COUNT = 25
MIN_SALARY_SAMPLE = 5
RANDOM_STATE = 42

FEATURE_COLUMNS: List[str] = [
    "log_job_count",
    "demand_pct",
    "role_coverage_pct",
    "city_coverage_pct",
    "median_salary_lpa",
    "mean_min_experience",
    "fresher_share_pct",
    "remote_hybrid_share_pct",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def build_skill_feature_matrix() -> Tuple[pd.DataFrame, dict]:
    """Build validated one-row-per-canonical-skill feature matrix from project data."""
    jobs = pd.read_csv(JOBS_PATH, low_memory=False)
    rels = pd.read_csv(REL_PATH, low_memory=False)
    skills = pd.read_csv(SKILLS_PATH, low_memory=False)

    # Assertions on input integrity
    assert jobs["job_id"].duplicated().sum() == 0, "Duplicate job_id in jobs_cleaned.csv"
    assert rels.duplicated(subset=["job_id", "canonical_skill_id"]).sum() == 0, "Duplicate (job_id, canonical_skill_id)!"

    total_jobs = int(jobs["job_id"].nunique())
    total_roles = int(jobs["role_category"].nunique())
    matched_jobs = jobs[jobs["geocode_status"] == "matched"]
    total_cities = int(matched_jobs["normalized_city"].nunique())

    rels = rels.copy()
    rels["is_flexible_mode"] = rels["work_mode"].fillna("").str.lower().isin(["remote", "hybrid"])
    rels["matched_city"] = np.where(rels["geocode_status"] == "matched", rels["normalized_city"], np.nan)

    agg = rels.groupby(["canonical_skill_id", "canonical_skill_name", "normalization_source"], as_index=False).agg(
        job_count=("job_id", "nunique"),
        role_breadth=("role_category", "nunique"),
        city_breadth=("matched_city", "nunique"),
        disclosed_salary_count=("salary_disclosed", "sum"),
        median_salary_lpa=("salary_lpa", "median"),
        mean_min_experience=("min_experience_yrs", "mean"),
        fresher_share_pct=("fresher_eligible", lambda s: round(float(s.mean()) * 100.0, 2)),
        remote_hybrid_share_pct=("is_flexible_mode", lambda s: round(float(s.mean()) * 100.0, 2)),
    )

    if "domain" in skills.columns:
        agg = agg.merge(
            skills[["canonical_skill_id", "domain"]].drop_duplicates("canonical_skill_id"),
            on="canonical_skill_id",
            how="left",
        )
    else:
        agg["domain"] = "Other Technical"

    # Filter to statistically reliable skills (min 25 unique job postings)
    df = agg[agg["job_count"] >= MIN_JOB_COUNT].copy().reset_index(drop=True)
    assert df["canonical_skill_id"].duplicated().sum() == 0, "Duplicate canonical_skill_id in feature matrix!"

    df["log_job_count"] = np.log1p(df["job_count"].astype(float)).round(4)
    df["demand_pct"] = (df["job_count"] / total_jobs * 100.0).round(4)
    df["role_coverage_pct"] = (df["role_breadth"] / max(total_roles, 1) * 100.0).round(2)
    df["city_coverage_pct"] = (df["city_breadth"] / max(total_cities, 1) * 100.0).round(2)
    df["mean_min_experience"] = df["mean_min_experience"].round(2)

    # Strictly preserve missing salary as NaN when sample size < MIN_SALARY_SAMPLE (never 0!)
    df["has_reliable_salary"] = (df["disclosed_salary_count"] >= MIN_SALARY_SAMPLE) & df["median_salary_lpa"].notna()
    df["median_salary_lpa"] = np.where(df["has_reliable_salary"], df["median_salary_lpa"].round(2), np.nan)

    # Feature distribution & IQR outlier summary
    distributions = {}
    for col in FEATURE_COLUMNS:
        s = df[col].dropna()
        q1, q3 = float(s.quantile(0.25)), float(s.quantile(0.75))
        iqr = q3 - q1
        outliers = int(((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum())
        distributions[col] = {
            "non_null": int(len(s)),
            "missing": int(df[col].isna().sum()),
            "min": round(float(s.min()), 4),
            "p25": round(q1, 4),
            "median": round(float(s.median()), 4),
            "p75": round(q3, 4),
            "max": round(float(s.max()), 4),
            "mean": round(float(s.mean()), 4),
            "std": round(float(s.std()), 4),
            "iqr_outlier_count": outliers,
        }

    meta = {
        "total_jobs_universe": total_jobs,
        "total_roles_universe": total_roles,
        "total_matched_cities_universe": total_cities,
        "total_canonical_skills_before_filter": int(len(agg)),
        "eligible_skills_clustered": int(len(df)),
        "min_job_count_threshold": MIN_JOB_COUNT,
        "min_salary_sample_threshold": MIN_SALARY_SAMPLE,
        "feature_distributions": distributions,
    }
    return df, meta


def make_pipeline(k: int, random_state: int = RANDOM_STATE) -> Pipeline:
    return Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("kmeans", KMeans(n_clusters=k, random_state=random_state, n_init=20)),
    ])


def assign_descriptive_labels(profiles_df: pd.DataFrame) -> Dict[int, str]:
    """Assign strictly cross-sectional descriptive labels (never temporal 'emerging'/'high-growth')."""
    labels: Dict[int, str] = {}
    ranked = profiles_df.sort_values("avg_demand_pct", ascending=False).reset_index(drop=True)
    used = set()
    for idx, row in ranked.iterrows():
        cid = int(row["cluster_id"])
        if idx == 0:
            lbl = "Core Broad-Market Skills"
        elif row["median_salary_lpa"] == ranked["median_salary_lpa"].max() and "Higher-Compensation Specialized Skills" not in used:
            lbl = "Higher-Compensation Specialized Skills"
        elif row["avg_fresher_share_pct"] == ranked["avg_fresher_share_pct"].max() and "Entry-Level Accessible Skills" not in used:
            lbl = "Entry-Level Accessible Skills"
        elif row["avg_role_coverage_pct"] >= ranked["avg_role_coverage_pct"].median() and "Cross-Role Generalist Skills" not in used:
            lbl = "Cross-Role Generalist Skills"
        else:
            lbl = f"Domain-Specific / Narrower-Scope Skills (Cluster {cid})"
        used.add(lbl)
        labels[cid] = lbl
    return labels


def save_plots(k_eval: List[dict], selected_k: int, df: pd.DataFrame, profiles_df: pd.DataFrame, pca_var: List[float]) -> None:
    ELBOW_PLOT_PATH.parent.mkdir(parents=True, exist_ok=True)
    ks = [r["k"] for r in k_eval]
    inertias = [r["inertia"] for r in k_eval]
    sils = [r["silhouette_score"] for r in k_eval]

    # 1. Elbow & Silhouette Plot
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.6), facecolor="#e9eef5")
    for ax in (ax1, ax2):
        ax.set_facecolor("#f4f7fc")
        ax.grid(True, linestyle="--", alpha=0.45, color="#c7ced9")

    ax1.plot(ks, inertias, marker="o", color="#547bf3", linewidth=2.4)
    ax1.axvline(selected_k, color="#8d79ed", linestyle="--", label=f"Selected K={selected_k}")
    ax1.set_title("Elbow Method (Inertia vs K)", fontsize=12, fontweight="bold", color="#202b3b")
    ax1.set_xlabel("Number of Clusters (K)")
    ax1.set_ylabel("Inertia (Within-Cluster SSE)")
    ax1.legend()

    ax2.plot(ks, sils, marker="s", color="#62cbb8", linewidth=2.4)
    ax2.axvline(selected_k, color="#8d79ed", linestyle="--", label=f"Selected K={selected_k}")
    ax2.set_title("Silhouette Score vs K (K=2..10)", fontsize=12, fontweight="bold", color="#202b3b")
    ax2.set_xlabel("Number of Clusters (K)")
    ax2.set_ylabel("Silhouette Score")
    ax2.legend()

    fig.tight_layout()
    fig.savefig(ELBOW_PLOT_PATH, dpi=150)
    plt.close(fig)

    # 2. Cluster Visualization (PCA 2D projection clearly labeled as visualization-only + Profile Chart)
    palette = ["#547bf3", "#8d79ed", "#62cbb8", "#7c9aff", "#d18b78", "#d99b43", "#4b65c8"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2), facecolor="#e9eef5")
    for ax in (ax1, ax2):
        ax.set_facecolor("#f4f7fc")
        ax.grid(True, linestyle="--", alpha=0.45, color="#c7ced9")

    for cid in sorted(df["cluster_id"].unique()):
        sub = df[df["cluster_id"] == cid]
        lbl = sub["cluster_label"].iloc[0]
        ax1.scatter(
            sub["pca_pc1"], sub["pca_pc2"],
            s=np.clip(sub["job_count"] * 0.08, 18, 260),
            alpha=0.72, color=palette[cid % len(palette)], edgecolors="#ffffff", linewidth=0.6,
            label=f"C{cid}: {lbl} (n={len(sub)})",
        )
    ax1.set_title(f"PCA 2D Projection (Visualization Only: {pca_var[0]*100:.1f}% + {pca_var[1]*100:.1f}% var)", fontsize=11, fontweight="bold", color="#202b3b")
    ax1.set_xlabel("PC1 (Projected — Not a Training Feature)")
    ax1.set_ylabel("PC2 (Projected — Not a Training Feature)")
    ax1.legend(fontsize=8, loc="best")

    y_pos = np.arange(len(profiles_df))
    ax2.barh(y_pos, profiles_df["avg_demand_pct"], color=[palette[i % len(palette)] for i in profiles_df["cluster_id"]])
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels([f"C{r['cluster_id']}: {r['cluster_label'][:26]}" for r in profiles_df.to_dict("records")], fontsize=8.5)
    ax2.invert_yaxis()
    ax2.set_xlabel("Average Skill Demand Share (%)")
    ax2.set_title("Cluster Profile: Mean Demand Share by Cluster", fontsize=11, fontweight="bold", color="#202b3b")

    fig.tight_layout()
    fig.savefig(CLUSTER_PLOT_PATH, dpi=150)
    plt.close(fig)


def train_pipeline() -> dict:
    df, data_meta = build_skill_feature_matrix()
    X = df[FEATURE_COLUMNS].copy()

    # Pre-scale once for K=2..10 evaluation metrics
    prep_only = Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())])
    X_scaled = prep_only.fit_transform(X)

    k_eval = []
    for k in range(2, 11):
        km = KMeans(n_clusters=k, random_state=RANDOM_STATE, n_init=20)
        preds = km.fit_predict(X_scaled)
        sil = float(silhouette_score(X_scaled, preds))
        sizes = pd.Series(preds).value_counts().sort_index().to_dict()
        k_eval.append({
            "k": k,
            "inertia": round(float(km.inertia_), 2),
            "silhouette_score": round(sil, 4),
            "min_cluster_size": int(min(sizes.values())),
            "max_cluster_size": int(max(sizes.values())),
            "cluster_sizes": {str(ck): int(cv) for ck, cv in sizes.items()},
        })

    # Select optimal K in [3..8] balancing quantitative silhouette score and cluster balance (no tiny clusters < 20)
    balanced = [r for r in k_eval if 3 <= r["k"] <= 8 and r["min_cluster_size"] >= 20]
    best = max(balanced, key=lambda r: r["silhouette_score"]) if balanced else max(k_eval, key=lambda r: r["silhouette_score"])
    selected_k = best["k"]

    # Fit final end-to-end scikit-learn Pipeline
    final_pipeline = make_pipeline(selected_k, random_state=RANDOM_STATE)
    final_labels = final_pipeline.fit_predict(X)
    final_sil = round(float(silhouette_score(X_scaled, final_labels)), 4)
    final_inertia = round(float(final_pipeline.named_steps["kmeans"].inertia_), 2)

    # Multi-seed stability check via Adjusted Rand Index (ARI)
    ari_scores = []
    for seed in [7, 21, 99, 123]:
        alt_preds = make_pipeline(selected_k, random_state=seed).fit_predict(X)
        ari_scores.append(round(float(adjusted_rand_score(final_labels, alt_preds)), 4))
    mean_ari = round(float(np.mean(ari_scores)), 4)

    # PCA 2D projection strictly for visualization
    pca = PCA(n_components=2, random_state=RANDOM_STATE)
    coords = pca.fit_transform(X_scaled)
    df["cluster_id"] = final_labels
    df["pca_pc1"] = np.round(coords[:, 0], 4)
    df["pca_pc2"] = np.round(coords[:, 1], 4)

    # Build cluster profiles
    profile_rows = []
    for cid, grp in df.groupby("cluster_id"):
        top_reps = grp.sort_values("job_count", ascending=False)["canonical_skill_name"].head(6).tolist()
        sal_valid = grp["median_salary_lpa"].dropna()
        profile_rows.append({
            "cluster_id": int(cid),
            "skill_count": int(len(grp)),
            "avg_job_count": round(float(grp["job_count"].mean()), 2),
            "avg_demand_pct": round(float(grp["demand_pct"].mean()), 3),
            "avg_role_breadth": round(float(grp["role_breadth"].mean()), 2),
            "avg_role_coverage_pct": round(float(grp["role_coverage_pct"].mean()), 2),
            "avg_city_breadth": round(float(grp["city_breadth"].mean()), 2),
            "avg_city_coverage_pct": round(float(grp["city_coverage_pct"].mean()), 2),
            "skills_with_reliable_salary": int(len(sal_valid)),
            "median_salary_lpa": round(float(sal_valid.median()), 2) if len(sal_valid) > 0 else np.nan,
            "avg_min_experience": round(float(grp["mean_min_experience"].mean()), 2),
            "avg_fresher_share_pct": round(float(grp["fresher_share_pct"].mean()), 2),
            "avg_remote_hybrid_share_pct": round(float(grp["remote_hybrid_share_pct"].mean()), 2),
            "representative_skills": ", ".join(top_reps),
        })

    profiles_df = pd.DataFrame(profile_rows).sort_values("cluster_id").reset_index(drop=True)
    label_map = assign_descriptive_labels(profiles_df)
    profiles_df["cluster_label"] = profiles_df["cluster_id"].map(label_map)
    df["cluster_label"] = df["cluster_id"].map(label_map)

    # Save plots
    save_plots(k_eval, selected_k, df, profiles_df, pca.explained_variance_ratio_.tolist())

    # Save fitted pipeline & outputs
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    ASSIGN_PATH.parent.mkdir(parents=True, exist_ok=True)
    EVAL_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)

    joblib.dump(final_pipeline, MODEL_PATH)

    assign_cols = [
        "canonical_skill_id", "canonical_skill_name", "domain", "normalization_source",
        "cluster_id", "cluster_label", "job_count", "demand_pct", "role_breadth",
        "role_coverage_pct", "city_breadth", "city_coverage_pct",
        "disclosed_salary_count", "median_salary_lpa", "has_reliable_salary",
        "mean_min_experience", "fresher_share_pct", "remote_hybrid_share_pct",
        "pca_pc1", "pca_pc2"
    ]
    df[assign_cols].sort_values(["cluster_id", "job_count"], ascending=[True, False]).to_csv(ASSIGN_PATH, index=False)
    profiles_df.to_csv(PROFILES_PATH, index=False)

    # Also keep legacy skill_clusters.csv synced so existing endpoints remain consistent
    df[[c for c in assign_cols if c not in ("pca_pc1", "pca_pc2")]].to_csv(
        ROOT / "data/processed/skill_features/skill_clusters.csv", index=False
    )

    trained_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    data_fingerprint = {
        "jobs_cleaned_sha256": sha256_file(JOBS_PATH),
        "job_skill_relationships_sha256": sha256_file(REL_PATH),
    }

    metadata = {
        "model_name": "skill_demand_kmeans",
        "model_type": "sklearn.pipeline.Pipeline(SimpleImputer -> StandardScaler -> KMeans)",
        "model_file": "models/saved_models/skill_demand_kmeans.joblib",
        "training_timestamp_utc": trained_at,
        "random_state": RANDOM_STATE,
        "n_init": 20,
        "selected_k": selected_k,
        "feature_columns": FEATURE_COLUMNS,
        "cluster_labels": {str(k): v for k, v in label_map.items()},
        "data_fingerprint": data_fingerprint,
        "data_summary": {k: v for k, v in data_meta.items() if k != "feature_distributions"},
    }
    META_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    evaluation = {
        "training_timestamp_utc": trained_at,
        "selected_k": selected_k,
        "selected_inertia": final_inertia,
        "selected_silhouette_score": final_sil,
        "stability_ari_seeds_7_21_99_123": ari_scores,
        "stability_ari_mean": mean_ari,
        "pca_visualization_explained_variance_ratio": [round(float(v), 4) for v in pca.explained_variance_ratio_],
        "k_evaluation": k_eval,
        "cluster_profiles": json.loads(profiles_df.to_json(orient="records")),
        "feature_distributions": data_meta["feature_distributions"],
    }
    EVAL_JSON_PATH.write_text(json.dumps(evaluation, indent=2), encoding="utf-8")

    return {"metadata": metadata, "evaluation": evaluation}


if __name__ == "__main__":
    res = train_pipeline()
    ev = res["evaluation"]
    print(f"Saved fitted Pipeline to {MODEL_PATH}")
    print(f"Selected K={ev['selected_k']} | Silhouette={ev['selected_silhouette_score']} | Inertia={ev['selected_inertia']} | Mean ARI={ev['stability_ari_mean']}")
    for p in ev["cluster_profiles"]:
        print(f"  C{p['cluster_id']} ({p['cluster_label']}): n={p['skill_count']}, avg_demand={p['avg_demand_pct']}%, med_sal={p['median_salary_lpa']}, top=[{p['representative_skills'][:60]}]")
