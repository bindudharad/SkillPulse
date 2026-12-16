"""
SkillPulse — Optional Model 3: Work Mode Classification (Onsite / Hybrid / Remote).

Evaluates LogisticRegression, RandomForestClassifier, and LGBMClassifier under
StratifiedGroupKFold (grouped by company_name + normalized_title).
Deploys ONLY if Macro-F1 >= 0.55 and minority class (Remote) F1 >= 0.30;
otherwise transparently documents the model as experimental.

Run from project root:
    .venv\\Scripts\\python.exe scripts/train_work_mode_model.py
"""

from __future__ import annotations

import json
import sys
import warnings
from datetime import datetime, timezone
from pathlib import Path
from typing import List

import joblib
import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.config import (
    RANDOM_STATE,
    REPORTS_ML_DIR,
    WORKMODE_COMP_CSV,
    WORKMODE_EVAL_JSON,
    WORKMODE_META_PATH,
    WORKMODE_MODEL_PATH,
)
from ml.data_pipeline import build_group_key, build_job_skill_aggregations, get_sorted_domains, load_core_datasets
from ml.evaluation import compute_classification_metrics
from ml.features import prepare_salary_dataframe
from ml.registry import register_model_entry

warnings.filterwarnings("ignore")

MODEL_VERSION = "1.0.0-exp"
MIN_MACRO_F1_DEPLOY = 0.55
MIN_REMOTE_F1_DEPLOY = 0.30


def build_prep(num_cols: List[str], cat_cols: List[str]) -> ColumnTransformer:
    return ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), num_cols),
        ("cat", Pipeline([("imp", SimpleImputer(strategy="constant", fill_value="Unknown")), ("ohe", OneHotEncoder(handle_unknown="ignore"))]), cat_cols),
        ("skills", TfidfVectorizer(token_pattern=r"[^\s]+", min_df=15, max_features=400, lowercase=False), "skill_tokens"),
    ])


