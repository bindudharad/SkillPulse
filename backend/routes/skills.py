"""Skills endpoints: /api/skills/top, /api/skills/trends, /api/skills/emerging, /api/skills/profile."""

from flask import Blueprint, jsonify, request
from backend.config import Config
from backend.data_loader import DataStore, safe_float, safe_int

skills_bp = Blueprint("skills", __name__)


def _parse_int(param: str, default: int, min_v: int, max_v: int) -> tuple[int | None, str | None]:
    raw = request.args.get(param, str(default))
    try:
        val = int(raw)
        if val < min_v or val > max_v:
            return None, f"Query parameter '{param}' must be between {min_v} and {max_v}."
        return val, None
    except ValueError:
        return None, f"Query parameter '{param}' must be an integer."


@skills_bp.route("/api/skills/top", methods=["GET"])
def get_top_skills():
    limit, err = _parse_int("limit", 20, 1, 100)
    if err:
        return jsonify({"error": err}), 400

    city = (request.args.get("city") or "").strip().lower()
    role = (request.args.get("role") or "").strip().lower()
    domain = (request.args.get("domain") or "").strip().lower()
    source_filter = (request.args.get("source") or "").strip().lower()

    store = DataStore.load_all()
    if city:
        cs = store["city_skills"]
        sub = cs[cs["normalized_city"].str.lower() == city].sort_values("job_count", ascending=False).head(limit)
        denom = safe_int(sub["city_total_jobs"].iloc[0]) if not sub.empty else 0
        items = [
            {
                "canonical_skill_id": r["canonical_skill_id"],
                "skill": r["canonical_skill_name"],
                "job_count": safe_int(r["job_count"]),
                "demand_pct": safe_float(r["city_skill_demand_pct"]),
            }
            for r in sub.to_dict("records")
        ]
        return jsonify({"filter": {"city": city}, "denominator_jobs": denom, "items": items}), 200

    if role:
        rs = store["role_skills"]
        sub = rs[rs["role_category"].str.lower() == role].sort_values("job_count", ascending=False).head(limit)
        denom = safe_int(sub["role_total_jobs"].iloc[0]) if not sub.empty else 0
        items = [
            {
                "canonical_skill_id": r["canonical_skill_id"],
                "skill": r["canonical_skill_name"],
                "job_count": safe_int(r["job_count"]),
                "demand_pct": safe_float(r["role_skill_demand_pct"]),
            }
            for r in sub.to_dict("records")
        ]
        return jsonify({"filter": {"role": role}, "denominator_jobs": denom, "items": items}), 200

    df = store["skills"]
    if domain and "domain" in df.columns:
        df = df[df["domain"].fillna("").str.lower() == domain]
    if source_filter in ("esco", "normalized_text"):
        df = df[df["normalization_source"] == source_filter]
    sub = df.head(limit)
    total_jobs = int(len(store["jobs"]))
    items = [
        {
            "canonical_skill_id": r["canonical_skill_id"],
            "skill": r["canonical_skill_name"],
            "domain": r.get("domain", "Other Technical"),
            "normalization_source": r["normalization_source"],
            "job_count": safe_int(r["job_count"]),
            "demand_pct": safe_float(r["demand_pct"]),
            "median_salary_lpa": safe_float(r["median_salary_lpa"]),
            "avg_min_experience": safe_float(r["avg_min_experience"]),
        }
        for r in sub.to_dict("records")
    ]
    return jsonify({
        "filter": {"domain": domain or "all", "source": source_filter or "all"},
        "denominator_jobs": total_jobs,
        "data_coverage_period": Config.DATA_COVERAGE_PERIOD,
        "items": items,
    }), 200


