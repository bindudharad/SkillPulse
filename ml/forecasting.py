"""Longitudinal monthly snapshot ingestion, validation, and extensible SARIMAX forecasting module."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
import pandas as pd

from ml.config import JOBSPIQ_SNAPSHOTS_PATH, REQUIRED_FORECAST_OBSERVATIONS, SKILLS_NORMALIZED_PATH, sha256_file

REQUIRED_SNAPSHOT_COLS = ["as_of", "skill", "active_jobs", "share_of_tech_jobs_pct"]


def validate_snapshot_dataframe(df: pd.DataFrame) -> Dict[str, Any]:
    """Validate snapshot schema, ISO dates, duplicate (as_of, skill) rows, and non-negative counts."""
    errors: List[str] = []
    missing_cols = [c for c in REQUIRED_SNAPSHOT_COLS if c not in df.columns]
    if missing_cols:
        return {"valid": False, "errors": [f"Missing required columns: {missing_cols}"]}

    parsed_dates = pd.to_datetime(df["as_of"], errors="coerce")
    bad_dates = int(parsed_dates.isna().sum())
    if bad_dates > 0:
        errors.append(f"{bad_dates} rows have invalid 'as_of' dates.")

    neg_jobs = int((pd.to_numeric(df["active_jobs"], errors="coerce").fillna(-1) < 0).sum())
    if neg_jobs > 0:
        errors.append(f"{neg_jobs} rows have negative or non-numeric 'active_jobs'.")

    dups = int(df.duplicated(subset=["as_of", "skill"]).sum())
    if dups > 0:
        errors.append(f"{dups} duplicate (as_of, skill) rows detected.")

    n_dates = int(parsed_dates.dropna().dt.strftime("%Y-%m-%d").nunique())
    n_skills = int(df["skill"].dropna().astype(str).nunique())
    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "row_count": int(len(df)),
        "distinct_dates": n_dates,
        "distinct_skills": n_skills,
        "required_observations": REQUIRED_FORECAST_OBSERVATIONS,
        "observation_deficit": max(0, REQUIRED_FORECAST_OBSERVATIONS - n_dates),
        "ready_for_forecasting": n_dates >= REQUIRED_FORECAST_OBSERVATIONS and len(errors) == 0,
    }


def ingest_snapshot_file(
    incoming_csv: Path,
    target_csv: Path = JOBSPIQ_SNAPSHOTS_PATH,
    source_name: str = "Jobspiq Open Data",
    license_name: str = "CC BY 4.0",
) -> Dict[str, Any]:
    """Validate, normalize skill IDs, deduplicate, and append a genuine monthly snapshot."""
    incoming = pd.read_csv(incoming_csv)
    val = validate_snapshot_dataframe(incoming)
    if not val["valid"]:
        raise ValueError(f"Snapshot validation failed: {val['errors']}")

    incoming = incoming.copy()
    incoming["as_of"] = pd.to_datetime(incoming["as_of"]).dt.strftime("%Y-%m-%d")
    incoming["skill"] = incoming["skill"].astype(str).str.strip()
    incoming["source"] = incoming.get("source", source_name)
    incoming["attribution"] = incoming.get("attribution", f"{source_name} ({license_name})")
    incoming["collected_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # Normalize skill names to canonical_skill_id where available
    if SKILLS_NORMALIZED_PATH.exists():
        sk = pd.read_csv(SKILLS_NORMALIZED_PATH, usecols=["canonical_skill_id", "canonical_skill_name"])
        lookup = dict(zip(sk["canonical_skill_name"].astype(str).str.lower().str.strip(), sk["canonical_skill_id"]))
        incoming["canonical_skill_id"] = incoming["skill"].str.lower().map(lookup).fillna("UNMAPPED")

    if target_csv.exists():
        existing = pd.read_csv(target_csv)
        combined = pd.concat([existing, incoming], ignore_index=True)
        combined = combined.drop_duplicates(subset=["as_of", "skill"], keep="last").sort_values(["as_of", "active_jobs"], ascending=[True, False])
    else:
        combined = incoming

    target_csv.parent.mkdir(parents=True, exist_ok=True)
    combined.to_csv(target_csv, index=False)

    final_val = validate_snapshot_dataframe(combined)
    final_val["target_sha256"] = sha256_file(target_csv)
    return final_val


def compute_smape(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    denom = (np.abs(y_true) + np.abs(y_pred)) / 2.0
    mask = denom > 0
    if not np.any(mask):
        return 0.0
    return round(float(np.mean(np.abs(y_true[mask] - y_pred[mask]) / denom[mask]) * 100.0), 2)


def evaluate_forecast_series(series: pd.Series) -> Dict[str, Any]:
    """
    Strictly gated expanding-window forecasting evaluator.
    Refuses to train if len(series) < REQUIRED_FORECAST_OBSERVATIONS (18).
    """
    n_obs = int(series.dropna().shape[0])
    if n_obs < REQUIRED_FORECAST_OBSERVATIONS:
        return {
            "available": False,
            "status": "blocked_insufficient_history",
            "observations_available": n_obs,
            "required_observations": REQUIRED_FORECAST_OBSERVATIONS,
            "deficit": REQUIRED_FORECAST_OBSERVATIONS - n_obs,
            "message": f"Forecasting refused: {n_obs} observations available; minimum {REQUIRED_FORECAST_OBSERVATIONS} required.",
        }

    # Expanding-window comparison when >= 18 real monthly points exist
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    from statsmodels.tsa.statespace.sarimax import SARIMAX

    y = series.dropna().to_numpy(dtype=float)
    split = max(12, int(len(y) * 0.75))
    y_tr, y_te = y[:split], y[split:]
    h = len(y_te)

    # 1. Seasonal Naive baseline
    naive_pred = np.array([y_tr[-(12 - (i % 12))] if len(y_tr) >= 12 else y_tr[-1] for i in range(h)], dtype=float)
    # 2. Exponential Smoothing
    es_pred = ExponentialSmoothing(y_tr, trend="add", seasonal=None).fit(optimized=True).forecast(h)
    # 3. SARIMAX(1,1,0)
    sarimax_pred = SARIMAX(y_tr, order=(1, 1, 0), enforce_stationarity=False, enforce_invertibility=False).fit(disp=False).forecast(h)

    results = {}
    for name, pred in [("SeasonalNaive", naive_pred), ("ExponentialSmoothing", es_pred), ("SARIMAX", sarimax_pred)]:
        p = np.asarray(pred, dtype=float)
        results[name] = {
            "mae": round(float(np.mean(np.abs(y_te - p))), 4),
            "rmse": round(float(np.sqrt(np.mean((y_te - p) ** 2))), 4),
            "smape_pct": compute_smape(y_te, p),
        }

    return {"available": True, "status": "evaluated", "observations_available": n_obs, "horizon": h, "models": results}