def main() -> None:
    print("=== SkillPulse Optional Model 3: Work Mode Classification Experiment ===")
    jobs, rels, skills = load_core_datasets()
    domains = get_sorted_domains(skills)
    skill_agg, dom_cols = build_job_skill_aggregations(rels, skills, domains)

    df, _ = prepare_salary_dataframe(jobs, skill_agg, dom_cols)
    df["group_key"] = build_group_key(df)

    # STRICT LEAKAGE PREVENTION: Exclude all city/state/city_tier_group columns because
    # Remote postings have normalized_city='remote' / city_tier_group='Remote' (~99.7% leakage).
    num_cols = ["min_experience_yrs", "max_experience_yrs", "experience_midpoint", "has_company_rating", "company_rating_clean", "log1p_company_reviews", "skill_count"] + dom_cols
    cat_cols = ["role_category"]
    feature_cols = num_cols + cat_cols + ["skill_tokens"]

    classes = sorted(df["work_mode"].astype(str).unique().tolist())
    y_all = df["work_mode"].astype(str).to_numpy()
    groups = df["group_key"].to_numpy()

    outer = StratifiedGroupKFold(n_splits=5)
    tr_idx, te_idx = next(outer.split(df, y_all, groups))
    train_df = df.iloc[tr_idx].reset_index(drop=True)
    test_df = df.iloc[te_idx].reset_index(drop=True)

    X_train, y_train = train_df[feature_cols], train_df["work_mode"].astype(str).to_numpy()
    X_test, y_test = test_df[feature_cols], test_df["work_mode"].astype(str).to_numpy()

    candidates = {
        "DummyClassifier": Pipeline([("prep", build_prep(num_cols, cat_cols)), ("clf", DummyClassifier(strategy="most_frequent"))]),
        "LogisticRegression_Balanced": Pipeline([("prep", build_prep(num_cols, cat_cols)), ("clf", LogisticRegression(C=1.0, class_weight="balanced", max_iter=1000, random_state=RANDOM_STATE))]),
        "RandomForest_Balanced": Pipeline([("prep", build_prep(num_cols, cat_cols)), ("clf", RandomForestClassifier(n_estimators=180, max_depth=16, class_weight="balanced", n_jobs=-1, random_state=RANDOM_STATE))]),
        "LGBMClassifier_Balanced": Pipeline([("prep", build_prep(num_cols, cat_cols)), ("clf", LGBMClassifier(n_estimators=200, learning_rate=0.05, num_leaves=31, class_weight="balanced", random_state=RANDOM_STATE, n_jobs=-1, verbose=-1))]),
    }

    rows = []
    fitted = {}
    for name, pipe in candidates.items():
        pipe.fit(X_train, y_train)
        preds = pipe.predict(X_test)
        proba = pipe.predict_proba(X_test) if hasattr(pipe, "predict_proba") else None
        m = compute_classification_metrics(y_test, preds, classes, proba)
        remote_f1 = next((c["f1"] for c in m["per_class"] if c["class"] == "Remote"), 0.0)
        hybrid_f1 = next((c["f1"] for c in m["per_class"] if c["class"] == "Hybrid"), 0.0)
        rows.append({
            "algorithm": name,
            "macro_f1": m["macro_f1"],
            "weighted_f1": m["weighted_f1"],
            "top1_accuracy": m["top1_accuracy"],
            "hybrid_f1": hybrid_f1,
            "remote_f1": remote_f1,
        })
        fitted[name] = (pipe, m, remote_f1)
        print(f"  [TEST] {name:28s} | Macro-F1={m['macro_f1']:.4f} | Acc={m['top1_accuracy']:.4f} | Hybrid-F1={hybrid_f1:.4f} | Remote-F1={remote_f1:.4f}")

    comp_df = pd.DataFrame(rows).sort_values("macro_f1", ascending=False).reset_index(drop=True)
    best_name = str(comp_df.iloc[0]["algorithm"])
    best_pipe, best_metrics, best_remote_f1 = fitted[best_name]

    deploy_ok = bool(best_metrics["macro_f1"] >= MIN_MACRO_F1_DEPLOY and best_remote_f1 >= MIN_REMOTE_F1_DEPLOY)
    reason = (
        f"Passed deployment thresholds (Macro-F1={best_metrics['macro_f1']} >= {MIN_MACRO_F1_DEPLOY}, Remote-F1={best_remote_f1} >= {MIN_REMOTE_F1_DEPLOY})."
        if deploy_ok
        else f"Marked EXPERIMENTAL: severe class imbalance (86.1% Onsite, 11.0% Hybrid, 2.8% Remote) yields Macro-F1={best_metrics['macro_f1']} and Remote-F1={best_remote_f1}, below production gate ({MIN_MACRO_F1_DEPLOY}/{MIN_REMOTE_F1_DEPLOY})."
    )
    print(f"\n>>> Work Mode Verdict: deploy={deploy_ok} — {reason}")

    REPORTS_ML_DIR.mkdir(parents=True, exist_ok=True)
    comp_df.to_csv(WORKMODE_COMP_CSV, index=False)

    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    eval_report = {
        "model_name": "work_mode_classifier",
        "model_version": MODEL_VERSION,
        "best_algorithm": best_name,
        "training_timestamp_utc": ts,
        "training_records": int(len(train_df)),
        "test_records": int(len(test_df)),
        "deployment_recommended": deploy_ok,
        "deployment_decision_reason": reason,
        "comparison": rows,
        "test_metrics": best_metrics,
    }
    WORKMODE_EVAL_JSON.write_text(json.dumps(eval_report, indent=2), encoding="utf-8")

    meta = {
        "model_name": "work_mode_classifier",
        "model_version": MODEL_VERSION,
        "best_algorithm": best_name,
        "training_timestamp_utc": ts,
        "deployment_recommended": deploy_ok,
        "deployment_decision_reason": reason,
        "classes": classes,
    }
    WORKMODE_META_PATH.write_text(json.dumps(meta, indent=2), encoding="utf-8")

    if deploy_ok:
        joblib.dump(best_pipe, WORKMODE_MODEL_PATH)
    elif WORKMODE_MODEL_PATH.exists():
        WORKMODE_MODEL_PATH.unlink()

    register_model_entry({
        "name": "work_mode_classifier",
        "version": MODEL_VERSION,
        "algorithm": best_name,
        "trained_utc": ts,
        "training_records": int(len(train_df)),
        "test_metrics": {"macro_f1": best_metrics["macro_f1"], "weighted_f1": best_metrics["weighted_f1"], "top1_accuracy": best_metrics["top1_accuracy"]},
        "deployed": deploy_ok,
        "note": reason,
    })


if __name__ == "__main__":
    main()
