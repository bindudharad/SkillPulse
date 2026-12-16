"""
SkillPulse — Salary Model Feature-Availability A/B Audit & External SRC-02 Validation.

1. Evaluates deployed Model 1A (trained with optional company_rating/reviews) on:
   - Held-out test set WITH company features
   - Held-out test set WITHOUT company features (simulating live Estimator API)
2. Trains Model 1B (Inference-Pure LGBMRegressor using ONLY features collected by the
   user-facing Estimator UI — zero company_rating / company_reviews_count).
3. Evaluates BOTH Model 1A and Model 1B on the completely independent SRC-02 dataset
   (data/interim/pii_redacted/indian_tech_jobs_2026_redacted.csv, June 2025, 6 data roles)
   to measure real cross-source / domain-shift generalization.

Run:
    $env:LOKY_MAX_CPU_COUNT="4"; .venv\\Scripts\\python.exe scripts/evaluate_salary_models_ab.py
"""

from __future__ import annotations

import json
import sys
import warnings
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

import joblib
import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.config import EXTERNAL_SRC02_PATH, RANDOM_STATE, REPORTS_ML_DIR, SALARY_META_PATH, SALARY_MODEL_PATH
from ml.data_pipeline import (
    build_group_key,
    build_job_skill_aggregations,
    build_reference_maps,
    get_sorted_domains,
    load_core_datasets,
)
from ml.evaluation import compute_regression_metrics
from ml.features import prepare_salary_dataframe, resolve_user_skills

warnings.filterwarnings("ignore")

OUT_JSON = REPORTS_ML_DIR / "salary_ab_and_external_validation.json"
CLEAN_MIN_LPA = 1.0
CLEAN_MAX_LPA = 60.0


def build_pure_preprocessor(num_cols: List[str], cat_cols: List[str]) -> ColumnTransformer:
    return ColumnTransformer(
        transformers=[
            ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), num_cols),
            ("cat", Pipeline([("imp", SimpleImputer(strategy="constant", fill_value="Unknown")), ("ohe", OneHotEncoder(handle_unknown="ignore"))]), cat_cols),
            ("skills", TfidfVectorizer(token_pattern=r"[^\s]+", min_df=10, max_features=350, lowercase=False), "skill_tokens"),
        ],
        sparse_threshold=0.3,
    )


