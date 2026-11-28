
import os
import uuid
import sqlite3

from flask import (
    Blueprint,
    request,
    jsonify,
    g,
    send_from_directory
)
from werkzeug.utils import secure_filename

from database import get_db_connection
from middleware import token_required


problem_bp = Blueprint("problems", __name__)


# -------------------------------------------------
# FILE UPLOAD CONFIGURATION
# -------------------------------------------------

UPLOAD_FOLDER = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "uploads"
)

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

ALLOWED_MIME_TYPES = {
    "image/png",
    "image/jpeg",
    "image/webp"
}


def allowed_file(file):

    if not file or not file.filename:
        return False

    filename = secure_filename(file.filename)

    if "." not in filename:
        return False

    extension = filename.rsplit(".", 1)[1].lower()

    return (
        extension in ALLOWED_EXTENSIONS
        and file.mimetype in ALLOWED_MIME_TYPES
    )


def get_image_url(image_filename):

    if not image_filename:
        return None

    return (
        request.host_url.rstrip("/")
        + "/uploads/"
        + image_filename
    )


# -------------------------------------------------
# 1. SERVE UPLOADED IMAGES
# GET /uploads/<filename>
# -------------------------------------------------

@problem_bp.route("/uploads/<path:filename>", methods=["GET"])
def serve_uploaded_image(filename):

    return send_from_directory(
        UPLOAD_FOLDER,
        filename
    )


# -------------------------------------------------
# 2. CREATE A NEW PROBLEM REPORT
# POST /api/problems
# -------------------------------------------------

@problem_bp.route("/api/problems", methods=["POST"])
@token_required
def create_problem():

    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    category = request.form.get("category", "").strip()
    location = request.form.get("location", "").strip()

    if not title or not description or not category or not location:
        return jsonify({
            "success": False,
            "error": "Title, description, category and location are required."
        }), 400

    if len(title) > 150:
        return jsonify({
            "success": False,
            "error": "Title must not exceed 150 characters."
        }), 400

    if len(description) > 3000:
        return jsonify({
            "success": False,
            "error": "Description must not exceed 3000 characters."
        }), 400

    if len(category) > 80 or len(location) > 200:
        return jsonify({
            "success": False,
            "error": "Category or location is too long."
        }), 400

    image = request.files.get("image")
    image_filename = None

    if image and image.filename:

        if not allowed_file(image):
            return jsonify({
                "success": False,
                "error": "Only PNG, JPG, JPEG and WEBP images are allowed."
            }), 400

        extension = secure_filename(
            image.filename
        ).rsplit(".", 1)[1].lower()

        image_filename = f"{uuid.uuid4().hex}.{extension}"

        image_path = os.path.join(
            UPLOAD_FOLDER,
            image_filename
        )

        image.save(image_path)

    connection = get_db_connection()

    try:

        cursor = connection.execute(
            """
            INSERT INTO problems
            (user_id, title, description, category, location, image_path)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                g.current_user["user_id"],
                title,
                description,
                category,
                location,
                image_filename
            )
        )

        problem_id = cursor.lastrowid

        connection.commit()

        return jsonify({
            "success": True,
            "message": "Problem reported successfully.",
            "problem": {
                "problem_id": problem_id,
                "title": title,
                "description": description,
                "category": category,
                "location": location,
                "image_path": image_filename,
                "image_url": get_image_url(image_filename),
                "status": "Pending",
                "user_id": g.current_user["user_id"],
                "reported_by": g.current_user["name"]
            }
        }), 201

    except sqlite3.Error:

        connection.rollback()

        if image_filename:
            saved_image = os.path.join(
                UPLOAD_FOLDER,
                image_filename
            )

            if os.path.exists(saved_image):
                os.remove(saved_image)

        return jsonify({
            "success": False,
            "error": "Unable to save the problem report."
        }), 500

    finally:
        connection.close()


# -------------------------------------------------
# 3. VIEW ALL PROBLEM REPORTS
# GET /api/problems
# -------------------------------------------------

@problem_bp.route("/api/problems", methods=["GET"])
def get_all_problems():

    connection = get_db_connection()

    try:

        rows = connection.execute(
            """
            SELECT
                problems.problem_id,
                problems.title,
                problems.description,
                problems.category,
                problems.location,
                problems.image_path,
                problems.status,
                problems.created_at,
                problems.updated_at,
                users.user_id,
                users.name AS reported_by,
                COUNT(votes.vote_id) AS votes
            FROM problems
            JOIN users
                ON problems.user_id = users.user_id
            LEFT JOIN votes
                ON problems.problem_id = votes.problem_id
            GROUP BY problems.problem_id
            ORDER BY problems.created_at DESC
            """
        ).fetchall()

        problems = []

        for row in rows:

            problem = dict(row)

            problem["image_url"] = get_image_url(
                problem["image_path"]
            )

            problems.append(problem)

        return jsonify({
            "success": True,
            "total": len(problems),
            "problems": problems
        }), 200

    finally:
        connection.close()


# -------------------------------------------------
# 4. VIEW ONE PROBLEM REPORT
# GET /api/problems/<problem_id>
# -------------------------------------------------

@problem_bp.route(
    "/api/problems/<int:problem_id>",
    methods=["GET"]
)
def get_problem(problem_id):

    connection = get_db_connection()

    try:

        row = connection.execute(
            """
            SELECT
                problems.problem_id,
                problems.title,
                problems.description,
                problems.category,
                problems.location,
                problems.image_path,
                problems.status,
                problems.created_at,
                problems.updated_at,
                users.user_id,
                users.name AS reported_by
            FROM problems
            JOIN users
                ON problems.user_id = users.user_id
            WHERE problems.problem_id = ?
            """,
            (problem_id,)
        ).fetchone()

        if row is None:
            return jsonify({
                "success": False,
                "error": "Problem report not found."
            }), 404

        problem = dict(row)

        problem["image_url"] = get_image_url(
            problem["image_path"]
        )

        return jsonify({
            "success": True,
            "problem": problem
        }), 200

    finally:
        connection.close()
