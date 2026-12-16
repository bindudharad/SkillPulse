"""Shared feature engineering for training and live Flask inference (exact schema parity)."""

from __future__ import annotations

from typing import Any, Dict, List, Tuple
import numpy as np
import pandas as pd

from ml.data_pipeline import _safe_domain_col


def prepare_salary_dataframe(
    jobs: pd.DataFrame,
    skill_agg: pd.DataFrame,
    dom_cols: List[str],
    top_cities: List[str] | None = None,
) -> Tuple[pd.DataFrame, List[str]]:
    """Build leakage-free feature DataFrame for salary prediction."""
    df = jobs.merge(skill_agg, on="job_id", how="left").copy()
    df["skill_tokens"] = df["skill_tokens"].fillna("")
    df["skill_count"] = df["skill_count"].fillna(0).astype(float)

    # Experience features
    df["min_experience_yrs"] = pd.to_numeric(df["min_experience_yrs"], errors="coerce").fillna(0.0)
    df["max_experience_yrs"] = pd.to_numeric(df["max_experience_yrs"], errors="coerce").fillna(df["min_experience_yrs"])
    df["experience_midpoint"] = (df["min_experience_yrs"] + df["max_experience_yrs"]) / 2.0
    df["experience_span"] = (df["max_experience_yrs"] - df["min_experience_yrs"]).clip(lower=0.0)
    df["fresher_experience_indicator"] = (df["min_experience_yrs"] <= 1.0).astype(float)

    # Company context: convert hidden sentinel 0.0 -> NaN + explicit availability indicator
    raw_rating = pd.to_numeric(df["company_rating"], errors="coerce").fillna(0.0)
    raw_reviews = pd.to_numeric(df["company_reviews_count"], errors="coerce").fillna(0.0)
    df["has_company_rating"] = (raw_rating > 0.0).astype(float)
    df["company_rating_clean"] = np.where(raw_rating > 0.0, raw_rating, np.nan)
    df["log1p_company_reviews"] = np.where(raw_reviews > 0.0, np.log1p(raw_reviews), np.nan)

    # Geography bucketing (top 25 cities + Other)
    city_series = df["normalized_city"].fillna("other").astype(str).str.lower().str.strip()
    if top_cities is None:
        top_cities = city_series.value_counts().head(25).index.tolist()
    df["city_bucket"] = np.where(city_series.isin(top_cities), city_series, "other")
    df["state_clean"] = df["state"].fillna("Unknown").astype(str)
    df["city_tier_clean"] = df["city_tier_group"].fillna("Other").astype(str)
    df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")

    df["role_category"] = df["role_category"].fillna("Other Tech").astype(str)
    df["work_mode"] = df["work_mode"].fillna("Onsite").astype(str)

    for c in dom_cols:
        df[c] = df[c].fillna(0.0).astype(float)

    return df, top_cities


def prepare_role_dataframe(
    jobs: pd.DataFrame,
    skill_agg: pd.DataFrame,
    dom_cols: List[str],
) -> pd.DataFrame:
    """Build strictly NON-LEAKY feature DataFrame for role classification (NO normalized_title!)."""
    df = jobs.merge(skill_agg, on="job_id", how="left").copy()
    df["skill_tokens"] = df["skill_tokens"].fillna("")
    df["skill_count"] = df["skill_count"].fillna(0).astype(float)
    df["min_experience_yrs"] = pd.to_numeric(df["min_experience_yrs"], errors="coerce").fillna(0.0)
    df["max_experience_yrs"] = pd.to_numeric(df["max_experience_yrs"], errors="coerce").fillna(df["min_experience_yrs"])
    df["experience_midpoint"] = (df["min_experience_yrs"] + df["max_experience_yrs"]) / 2.0
    df["work_mode"] = df["work_mode"].fillna("Onsite").astype(str)

    share_cols = [f"{c}_share" for c in dom_cols]
    for sc in share_cols:
        df[sc] = df[sc].fillna(0.0).astype(float)

    return df


