"""Overview, Metadata, and Filters routes: /api/overview, /api/metadata, /api/filters."""

from flask import Blueprint, jsonify, request
from backend.config import Config
from backend.data_loader import DataStore, safe_float, safe_int
from backend.services.overview_service import get_filters_payload, get_metadata_payload

overview_bp = Blueprint("overview", __name__)


@overview_bp.route("/api/metadata", methods=["GET"])
def get_metadata():
    return jsonify(get_metadata_payload()), 200


@overview_bp.route("/api/filters", methods=["GET"])
def get_filters():
    return jsonify(get_filters_payload()), 200


@overview_bp.route("/api/overview", methods=["GET"])
def get_overview():
    store = DataStore.load_all()
    jobs = store["jobs"]
    skills = store["skills"]
    rels = store["relationships"]
    jobspiq_nov = store["jobspiq_nov"]

    if jobs.empty:
        return jsonify({"error": "Curated jobs dataset is unavailable."}), 503

    # Optional global filters
    city = (request.args.get("city") or "").strip().lower()
    state = (request.args.get("state") or "").strip().lower()
    role = (request.args.get("role") or "").strip().lower()
    work_mode = (request.args.get("work_mode") or "").strip().lower()

    sub_jobs = jobs
    if city:
        sub_jobs = sub_jobs[sub_jobs["normalized_city"].fillna("").str.lower() == city]
    if state:
        sub_jobs = sub_jobs[sub_jobs["state"].fillna("").str.lower() == state]
    if role:
        sub_jobs = sub_jobs[sub_jobs["role_category"].fillna("").str.lower() == role]
    if work_mode:
        sub_jobs = sub_jobs[sub_jobs["work_mode"].fillna("").str.lower() == work_mode]

    total_jobs = int(len(sub_jobs))
    disclosed_jobs = int(sub_jobs["salary_disclosed"].sum()) if total_jobs else 0
    matched_geo = int((sub_jobs["geocode_status"] == "matched").sum()) if total_jobs else 0
    fresher_jobs = int(sub_jobs["fresher_eligible"].sum()) if total_jobs else 0
    esco_rels = int((rels["normalization_source"] == "esco").sum()) if not rels.empty else 0

    # BUG-02 FIX: Compute top_skills using the filtered posting population when global filters are active
    has_filter = bool(city or state or role or work_mode)
    if has_filter:
        if total_jobs == 0 or rels.empty:
            top_skills = []
        else:
            filtered_ids = set(sub_jobs["job_id"])
            sub_rels = rels[rels["job_id"].isin(filtered_ids)]
            if sub_rels.empty:
                top_skills = []
            else:
                sg = (
                    sub_rels.groupby(["canonical_skill_id", "canonical_skill_name", "normalization_source"], as_index=False)
                    .agg(job_count=("job_id", "nunique"), median_salary_lpa=("salary_lpa", "median"))
                    .sort_values("job_count", ascending=False)
                    .head(10)
                )
                top_skills = [
                    {
                        "canonical_skill_id": r["canonical_skill_id"],
                        "skill": r["canonical_skill_name"],
                        "job_count": safe_int(r["job_count"]),
                        "demand_pct": round(safe_int(r["job_count"]) / total_jobs * 100, 2),
                        "median_salary_lpa": safe_float(r["median_salary_lpa"]),
                        "normalization_source": r["normalization_source"],
                    }
                    for r in sg.to_dict("records")
                ]
    else:
        top_skills = [
            {
                "canonical_skill_id": r["canonical_skill_id"],
                "skill": r["canonical_skill_name"],
                "domain": r.get("domain", "Other Technical"),
                "job_count": safe_int(r["job_count"]),
                "demand_pct": safe_float(r["demand_pct"]),
                "median_salary_lpa": safe_float(r["median_salary_lpa"]),
                "normalization_source": r["normalization_source"],
            }
            for r in skills.head(10).to_dict("records")
        ]

    domain_dist = []
    if "domain" in skills.columns:
        dg = skills.groupby("domain", as_index=False).agg(
            skill_count=("canonical_skill_id", "count"),
            total_mentions=("job_count", "sum"),
        ).sort_values("total_mentions", ascending=False)
        domain_dist = [
            {
                "domain": r["domain"],
                "skill_count": safe_int(r["skill_count"]),
                "total_mentions": safe_int(r["total_mentions"]),
            }
            for r in dg.to_dict("records")
        ]

    matched_df = sub_jobs[sub_jobs["geocode_status"] == "matched"]
    top_cities_list = []
    if not matched_df.empty:
        tc = (
            matched_df.groupby(["normalized_city", "state"], as_index=False)
            .agg(job_count=("job_id", "nunique"), median_salary_lpa=("salary_lpa", "median"))
            .sort_values("job_count", ascending=False)
            .head(8)
        )
        top_cities_list = [
            {
                "city": r["normalized_city"].title(),
                "state": r["state"],
                "job_count": safe_int(r["job_count"]),
                "share_pct": round(safe_int(r["job_count"]) / max(total_jobs, 1) * 100, 2),
                "median_salary_lpa": safe_float(r["median_salary_lpa"]),
            }
            for r in tc.to_dict("records")
        ]

    top_roles_list = []
    if total_jobs:
        tr = (
            sub_jobs.groupby("role_category", as_index=False)
            .agg(job_count=("job_id", "nunique"), median_salary_lpa=("salary_lpa", "median"))
            .sort_values("job_count", ascending=False)
            .head(8)
        )
        top_roles_list = [
            {
                "role_category": r["role_category"],
                "job_count": safe_int(r["job_count"]),
                "share_pct": round(safe_int(r["job_count"]) / max(total_jobs, 1) * 100, 2),
                "median_salary_lpa": safe_float(r["median_salary_lpa"]),
            }
            for r in tr.to_dict("records")
        ]

    exp_sal = store["exp_salaries"]
    exp_dist = [
        {
            "experience_band": r["experience_band"],
            "total_jobs": safe_int(r["total_jobs"]),
            "median_salary_lpa": safe_float(r.get("median_salary_lpa")),
        }
        for r in exp_sal.to_dict("records")
    ] if not exp_sal.empty else []

    return jsonify({
        "metadata": {
            "data_coverage_period": Config.DATA_COVERAGE_PERIOD,
            "primary_sample_size": total_jobs,
            "source_attribution": "Primary: Naukri.com India Tech 2025 (32,438 postings); Benchmark: Jobspiq (CC BY 4.0).",
            "forecast_status": "unavailable",
            "forecast_message": "Forecast unavailable – insufficient historical observations.",
        },
        "kpis": {
            "total_tech_jobs": total_jobs,
            "unique_canonical_skills": int(len(skills)),
            "unique_role_categories": int(sub_jobs["role_category"].nunique()) if total_jobs else 0,
            "unique_cities": int(matched_df["normalized_city"].nunique()) if not matched_df.empty else 0,
            "unique_skill_relationships": int(len(rels)),
            "esco_match_rate_pct": round(esco_rels / max(len(rels), 1) * 100, 2),
            "geocoded_match_rate_pct": round(matched_geo / max(total_jobs, 1) * 100, 2),
            "salary_disclosure_rate_pct": round(disclosed_jobs / max(total_jobs, 1) * 100, 2),
            "disclosed_salary_count": disclosed_jobs,
            "fresher_eligible_pct": round(fresher_jobs / max(total_jobs, 1) * 100, 2),
            "median_tech_salary_lpa": safe_float(sub_jobs["salary_lpa"].median()) if total_jobs else None,
            "jobspiq_benchmark_skills": int(len(jobspiq_nov)),
        },
        "top_skills": top_skills,
        "domain_distribution": domain_dist,
        "top_cities": top_cities_list,
        "top_roles": top_roles_list,
        "experience_distribution": exp_dist,
    }), 200
