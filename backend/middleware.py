
from functools import wraps

from flask import request, jsonify, g

from auth import decode_access_token
from database import get_db_connection


def token_required(function):
    @wraps(function)
    def decorated_function(*args, **kwargs):

        authorization = request.headers.get("Authorization")

        if not authorization or not authorization.startswith("Bearer "):
            return jsonify({
                "success": False,
                "error": "Authentication token is required."
            }), 401

        token = authorization.split(" ", 1)[1].strip()

        try:
            payload = decode_access_token(token)
            user_id = int(payload["sub"])

            connection = get_db_connection()

            try:
                user = connection.execute(
                    """
                    SELECT user_id, name, email, role
                    FROM users
                    WHERE user_id = ?
                    """,
                    (user_id,)
                ).fetchone()
            finally:
                connection.close()

            if user is None:
                return jsonify({
                    "success": False,
                    "error": "User account not found."
                }), 401

            g.current_user = dict(user)

        except (ValueError, KeyError, TypeError):
            return jsonify({
                "success": False,
                "error": "Invalid or expired authentication token."
            }), 401

        return function(*args, **kwargs)

    return decorated_function


def admin_required(function):
    @wraps(function)
    @token_required
    def decorated_function(*args, **kwargs):

        if g.current_user["role"] != "admin":
            return jsonify({
                "success": False,
                "error": "Admin access is required."
            }), 403

        return function(*args, **kwargs)

    return decorated_function
