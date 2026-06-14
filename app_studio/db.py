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
        _register_jsonb_dict_adapter()
        return psycopg2.connect(url)
    except Exception as exc:
        logger.warning("db.get_conn: cannot connect (%s)", exc)
        return None


_JSONB_ADAPTER_REGISTERED = False


def _register_jsonb_dict_adapter() -> None:
    """Teach psycopg2 to adapt a Python ``dict`` to JSONB automatically.

    Without this, ``cur.execute(..., (some_dict,))`` against a JSONB column raises
    ``can't adapt type 'dict'`` — the hermetic FakeConn accepts raw dicts (it just
    stores the object), so a proof/payload insert that works in tests crashes live.
    Registering ``dict -> Json`` once closes that fake-vs-real divergence for EVERY
    JSONB insert (proof_packets.payload, rag_patterns.hints, gev_verdict, ...) with
    no call-site changes. Idempotent. (Same root-cause class as the UUID-vs-int and
    bigint-vs-uuid bugs: the fake is more permissive than real psycopg2.)
    """
    global _JSONB_ADAPTER_REGISTERED
    if _JSONB_ADAPTER_REGISTERED:
        return
    try:
        from psycopg2.extensions import register_adapter  # type: ignore
        from psycopg2.extras import Json  # type: ignore

        register_adapter(dict, Json)
        _JSONB_ADAPTER_REGISTERED = True
    except Exception as exc:  # pragma: no cover - psycopg2 always present when live
        logger.debug("db: could not register jsonb dict adapter (%s)", exc)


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
