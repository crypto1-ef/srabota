"""
Database module — SQLite via Python's built-in sqlite3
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
            CREATE TABLE IF NOT EXISTS workers (
                telegram_id     INTEGER PRIMARY KEY,
                username        TEXT,
                full_name       TEXT NOT NULL,
                age             INTEGER,
                location        TEXT,
                phone           TEXT,
                photo_file_id   TEXT,
                status          TEXT DEFAULT 'available',
                approved        INTEGER DEFAULT 0,
                created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
    logger.info("Database initialised.")


# ── Workers ────────────────────────────────────────────────────────────────────

def worker_exists(telegram_id: int) -> bool:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT 1 FROM workers WHERE telegram_id = ?", (telegram_id,)
        ).fetchone()
    return row is not None


def get_worker(telegram_id: int):
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM workers WHERE telegram_id = ?", (telegram_id,)
        ).fetchone()


def create_worker(telegram_id, username, full_name, age, location, phone, photo_file_id):
    with get_conn() as conn:
        conn.execute("""
            INSERT INTO workers (telegram_id, username, full_name, age, location, phone, photo_file_id, approved)
            VALUES (?, ?, ?, ?, ?, ?, ?, 0)
        """, (telegram_id, username, full_name, age, location, phone, photo_file_id))
        conn.commit()


def approve_worker(telegram_id: int):
    with get_conn() as conn:
        conn.execute(
            "UPDATE workers SET approved = 1 WHERE telegram_id = ?", (telegram_id,)
        )
        conn.commit()


def reject_worker(telegram_id: int):
    with get_conn() as conn:
        conn.execute(
            "DELETE FROM workers WHERE telegram_id = ?", (telegram_id,)
        )
        conn.commit()


def set_status(telegram_id: int, status: str):
    with get_conn() as conn:
        conn.execute(
            "UPDATE workers SET status = ? WHERE telegram_id = ?", (status, telegram_id)
        )
        conn.commit()


def get_all_approved():
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM workers WHERE approved = 1 ORDER BY full_name"
        ).fetchall()


def get_all_pending():
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM workers WHERE approved = 0 ORDER BY created_at"
        ).fetchall()
