"""Geographic endpoints: /api/geography, /api/geography/overview, /api/geography/skills."""

from flask import Blueprint, jsonify, request
from backend.data_loader import DataStore, safe_float, safe_int

geography_bp = Blueprint("geography", __name__)


@geography_bp.route("/api/geography", methods=["GET"])
@geography_bp.route("/api/geography/overview", methods=["GET"])
def get_geography():
    raw_limit = request.args.get("limit", "25")
    try:
        limit = int(raw_limit)
        if limit < 1 or limit > 200:
            return jsonify({"error": "limit must be between 1 and 200."}), 400
    except ValueError:
        return jsonify({"error": "limit must be an integer."}), 400

    state_filter = (request.args.get("state") or "").strip().lower()
    store = DataStore.load_all()
    jobs = store["jobs"]
    matched = jobs[jobs["geocode_status"] == "matched"].copy()

    if state_filter:
        matched = matched[matched["state"].str.lower() == state_filter]

    total_matched = int(len(matched))
    if matched.empty:
        return jsonify({"total_matched_jobs": 0, "items": [], "states": []}), 200

    agg = (
        matched.groupby(["normalized_city", "state", "latitude", "longitude"], as_index=False)
        .agg(
            job_count=("job_id", "nunique"),
            disclosed_salary_count=("salary_disclosed", "sum"),
            median_salary_lpa=("salary_lpa", "median"),
            fresher_share_pct=("fresher_eligible", lambda s: round(float(s.mean()) * 100.0, 2)),
        )
        .sort_values("job_count", ascending=False)
        .head(limit)
    )

    state_agg = (
        matched.groupby("state", as_index=False)
        .agg(job_count=("job_id", "nunique"), median_salary_lpa=("salary_lpa", "median"))
        .sort_values("job_count", ascending=False)
        .head(15)
    )

    items = [
        {
            "city": r["normalized_city"].title(),
            "normalized_city": r["normalized_city"],
            "state": r["state"],
            "latitude": safe_float(r["latitude"]),
            "longitude": safe_float(r["longitude"]),
            "job_count": safe_int(r["job_count"]),
            "share_of_matched_pct": round(safe_int(r["job_count"]) / max(total_matched, 1) * 100, 2),
            "disclosed_salary_count": safe_int(r["disclosed_salary_count"]),
            "median_salary_lpa": safe_float(r["median_salary_lpa"]),
            "fresher_share_pct": safe_float(r["fresher_share_pct"]),
        }
        for r in agg.to_dict("records")
    ]
    states = [
        {
            "state": r["state"],
            "job_count": safe_int(r["job_count"]),
            "share_pct": round(safe_int(r["job_count"]) / max(total_matched, 1) * 100, 2),
            "median_salary_lpa": safe_float(r["median_salary_lpa"]),
        }
        for r in state_agg.to_dict("records")
    ]
    return jsonify({"total_matched_jobs": total_matched, "items": items, "states": states}), 200


@geography_bp.route("/api/geography/skills", methods=["GET"])
def get_geography_skills():
    city = (request.args.get("city") or "").strip().lower()
    state = (request.args.get("state") or "").strip().lower()
    raw_limit = request.args.get("limit", "15")
    try:
        limit = int(raw_limit)
        if limit < 1 or limit > 100:
            return jsonify({"error": "limit must be between 1 and 100."}), 400
    except ValueError:
        return jsonify({"error": "limit must be an integer."}), 400

    store = DataStore.load_all()
    if state and not city:
        ss = store["state_skills"]
        sub = ss[ss["state"].str.lower() == state].sort_values("job_count", ascending=False).head(limit)
        items = [
            {
                "state": r["state"],
                "canonical_skill_id": r["canonical_skill_id"],
                "skill": r["canonical_skill_name"],
                "job_count": safe_int(r["job_count"]),
                "state_total_jobs": safe_int(r["state_total_jobs"]),
                "state_skill_demand_pct": safe_float(r["state_skill_demand_pct"]),
            }
            for r in sub.to_dict("records")
        ]
        return jsonify({"state_filter": state, "items": items}), 200

    cs = store["city_skills"]
    if city:
        sub = cs[cs["normalized_city"].str.lower() == city].sort_values("job_count", ascending=False).head(limit)
    else:
        sub = cs.sort_values(["city_total_jobs", "job_count"], ascending=[False, False]).head(limit)

    items = [
        {
            "city": r["normalized_city"].title(),
            "state": r["state"],
            "canonical_skill_id": r["canonical_skill_id"],
            "skill": r["canonical_skill_name"],
            "job_count": safe_int(r["job_count"]),
            "city_total_jobs": safe_int(r["city_total_jobs"]),
            "city_skill_demand_pct": safe_float(r["city_skill_demand_pct"]),
        }
        for r in sub.to_dict("records")
    ]
    return jsonify({"city_filter": city or "all", "items": items}), 200
