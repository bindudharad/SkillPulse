"""Forecasting readiness service — scientifically enforces minimum history."""

from __future__ import annotations

import pandas as pd
from backend.data_loader import DataStore

REQUIRED_OBSERVATIONS = 18


def get_forecast_status_payload() -> dict:
    store = DataStore.load_all()
    snaps = store["jobspiq_snapshots"]
    if snaps.empty:
        dates = []
    else:
        dates = sorted(pd.to_datetime(snaps["as_of"].unique()))
    n_obs = len(dates)
    available = n_obs >= REQUIRED_OBSERVATIONS
    return {
        "available": available,
        "reason": "Ready for SARIMAX" if available else "Insufficient consistent monthly observations",
        "observations_available": n_obs,
        "required_observations": REQUIRED_OBSERVATIONS,
        "available_snapshot_dates": [d.strftime("%Y-%m-%d") for d in dates],
        "message": (
            "Sufficient monthly snapshots available for forecasting."
            if available
            else "Collect additional monthly snapshots before forecasting."
        ),
    }
