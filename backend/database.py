import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "legal_sathi.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they don't exist yet. Safe to call every startup."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            phone TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            token TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            case_text TEXT NOT NULL,
            case_type TEXT,
            result_json TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()


# ---------- Users ----------

def create_user(email, phone, password_hash, salt):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (email, phone, password_hash, salt, created_at) VALUES (?, ?, ?, ?, ?)",
        (email, phone, password_hash, salt, datetime.utcnow().isoformat()),
    )
    conn.commit()
    user_id = cur.lastrowid
    conn.close()
    return user_id


def get_user_by_email(email):
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    return row


def get_user_by_phone(phone):
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE phone = ?", (phone,)).fetchone()
    conn.close()
    return row


def get_user_by_id(user_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return row


# ---------- Sessions ----------

def create_session(token, user_id):
    conn = get_connection()
    conn.execute(
        "INSERT INTO sessions (token, user_id, created_at) VALUES (?, ?, ?)",
        (token, user_id, datetime.utcnow().isoformat()),
    )
    conn.commit()
    conn.close()


def get_user_id_by_token(token):
    conn = get_connection()
    row = conn.execute("SELECT user_id FROM sessions WHERE token = ?", (token,)).fetchone()
    conn.close()
    return row["user_id"] if row else None


def delete_session(token):
    conn = get_connection()
    conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
    conn.commit()
    conn.close()


# ---------- History ----------

def save_case(user_id, case_text, case_type, result_json):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO history (user_id, case_text, case_type, result_json, created_at) VALUES (?, ?, ?, ?, ?)",
        (user_id, case_text, case_type, result_json, datetime.utcnow().isoformat()),
    )
    conn.commit()
    case_id = cur.lastrowid
    conn.close()
    return case_id


def get_history_for_user(user_id, limit=50):
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, case_text, case_type, created_at FROM history "
        "WHERE user_id = ? ORDER BY id DESC LIMIT ?",
        (user_id, limit),
    ).fetchall()
    conn.close()
    return rows


def get_case_by_id(case_id, user_id):
    """Only returns the case if it belongs to the given user."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM history WHERE id = ? AND user_id = ?",
        (case_id, user_id),
    ).fetchone()
    conn.close()
    return row
