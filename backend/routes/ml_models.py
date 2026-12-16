"""Supervised ML & Registry REST API routes."""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from backend.services.model_registry_service import get_models_status_payload
from backend.services.role_ml_service import get_role_model_metrics, predict_role
from backend.services.salary_ml_service import get_salary_model_metrics, predict_salary

ml_models_bp = Blueprint("ml_models", __name__)


@ml_models_bp.route("/api/ml/models/status", methods=["GET"])
def api_models_status():
    return jsonify(get_models_status_payload()), 200


@ml_models_bp.route("/api/ml/salary-model/metrics", methods=["GET"])
def api_salary_metrics():
    payload = get_salary_model_metrics()
    status = 200 if payload.get("available") else 503
    return jsonify(payload), status


@ml_models_bp.route("/api/ml/predict-salary", methods=["POST"])
def api_predict_salary():
    body = request.get_json(silent=True)
    if body is None:
        return jsonify({"error": "Invalid or missing JSON request body."}), 400
    try:
        res = predict_salary(body)
        return jsonify(res), 200
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except FileNotFoundError as exc:
        return jsonify({"error": str(exc), "available": False}), 503
    except Exception:
        return jsonify({"error": "Failed to generate salary prediction."}), 500


@ml_models_bp.route("/api/ml/role-model/metrics", methods=["GET"])
def api_role_metrics():
    payload = get_role_model_metrics()
    status = 200 if payload.get("available") else 503
    return jsonify(payload), status


@ml_models_bp.route("/api/ml/predict-role", methods=["POST"])
def api_predict_role():
    body = request.get_json(silent=True)
    if body is None:
        return jsonify({"error": "Invalid or missing JSON request body."}), 400
    try:
        res = predict_role(body)
        return jsonify(res), 200
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except FileNotFoundError as exc:
        return jsonify({"error": str(exc), "available": False}), 503
    except Exception:
        return jsonify({"error": "Failed to generate role prediction."}), 500
