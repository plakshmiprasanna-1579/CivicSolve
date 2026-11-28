
from flask import Blueprint, jsonify, request
from middleware import token_required
from ai.ai_assistant import analyze_problem

ai_bp = Blueprint("ai", __name__)


@ai_bp.route("/api/ai/analyze", methods=["POST"])
@token_required
def analyze():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "error": "Please provide valid JSON data."
        }), 400

    description = data.get("description", "")

    if not isinstance(description, str) or len(description.strip()) < 10:
        return jsonify({
            "success": False,
            "error": "Please enter at least 10 characters."
        }), 400

    result = analyze_problem(description)

    if not result.get("success"):
        return jsonify(result), 503

    return jsonify(result), 200
