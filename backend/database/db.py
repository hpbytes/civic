import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

import psycopg
from psycopg.rows import dict_row


DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./civicbridge.db")


def _is_sqlite() -> bool:
    return DATABASE_URL.startswith("sqlite:///")


def _sqlite_path() -> str:
    return DATABASE_URL.replace("sqlite:///", "", 1)


class CursorProxy:
    def __init__(self, cursor, sqlite_mode: bool):
        self._cursor = cursor
        self._sqlite_mode = sqlite_mode

    def execute(self, query, params=None):
        params = params or ()
        if self._sqlite_mode:
            query = query.replace("%s", "?")
        return self._cursor.execute(query, params)

    def fetchone(self):
        row = self._cursor.fetchone()
        if row is None:
            return None
        return dict(row) if self._sqlite_mode else row

    def fetchall(self):
        rows = self._cursor.fetchall()
        if self._sqlite_mode:
            return [dict(r) for r in rows]
        return rows


def get_connection():
    if _is_sqlite():
        conn = sqlite3.connect(_sqlite_path())
        conn.row_factory = sqlite3.Row
        return conn
    return psycopg.connect(DATABASE_URL)


@contextmanager
def get_cursor(commit: bool = False):
    conn = get_connection()
    sqlite_mode = _is_sqlite()
    try:
        if sqlite_mode:
            cursor = conn.cursor()
            try:
                yield CursorProxy(cursor, sqlite_mode=True)
            finally:
                cursor.close()
        else:
            with conn.cursor(row_factory=dict_row) as cursor:
                yield CursorProxy(cursor, sqlite_mode=False)
        if commit:
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    conn = get_connection()
    try:
        if _is_sqlite():
            sql = """
            CREATE TABLE IF NOT EXISTS complaints (
                ticket_id TEXT PRIMARY KEY,
                citizen_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                location TEXT,
                latitude REAL,
                longitude REAL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending',
                department TEXT NOT NULL,
                urgency INTEGER NOT NULL DEFAULT 5,
                channel TEXT NOT NULL,
                sentiment TEXT DEFAULT 'Neutral',
                summary TEXT,
                village TEXT,
                language TEXT DEFAULT 'English',
                image_path TEXT,
                duplicate_of TEXT,
                cluster_alert INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                resolved_at TIMESTAMP NULL
            );

            CREATE TABLE IF NOT EXISTS officers (
                officer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                department TEXT NOT NULL,
                zone TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'officer',
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS complaint_history (
                history_id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_id TEXT NOT NULL,
                status TEXT NOT NULL,
                updated_by TEXT NOT NULL,
                timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                notes TEXT
            );

            CREATE INDEX IF NOT EXISTS idx_complaints_status ON complaints(status);
            CREATE INDEX IF NOT EXISTS idx_complaints_category ON complaints(category);
            CREATE INDEX IF NOT EXISTS idx_complaints_created_at ON complaints(created_at);
            CREATE INDEX IF NOT EXISTS idx_complaints_lat_lng ON complaints(latitude, longitude);
            CREATE INDEX IF NOT EXISTS idx_history_ticket_id ON complaint_history(ticket_id);
            """
            conn.executescript(sql)
        else:
            schema_path = Path(__file__).resolve().parent / "schema.sql"
            with open(schema_path, "r", encoding="utf-8") as file:
                sql = file.read()
            with conn.cursor() as cursor:
                cursor.execute(sql)
        conn.commit()
    finally:
        conn.close()


def health_check() -> bool:
    try:
        with get_cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        return True
    except Exception:
        return False
