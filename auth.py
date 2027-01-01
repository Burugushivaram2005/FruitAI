
import streamlit as st
import sqlite3
import hashlib
import secrets
import hmac
from pathlib import Path


# DATABASE LOCATION
DB_PATH = Path(__file__).resolve().parent / "fruitai_users.db"


# CONNECT TO DATABASE
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# INITIALIZE DATABASE
def init_db():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            is_admin INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    columns = [
        row[1] for row in cursor.execute(
            "PRAGMA table_info(users)"
        ).fetchall()
    ]

    if "is_admin" not in columns:
        cursor.execute("""
            ALTER TABLE users
            ADD COLUMN is_admin INTEGER NOT NULL DEFAULT 0
        """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS prediction_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            fruit TEXT NOT NULL,
            condition TEXT NOT NULL,
            confidence REAL NOT NULL,
            prediction_time TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
            ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


# HASH PASSWORD
def hash_password(password, salt):

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        600000
    )

    return password_hash.hex()


# REGISTER USER
def register_user(username, email, password):

    username = username.strip()
    email = email.strip().lower()

    if not username or not email or not password:
        return False, "All fields are required."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    salt = secrets.token_bytes(16).hex()
    password_hash = hash_password(password, salt)

    conn = get_connection()
    cursor = conn.cursor()

    try:

        cursor.execute("""
            INSERT INTO users
            (username, email, password_hash, salt)
            VALUES (?, ?, ?, ?)
        """, (username, email, password_hash, salt))

        conn.commit()

        return True, "Registration successful!"

    except sqlite3.IntegrityError:

        return False, "Username or email already exists."

    finally:
        conn.close()


# LOGIN USER
def login_user(email, password):

    email = email.strip().lower()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, username, password_hash, salt, is_admin
        FROM users
        WHERE email = ?
    """, (email,))

    user = cursor.fetchone()
    conn.close()

    if user is None:
        return None

    user_id, username, stored_hash, salt, is_admin = user

    entered_hash = hash_password(password, salt)

    if hmac.compare_digest(entered_hash, stored_hash):

        # CLOUD ADMIN EMAIL VERIFICATION
        try:
            admin_email = (
                st.secrets.get("ADMIN_EMAIL", "")
                .strip()
                .lower()
            )
        except Exception:
            admin_email = ""

        if admin_email and email == admin_email:
            is_admin = 1

        return {
            "id": user_id,
            "username": username,
            "email": email,
            "is_admin": bool(is_admin)
        }

    return None


# SAVE PREDICTION
def save_prediction(user_id, fruit, condition, confidence, prediction_time):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO prediction_history
        (user_id, fruit, condition, confidence, prediction_time)
        VALUES (?, ?, ?, ?, ?)
    """, (user_id, fruit, condition, confidence, prediction_time))

    conn.commit()
    conn.close()


# GET USER PREDICTION HISTORY
def get_prediction_history(user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT fruit, condition, confidence, prediction_time
        FROM prediction_history
        WHERE user_id = ?
        ORDER BY id DESC
    """, (user_id,))

    history = cursor.fetchall()
    conn.close()

    return history


# CLEAR USER PREDICTION HISTORY
def clear_prediction_history(user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM prediction_history
        WHERE user_id = ?
    """, (user_id,))

    conn.commit()
    conn.close()


# GET ALL USERS - ADMIN
def get_all_users():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            users.id,
            users.username,
            users.email,
            users.created_at,
            COUNT(prediction_history.id) AS total_predictions
        FROM users
        LEFT JOIN prediction_history
        ON users.id = prediction_history.user_id
        GROUP BY users.id
        ORDER BY users.id DESC
    """)

    users = cursor.fetchall()
    conn.close()

    return users


# GET ALL PREDICTIONS - ADMIN
def get_all_predictions():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            prediction_history.id,
            users.username,
            users.email,
            prediction_history.fruit,
            prediction_history.condition,
            prediction_history.confidence,
            prediction_history.prediction_time
        FROM prediction_history
        JOIN users
        ON prediction_history.user_id = users.id
        ORDER BY prediction_history.id DESC
    """)

    predictions = cursor.fetchall()
    conn.close()

    return predictions


# GET ADMIN STATISTICS
def get_admin_statistics():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM prediction_history")
    total_predictions = cursor.fetchone()[0]

    cursor.execute("""
        SELECT fruit, COUNT(*)
        FROM prediction_history
        GROUP BY fruit
    """)
    fruit_stats = cursor.fetchall()

    cursor.execute("""
        SELECT condition, COUNT(*)
        FROM prediction_history
        GROUP BY condition
    """)
    condition_stats = cursor.fetchall()

    conn.close()

    return {
        "total_users": total_users,
        "total_predictions": total_predictions,
        "fruit_stats": fruit_stats,
        "condition_stats": condition_stats
    }


# CREATE DATABASE TABLES
init_db()