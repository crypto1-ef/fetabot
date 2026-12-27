"""
EthioFeta — SQLite database layer
"""

import sqlite3
import logging
from config import DATABASE_PATH

logger = logging.getLogger(__name__)


def get_conn():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS requests (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id     INTEGER NOT NULL,
                username        TEXT,
                full_name       TEXT,
                age             TEXT,
                city            TEXT,
                location        TEXT,
                duration        TEXT,
                worktype        TEXT,
                photo_file_id   TEXT,
                status          TEXT DEFAULT 'pending',
                matched_worker  INTEGER,
                permit_file_id  TEXT,
                created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key   TEXT PRIMARY KEY,
                value TEXT
            )
        """)
        conn.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('short_price', '500')")
        conn.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('long_price', '1000')")
        conn.commit()
    logger.info("Database initialised.")


def create_request(customer_id, username, full_name, age, city, location, duration, worktype, photo_file_id=""):
    with get_conn() as conn:
        cur = conn.execute("""
            INSERT INTO requests
              (customer_id, username, full_name, age, city, location, duration, worktype, photo_file_id, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending')
        """, (customer_id, username, full_name, age, city, location, duration, worktype, photo_file_id))
        conn.commit()
        return cur.lastrowid


def get_request(request_id):
    with get_conn() as conn:
        return conn.execute("SELECT * FROM requests WHERE id = ?", (request_id,)).fetchone()


def get_active_request(customer_id):
    with get_conn() as conn:
        return conn.execute("""
            SELECT * FROM requests
            WHERE customer_id = ?
              AND status NOT IN ('completed', 'dismissed')
            ORDER BY created_at DESC LIMIT 1
        """, (customer_id,)).fetchone()


def get_all_pending():
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM requests WHERE status = 'pending' ORDER BY created_at"
        ).fetchall()


def get_all_requests():
    with get_conn() as conn:
        return conn.execute("SELECT * FROM requests ORDER BY created_at DESC").fetchall()


def set_request_status(request_id, status):
    with get_conn() as conn:
        conn.execute("UPDATE requests SET status = ? WHERE id = ?", (status, request_id))
        conn.commit()


def set_matched_worker(request_id, worker_id):
    with get_conn() as conn:
        conn.execute("""
            UPDATE requests SET matched_worker = ?, status = 'awaiting_permit' WHERE id = ?
        """, (worker_id, request_id))
        conn.commit()


def set_permit(request_id, file_id):
    with get_conn() as conn:
        conn.execute("""
            UPDATE requests SET permit_file_id = ?, status = 'permit_review' WHERE id = ?
        """, (file_id, request_id))
        conn.commit()


def get_setting(key):
    with get_conn() as conn:
        row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else None


def set_setting(key, value):
    with get_conn() as conn:
        conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value)))
        conn.commit()
