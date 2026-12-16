"""
SkillPulse — Model 1: Job-Level Tech Salary Prediction (salary_lpa Regression).

Trains and compares 7 algorithms (DummyRegressor, Ridge, ElasticNet, RandomForestRegressor,
HistGradientBoostingRegressor, LGBMRegressor, XGBRegressor) using TransformedTargetRegressor
(log1p/expm1), leakage-free GroupShuffleSplit (80/20) + 5-fold GroupKFold CV, RandomizedSearchCV
tuning, conformal residual interval calibration, subgroup diagnostics, and artifact serialization.

Run from project root:
    .venv\\Scripts\\python.exe scripts/train_salary_model.py
"""

from __future__ import annotations

import json
import sys
import warnings
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import ElasticNet, Ridge
from sklearn.model_selection import GroupKFold, GroupShuffleSplit, RandomizedSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBRegressor

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.config import (
    JOBS_CLEANED_PATH,
    JOB_SKILL_REL_PATH,
    RANDOM_STATE,
    REPORTS_ML_DIR,
    SALARY_COMP_CSV,
    SALARY_EVAL_JSON,
    SALARY_META_PATH,
    SALARY_MODEL_PATH,
    SALARY_PLOT_AVP,
    SALARY_PLOT_IMP,
    sha256_file,
)
from ml.data_pipeline import (
    build_group_key,
    build_job_skill_aggregations,
    build_reference_maps,
    get_sorted_domains,
    load_core_datasets,
)
from ml.evaluation import compute_regression_metrics, compute_subgroup_regression_metrics
from ml.features import prepare_salary_dataframe
from ml.registry import register_model_entry

warnings.filterwarnings("ignore")

MODEL_VERSION = "1.1.0"
CLEAN_MIN_LPA = 1.0
CLEAN_MAX_LPA = 60.0


def build_preprocessor(num_cols: List[str], cat_cols: List[str], dense: bool = False) -> ColumnTransformer:
    num_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    cat_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="constant", fill_value="Unknown")),
        ("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=not dense)),
    ])
    tfidf = TfidfVectorizer(
        token_pattern=r"[^\s]+",
        min_df=10,
        max_features=350,
        lowercase=False,
    )
    return ColumnTransformer(
        transformers=[
            ("num", num_pipe, num_cols),
            ("cat", cat_pipe, cat_cols),
            ("skills", tfidf, "skill_tokens"),
        ],
        sparse_threshold=0.0 if dense else 0.3,
    )


def wrap_regressor(preprocessor: ColumnTransformer, estimator) -> TransformedTargetRegressor:
    pipe = Pipeline([
        ("prep", preprocessor),
        ("reg", estimator),
    ])
    return TransformedTargetRegressor(
        regressor=pipe,
        func=np.log1p,
        inverse_func=np.expm1,
    )


def evaluate_cv_model(
    model_builder,
    X_train: pd.DataFrame,
    y_train: np.ndarray,
    groups_train: np.ndarray,
    n_splits: int = 5,
) -> Dict[str, Any]:
    gkf = GroupKFold(n_splits=n_splits)
    oof_preds = np.zeros(len(y_train), dtype=float)
    for tr_idx, va_idx in gkf.split(X_train, y_train, groups_train):
        mdl = model_builder()
        mdl.fit(X_train.iloc[tr_idx], y_train[tr_idx])
        preds = np.clip(mdl.predict(X_train.iloc[va_idx]), 0.5, 250.0)
        oof_preds[va_idx] = preds
    metrics = compute_regression_metrics(y_train, oof_preds)
    return {"metrics": metrics, "oof_preds": oof_preds}


