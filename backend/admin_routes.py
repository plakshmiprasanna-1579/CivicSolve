
import sqlite3
from flask import Blueprint, request, jsonify, g

from database import get_db_connection
from middleware import admin_required


admin_bp = Blueprint("admin", __name__)


# 1. Update Problem Status
@admin_bp.route(
    "/api/admin/problems/<int:problem_id>/status",
    methods=["PATCH"]
)
@admin_required
def update_problem_status(problem_id):

    data = request.get_json(silent=True) or {}

    new_status = data.get("status")
    note = data.get("note", "")

    allowed_statuses = ["Pending", "In Progress", "Resolved"]

    if new_status not in allowed_statuses:
        return jsonify({
            "success": False,
            "error": "Invalid status."
        }), 400

    if not isinstance(note, str) or len(note) > 500:
        return jsonify({
            "success": False,
            "error": "Note must be 500 characters or fewer."
        }), 400

    connection = get_db_connection()

    try:
        problem = connection.execute(
            """
            SELECT problem_id, status
            FROM problems
            WHERE problem_id = ?
            """,
            (problem_id,)
        ).fetchone()

        if problem is None:
            return jsonify({
                "success": False,
                "error": "Problem not found."
            }), 404

        old_status = problem["status"]

        if old_status == new_status:
            return jsonify({
                "success": False,
                "error": "Problem already has this status."
            }), 409

        connection.execute(
            """
            UPDATE problems
            SET status = ?, updated_at = CURRENT_TIMESTAMP
            WHERE problem_id = ?
            """,
            (new_status, problem_id)
        )

        connection.execute(
            """
            INSERT INTO status_history
            (problem_id, old_status, new_status, changed_by, note)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                problem_id,
                old_status,
                new_status,
                g.current_user["user_id"],
                note.strip()
            )
        )

        connection.commit()

        return jsonify({
            "success": True,
            "message": "Problem status updated successfully.",
            "problem_id": problem_id,
            "old_status": old_status,
            "new_status": new_status
        }), 200

    except sqlite3.Error:
        connection.rollback()

        return jsonify({
            "success": False,
            "error": "Database error occurred."
        }), 500

    finally:
        connection.close()


# 2. Get Problem Status History
@admin_bp.route(
    "/api/admin/problems/<int:problem_id>/history",
    methods=["GET"]
)
@admin_required
def get_problem_status_history(problem_id):

    connection = get_db_connection()

    try:
        problem = connection.execute(
            """
            SELECT problem_id
            FROM problems
            WHERE problem_id = ?
            """,
            (problem_id,)
        ).fetchone()

        if problem is None:
            return jsonify({
                "success": False,
                "error": "Problem not found."
            }), 404

        history = connection.execute(
            """
            SELECT
                sh.history_id,
                sh.problem_id,
                sh.old_status,
                sh.new_status,
                sh.note,
                sh.changed_at,
                u.name AS admin_name
            FROM status_history sh
            JOIN users u ON sh.changed_by = u.user_id
            WHERE sh.problem_id = ?
            ORDER BY sh.history_id DESC
            """,
            (problem_id,)
        ).fetchall()

        return jsonify({
            "success": True,
            "problem_id": problem_id,
            "total": len(history),
            "history": [dict(row) for row in history]
        }), 200

    except sqlite3.Error:
        return jsonify({
            "success": False,
            "error": "Database error occurred."
        }), 500

    finally:
        connection.close()


# 3. Get Platform Statistics
@admin_bp.route(
    "/api/admin/statistics",
    methods=["GET"]
)
@admin_required
def get_statistics():

    connection = get_db_connection()

    try:
        total_users = connection.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

        total_problems = connection.execute(
            "SELECT COUNT(*) FROM problems"
        ).fetchone()[0]

        total_votes = connection.execute(
            "SELECT COUNT(*) FROM votes"
        ).fetchone()[0]

        total_comments = connection.execute(
            "SELECT COUNT(*) FROM comments"
        ).fetchone()[0]

        total_solutions = connection.execute(
            "SELECT COUNT(*) FROM solutions"
        ).fetchone()[0]

        status_counts = connection.execute(
            """
            SELECT status, COUNT(*) AS total
            FROM problems
            GROUP BY status
            """
        ).fetchall()

        category_counts = connection.execute(
            """
            SELECT category, COUNT(*) AS total
            FROM problems
            GROUP BY category
            ORDER BY total DESC
            """
        ).fetchall()

        return jsonify({
            "success": True,
            "statistics": {
                "total_users": total_users,
                "total_problems": total_problems,
                "total_votes": total_votes,
                "total_comments": total_comments,
                "total_solutions": total_solutions,

                "problems_by_status": {
                    row["status"]: row["total"]
                    for row in status_counts
                },

                "problems_by_category": [
                    {
                        "category": row["category"],
                        "total": row["total"]
                    }
                    for row in category_counts
                ]
            }
        }), 200

    except sqlite3.Error:
        return jsonify({
            "success": False,
            "error": "Database error occurred."
        }), 500

    finally:
        connection.close()
