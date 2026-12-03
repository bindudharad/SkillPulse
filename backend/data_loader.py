"""Cached in-memory data loader for SkillPulse privacy-safe datasets & model metrics."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict
import pandas as pd

from backend.config import Config


def _read_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path, low_memory=False)


def _read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


class DataStore:
    """Singleton cached container so large CSVs are loaded once, never per HTTP request."""

    @staticmethod
    @lru_cache(maxsize=1)
    def load_all() -> Dict[str, Any]:
        return {
            "jobs": _read_csv(Config.JOBS_CLEANED_PATH),
            "skills": _read_csv(Config.SKILLS_NORMALIZED_PATH),
            "taxonomy": _read_csv(Config.SKILL_TAXONOMY_PATH),
            "relationships": _read_csv(Config.JOB_SKILL_REL_PATH),
            "skill_features": _read_csv(Config.SKILL_FEATURES_PATH),
            "skill_clusters": _read_csv(Config.SKILL_CLUSTERS_PATH),
            "skill_cooc": _read_csv(Config.SKILL_COOC_PATH),
            "city_skills": _read_csv(Config.CITY_SKILL_DEMAND_PATH),
            "state_skills": _read_csv(Config.STATE_SKILL_DEMAND_PATH),
            "role_skills": _read_csv(Config.ROLE_SKILL_DEMAND_PATH),
            "role_matrix": _read_csv(Config.ROLE_SKILL_MATRIX_PATH),
            "skill_salaries": _read_csv(Config.SKILL_SALARY_SUMMARY_PATH),
            "role_salaries": _read_csv(Config.ROLE_SALARY_SUMMARY_PATH),
            "city_salaries": _read_csv(Config.CITY_SALARY_SUMMARY_PATH),
            "exp_salaries": _read_csv(Config.EXP_SALARY_SUMMARY_PATH),
            "kmeans_metrics": _read_json(Config.KMEANS_METRICS_PATH),
            "jobspiq_snapshots": _read_csv(Config.JOBSPIQ_SNAPSHOTS_PATH),
            "jobspiq_oct": _read_csv(Config.JOBSPIQ_SKILLS_OCT),
            "jobspiq_nov": _read_csv(Config.JOBSPIQ_SKILLS_NOV),
            "jobspiq_sal_nov": _read_csv(Config.JOBSPIQ_SALARIES_NOV),
        }

    @staticmethod
    def clear_cache() -> None:
        DataStore.load_all.cache_clear()


def safe_float(val) -> float | None:
    if val is None or pd.isna(val):
        return None
    return round(float(val), 2)


def safe_int(val) -> int:
    if val is None or pd.isna(val):
        return 0
    return int(val)
