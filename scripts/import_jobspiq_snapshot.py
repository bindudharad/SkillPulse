"""
SkillPulse — Phase 9: Import Dated Jobspiq Snapshots into Monthly Demand Store.

Reads all YYYY-MM-DD/skills-demand-india.csv snapshots under
data/raw/historical_demand/jobspiq/ and writes a consolidated, provenance-tagged
longitudinal table to data/processed/monthly_skill_demand/jobspiq_snapshots.csv.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
JOBSPIQ_DIR = ROOT / "data/raw/historical_demand/jobspiq"
OUT_PATH = ROOT / "data/processed/monthly_skill_demand/jobspiq_snapshots.csv"


def import_snapshots() -> pd.DataFrame:
    frames = []
    collected_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for snap_dir in sorted(JOBSPIQ_DIR.iterdir()):
        if not snap_dir.is_dir():
            continue
        csv_path = snap_dir / "skills-demand-india.csv"
        if not csv_path.exists():
            continue
        df = pd.read_csv(csv_path)
        df["source"] = "jobspiq_public"
        df["methodology_version"] = "jobspiq_30d_rolling_v1"
        df["denominator_note"] = "All active deduplicated India tech postings seen in trailing 30 days"
        df["collected_at"] = collected_at
        frames.append(df)

    if not frames:
        return pd.DataFrame()

    combined = pd.concat(frames, ignore_index=True)
    combined = combined.drop_duplicates(subset=["source", "as_of", "skill"], keep="last")
    combined = combined.sort_values(["as_of", "rank"]).reset_index(drop=True)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    combined.to_csv(OUT_PATH, index=False)
    return combined


if __name__ == "__main__":
    out = import_snapshots()
    dates = sorted(out["as_of"].unique().tolist()) if not out.empty else []
    print(f"Imported {len(out)} Jobspiq snapshot rows across {len(dates)} snapshot dates: {dates}")