def save_plots(y_true: np.ndarray, y_pred: np.ndarray, top_features: List[Dict[str, Any]], best_name: str) -> None:
    REPORTS_ML_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Actual vs Predicted scatter
    fig, ax = plt.subplots(figsize=(7.5, 6.0), facecolor="#0c0c0e")
    ax.set_facecolor("#17171a")
    ax.grid(True, linestyle="--", alpha=0.35, color="#2e2e34")
    ax.scatter(y_true, y_pred, alpha=0.45, s=22, color="#a39cff", edgecolors="none")
    lim = max(float(np.percentile(y_true, 99)), float(np.percentile(y_pred, 99)), 45.0)
    ax.plot([0, lim], [0, lim], color="#3dc48a", linestyle="--", linewidth=1.8, label="Perfect Prediction (y = x)")
    ax.set_xlim(0, lim)
    ax.set_ylim(0, lim)
    ax.set_xlabel("Actual Disclosed Salary (LPA)", color="#edebe6")
    ax.set_ylabel("Predicted Salary (LPA)", color="#edebe6")
    ax.set_title(f"Salary Predictor ({best_name}) — Actual vs Predicted (Held-Out Test Set)", color="#edebe6", fontweight="bold")
    ax.tick_params(colors="#9b9aa1")
    ax.legend(facecolor="#17171a", edgecolor="#2e2e34", labelcolor="#edebe6")
    fig.tight_layout()
    fig.savefig(SALARY_PLOT_AVP, dpi=150)
    plt.close(fig)

    # 2. Top Feature Importances
    if top_features:
        top15 = top_features[:15][::-1]
        fig, ax = plt.subplots(figsize=(8.5, 5.8), facecolor="#0c0c0e")
        ax.set_facecolor("#17171a")
        ax.grid(True, axis="x", linestyle="--", alpha=0.35, color="#2e2e34")
        names = [f["feature"] for f in top15]
        vals = [f["importance"] for f in top15]
        ax.barh(names, vals, color="#4b3fd1", edgecolor="#a39cff", linewidth=0.7)
        ax.set_xlabel("Relative Importance", color="#edebe6")
        ax.set_title(f"Top 15 Predictive Features — {best_name}", color="#edebe6", fontweight="bold")
        ax.tick_params(colors="#edebe6", labelsize=9)
        fig.tight_layout()
        fig.savefig(SALARY_PLOT_IMP, dpi=150)
        plt.close(fig)


def extract_feature_importances(fitted_ttr: TransformedTargetRegressor) -> List[Dict[str, Any]]:
    pipe = fitted_ttr.regressor_
    prep = pipe.named_steps["prep"]
    reg = pipe.named_steps["reg"]
    try:
        feat_names = list(prep.get_feature_names_out())
    except Exception:
        return []

    if hasattr(reg, "feature_importances_"):
        raw_imp = np.asarray(reg.feature_importances_, dtype=float)
    elif hasattr(reg, "coef_"):
        raw_imp = np.abs(np.asarray(reg.coef_, dtype=float).ravel())
    else:
        return []

    total = float(np.sum(raw_imp)) or 1.0
    pairs = [
        {"feature": str(n).replace("num__", "").replace("cat__", "").replace("skills__", "skill:"), "importance": round(float(v / total), 5)}
        for n, v in zip(feat_names, raw_imp)
    ]
    pairs.sort(key=lambda x: x["importance"], reverse=True)
    return pairs[:25]


