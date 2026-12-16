"""
SkillPulse — Model 2: Skill-to-Role Multi-Class Classifier (role_category).

STRICT NON-LEAKAGE: normalized_title is NEVER used as an input feature.
Predicts suitable technology role categories strictly from ESCO canonical skills,
13 skill-domain shares, experience range, and work mode.

Compares 5 algorithms (DummyClassifier, LogisticRegression, Calibrated LinearSVC,
LGBMClassifier, XGBClassifier) using StratifiedGroupKFold grouped by (company_name, normalized_title).
Primary selection metric: Macro-F1. Also reports Weighted-F1, Top-1, Top-3, and per-class F1.

Run from project root:
    .venv\\Scripts\\python.exe scripts/train_role_classifier.py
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
from lightgbm import LGBMClassifier
from sklearn.calibration import CalibratedClassifierCV
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder, OneHotEncoder, StandardScaler
from sklearn.svm import LinearSVC
from sklearn.utils.class_weight import compute_sample_weight
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.config import (
    JOBS_CLEANED_PATH,
    JOB_SKILL_REL_PATH,
    RANDOM_STATE,
    REPORTS_ML_DIR,
    ROLE_COMP_CSV,
    ROLE_EVAL_JSON,
    ROLE_META_PATH,
    ROLE_MODEL_PATH,
    ROLE_PLOT_CM,
    sha256_file,
)
from ml.data_pipeline import (
    build_job_skill_aggregations,
    build_reference_maps,
    get_sorted_domains,
    load_core_datasets,
)
from ml.evaluation import compute_classification_metrics
from ml.features import prepare_role_dataframe
from ml.registry import register_model_entry

warnings.filterwarnings("ignore")

MODEL_VERSION = "1.0.0"


def build_role_preprocessor(num_cols: List[str], cat_cols: List[str]) -> ColumnTransformer:
    num_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    cat_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="constant", fill_value="Onsite")),
        ("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=True)),
    ])
    tfidf = TfidfVectorizer(
        token_pattern=r"[^\s]+",
        min_df=5,
        max_features=1200,
        lowercase=False,
        sublinear_tf=True,
    )
    return ColumnTransformer(
        transformers=[
            ("num", num_pipe, num_cols),
            ("cat", cat_pipe, cat_cols),
            ("skills", tfidf, "skill_tokens"),
        ],
        sparse_threshold=0.8,
    )


def save_confusion_matrix_plot(cm: List[List[int]], classes: List[str], best_name: str) -> None:
    REPORTS_ML_DIR.mkdir(parents=True, exist_ok=True)
    arr = np.asarray(cm, dtype=float)
    row_sums = np.maximum(arr.sum(axis=1, keepdims=True), 1.0)
    norm = arr / row_sums

    fig, ax = plt.subplots(figsize=(11, 9.5), facecolor="#0c0c0e")
    ax.set_facecolor("#17171a")
    im = ax.imshow(norm, interpolation="nearest", cmap="magma", vmin=0, vmax=1)
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.ax.tick_params(colors="#edebe6")
    cbar.set_label("Row-Normalized Recall", color="#edebe6")

    short_labels = [c[:22] for c in classes]
    ax.set_xticks(np.arange(len(classes)))
    ax.set_yticks(np.arange(len(classes)))
    ax.set_xticklabels(short_labels, rotation=45, ha="right", fontsize=8, color="#edebe6")
    ax.set_yticklabels(short_labels, fontsize=8, color="#edebe6")
    ax.set_xlabel("Predicted Role Category", color="#edebe6")
    ax.set_ylabel("True Role Category", color="#edebe6")
    ax.set_title(f"Skill-to-Role Confusion Matrix ({best_name}) — Row-Normalized Recall", color="#edebe6", fontweight="bold")
    fig.tight_layout()
    fig.savefig(ROLE_PLOT_CM, dpi=150)
    plt.close(fig)


def eval_cv_classifier(
    name: str,
    builder,
    X_train: pd.DataFrame,
    y_train: np.ndarray,
    groups_train: np.ndarray,
    classes: List[str],
    use_label_enc: bool = False,
) -> Dict[str, Any]:
    sgkf = StratifiedGroupKFold(n_splits=4)
    oof_preds = np.empty(len(y_train), dtype=object)
    oof_proba = np.zeros((len(y_train), len(classes)), dtype=float)
    le = LabelEncoder().fit(classes)

    for tr_idx, va_idx in sgkf.split(X_train, y_train, groups_train):
        mdl = builder()
        if use_label_enc:
            y_tr_enc = le.transform(y_train[tr_idx])
            sw = compute_sample_weight("balanced", y_tr_enc)
            mdl.fit(X_train.iloc[tr_idx], y_tr_enc, clf__sample_weight=sw)
            p_enc = mdl.predict(X_train.iloc[va_idx])
            oof_preds[va_idx] = le.inverse_transform(p_enc)
            if hasattr(mdl, "predict_proba"):
                oof_proba[va_idx] = mdl.predict_proba(X_train.iloc[va_idx])
        else:
            mdl.fit(X_train.iloc[tr_idx], y_train[tr_idx])
            oof_preds[va_idx] = mdl.predict(X_train.iloc[va_idx])
            if hasattr(mdl, "predict_proba"):
                prob = mdl.predict_proba(X_train.iloc[va_idx])
                mdl_classes = list(mdl.classes_)
                for j, c in enumerate(mdl_classes):
                    if c in classes:
                        oof_proba[va_idx, classes.index(c)] = prob[:, j]

    metrics = compute_classification_metrics(y_train, oof_preds, classes, oof_proba if np.any(oof_proba) else None)
    return {
        "algorithm": name,
        "macro_f1": metrics["macro_f1"],
        "weighted_f1": metrics["weighted_f1"],
        "top1_accuracy": metrics["top1_accuracy"],
        "top3_accuracy": metrics["top3_accuracy"],
        "macro_precision": metrics["macro_precision"],
        "macro_recall": metrics["macro_recall"],
    }


def main() -> None:
    print("=== SkillPulse Model 2: Skill-to-Role Classification Pipeline ===")
    jobs, rels, skills = load_core_datasets()
    domains = get_sorted_domains(skills)
    skill_agg, dom_cols = build_job_skill_aggregations(rels, skills, domains)
    ref_maps = build_reference_maps(jobs, skills)

    df = prepare_role_dataframe(jobs, skill_agg, dom_cols)
    df["group_key"] = (
        df["company_name"].fillna("unknown").astype(str).str.lower().str.strip()
        + "||"
        + df["normalized_title"].fillna("unknown").astype(str).str.lower().str.strip()
    )

    share_cols = [f"{c}_share" for c in dom_cols]
    num_cols = ["min_experience_yrs", "max_experience_yrs", "experience_midpoint", "skill_count"] + share_cols
    cat_cols = ["work_mode"]
    feature_cols = num_cols + cat_cols + ["skill_tokens"]

    # Explicit non-leakage assertion
    assert "normalized_title" not in feature_cols, "TARGET LEAKAGE: normalized_title must NEVER be a feature!"

    classes = sorted(df["role_category"].dropna().astype(str).unique().tolist())
    y_all = df["role_category"].astype(str).to_numpy()
    groups_all = df["group_key"].to_numpy()

    # Outer 80/20 StratifiedGroupKFold split (fold 0 = untouched 20% test set)
    outer = StratifiedGroupKFold(n_splits=5)
    tr_idx, te_idx = next(outer.split(df, y_all, groups_all))
    train_df = df.iloc[tr_idx].reset_index(drop=True)
    test_df = df.iloc[te_idx].reset_index(drop=True)

    overlap = set(train_df["group_key"]).intersection(set(test_df["group_key"]))
    assert len(overlap) == 0, f"Group leakage detected: {len(overlap)} overlapping groups!"

    X_train = train_df[feature_cols]
    y_train = train_df["role_category"].astype(str).to_numpy()
    groups_train = train_df["group_key"].to_numpy()

    X_test = test_df[feature_cols]
    y_test = test_df["role_category"].astype(str).to_numpy()

    print(f"Total jobs={len(df):,} | Train={len(train_df):,} | Test={len(test_df):,} | Classes={len(classes)} | Group overlap=0")

    builders = {
        "DummyClassifier": (
            lambda: Pipeline([("prep", build_role_preprocessor(num_cols, cat_cols)), ("clf", DummyClassifier(strategy="most_frequent"))]),
            False,
        ),
        "LogisticRegression_Balanced": (
            lambda: Pipeline([("prep", build_role_preprocessor(num_cols, cat_cols)), ("clf", LogisticRegression(C=2.0, class_weight="balanced", max_iter=1000, random_state=RANDOM_STATE))]),
            False,
        ),
        "Calibrated_LinearSVC": (
            lambda: Pipeline([("prep", build_role_preprocessor(num_cols, cat_cols)), ("clf", CalibratedClassifierCV(LinearSVC(C=0.5, class_weight="balanced", random_state=RANDOM_STATE), cv=3, method="sigmoid"))]),
            False,
        ),
        "LGBMClassifier_Balanced": (
            lambda: Pipeline([("prep", build_role_preprocessor(num_cols, cat_cols)), ("clf", LGBMClassifier(n_estimators=180, learning_rate=0.06, num_leaves=31, class_weight="balanced", colsample_bytree=0.8, random_state=RANDOM_STATE, n_jobs=-1, verbose=-1))]),
            False,
        ),
        "XGBClassifier_Balanced": (
            lambda: Pipeline([("prep", build_role_preprocessor(num_cols, cat_cols)), ("clf", XGBClassifier(n_estimators=180, learning_rate=0.08, max_depth=6, subsample=0.8, colsample_bytree=0.7, objective="multi:softprob", num_class=len(classes), random_state=RANDOM_STATE, n_jobs=-1, verbosity=0))]),
            True,
        ),
    }

    comp_rows = []
    for name, (builder, use_le) in builders.items():
        res = eval_cv_classifier(name, builder, X_train, y_train, groups_train, classes, use_label_enc=use_le)
        comp_rows.append(res)
        print(f"  [CV] {name:28s} | Macro-F1={res['macro_f1']:.4f} | Weighted-F1={res['weighted_f1']:.4f} | Top1={res['top1_accuracy']:.4f} | Top3={res['top3_accuracy']}")

    comp_df = pd.DataFrame(comp_rows).sort_values(["macro_f1", "weighted_f1"], ascending=False).reset_index(drop=True)
    champion_name = str(comp_df.iloc[0]["algorithm"])
    print(f"\n>>> Selected Champion: {champion_name} (CV Macro-F1={comp_df.iloc[0]['macro_f1']:.4f})")

    # Fit champion on full 80% train set & evaluate ONCE on untouched 20% test set
    champ_builder, use_le = builders[champion_name]
    champ_pipe = champ_builder()
    le = LabelEncoder().fit(classes)

    if use_le:
        y_tr_enc = le.transform(y_train)
        sw = compute_sample_weight("balanced", y_tr_enc)
        champ_pipe.fit(X_train, y_tr_enc, clf__sample_weight=sw)
        y_pred_test = le.inverse_transform(champ_pipe.predict(X_test))
        y_proba_test = champ_pipe.predict_proba(X_test)
        artifact_obj = {"pipeline": champ_pipe, "label_encoder": le, "classes": classes, "uses_label_encoder": True}
    else:
        champ_pipe.fit(X_train, y_train)
        y_pred_test = champ_pipe.predict(X_test)
        y_proba_test = None
        if hasattr(champ_pipe, "predict_proba"):
            prob = champ_pipe.predict_proba(X_test)
            y_proba_test = np.zeros((len(X_test), len(classes)), dtype=float)
            for j, c in enumerate(list(champ_pipe.classes_)):
                if c in classes:
                    y_proba_test[:, classes.index(c)] = prob[:, j]
        artifact_obj = {"pipeline": champ_pipe, "label_encoder": None, "classes": classes, "uses_label_encoder": False}

    test_metrics = compute_classification_metrics(y_test, y_pred_test, classes, y_proba_test)
    print(
        f"  [TEST] Macro-F1={test_metrics['macro_f1']:.4f} | Weighted-F1={test_metrics['weighted_f1']:.4f} | "
        f"Top1={test_metrics['top1_accuracy']:.4f} | Top3={test_metrics['top3_accuracy']}"
    )

    # Save artifacts
    ROLE_MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORTS_ML_DIR.mkdir(parents=True, exist_ok=True)

    joblib.dump(artifact_obj, ROLE_MODEL_PATH)
    comp_df.to_csv(ROLE_COMP_CSV, index=False)
    save_confusion_matrix_plot(test_metrics["confusion_matrix"], classes, champion_name)

    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    fingerprints = {
        "jobs_cleaned_sha256": sha256_file(JOBS_CLEANED_PATH),
        "job_skill_relationships_sha256": sha256_file(JOB_SKILL_REL_PATH),
    }
    probabilities_calibrated = "Calibrated" in champion_name or "LogisticRegression" in champion_name

    metadata = {
        "model_name": "role_classifier",
        "model_version": MODEL_VERSION,
        "best_algorithm": champion_name,
        "training_timestamp_utc": ts,
        "random_state": RANDOM_STATE,
        "target_column": "role_category",
        "num_classes": len(classes),
        "classes": classes,
        "probabilities_calibrated": probabilities_calibrated,
        "training_records": int(len(train_df)),
        "test_records": int(len(test_df)),
        "validation_strategy": "Outer 80/20 StratifiedGroupKFold + Inner 4-fold StratifiedGroupKFold grouped by (company_name, normalized_title); normalized_title strictly excluded from features",
        "feature_schema": {
            "numeric_columns": num_cols,
            "categorical_columns": cat_cols,
            "text_columns": ["skill_tokens"],
        },
        "domains": domains,
        "valid_work_modes": ref_maps["valid_work_modes"],
        "data_fingerprint": fingerprints,
        "leakage_safeguard": "normalized_title is excluded from feature_cols to prevent rule-based target leakage.",
    }
    ROLE_META_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    eval_report = {
        "model_name": "role_classifier",
        "model_version": MODEL_VERSION,
        "best_algorithm": champion_name,
        "training_timestamp_utc": ts,
        "data_summary": {
            "total_records": int(len(df)),
            "train_records": int(len(train_df)),
            "test_records": int(len(test_df)),
            "num_classes": len(classes),
            "group_overlap_count": 0,
        },
        "cv_comparison": comp_rows,
        "test_metrics": test_metrics,
    }
    ROLE_EVAL_JSON.write_text(json.dumps(eval_report, indent=2), encoding="utf-8")

    register_model_entry({
        "name": "role_classifier",
        "version": MODEL_VERSION,
        "algorithm": champion_name,
        "trained_utc": ts,
        "training_records": int(len(train_df)),
        "validation_method": metadata["validation_strategy"],
        "test_metrics": {
            "macro_f1": test_metrics["macro_f1"],
            "weighted_f1": test_metrics["weighted_f1"],
            "top1_accuracy": test_metrics["top1_accuracy"],
            "top3_accuracy": test_metrics["top3_accuracy"],
        },
        "artifact_path": "models/saved_models/role_classifier.joblib",
        "data_fingerprint": fingerprints,
        "deployed": True,
    })

    print(f"Saved model -> {ROLE_MODEL_PATH} ({ROLE_MODEL_PATH.stat().st_size:,} bytes)")
    print(f"Saved eval  -> {ROLE_EVAL_JSON}")


if __name__ == "__main__":
    main()
