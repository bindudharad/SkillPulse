"""Clustering ML API routes: GET /api/ml/skill-clusters and GET /api/clusters."""

from flask import Blueprint, jsonify, request
from backend.services.clustering_service import get_clusters_payload

clustering_bp = Blueprint("clustering", __name__)


@clustering_bp.route("/api/ml/skill-clusters", methods=["GET"])
@clustering_bp.route("/api/clusters", methods=["GET"])
def get_clusters():
    raw_cid = request.args.get("cluster_id")
    cluster_id = None
    if raw_cid is not None and raw_cid.strip() != "":
        try:
            cluster_id = int(raw_cid)
        except ValueError:
            return jsonify({"error": "cluster_id must be an integer."}), 400
    domain = (request.args.get("domain") or "").strip()
    return jsonify(get_clusters_payload(cluster_id=cluster_id, domain=domain)), 200