def main() -> None:
    print("=== SkillPulse Model 1: Salary Prediction Training Pipeline ===")
    jobs, rels, skills = load_core_datasets()
    domains = get_sorted_domains(skills)
    skill_agg, dom_cols = build_job_skill_aggregations(rels, skills, domains)
    ref_maps = build_reference_maps(jobs, skills)

    # 1. Filter valid disclosed salaries (> 0)
    disclosed = jobs[jobs["salary_disclosed"] & jobs["salary_lpa"].notna() & (jobs["salary_lpa"] > 0)].copy()
    n_disclosed_raw = len(disclosed)

    # 2. Deduplicate exact feature-target duplicates
    dedup_subset = ["normalized_title", "company_name", "normalized_city", "min_experience_yrs", "max_experience_yrs", "salary_lpa"]
    disclosed = disclosed.drop_duplicates(subset=dedup_subset, keep="first").reset_index(drop=True)
    n_after_dedup = len(disclosed)

    # Build group key before splitting
    disclosed["group_key"] = build_group_key(disclosed)

    # 3. Prepare full feature frame (unfiltered disclosed salaries)
    full_df, top_cities = prepare_salary_dataframe(disclosed, skill_agg, dom_cols)

    # Option A (Inference-Pure): Train strictly on features reliably available via the user-facing
    # Salary Estimator API (zero company_rating / company_reviews_count train-serve skew).
    num_cols = [
        "min_experience_yrs",
        "max_experience_yrs",
        "experience_midpoint",
        "experience_span",
        "fresher_experience_indicator",
        "latitude",
        "longitude",
        "skill_count",
    ] + dom_cols
    cat_cols = ["role_category", "work_mode", "city_bucket", "state_clean", "city_tier_clean"]
    feature_cols = num_cols + cat_cols + ["skill_tokens"]

    # 4. Outer 80/20 GroupShuffleSplit on FULL deduplicated disclosed dataset
    gss = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=RANDOM_STATE)
    tr_idx_all, te_idx_all = next(gss.split(full_df, full_df["salary_lpa"], full_df["group_key"]))

    train_unfiltered = full_df.iloc[tr_idx_all].reset_index(drop=True)
    test_unfiltered = full_df.iloc[te_idx_all].reset_index(drop=True)

    # Verify ZERO group overlap between train and test!
    overlap = set(train_unfiltered["group_key"]).intersection(set(test_unfiltered["group_key"]))
    assert len(overlap) == 0, f"Group leakage detected: {len(overlap)} overlapping groups!"

    # Clean training band (1.0 - 60.0 LPA) vs unfiltered test preservation
    train_clean = train_unfiltered[
        (train_unfiltered["salary_lpa"] >= CLEAN_MIN_LPA) & (train_unfiltered["salary_lpa"] <= CLEAN_MAX_LPA)
    ].reset_index(drop=True)
    test_clean = test_unfiltered[
        (test_unfiltered["salary_lpa"] >= CLEAN_MIN_LPA) & (test_unfiltered["salary_lpa"] <= CLEAN_MAX_LPA)
    ].reset_index(drop=True)

    print(
        f"Disclosed={n_disclosed_raw}, After exact dedup={n_after_dedup} | "
        f"Train(clean 1-60 LPA)={len(train_clean)} (unfiltered={len(train_unfiltered)}) | "
        f"Test(clean)={len(test_clean)} (unfiltered={len(test_unfiltered)}) | Group overlap=0"
    )

    X_train = train_clean[feature_cols]
    y_train = train_clean["salary_lpa"].to_numpy(dtype=float)
    groups_train = train_clean["group_key"].to_numpy()

    # 5. Compare all 7 candidate algorithms via identical 5-fold GroupKFold CV
    candidates = {
        "DummyRegressor": lambda: wrap_regressor(build_preprocessor(num_cols, cat_cols, dense=False), DummyRegressor(strategy="median")),
        "Ridge": lambda: wrap_regressor(build_preprocessor(num_cols, cat_cols, dense=False), Ridge(alpha=5.0, random_state=RANDOM_STATE)),
        "ElasticNet": lambda: wrap_regressor(build_preprocessor(num_cols, cat_cols, dense=False), ElasticNet(alpha=0.01, l1_ratio=0.3, max_iter=2000, random_state=RANDOM_STATE)),
        "RandomForestRegressor": lambda: wrap_regressor(build_preprocessor(num_cols, cat_cols, dense=False), RandomForestRegressor(n_estimators=150, max_depth=16, min_samples_leaf=3, n_jobs=4, random_state=RANDOM_STATE)),
        "HistGradientBoostingRegressor": lambda: wrap_regressor(build_preprocessor(num_cols, cat_cols, dense=True), HistGradientBoostingRegressor(max_iter=200, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=15, random_state=RANDOM_STATE)),
        "LGBMRegressor": lambda: wrap_regressor(build_preprocessor(num_cols, cat_cols, dense=False), LGBMRegressor(n_estimators=250, learning_rate=0.05, num_leaves=31, colsample_bytree=0.8, subsample=0.8, random_state=RANDOM_STATE, n_jobs=4, verbose=-1)),
        "XGBRegressor": lambda: wrap_regressor(build_preprocessor(num_cols, cat_cols, dense=False), XGBRegressor(n_estimators=250, learning_rate=0.05, max_depth=6, subsample=0.8, colsample_bytree=0.8, reg_lambda=2.0, random_state=RANDOM_STATE, n_jobs=4, verbosity=0)),
    }

    comp_rows = []
    oof_store: Dict[str, np.ndarray] = {}
    for name, builder in candidates.items():
        res = evaluate_cv_model(builder, X_train, y_train, groups_train, n_splits=5)
        m = res["metrics"]
        oof_store[name] = res["oof_preds"]
        comp_rows.append({"algorithm": name, "stage": "5fold_group_cv_default", **m})
        print(f"  [CV] {name:30s} | RMSE={m['rmse_lpa']:.3f} | MAE={m['mae_lpa']:.3f} | R2={m['r2']:.4f} | Within±3LPA={m['within_3lpa_rate']:.1f}%")

    # 6. Hyperparameter Tuning (RandomizedSearchCV) on top boosting families (LightGBM & XGBoost)
    gkf_tune = GroupKFold(n_splits=5)

    lgbm_base = wrap_regressor(
        build_preprocessor(num_cols, cat_cols, dense=False),
        LGBMRegressor(random_state=RANDOM_STATE, n_jobs=-1, verbose=-1),
    )
    lgbm_dist = {
        "regressor__reg__n_estimators": [200, 350, 500],
        "regressor__reg__learning_rate": [0.03, 0.05, 0.08],
        "regressor__reg__num_leaves": [20, 31, 48],
        "regressor__reg__min_child_samples": [10, 20, 35],
        "regressor__reg__colsample_bytree": [0.7, 0.85, 1.0],
        "regressor__reg__reg_alpha": [0.0, 0.5, 2.0],
        "regressor__reg__reg_lambda": [0.5, 2.0, 5.0],
    }
    rs_lgbm = RandomizedSearchCV(
        lgbm_base,
        param_distributions=lgbm_dist,
        n_iter=6,
        scoring="neg_root_mean_squared_error",
        cv=gkf_tune,
        random_state=RANDOM_STATE,
        n_jobs=1,
    )
    rs_lgbm.fit(X_train, y_train, groups=groups_train)
    best_lgbm_params = {k.replace("regressor__reg__", ""): v for k, v in rs_lgbm.best_params_.items()}
    lgbm_tuned_res = evaluate_cv_model(
        lambda: wrap_regressor(
            build_preprocessor(num_cols, cat_cols, dense=False),
            LGBMRegressor(**best_lgbm_params, random_state=RANDOM_STATE, n_jobs=-1, verbose=-1),
        ),
        X_train, y_train, groups_train, n_splits=5,
    )
    comp_rows.append({"algorithm": "LGBMRegressor_Tuned", "stage": "5fold_group_cv_tuned", **lgbm_tuned_res["metrics"]})
    oof_store["LGBMRegressor_Tuned"] = lgbm_tuned_res["oof_preds"]
    print(f"  [TUNED] LGBMRegressor_Tuned        | RMSE={lgbm_tuned_res['metrics']['rmse_lpa']:.3f} | MAE={lgbm_tuned_res['metrics']['mae_lpa']:.3f} | R2={lgbm_tuned_res['metrics']['r2']:.4f}")

    xgb_base = wrap_regressor(
        build_preprocessor(num_cols, cat_cols, dense=False),
        XGBRegressor(random_state=RANDOM_STATE, n_jobs=-1, verbosity=0),
    )
    xgb_dist = {
        "regressor__reg__n_estimators": [200, 350, 500],
        "regressor__reg__learning_rate": [0.03, 0.05, 0.08],
        "regressor__reg__max_depth": [4, 6, 8],
        "regressor__reg__min_child_weight": [3, 8, 15],
        "regressor__reg__subsample": [0.75, 0.9],
        "regressor__reg__colsample_bytree": [0.7, 0.85],
        "regressor__reg__reg_lambda": [1.0, 3.0, 8.0],
    }
    rs_xgb = RandomizedSearchCV(
        xgb_base,
        param_distributions=xgb_dist,
        n_iter=6,
        scoring="neg_root_mean_squared_error",
        cv=gkf_tune,
        random_state=RANDOM_STATE,
        n_jobs=1,
    )
    rs_xgb.fit(X_train, y_train, groups=groups_train)
    best_xgb_params = {k.replace("regressor__reg__", ""): v for k, v in rs_xgb.best_params_.items()}
    xgb_tuned_res = evaluate_cv_model(
        lambda: wrap_regressor(
            build_preprocessor(num_cols, cat_cols, dense=False),
            XGBRegressor(**best_xgb_params, random_state=RANDOM_STATE, n_jobs=-1, verbosity=0),
        ),
        X_train, y_train, groups_train, n_splits=5,
    )
    comp_rows.append({"algorithm": "XGBRegressor_Tuned", "stage": "5fold_group_cv_tuned", **xgb_tuned_res["metrics"]})
    oof_store["XGBRegressor_Tuned"] = xgb_tuned_res["oof_preds"]
    print(f"  [TUNED] XGBRegressor_Tuned         | RMSE={xgb_tuned_res['metrics']['rmse_lpa']:.3f} | MAE={xgb_tuned_res['metrics']['mae_lpa']:.3f} | R2={xgb_tuned_res['metrics']['r2']:.4f}")

    # 7. Select Champion by lowest CV RMSE (tie-breaker: lowest MAE)
    comp_df = pd.DataFrame(comp_rows).sort_values(["rmse_lpa", "mae_lpa"]).reset_index(drop=True)
    champion_name = str(comp_df.iloc[0]["algorithm"])
    champion_cv = comp_df.iloc[0].to_dict()
    print(f"\n>>> Selected Champion: {champion_name} (CV RMSE={champion_cv['rmse_lpa']:.3f}, CV MAE={champion_cv['mae_lpa']:.3f}, CV R2={champion_cv['r2']:.4f})")

    if champion_name == "LGBMRegressor_Tuned":
        champion_model = wrap_regressor(
            build_preprocessor(num_cols, cat_cols, dense=False),
            LGBMRegressor(**best_lgbm_params, random_state=RANDOM_STATE, n_jobs=-1, verbose=-1),
        )
        best_hparams = best_lgbm_params
    elif champion_name == "XGBRegressor_Tuned":
        champion_model = wrap_regressor(
            build_preprocessor(num_cols, cat_cols, dense=False),
            XGBRegressor(**best_xgb_params, random_state=RANDOM_STATE, n_jobs=-1, verbosity=0),
        )
        best_hparams = best_xgb_params
    else:
        champion_model = candidates[champion_name]()
        best_hparams = {}

    # Fit champion once on full 80% clean training set
    champion_model.fit(X_train, y_train)

    # Calibrate 80% conformal log-space residual interval on OOF predictions
    oof_champ = oof_store[champion_name]
    log_res = np.log1p(y_train) - np.log1p(np.clip(oof_champ, 0.5, 250.0))
    q_low = float(np.quantile(log_res, 0.10))
    q_high = float(np.quantile(log_res, 0.90))

    # 8. Evaluate ONCE on untouched 20% held-out test set (both clean band & unfiltered)
    y_test_clean = test_clean["salary_lpa"].to_numpy(dtype=float)
    pred_test_clean = np.clip(champion_model.predict(test_clean[feature_cols]), 0.5, 250.0)
    test_metrics_clean = compute_regression_metrics(y_test_clean, pred_test_clean)

    # Check empirical 80% interval coverage on untouched test set
    pred_low = np.clip(np.expm1(np.log1p(pred_test_clean) + q_low), 0.5, 250.0)
    pred_high = np.clip(np.expm1(np.log1p(pred_test_clean) + q_high), 0.5, 250.0)
    emp_coverage_80 = round(float(np.mean((y_test_clean >= pred_low) & (y_test_clean <= pred_high)) * 100.0), 2)

    y_test_unfiltered = test_unfiltered["salary_lpa"].to_numpy(dtype=float)
    pred_test_unfiltered = np.clip(champion_model.predict(test_unfiltered[feature_cols]), 0.5, 250.0)
    test_metrics_unfiltered = compute_regression_metrics(y_test_unfiltered, pred_test_unfiltered)

    print(f"  [TEST Clean 1-60 LPA]  RMSE={test_metrics_clean['rmse_lpa']:.3f} | MAE={test_metrics_clean['mae_lpa']:.3f} | R2={test_metrics_clean['r2']:.4f} | 80% PI coverage={emp_coverage_80}%")
    print(f"  [TEST Unfiltered All]  RMSE={test_metrics_unfiltered['rmse_lpa']:.3f} | MAE={test_metrics_unfiltered['mae_lpa']:.3f} | R2={test_metrics_unfiltered['r2']:.4f}")

    # Subgroup diagnostics on held-out clean test set
    test_diag = test_clean.copy()
    test_diag["experience_band"] = pd.cut(
        test_diag["min_experience_yrs"],
        bins=[-0.1, 2, 5, 8, 12, 100],
        labels=["0-2 yrs", "3-5 yrs", "6-8 yrs", "9-12 yrs", "13+ yrs"],
    ).astype(str)
    subgroup_role = compute_subgroup_regression_metrics(test_diag, y_test_clean, pred_test_clean, "role_category", min_samples=15)
    subgroup_exp = compute_subgroup_regression_metrics(test_diag, y_test_clean, pred_test_clean, "experience_band", min_samples=15)
    subgroup_city = compute_subgroup_regression_metrics(test_diag, y_test_clean, pred_test_clean, "city_tier_clean", min_samples=15)

    top_features = extract_feature_importances(champion_model)

    # 9. Save artifacts, metadata, evaluation report, comparison CSV, plots & registry
    SALARY_MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORTS_ML_DIR.mkdir(parents=True, exist_ok=True)

    joblib.dump(champion_model, SALARY_MODEL_PATH)
    comp_df.to_csv(SALARY_COMP_CSV, index=False)
    save_plots(y_test_clean, pred_test_clean, top_features, champion_name)

    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    fingerprints = {
        "jobs_cleaned_sha256": sha256_file(JOBS_CLEANED_PATH),
        "job_skill_relationships_sha256": sha256_file(JOB_SKILL_REL_PATH),
    }

    metadata = {
        "model_name": "salary_predictor",
        "model_version": MODEL_VERSION,
        "best_algorithm": champion_name,
        "training_timestamp_utc": ts,
        "random_state": RANDOM_STATE,
        "target_column": "salary_lpa",
        "target_transform": "log1p / expm1",
        "clean_training_band_lpa": [CLEAN_MIN_LPA, CLEAN_MAX_LPA],
        "training_records": int(len(train_clean)),
        "test_records_clean": int(len(test_clean)),
        "test_records_unfiltered": int(len(test_unfiltered)),
        "disclosed_records_raw": int(n_disclosed_raw),
        "disclosed_records_after_dedup": int(n_after_dedup),
        "validation_strategy": "Outer 80/20 GroupShuffleSplit + Inner 5-fold GroupKFold on (company_name, normalized_title, normalized_city)",
        "best_hyperparameters": best_hparams,
        "interval_calibration": {
            "method": "OOF log1p conformal residual quantiles (10th/90th)",
            "nominal_coverage_pct": 80.0,
            "empirical_test_coverage_pct": emp_coverage_80,
            "log_residual_q10": round(q_low, 5),
            "log_residual_q90": round(q_high, 5),
            "calibrated": bool(70.0 <= emp_coverage_80 <= 90.0),
        },
        "feature_schema": {
            "numeric_columns": num_cols,
            "categorical_columns": cat_cols,
            "text_columns": ["skill_tokens"],
        },
        "domains": domains,
        "top_cities": top_cities,
        "valid_roles": ref_maps["valid_roles"],
        "valid_work_modes": ref_maps["valid_work_modes"],
        "data_fingerprint": fingerprints,
        "disclosure_caveat": (
            "Trained on 19.66% of India tech postings with disclosed salaries (>0 LPA). "
            "Estimates expected disclosed market compensation and does not guarantee causal pay uplift."
        ),
    }
    SALARY_META_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    eval_report = {
        "model_name": "salary_predictor",
        "model_version": MODEL_VERSION,
        "best_algorithm": champion_name,
        "training_timestamp_utc": ts,
        "data_summary": {
            "disclosed_raw": int(n_disclosed_raw),
            "after_exact_dedup": int(n_after_dedup),
            "train_clean_1_60_lpa": int(len(train_clean)),
            "test_clean_1_60_lpa": int(len(test_clean)),
            "test_unfiltered_all": int(len(test_unfiltered)),
            "group_overlap_count": 0,
        },
        "cv_comparison": comp_rows,
        "test_metrics": test_metrics_clean,
        "test_metrics_unfiltered": test_metrics_unfiltered,
        "interval_calibration": metadata["interval_calibration"],
        "subgroups": {
            "by_role_category": subgroup_role,
            "by_experience_band": subgroup_exp,
            "by_city_tier": subgroup_city,
        },
        "top_feature_importances": top_features,
    }
    SALARY_EVAL_JSON.write_text(json.dumps(eval_report, indent=2), encoding="utf-8")

    register_model_entry({
        "name": "salary_predictor",
        "version": MODEL_VERSION,
        "algorithm": champion_name,
        "trained_utc": ts,
        "training_records": int(len(train_clean)),
        "validation_method": metadata["validation_strategy"],
        "test_metrics": test_metrics_clean,
        "best_hyperparameters": best_hparams,
        "artifact_path": "models/saved_models/salary_predictor.joblib",
        "data_fingerprint": fingerprints,
        "deployed": True,
    })

    print(f"Saved model -> {SALARY_MODEL_PATH} ({SALARY_MODEL_PATH.stat().st_size:,} bytes)")
    print(f"Saved eval  -> {SALARY_EVAL_JSON}")


if __name__ == "__main__":
    main()
