
import sqlite3
import os

# Get the backend folder location
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Database file location
DATABASE_PATH = os.path.join(BASE_DIR, "civicsolve.db")


def get_db_connection():
    connection = sqlite3.connect(DATABASE_PATH)

    # Allows accessing columns using their names
    connection.row_factory = sqlite3.Row

    # Enforce foreign key relationships
    connection.execute("PRAGMA foreign_keys = ON")

    return connection
