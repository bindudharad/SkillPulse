"""Salary analytics endpoint: /api/salaries (by skill, role, city, experience + Jobspiq benchmark)."""

from flask import Blueprint, jsonify, request
from backend.data_loader import DataStore, safe_float, safe_int

salaries_bp = Blueprint("salaries", __name__)


@salaries_bp.route("/api/salaries", methods=["GET"])
def get_salaries():
    raw_limit = request.args.get("limit", "20")
    raw_min = request.args.get("min_disclosed", "25")
    try:
        limit = int(raw_limit)
        min_disclosed = int(raw_min)
        if limit < 1 or limit > 100 or min_disclosed < 1:
            return jsonify({"error": "Invalid 'limit' or 'min_disclosed' parameter."}), 400
    except ValueError:
        return jsonify({"error": "'limit' and 'min_disclosed' must be integers."}), 400

    store = DataStore.load_all()
    jobs = store["jobs"]
    sal = store["skill_salaries"]
    role_sal = store["role_salaries"]
    city_sal = store["city_salaries"]
    exp_sal = store["exp_salaries"]
    jobspiq_sal = store["jobspiq_sal_nov"]

    disclosed = jobs[jobs["salary_disclosed"] & jobs["salary_lpa"].notna()]
    filtered_skills = sal[sal["disclosed_jobs"] >= min_disclosed].sort_values("median_salary_lpa", ascending=False).head(limit)

    skill_items = [
        {
            "canonical_skill_id": r["canonical_skill_id"],
            "skill": r["canonical_skill_name"],
            "disclosed_jobs": safe_int(r["disclosed_jobs"]),
            "p25_salary_lpa": safe_float(r["p25_salary_lpa"]),
            "median_salary_lpa": safe_float(r["median_salary_lpa"]),
            "p75_salary_lpa": safe_float(r["p75_salary_lpa"]),
            "mean_salary_lpa": safe_float(r["mean_salary_lpa"]),
            "avg_min_experience": safe_float(r["avg_min_experience"]),
        }
        for r in filtered_skills.to_dict("records")
    ]

    by_role = [
        {
            "role_category": r["role_category"],
            "total_jobs": safe_int(r["total_jobs"]),
            "disclosed_jobs": safe_int(r["disclosed_jobs"]),
            "disclosure_rate_pct": safe_float(r["disclosure_rate_pct"]),
            "p25_salary_lpa": safe_float(r.get("p25_salary_lpa")),
            "median_salary_lpa": safe_float(r.get("median_salary_lpa")),
            "p75_salary_lpa": safe_float(r.get("p75_salary_lpa")),
        }
        for r in role_sal.head(15).to_dict("records")
    ] if not role_sal.empty else []

    by_city = [
        {
            "city": str(r["normalized_city"]).title(),
            "total_jobs": safe_int(r["total_jobs"]),
            "disclosed_jobs": safe_int(r["disclosed_jobs"]),
            "disclosure_rate_pct": safe_float(r["disclosure_rate_pct"]),
            "median_salary_lpa": safe_float(r.get("median_salary_lpa")),
        }
        for r in city_sal[city_sal["disclosed_jobs"] >= 20].head(15).to_dict("records")
    ] if not city_sal.empty else []

    exp_order = {
        "0-2 yrs (Fresher/Junior)": 0,
        "3-5 yrs (Mid)": 1,
        "6-8 yrs (Senior)": 2,
        "9-12 yrs (Lead)": 3,
        "13+ yrs (Principal/Arch)": 4,
    }
    by_exp = sorted(
        [
            {
                "experience_band": r["experience_band"],
                "total_jobs": safe_int(r["total_jobs"]),
                "disclosed_jobs": safe_int(r["disclosed_jobs"]),
                "disclosure_rate_pct": safe_float(r["disclosure_rate_pct"]),
                "p25_salary_lpa": safe_float(r.get("p25_salary_lpa")),
                "median_salary_lpa": safe_float(r.get("median_salary_lpa")),
                "p75_salary_lpa": safe_float(r.get("p75_salary_lpa")),
            }
            for r in exp_sal.to_dict("records")
        ],
        key=lambda x: exp_order.get(x["experience_band"], 99),
    ) if not exp_sal.empty else []

    benchmark_items = [
        {
            "group_type": r["group_type"],
            "group": r["group"],
            "stated_salaries": safe_int(r["stated_salaries"]),
            "lower_quartile_lpa": safe_float(r["lower_quartile_lpa"]),
            "median_lpa": safe_float(r["median_lpa"]),
            "upper_quartile_lpa": safe_float(r["upper_quartile_lpa"]),
            "as_of": r["as_of"],
        }
        for r in jobspiq_sal.to_dict("records")
    ]

    return jsonify({
        "disclosure_caveat": {
            "total_tech_jobs": int(len(jobs)),
            "disclosed_salary_jobs": int(len(disclosed)),
            "disclosure_rate_pct": round(len(disclosed) / max(len(jobs), 1) * 100, 2),
            "note": "Only postings with disclosed salaries (> 0 LPA) are included. Disclosed salaries represent a non-random subset and do not guarantee causal pay uplift.",
        },
        "top_paying_skills": skill_items,
        "by_role": by_role,
        "by_city": by_city,
        "by_experience": by_exp,
        "jobspiq_benchmark_2026_11_01": {
            "attribution": "Jobspiq (https://jobspiq.in/data), CC BY 4.0",
            "items": benchmark_items,
        },
    }), 200