@skills_bp.route("/api/skills/trends", methods=["GET"])
def get_skill_trends():
    limit, err = _parse_int("limit", 20, 1, 76)
    if err:
        return jsonify({"error": err}), 400

    store = DataStore.load_all()
    oct_df = store["jobspiq_oct"]
    nov_df = store["jobspiq_nov"]

    comparison = []
    if not oct_df.empty and not nov_df.empty:
        merged = nov_df.merge(
            oct_df[["skill", "share_of_tech_jobs_pct", "active_jobs", "rank"]],
            on="skill",
            how="left",
            suffixes=("_nov", "_oct"),
        ).sort_values("rank_nov").head(limit)
        for r in merged.to_dict("records"):
            oct_share = safe_float(r.get("share_of_tech_jobs_pct_oct"))
            nov_share = safe_float(r.get("share_of_tech_jobs_pct_nov"))
            delta = round(nov_share - oct_share, 2) if (oct_share is not None and nov_share is not None) else None
            rel_growth = round((delta / oct_share) * 100.0, 2) if (delta is not None and oct_share and oct_share > 0) else None
            comparison.append({
                "skill": r["skill"],
                "rank_2026_11_01": safe_int(r["rank_nov"]),
                "share_pct_2026_10_18": oct_share,
                "share_pct_2026_11_01": nov_share,
                "share_delta_pct_pts": delta,
                "relative_change_pct": rel_growth,
                "active_jobs_2026_11_01": safe_int(r["active_jobs_nov"]),
            })

    return jsonify({
        "forecast_availability": {
            "status": "unavailable",
            "message": "Forecast unavailable – insufficient historical observations.",
            "available_snapshots": ["2026-10-18", "2026-11-01"],
            "snapshot_gap_days": 14,
            "minimum_monthly_periods_required": 18,
            "methodology_note": (
                "Two-point snapshot comparison only (14 days apart, overlapping 30-day rolling windows). "
                "Not a continuous multi-month trend."
            ),
        },
        "benchmark_attribution": "Jobspiq (https://jobspiq.in/data), CC BY 4.0",
        "snapshot_comparison": comparison,
    }), 200


@skills_bp.route("/api/skills/emerging", methods=["GET"])
def get_emerging_skills():
    """Return top positive share-point movers across Jobspiq snapshots with explicit min-volume guard."""
    limit, err = _parse_int("limit", 15, 1, 50)
    if err:
        return jsonify({"error": err}), 400
    store = DataStore.load_all()
    oct_df = store["jobspiq_oct"]
    nov_df = store["jobspiq_nov"]
    items = []
    if not oct_df.empty and not nov_df.empty:
        m = nov_df.merge(
            oct_df[["skill", "share_of_tech_jobs_pct", "active_jobs"]],
            on="skill", how="inner", suffixes=("_nov", "_oct")
        )
        m = m[m["active_jobs_oct"] >= 500].copy()  # Minimum volume guard
        m["pct_pt_change"] = (m["share_of_tech_jobs_pct_nov"] - m["share_of_tech_jobs_pct_oct"]).round(2)
        m["rel_growth_pct"] = ((m["pct_pt_change"] / m["share_of_tech_jobs_pct_oct"]) * 100.0).round(2)
        m = m.sort_values("pct_pt_change", ascending=False).head(limit)
        items = [
            {
                "skill": r["skill"],
                "prev_share_pct": safe_float(r["share_of_tech_jobs_pct_oct"]),
                "curr_share_pct": safe_float(r["share_of_tech_jobs_pct_nov"]),
                "pct_pt_change": safe_float(r["pct_pt_change"]),
                "rel_growth_pct": safe_float(r["rel_growth_pct"]),
                "curr_active_jobs": safe_int(r["active_jobs_nov"]),
            }
            for r in m.to_dict("records")
        ]
    return jsonify({
        "caveat": "Indicative 14-day share delta across 2 overlapping 30-day Jobspiq snapshots (min 500 postings). Multi-month history required for confirmed emergence.",
        "attribution": "Jobspiq (https://jobspiq.in/data), CC BY 4.0",
        "items": items,
    }), 200


