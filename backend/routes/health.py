"""Health check endpoint."""

from flask import Blueprint, jsonify
from backend.config import Config
from backend.data_loader import DataStore

health_bp = Blueprint("health", __name__)


@health_bp.route("/api/health", methods=["GET"])
def get_health():
    store = DataStore.load_all()
    datasets_loaded = {k: int(len(df)) for k, df in store.items()}
    ready = datasets_loaded.get("jobs", 0) > 0 and datasets_loaded.get("skills", 0) > 0
    return jsonify({
        "status": "ok" if ready else "degraded",
        "service": "SkillPulse API",
        "data_coverage_period": Config.DATA_COVERAGE_PERIOD,
        "privacy_mode": "pii_redacted_curated_only",
        "datasets_loaded": datasets_loaded,
    }), 200 if ready else 503
