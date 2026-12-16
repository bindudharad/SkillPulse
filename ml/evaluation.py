"""Standardized regression and classification evaluation metrics."""

from __future__ import annotations

from typing import Dict, List
import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    median_absolute_error,
    precision_score,
    r2_score,
    recall_score,
    root_mean_squared_error,
)


def compute_regression_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    y_t = np.asarray(y_true, dtype=float)
    y_p = np.asarray(y_pred, dtype=float)
    abs_err = np.abs(y_t - y_p)
    # Safe MAPE: exclude near-zero actuals (< 0.5 LPA) from denominator
    mask = y_t >= 0.5
    mape = float(np.mean(abs_err[mask] / y_t[mask]) * 100.0) if np.any(mask) else float("nan")
    within_20pct = float(np.mean((abs_err[mask] / y_t[mask]) <= 0.20) * 100.0) if np.any(mask) else float("nan")
    within_3lpa = float(np.mean(abs_err <= 3.0) * 100.0)

    return {
        "mae_lpa": round(float(mean_absolute_error(y_t, y_p)), 4),
        "rmse_lpa": round(float(root_mean_squared_error(y_t, y_p)), 4),
        "r2": round(float(r2_score(y_t, y_p)), 4),
        "mdae_lpa": round(float(median_absolute_error(y_t, y_p)), 4),
        "mape_pct": round(mape, 2),
        "within_20pct_rate": round(within_20pct, 2),
        "within_3lpa_rate": round(within_3lpa, 2),
        "n_samples": int(len(y_t)),
    }


def compute_subgroup_regression_metrics(
    df_test: pd.DataFrame,
    y_true: np.ndarray,
    y_pred: np.ndarray,
    group_col: str,
    min_samples: int = 10,
) -> List[Dict[str, object]]:
    rows = []
    sub = df_test[[group_col]].copy()
    sub["_y_true"] = y_true
    sub["_y_pred"] = y_pred
    for grp, gdf in sub.groupby(group_col):
        if len(gdf) < min_samples:
            continue
        m = compute_regression_metrics(gdf["_y_true"].to_numpy(), gdf["_y_pred"].to_numpy())
        rows.append({group_col: str(grp), **m})
    rows.sort(key=lambda r: r["n_samples"], reverse=True)
    return rows


def compute_classification_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    classes: List[str],
    y_proba: np.ndarray | None = None,
) -> Dict[str, object]:
    y_t = np.asarray(y_true)
    y_p = np.asarray(y_pred)

    macro_f1 = float(f1_score(y_t, y_p, average="macro", zero_division=0))
    weighted_f1 = float(f1_score(y_t, y_p, average="weighted", zero_division=0))
    top1 = float(accuracy_score(y_t, y_p))
    prec_macro = float(precision_score(y_t, y_p, average="macro", zero_division=0))
    rec_macro = float(recall_score(y_t, y_p, average="macro", zero_division=0))

    top3 = None
    if y_proba is not None and y_proba.shape[1] >= 3:
        class_arr = np.asarray(classes)
        top3_idx = np.argsort(y_proba, axis=1)[:, -3:]
        hits = [y_t[i] in class_arr[top3_idx[i]] for i in range(len(y_t))]
        top3 = round(float(np.mean(hits)), 4)

    per_class = []
    for cls in classes:
        mask_true = y_t == cls
        mask_pred = y_p == cls
        tp = int(np.sum(mask_true & mask_pred))
        fp = int(np.sum((~mask_true) & mask_pred))
        fn = int(np.sum(mask_true & (~mask_pred)))
        p = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        r = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * p * r / (p + r)) if (p + r) > 0 else 0.0
        per_class.append({
            "class": str(cls),
            "support": int(np.sum(mask_true)),
            "precision": round(p, 4),
            "recall": round(r, 4),
            "f1": round(f1, 4),
        })

    cm = confusion_matrix(y_t, y_p, labels=classes).tolist()
    return {
        "macro_f1": round(macro_f1, 4),
        "weighted_f1": round(weighted_f1, 4),
        "top1_accuracy": round(top1, 4),
        "top3_accuracy": top3,
        "macro_precision": round(prec_macro, 4),
        "macro_recall": round(rec_macro, 4),
        "n_samples": int(len(y_t)),
        "per_class": per_class,
        "confusion_matrix": cm,
        "classes": [str(c) for c in classes],
    }
