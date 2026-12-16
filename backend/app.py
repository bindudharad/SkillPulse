"""SkillPulse Flask Application Factory (17 REST endpoints)."""

from __future__ import annotations

from flask import Flask, jsonify, request

from backend.config import Config
from backend.routes.health import health_bp
from backend.routes.overview import overview_bp
from backend.routes.skills import skills_bp
from backend.routes.geography import geography_bp
from backend.routes.roles import roles_bp
from backend.routes.salaries import salaries_bp
from backend.routes.clustering import clustering_bp
from backend.routes.forecasting import forecasting_bp
from backend.routes.ml_models import ml_models_bp


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)

    try:
        from flask_cors import CORS  # type: ignore

        CORS(app, resources={r"/api/*": {"origins": Config.ALLOWED_ORIGINS}})
    except ImportError:
        @app.after_request
        def add_restricted_cors(response):
            origin = request.headers.get("Origin")
            if origin and origin in Config.ALLOWED_ORIGINS:
                response.headers["Access-Control-Allow-Origin"] = origin
                response.headers["Vary"] = "Origin"
                response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
                response.headers["Access-Control-Allow-Headers"] = "Content-Type"
            return response

    for bp in [health_bp, overview_bp, skills_bp, geography_bp, roles_bp, salaries_bp, clustering_bp, forecasting_bp, ml_models_bp]:
        app.register_blueprint(bp)

    @app.errorhandler(404)
    def not_found(_err):
        return jsonify({"error": "Endpoint not found."}), 404

    @app.errorhandler(500)
    def server_error(_err):
        return jsonify({"error": "Internal server error."}), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=Config.DEBUG)
