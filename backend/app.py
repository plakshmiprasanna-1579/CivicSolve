
import os

from flask import Flask, jsonify, request, g
from flask_cors import CORS
from dotenv import load_dotenv

from database import get_db_connection
from models import create_tables
from auth import register_user, login_user
from middleware import token_required

from problem_routes import problem_bp
from collaboration_routes import collaboration_bp
from admin_routes import admin_bp
from ai_routes import ai_bp


load_dotenv()


def create_app():

    app = Flask(__name__)

    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

    # Allowed frontend origins
    allowed_origins = [
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ]

    # Add deployed frontend URL from environment
    frontend_origin = os.getenv("FRONTEND_ORIGIN")

    if frontend_origin:
        frontend_origins = [
            origin.strip().rstrip("/")
            for origin in frontend_origin.split(",")
            if origin.strip()
        ]

        allowed_origins.extend(frontend_origins)

    CORS(
        app,
        origins=allowed_origins
    )

    # Create database tables
    create_tables()

    # Register API blueprints
    app.register_blueprint(problem_bp)
    app.register_blueprint(collaboration_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(ai_bp)

    @app.route("/", methods=["GET"])
    def home():
        return jsonify({
            "success": True,
            "message": "Welcome to CivicSolve API."
        })

    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({
            "success": True,
            "message": "CivicSolve backend is running."
        })

    @app.route("/api/register", methods=["POST"])
    def register():

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "error": "Please provide valid JSON data."
            }), 400

        try:
            user = register_user(
                data.get("name"),
                data.get("email"),
                data.get("password")
            )

            return jsonify({
                "success": True,
                "message": "Account created successfully.",
                "user": user
            }), 201

        except ValueError as error:
            return jsonify({
                "success": False,
                "error": str(error)
            }), 400

    @app.route("/api/login", methods=["POST"])
    def login():

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "error": "Please provide valid JSON data."
            }), 400

        try:
            result = login_user(
                data.get("email"),
                data.get("password")
            )

            return jsonify({
                "success": True,
                "message": "Login successful.",
                "access_token": result["access_token"],
                "token_type": "Bearer",
                "expires_in": 86400,
                "user": result["user"]
            }), 200

        except ValueError as error:
            return jsonify({
                "success": False,
                "error": str(error)
            }), 401

    @app.route("/api/me", methods=["GET"])
    @token_required
    def current_user():

        return jsonify({
            "success": True,
            "user": g.current_user
        }), 200

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "success": False,
            "error": "Endpoint not found."
        }), 404

    @app.errorhandler(413)
    def file_too_large(error):
        return jsonify({
            "success": False,
            "error": "Uploaded file is too large. Maximum size is 5 MB."
        }), 413

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({
            "success": False,
            "error": "An internal server error occurred."
        }), 500

    return app


# Create Flask app for Gunicorn / deployment
app = create_app()


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
