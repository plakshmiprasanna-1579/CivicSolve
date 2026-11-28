
from getpass import getpass
from werkzeug.security import generate_password_hash
from auth import validate_password
from database import get_db_connection

email = "prasanna.test@example.com"

password = getpass("Enter new admin password: ")
confirm_password = getpass("Confirm new admin password: ")

if password != confirm_password:
    print("Passwords do not match.")
    raise SystemExit

try:
    validate_password(password)
except ValueError as error:
    print("Password error:", error)
    raise SystemExit

connection = get_db_connection()

try:
    cursor = connection.execute(
        """
        UPDATE users
        SET password_hash = ?
        WHERE email = ? AND role = 'admin'
        """,
        (generate_password_hash(password), email)
    )

    if cursor.rowcount == 1:
        connection.commit()
        print("Admin password reset successfully!")
    else:
        connection.rollback()
        print("Admin account not found.")

finally:
    connection.close()