def align_src02_external(meta: Dict, ref_maps: Dict, domains: List[str]) -> pd.DataFrame:
    """Align independent SRC-02 dataset to the exact salary feature schema."""
    raw = pd.read_csv(EXTERNAL_SRC02_PATH, low_memory=False)
    df = raw[raw["salary_disclosed"] & raw["salary_midpoint_lpa"].notna()].copy()
    df["salary_lpa"] = pd.to_numeric(df["salary_midpoint_lpa"], errors="coerce")
    df = df[(df["salary_lpa"] >= CLEAN_MIN_LPA) & (df["salary_lpa"] <= CLEAN_MAX_LPA)].reset_index(drop=True)

    # Role normalization mapping from SRC-02 labels to primary 19 role_category names
    role_map = {
        "data scientist": "Data Scientist",
        "data analyst": "Data Analyst",
        "data engineer": "Data Engineer",
        "machine learning engineer": "ML / AI Engineer",
        "ai engineer": "ML / AI Engineer",
        "python developer": "Software Engineer",
        "business analyst": "Business Analyst",
    }

    top_cities = set(meta.get("top_cities", []))
    rows = []
    for r in df.itertuples(index=False):
        min_exp = float(r.experience_min_yrs) if pd.notna(r.experience_min_yrs) else 0.0
        max_exp = float(r.experience_max_yrs) if pd.notna(r.experience_max_yrs) else min_exp
        if max_exp < min_exp:
            max_exp = min_exp
        raw_role = str(getattr(r, "role_category", "")).strip().lower()
        role = role_map.get(raw_role, "Other Tech")

        raw_wm = str(getattr(r, "work_mode", "Onsite")).strip().title()
        work_mode = raw_wm if raw_wm in {"Onsite", "Hybrid", "Remote"} else "Onsite"

        city_raw = str(getattr(r, "primary_city", "other")).strip().lower()
        city_bucket = city_raw if city_raw in top_cities else "other"
        cinfo = ref_maps["city_map"].get(city_raw, {})

        raw_skills_str = str(getattr(r, "skills_required", "") or "")
        skill_list = [s.strip() for s in raw_skills_str.replace("|", ",").split(",") if s.strip()]
        tokens, skill_count, dom_counts, _, _, _ = resolve_user_skills(
            skill_list, ref_maps["skill_name_to_id"], ref_maps["skill_id_to_domain"], domains
        )

        row = {
            "salary_lpa": float(r.salary_lpa),
            "min_experience_yrs": min_exp,
            "max_experience_yrs": max_exp,
            "experience_midpoint": (min_exp + max_exp) / 2.0,
            "experience_span": max(0.0, max_exp - min_exp),
            "fresher_experience_indicator": 1.0 if min_exp <= 1.0 else 0.0,
            "has_company_rating": 0.0,
            "company_rating_clean": np.nan,
            "log1p_company_reviews": np.nan,
            "role_category": role,
            "work_mode": work_mode,
            "city_bucket": city_bucket,
            "state_clean": cinfo.get("state", "Unknown"),
            "city_tier_clean": cinfo.get("city_tier_group", "Other"),
            "latitude": cinfo.get("latitude", np.nan),
            "longitude": cinfo.get("longitude", np.nan),
            "skill_count": float(skill_count),
            "skill_tokens": tokens,
        }
        row.update(dom_counts)
        rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    print("=== Salary Model Feature-Availability A/B Audit & External SRC-02 Validation ===")
    jobs, rels, skills = load_core_datasets()
    domains = get_sorted_domains(skills)
    skill_agg, dom_cols = build_job_skill_aggregations(rels, skills, domains)
    ref_maps = build_reference_maps(jobs, skills)
    meta = json.loads(SALARY_META_PATH.read_text(encoding="utf-8"))

    # Reconstruct exact held-out split from train_salary_model.py
    disclosed = jobs[jobs["salary_disclosed"] & jobs["salary_lpa"].notna() & (jobs["salary_lpa"] > 0)].copy()
    dedup_subset = ["normalized_title", "company_name", "normalized_city", "min_experience_yrs", "max_experience_yrs", "salary_lpa"]
    disclosed = disclosed.drop_duplicates(subset=dedup_subset, keep="first").reset_index(drop=True)
    disclosed["group_key"] = build_group_key(disclosed)
    full_df, _ = prepare_salary_dataframe(disclosed, skill_agg, dom_cols, top_cities=meta["top_cities"])

    gss = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=RANDOM_STATE)
    tr_idx, te_idx = next(gss.split(full_df, full_df["salary_lpa"], full_df["group_key"]))
    train_clean = full_df.iloc[tr_idx]
    train_clean = train_clean[(train_clean["salary_lpa"] >= CLEAN_MIN_LPA) & (train_clean["salary_lpa"] <= CLEAN_MAX_LPA)].reset_index(drop=True)
    test_clean = full_df.iloc[te_idx]
    test_clean = test_clean[(test_clean["salary_lpa"] >= CLEAN_MIN_LPA) & (test_clean["salary_lpa"] <= CLEAN_MAX_LPA)].reset_index(drop=True)

    full_num_cols = meta["feature_schema"]["numeric_columns"]
    cat_cols = meta["feature_schema"]["categorical_columns"]
    full_feat_cols = full_num_cols + cat_cols + ["skill_tokens"]

    # Model 1A: Deployed model
    model_1a = joblib.load(SALARY_MODEL_PATH)
    y_test = test_clean["salary_lpa"].to_numpy(dtype=float)

    pred_1a_full = np.clip(model_1a.predict(test_clean[full_feat_cols]), 0.5, 250.0)
    m_1a_full = compute_regression_metrics(y_test, pred_1a_full)

    # Model 1A evaluated WITHOUT company features (simulating real user-facing Estimator!)
    test_no_comp = test_clean[full_feat_cols].copy()
    test_no_comp["has_company_rating"] = 0.0
    test_no_comp["company_rating_clean"] = np.nan
    test_no_comp["log1p_company_reviews"] = np.nan
    pred_1a_nocomp = np.clip(model_1a.predict(test_no_comp), 0.5, 250.0)
    m_1a_nocomp = compute_regression_metrics(y_test, pred_1a_nocomp)

    # Model 1B: Inference-Pure (strictly excluding company_rating / reviews)
    pure_num_cols = [c for c in full_num_cols if c not in {"has_company_rating", "company_rating_clean", "log1p_company_reviews"}]
    pure_feat_cols = pure_num_cols + cat_cols + ["skill_tokens"]
    best_hp = meta.get("best_hyperparameters", {})
    model_1b = TransformedTargetRegressor(
        regressor=Pipeline([
            ("prep", build_pure_preprocessor(pure_num_cols, cat_cols)),
            ("reg", LGBMRegressor(**best_hp, random_state=RANDOM_STATE, n_jobs=4, verbose=-1)),
        ]),
        func=np.log1p,
        inverse_func=np.expm1,
    )
    model_1b.fit(train_clean[pure_feat_cols], train_clean["salary_lpa"].to_numpy(dtype=float))
    pred_1b_test = np.clip(model_1b.predict(test_clean[pure_feat_cols]), 0.5, 250.0)
    m_1b_test = compute_regression_metrics(y_test, pred_1b_test)

    print(f"  [Model 1A - With Company Feats]    RMSE={m_1a_full['rmse_lpa']:.4f} | MAE={m_1a_full['mae_lpa']:.4f} | R2={m_1a_full['r2']:.4f}")
    print(f"  [Model 1A - No Company (API Sim)]  RMSE={m_1a_nocomp['rmse_lpa']:.4f} | MAE={m_1a_nocomp['mae_lpa']:.4f} | R2={m_1a_nocomp['r2']:.4f}")
    print(f"  [Model 1B - Inference-Pure]        RMSE={m_1b_test['rmse_lpa']:.4f} | MAE={m_1b_test['mae_lpa']:.4f} | R2={m_1b_test['r2']:.4f}")

    # External Validation on Independent SRC-02 (June 2025, 6 Data/Python roles)
    ext_df = align_src02_external(meta, ref_maps, domains)
    y_ext = ext_df["salary_lpa"].to_numpy(dtype=float)
    pred_1a_ext = np.clip(model_1a.predict(ext_df[full_feat_cols]), 0.5, 250.0)
    pred_1b_ext = np.clip(model_1b.predict(ext_df[pure_feat_cols]), 0.5, 250.0)
    m_1a_ext = compute_regression_metrics(y_ext, pred_1a_ext)
    m_1b_ext = compute_regression_metrics(y_ext, pred_1b_ext)

    print(f"\n  [SRC-02 External (n={len(ext_df)})] Model 1A: RMSE={m_1a_ext['rmse_lpa']:.4f} | MAE={m_1a_ext['mae_lpa']:.4f} | R2={m_1a_ext['r2']:.4f} | Within±3LPA={m_1a_ext['within_3lpa_rate']}%")
    print(f"  [SRC-02 External (n={len(ext_df)})] Model 1B: RMSE={m_1b_ext['rmse_lpa']:.4f} | MAE={m_1b_ext['mae_lpa']:.4f} | R2={m_1b_ext['r2']:.4f} | Within±3LPA={m_1b_ext['within_3lpa_rate']}%")

    pure_wins_api = m_1b_test["rmse_lpa"] < m_1a_nocomp["rmse_lpa"]
    decision = (
        "Model 1B (Inference-Pure) outperforms Model 1A under real user-facing API conditions (without company rating/reviews)."
        if pure_wins_api
        else "Model 1A (Full Context with median imputation fallback) matches or outperforms Model 1B even when company metadata is omitted; preserved as production artifact."
    )
    print(f"\n>>> A/B Decision: {decision}")

    out = {
        "evaluated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "internal_test_n": int(len(test_clean)),
        "external_src02_n": int(len(ext_df)),
        "model_1a_full_context_with_company": m_1a_full,
        "model_1a_api_simulation_without_company": m_1a_nocomp,
        "model_1b_inference_pure": m_1b_test,
        "external_src02_model_1a": m_1a_ext,
        "external_src02_model_1b": m_1b_ext,
        "inference_pure_wins_api_sim": pure_wins_api,
        "decision": decision,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"Saved A/B & External Validation report -> {OUT_JSON}")


if __name__ == "__main__":
    main()