@skills_bp.route("/api/skills/profile", methods=["GET"])
def get_skill_profile():
    skill_query = (request.args.get("skill") or "").strip()
    if not skill_query:
        return jsonify({"error": "Query parameter 'skill' is required."}), 400

    store = DataStore.load_all()
    skills = store["skills"]
    q_low = skill_query.lower()

    exact = skills[skills["canonical_skill_name"].str.lower() == q_low]
    if exact.empty:
        partial = skills[skills["canonical_skill_name"].str.lower().str.contains(q_low, regex=False)]
        if partial.empty:
            return jsonify({"error": f"Skill '{skill_query}' not found."}), 404
        row = partial.iloc[0]
    else:
        row = exact.iloc[0]

    cid = row["canonical_skill_id"]
    sname = row["canonical_skill_name"]
    cs = store["city_skills"]
    rs = store["role_skills"]
    sal = store["skill_salaries"]
    feat = store["skill_features"]
    cooc = store["skill_cooc"]

    top_cities = [
        {
            "city": r["normalized_city"].title(),
            "state": r["state"],
            "job_count": safe_int(r["job_count"]),
            "city_skill_demand_pct": safe_float(r["city_skill_demand_pct"]),
        }
        for r in cs[cs["canonical_skill_id"] == cid].sort_values("job_count", ascending=False).head(10).to_dict("records")
    ]
    top_roles = [
        {
            "role_category": r["role_category"],
            "job_count": safe_int(r["job_count"]),
            "role_skill_demand_pct": safe_float(r["role_skill_demand_pct"]),
        }
        for r in rs[rs["canonical_skill_id"] == cid].sort_values("job_count", ascending=False).head(10).to_dict("records")
    ]

    associated_skills = []
    if not cooc.empty:
        sub_c = cooc[(cooc["skill_a"] == sname) | (cooc["skill_b"] == sname)].sort_values("cooccurrence_jobs", ascending=False).head(8)
        for r in sub_c.to_dict("records"):
            other = r["skill_b"] if r["skill_a"] == sname else r["skill_a"]
            associated_skills.append({
                "skill": other,
                "cooccurrence_jobs": safe_int(r["cooccurrence_jobs"]),
                "jaccard_similarity": safe_float(r["jaccard_similarity"]),
            })

    sal_row = sal[sal["canonical_skill_id"] == cid]
    salary_stats = None
    if not sal_row.empty:
        sr = sal_row.iloc[0]
        salary_stats = {
            "disclosed_jobs": safe_int(sr["disclosed_jobs"]),
            "p25_salary_lpa": safe_float(sr["p25_salary_lpa"]),
            "median_salary_lpa": safe_float(sr["median_salary_lpa"]),
            "p75_salary_lpa": safe_float(sr["p75_salary_lpa"]),
            "mean_salary_lpa": safe_float(sr["mean_salary_lpa"]),
        }

    feat_row = feat[feat["canonical_skill_id"] == cid]
    features = {}
    if not feat_row.empty:
        fr = feat_row.iloc[0]
        features = {
            "role_breadth": safe_int(fr["role_breadth"]),
            "city_breadth": safe_int(fr["city_breadth"]),
            "fresher_share_pct": safe_float(fr["fresher_share_pct"]),
            "remote_hybrid_share_pct": safe_float(fr["remote_hybrid_share_pct"]),
        }

    return jsonify({
        "canonical_skill_id": cid,
        "skill": sname,
        "domain": row.get("domain", "Other Technical"),
        "normalization_source": row["normalization_source"],
        "job_count": safe_int(row["job_count"]),
        "demand_pct": safe_float(row["demand_pct"]),
        "avg_min_experience": safe_float(row["avg_min_experience"]),
        "features": features,
        "salary_stats": salary_stats,
        "associated_skills": associated_skills,
        "top_cities": top_cities,
        "top_roles": top_roles,
    }), 200
