"""Forecasting API routes: GET /api/forecast/status and GET /api/forecast."""

from flask import Blueprint, jsonify
from backend.services.forecast_service import get_forecast_status_payload

forecasting_bp = Blueprint("forecasting", __name__)


@forecasting_bp.route("/api/forecast/status", methods=["GET"])
def get_forecast_status():
    return jsonify(get_forecast_status_payload()), 200


@forecasting_bp.route("/api/forecast", methods=["GET"])
def get_forecast():
    status = get_forecast_status_payload()
    if not status["available"]:
        return jsonify({
            **status,
            "forecasts": [],
            "note": "Forecast unavailable – insufficient historical observations.",
        }), 200
    return jsonify({**status, "forecasts": []}), 200
