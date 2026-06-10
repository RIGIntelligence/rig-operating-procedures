"""db.py — Shared Supabase/PostgreSQL connection for RIG App Studio.

Uses JIB_DATABASE_URL from env. All callers import get_conn() and
handle their own commit/close. Returns None when the env var is absent
or the connection fails — callers must check before using.

Pattern: call get_conn() → if None, operate offline (static corpus).
"""
from __future__ import annotations

import logging
import os

logger = logging.getLogger(__name__)

_DB_URL_ENV = "JIB_DATABASE_URL"


def get_conn():
    """Return a live psycopg2 connection or None if unavailable."""
    url = os.environ.get(_DB_URL_ENV, "")
    if not url:
        return None
    try:
        import psycopg2  # type: ignore
        return psycopg2.connect(url)
    except Exception as exc:
        logger.warning("db.get_conn: cannot connect (%s)", exc)
        return None


def is_available() -> bool:
    """Quick check: can we reach the database right now?"""
    conn = get_conn()
    if conn is None:
        return False
    try:
        conn.close()
        return True
    except Exception:
        return False


__all__ = ["get_conn", "is_available"]
