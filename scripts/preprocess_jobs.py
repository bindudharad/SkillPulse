"""
SkillPulse — Phase 2: Preprocessing Entry Point (preprocess_jobs.py).

Delegates cleanly to the idempotent preprocessing pipeline in
scripts/run_preprocessing_pipeline.py so both CLI entrypoints remain consistent.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.run_preprocessing_pipeline import run_pipeline

if __name__ == "__main__":
    stats = run_pipeline()
    print("preprocess_jobs.py complete:")
    for k, v in stats.items():
        print(f"  {k}: {v:,}")
