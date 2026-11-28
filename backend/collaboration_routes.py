
import sqlite3

from flask import Blueprint, request, jsonify, g

from database import get_db_connection
from middleware import token_required


collaboration_bp = Blueprint("collaboration", __name__)


# Check whether a problem exists
def problem_exists(connection, problem_id):
    problem = connection.execute(
        "SELECT problem_id FROM problems WHERE problem_id = ?",
        (problem_id,)
    ).fetchone()

    return problem is not None


# -------------------------------------------------
# 1. UPVOTE A PROBLEM
# POST /api/problems/<problem_id>/vote
# -------------------------------------------------

@collaboration_bp.route(
    "/api/problems/<int:problem_id>/vote",
    methods=["POST"]
)
@token_required
def upvote_problem(problem_id):
    connection = get_db_connection()

    try:
        if not problem_exists(connection, problem_id):
            return jsonify({
                "success": False,
                "error": "Problem report not found."
            }), 404

        connection.execute(
            """
            INSERT INTO votes (problem_id, user_id)
            VALUES (?, ?)
            """,
            (problem_id, g.current_user["user_id"])
        )

        connection.commit()

        vote_count = connection.execute(
            """
            SELECT COUNT(*) AS total_votes
            FROM votes
            WHERE problem_id = ?
            """,
            (problem_id,)
        ).fetchone()["total_votes"]

        return jsonify({
            "success": True,
            "message": "Your vote has been recorded.",
            "problem_id": problem_id,
            "total_votes": vote_count
        }), 201

    except sqlite3.IntegrityError:
        return jsonify({
            "success": False,
            "error": "You have already voted for this problem."
        }), 409

    finally:
        connection.close()


# -------------------------------------------------
# 2. ADD A COMMENT
# POST /api/problems/<problem_id>/comments
# -------------------------------------------------

@collaboration_bp.route(
    "/api/problems/<int:problem_id>/comments",
    methods=["POST"]
)
@token_required
def add_comment(problem_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "error": "Please provide valid JSON data."
        }), 400

    comment_text = data.get("comment_text")

    if not isinstance(comment_text, str) or not comment_text.strip():
        return jsonify({
            "success": False,
            "error": "Comment cannot be empty."
        }), 400

    comment_text = comment_text.strip()

    if len(comment_text) > 1000:
        return jsonify({
            "success": False,
            "error": "Comment must not exceed 1000 characters."
        }), 400

    connection = get_db_connection()

    try:
        if not problem_exists(connection, problem_id):
            return jsonify({
                "success": False,
                "error": "Problem report not found."
            }), 404

        cursor = connection.execute(
            """
            INSERT INTO comments
            (problem_id, user_id, comment_text)
            VALUES (?, ?, ?)
            """,
            (
                problem_id,
                g.current_user["user_id"],
                comment_text
            )
        )

        connection.commit()

        return jsonify({
            "success": True,
            "message": "Comment added successfully.",
            "comment": {
                "comment_id": cursor.lastrowid,
                "problem_id": problem_id,
                "user_id": g.current_user["user_id"],
                "name": g.current_user["name"],
                "comment_text": comment_text
            }
        }), 201

    finally:
        connection.close()


# -------------------------------------------------
# 3. VIEW COMMENTS
# GET /api/problems/<problem_id>/comments
# -------------------------------------------------

@collaboration_bp.route(
    "/api/problems/<int:problem_id>/comments",
    methods=["GET"]
)
def get_comments(problem_id):
    connection = get_db_connection()

    try:
        if not problem_exists(connection, problem_id):
            return jsonify({
                "success": False,
                "error": "Problem report not found."
            }), 404

        rows = connection.execute(
            """
            SELECT
                comments.comment_id,
                comments.problem_id,
                comments.comment_text,
                comments.created_at,
                users.user_id,
                users.name
            FROM comments
            JOIN users
                ON comments.user_id = users.user_id
            WHERE comments.problem_id = ?
            ORDER BY comments.created_at DESC
            """,
            (problem_id,)
        ).fetchall()

        return jsonify({
            "success": True,
            "total": len(rows),
            "comments": [dict(row) for row in rows]
        }), 200

    finally:
        connection.close()


# -------------------------------------------------
# 4. SUGGEST A SOLUTION
# POST /api/problems/<problem_id>/solutions
# -------------------------------------------------

@collaboration_bp.route(
    "/api/problems/<int:problem_id>/solutions",
    methods=["POST"]
)
@token_required
def add_solution(problem_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "error": "Please provide valid JSON data."
        }), 400

    solution_text = data.get("solution_text")

    if not isinstance(solution_text, str) or not solution_text.strip():
        return jsonify({
            "success": False,
            "error": "Solution cannot be empty."
        }), 400

    solution_text = solution_text.strip()

    if len(solution_text) > 2000:
        return jsonify({
            "success": False,
            "error": "Solution must not exceed 2000 characters."
        }), 400

    connection = get_db_connection()

    try:
        if not problem_exists(connection, problem_id):
            return jsonify({
                "success": False,
                "error": "Problem report not found."
            }), 404

        cursor = connection.execute(
            """
            INSERT INTO solutions
            (problem_id, user_id, solution_text)
            VALUES (?, ?, ?)
            """,
            (
                problem_id,
                g.current_user["user_id"],
                solution_text
            )
        )

        connection.commit()

        return jsonify({
            "success": True,
            "message": "Solution suggested successfully.",
            "solution": {
                "solution_id": cursor.lastrowid,
                "problem_id": problem_id,
                "user_id": g.current_user["user_id"],
                "name": g.current_user["name"],
                "solution_text": solution_text
            }
        }), 201

    finally:
        connection.close()


# -------------------------------------------------
# 5. VIEW SUGGESTED SOLUTIONS
# GET /api/problems/<problem_id>/solutions
# -------------------------------------------------

@collaboration_bp.route(
    "/api/problems/<int:problem_id>/solutions",
    methods=["GET"]
)
def get_solutions(problem_id):
    connection = get_db_connection()

    try:
        if not problem_exists(connection, problem_id):
            return jsonify({
                "success": False,
                "error": "Problem report not found."
            }), 404

        rows = connection.execute(
            """
            SELECT
                solutions.solution_id,
                solutions.problem_id,
                solutions.solution_text,
                solutions.created_at,
                users.user_id,
                users.name
            FROM solutions
            JOIN users
                ON solutions.user_id = users.user_id
            WHERE solutions.problem_id = ?
            ORDER BY solutions.created_at DESC
            """,
            (problem_id,)
        ).fetchall()

        return jsonify({
            "success": True,
            "total": len(rows),
            "solutions": [dict(row) for row in rows]
        }), 200

    finally:
        connection.close()
