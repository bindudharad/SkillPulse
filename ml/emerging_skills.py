"""Longitudinal emerging-skill labeling and trend-categorization infrastructure.

Strictly enforces real longitudinal history before generating forward-looking growth labels.
Never fabricates emerging-skill labels from a single cross-sectional snapshot.
"""

from __future__ import annotations

from typing import Any, Dict
import numpy as np
import pandas as pd


def build_skill_frequency_history(snapshots_df: pd.DataFrame) -> pd.DataFrame:
    """Pivot validated snapshots into a (date x skill) demand-share time-series matrix."""
    df = snapshots_df.copy()
    df["as_of"] = pd.to_datetime(df["as_of"]).dt.strftime("%Y-%m-%d")
    piv = df.pivot_table(index="as_of", columns="skill", values="share_of_tech_jobs_pct", aggfunc="mean")
    return piv.sort_index()


def generate_emerging_skill_labels(
    snapshots_df: pd.DataFrame,
    horizon_steps: int = 6,
    growth_threshold_pct: float = 25.0,
    min_base_share_pct: float = 0.25,
) -> Dict[str, Any]:
    """
    Generate forward-looking emerging-skill labels from genuine longitudinal snapshots.
    Requires at least (horizon_steps + 2) distinct dates so features at time t use ONLY <= t
    and labels are computed strictly from t -> t + horizon_steps.
    """
    history = build_skill_frequency_history(snapshots_df)
    n_dates = len(history)
    required_dates = horizon_steps + 2

    if n_dates < required_dates:
        return {
            "available": False,
            "status": "blocked_insufficient_history",
            "dates_available": n_dates,
            "dates_required": required_dates,
            "labels_df": pd.DataFrame(),
            "message": (
                f"Cannot generate genuine emerging-skill labels: {n_dates} snapshot dates available, "
                f"minimum {required_dates} required for a {horizon_steps}-step forward horizon."
            ),
        }

    rows = []
    dates = history.index.tolist()
    for t_idx in range(1, n_dates - horizon_steps):
        t_date = dates[t_idx]
        prev_date = dates[t_idx - 1]
        fut_date = dates[t_idx + horizon_steps]
        for skill in history.columns:
            val_prev = history.loc[prev_date, skill]
            val_t = history.loc[t_date, skill]
            val_fut = history.loc[fut_date, skill]
            if pd.isna(val_t) or pd.isna(val_fut) or val_t < min_base_share_pct:
                continue
            past_momentum = ((val_t - val_prev) / val_prev * 100.0) if (pd.notna(val_prev) and val_prev > 0) else 0.0
            fwd_growth_pct = (val_fut - val_t) / val_t * 100.0
            if fwd_growth_pct >= growth_threshold_pct:
                category = "Emerging"
                label = 1
            elif fwd_growth_pct <= -15.0:
                category = "Declining"
                label = 0
            else:
                category = "Stable"
                label = 0
            rows.append({
                "as_of": t_date,
                "horizon_date": fut_date,
                "skill": skill,
                "current_share_pct": round(float(val_t), 4),
                "past_1step_momentum_pct": round(float(past_momentum), 2),
                "forward_growth_pct": round(float(fwd_growth_pct), 2),
                "trend_category": category,
                "is_emerging": label,
            })

    labels_df = pd.DataFrame(rows)
    return {
        "available": True,
        "status": "ready",
        "dates_available": n_dates,
        "dates_required": required_dates,
        "label_count": int(len(labels_df)),
        "positive_emerging_count": int(labels_df["is_emerging"].sum()) if not labels_df.empty else 0,
        "labels_df": labels_df,
    }