def resolve_user_skills(
    raw_skills: List[str],
    skill_name_to_id: Dict[str, str],
    skill_id_to_domain: Dict[str, str],
    domains: List[str],
) -> Tuple[str, int, Dict[str, float], Dict[str, float], List[str], List[str]]:
    """Map user-provided skill names or canonical IDs to exact training-time tokens & domain counts/shares."""
    matched_ids: List[str] = []
    unmatched: List[str] = []
    for s in raw_skills:
        s_clean = str(s).strip()
        if not s_clean:
            continue
        if s_clean in skill_id_to_domain:
            matched_ids.append(s_clean)
        elif s_clean.lower() in skill_name_to_id:
            matched_ids.append(skill_name_to_id[s_clean.lower()])
        else:
            unmatched.append(s_clean)

    uniq_ids = sorted(set(matched_ids))
    skill_count = len(uniq_ids)
    tokens = " ".join(uniq_ids)

    dom_counts = {_safe_domain_col(d): 0.0 for d in domains}
    for cid in uniq_ids:
        dom = skill_id_to_domain.get(cid, "Other Technical")
        col = _safe_domain_col(dom)
        if col in dom_counts:
            dom_counts[col] += 1.0

    denom = max(skill_count, 1)
    dom_shares = {f"{k}_share": round(v / denom, 4) for k, v in dom_counts.items()}
    return tokens, skill_count, dom_counts, dom_shares, uniq_ids, unmatched


def build_single_salary_inference_row(
    payload: Dict[str, Any],
    meta: Dict[str, Any],
    ref_maps: Dict[str, Any],
) -> Tuple[pd.DataFrame, List[str], List[str]]:
    """Construct a single-row DataFrame matching the exact salary_predictor.joblib input schema."""
    min_exp = float(payload["min_experience_yrs"])
    max_exp = float(payload["max_experience_yrs"])
    role = str(payload["role_category"]).strip()
    work_mode = str(payload.get("work_mode", "Onsite")).strip()
    city_raw = str(payload.get("city", "other")).strip().lower()

    top_cities = set(meta.get("top_cities", []))
    city_bucket = city_raw if city_raw in top_cities else "other"
    city_info = ref_maps["city_map"].get(city_raw, {})

    raw_rating = payload.get("company_rating")
    raw_reviews = payload.get("company_reviews_count")
    has_rating = 1.0 if (raw_rating is not None and float(raw_rating) > 0) else 0.0
    rating_clean = float(raw_rating) if has_rating > 0 else np.nan
    reviews_clean = float(np.log1p(float(raw_reviews))) if (raw_reviews is not None and float(raw_reviews) > 0) else np.nan

    domains = meta["domains"]
    tokens, skill_count, dom_counts, _, matched_ids, unmatched = resolve_user_skills(
        payload["skills"],
        ref_maps["skill_name_to_id"],
        ref_maps["skill_id_to_domain"],
        domains,
    )

    row: Dict[str, Any] = {
        "min_experience_yrs": min_exp,
        "max_experience_yrs": max_exp,
        "experience_midpoint": (min_exp + max_exp) / 2.0,
        "experience_span": max(0.0, max_exp - min_exp),
        "fresher_experience_indicator": 1.0 if min_exp <= 1.0 else 0.0,
        "has_company_rating": has_rating,
        "company_rating_clean": rating_clean,
        "log1p_company_reviews": reviews_clean,
        "role_category": role,
        "work_mode": work_mode,
        "city_bucket": city_bucket,
        "state_clean": city_info.get("state", "Unknown"),
        "city_tier_clean": city_info.get("city_tier_group", "Other"),
        "latitude": city_info.get("latitude", np.nan),
        "longitude": city_info.get("longitude", np.nan),
        "skill_count": float(skill_count),
        "skill_tokens": tokens,
    }
    row.update(dom_counts)
    return pd.DataFrame([row]), matched_ids, unmatched


def build_single_role_inference_row(
    payload: Dict[str, Any],
    meta: Dict[str, Any],
    ref_maps: Dict[str, Any],
) -> Tuple[pd.DataFrame, List[str], List[str]]:
    """Construct a single-row DataFrame matching the exact role_classifier.joblib input schema."""
    min_exp = float(payload.get("min_experience_yrs", 2.0))
    max_exp = float(payload.get("max_experience_yrs", max(min_exp, min_exp + 2.0)))
    work_mode = str(payload.get("work_mode", "Onsite")).strip()

    domains = meta["domains"]
    tokens, skill_count, _, dom_shares, matched_ids, unmatched = resolve_user_skills(
        payload["skills"],
        ref_maps["skill_name_to_id"],
        ref_maps["skill_id_to_domain"],
        domains,
    )

    row: Dict[str, Any] = {
        "min_experience_yrs": min_exp,
        "max_experience_yrs": max_exp,
        "experience_midpoint": (min_exp + max_exp) / 2.0,
        "work_mode": work_mode,
        "skill_count": float(skill_count),
        "skill_tokens": tokens,
    }
    row.update(dom_shares)
    return pd.DataFrame([row]), matched_ids, unmatched
