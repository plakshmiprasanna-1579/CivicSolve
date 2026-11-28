
import os
import sqlite3
import jwt

from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from email_validator import validate_email, EmailNotValidError
from werkzeug.security import generate_password_hash, check_password_hash

from database import get_db_connection


# Load environment variables
load_dotenv()

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24
JWT_ISSUER = "CivicSolve"


# -------------------------------
# 1. Password validation
# -------------------------------

def validate_password(password):

    if not isinstance(password, str):
        raise ValueError("Password must be text.")

    if len(password) < 8 or len(password) > 128:
        raise ValueError("Password must contain 8 to 128 characters.")

    if not any(char.isupper() for char in password):
        raise ValueError("Password must contain an uppercase letter.")

    if not any(char.islower() for char in password):
        raise ValueError("Password must contain a lowercase letter.")

    if not any(char.isdigit() for char in password):
        raise ValueError("Password must contain a number.")


# -------------------------------
# 2. User details validation
# -------------------------------

def validate_user_details(name, email, password):

    if not isinstance(name, str):
        raise ValueError("Name must be text.")

    name = name.strip()

    if len(name) < 2 or len(name) > 80:
        raise ValueError("Name must contain 2 to 80 characters.")

    if not isinstance(email, str):
        raise ValueError("Email must be text.")

    email = email.strip().lower()

    try:
        validated_email = validate_email(
            email,
            check_deliverability=False
        )
        email = validated_email.normalized

    except EmailNotValidError:
        raise ValueError("Please enter a valid email address.")

    validate_password(password)

    return name, email


# -------------------------------
# 3. JWT secret validation
# -------------------------------

def get_jwt_secret():

    if not JWT_SECRET_KEY or len(JWT_SECRET_KEY) < 32:
        raise RuntimeError(
            "JWT_SECRET_KEY is missing or too short. "
            "Configure it in the .env file."
        )

    return JWT_SECRET_KEY


# -------------------------------
# 4. Create access token
# -------------------------------

def create_access_token(user):

    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user["user_id"]),
        "role": user["role"],
        "iat": now,
        "exp": now + timedelta(hours=JWT_EXPIRATION_HOURS),
        "iss": JWT_ISSUER
    }

    return jwt.encode(
        payload,
        get_jwt_secret(),
        algorithm=JWT_ALGORITHM
    )


# -------------------------------
# 5. Verify access token
# -------------------------------

def decode_access_token(token):

    try:
        payload = jwt.decode(
            token,
            get_jwt_secret(),
            algorithms=[JWT_ALGORITHM],
            issuer=JWT_ISSUER,
            options={"require": ["exp", "iat", "sub", "iss"]}
        )

        return payload

    except jwt.ExpiredSignatureError:
        raise ValueError("Your login session has expired.")

    except jwt.InvalidTokenError:
        raise ValueError("Invalid authentication token.")


# -------------------------------
# 6. Register user
# -------------------------------

def register_user(name, email, password):

    name, email = validate_user_details(
        name,
        email,
        password
    )

    password_hash = generate_password_hash(password)

    connection = get_db_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO users (name, email, password_hash)
            VALUES (?, ?, ?)
            """,
            (name, email, password_hash)
        )

        connection.commit()

        return {
            "user_id": cursor.lastrowid,
            "name": name,
            "email": email,
            "role": "user"
        }

    except sqlite3.IntegrityError:
        connection.rollback()
        raise ValueError("An account with this email already exists.")

    finally:
        connection.close()


# -------------------------------
# 7. Login user
# -------------------------------


def login_user(email, password):

    if not isinstance(email, str) or not isinstance(password, str):
        raise ValueError("Email and password are required.")

    email = email.strip().lower()

    if not email or not password:
        raise ValueError("Email and password are required.")

    connection = get_db_connection()

    try:
        user = connection.execute(
            """
            SELECT user_id, name, email, password_hash, role
            FROM users
            WHERE email = ?
            """,
            (email,)
        ).fetchone()

    finally:
        connection.close()

    if user is None or not check_password_hash(
        user["password_hash"], password
    ):
        raise ValueError("Invalid email or password.")

    # Check the admin email from Render environment
    admin_email = os.getenv("ADMIN_EMAIL", "").strip().lower()

    if admin_email and email == admin_email:

        connection = get_db_connection()

        try:
            connection.execute(
                "UPDATE users SET role = 'admin' WHERE email = ?",
                (email,)
            )
            connection.commit()

        finally:
            connection.close()

        role = "admin"

    else:
        role = user["role"]

    user_data = {
        "user_id": user["user_id"],
        "name": user["name"],
        "email": user["email"],
        "role": role
    }

    access_token = create_access_token(user_data)

    return {
        "user": user_data,
        "access_token": access_token,
        "token_type": "Bearer",
        "expires_in": JWT_EXPIRATION_HOURS * 60 * 60
    }

# -------------------------------
# 8. Authentication testing
# -------------------------------

if __name__ == "__main__":

    print("================================")
    print("CIVICSOLVE AUTHENTICATION TEST")
    print("================================")

    test_email = "testuser@example.com"
    test_password = "CivicSolve123"

    try:
        user = register_user(
            "Test User",
            test_email,
            test_password
        )

        print("\nRegistration successful!")
        print("User ID:", user["user_id"])
        print("Name:", user["name"])

    except ValueError as error:
        print("\nRegistration:", error)

    try:
        result = login_user(
            test_email,
            test_password
        )

        print("\nLogin successful!")
        print("User:", result["user"]["name"])
        print("Role:", result["user"]["role"])
        print("Token type:", result["token_type"])
        print("Token generated:", bool(result["access_token"]))

        # Verify the generated token
        claims = decode_access_token(result["access_token"])

        print("Token verification: Successful")
        print("Token user ID:", claims["sub"])

    except ValueError as error:
        print("\nLogin:", error)

    print("\n================================")
    print("AUTHENTICATION TEST COMPLETED")
    print("================================")
