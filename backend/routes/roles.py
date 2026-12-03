"""Role endpoints: /api/roles, /api/roles/skills, /api/roles/matrix."""

from flask import Blueprint, jsonify, request
from backend.data_loader import DataStore, safe_float, safe_int

roles_bp = Blueprint("roles", __name__)


@roles_bp.route("/api/roles", methods=["GET"])
def get_roles():
    store = DataStore.load_all()
    jobs = store["jobs"]
    if jobs.empty:
        return jsonify({"total_jobs": 0, "items": []}), 200

    total = int(len(jobs))
    agg = (
        jobs.groupby("role_category", as_index=False)
        .agg(
            job_count=("job_id", "nunique"),
            disclosed_salary_count=("salary_disclosed", "sum"),
            median_salary_lpa=("salary_lpa", "median"),
            avg_min_experience=("min_experience_yrs", "mean"),
            fresher_share_pct=("fresher_eligible", lambda s: round(float(s.mean()) * 100.0, 2)),
        )
        .sort_values("job_count", ascending=False)
    )
    items = [
        {
            "role_category": r["role_category"],
            "job_count": safe_int(r["job_count"]),
            "share_pct": round(safe_int(r["job_count"]) / max(total, 1) * 100, 2),
            "disclosed_salary_count": safe_int(r["disclosed_salary_count"]),
            "median_salary_lpa": safe_float(r["median_salary_lpa"]),
            "avg_min_experience": safe_float(r["avg_min_experience"]),
            "fresher_share_pct": safe_float(r["fresher_share_pct"]),
        }
        for r in agg.to_dict("records")
    ]
    return jsonify({"total_jobs": total, "items": items}), 200


@roles_bp.route("/api/roles/skills", methods=["GET"])
def get_role_skills():
    role = (request.args.get("role") or "").strip().lower()
    raw_limit = request.args.get("limit", "15")
    try:
        limit = int(raw_limit)
        if limit < 1 or limit > 100:
            return jsonify({"error": "limit must be between 1 and 100."}), 400
    except ValueError:
        return jsonify({"error": "limit must be an integer."}), 400

    store = DataStore.load_all()
    rs = store["role_skills"]
    if role:
        sub = rs[rs["role_category"].str.lower() == role].sort_values("job_count", ascending=False).head(limit)
    else:
        sub = rs.sort_values(["role_total_jobs", "job_count"], ascending=[False, False]).head(limit)

    items = [
        {
            "role_category": r["role_category"],
            "canonical_skill_id": r["canonical_skill_id"],
            "skill": r["canonical_skill_name"],
            "job_count": safe_int(r["job_count"]),
            "role_total_jobs": safe_int(r["role_total_jobs"]),
            "role_skill_demand_pct": safe_float(r["role_skill_demand_pct"]),
        }
        for r in sub.to_dict("records")
    ]
    return jsonify({"role_filter": role or "all", "items": items}), 200


@roles_bp.route("/api/roles/matrix", methods=["GET"])
def get_role_matrix():
    store = DataStore.load_all()
    rm = store["role_matrix"]
    items = [
        {
            "role": r["role"],
            "skill": r["skill"],
            "job_count": safe_int(r["job_count"]),
            "total_role_jobs": safe_int(r["total_role_jobs"]),
            "demand_percentage": safe_float(r["demand_percentage"]),
        }
        for r in rm.head(200).to_dict("records")
    ] if not rm.empty else []
    return jsonify({"items": items}), 200
