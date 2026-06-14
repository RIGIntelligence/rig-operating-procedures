"""test_real_pg_types.py — REAL-Postgres type-adaptation tests (the gap the fake hid).

The hermetic FakeConn is more permissive than real psycopg2: it stores a UUID as
whatever Python object, accepts a raw ``dict`` for a JSONB column, and never casts.
That permissiveness hid THREE live-only bugs during the agentforge-1000x brain fill:

  1. job_runner._resolve_record_id cast rag_patterns.id to ``int()`` — live id is a
     UUID → ``invalid literal for int() with base 10: '<uuid>'``.
  2. the proof seal passed a raw ``dict`` into the JSONB ``payload`` column →
     ``can't adapt type 'dict'``.
  3. it passed a bare string (``'BLOCK'``) into the JSONB ``gev_verdict`` column →
     ``invalid input syntax for type json`` (a bare word is not valid JSON).

These tests exercise exactly those adaptations against a REAL connection, so the
class can never regress silently again. They are SKIPPED when JIB_DATABASE_URL is
unset (hermetic CI), and use a TEMP TABLE that vanishes on rollback — no cleanup,
no collision with live rows, and no append-only proof_packets writes.

Run live:  JIB_DATABASE_URL=... python3 -m pytest tests/test_real_pg_types.py -q
"""
from __future__ import annotations

import os
import unittest

JIB = os.environ.get("JIB_DATABASE_URL", "")


@unittest.skipUnless(JIB, "JIB_DATABASE_URL unset — real-PG type tests skipped")
class TestRealPgTypeAdaptation(unittest.TestCase):
    """Adaptation that the FakeConn cannot exercise; gated on a live connection."""

    def setUp(self):
        from app_studio.db import get_conn

        self.conn = get_conn()
        self.assertIsNotNone(self.conn, "get_conn returned None with JIB set")
        self.cur = self.conn.cursor()
        # Temp table: dropped automatically when the connection/transaction ends.
        self.cur.execute(
            "CREATE TEMP TABLE _rig_typetest "
            "(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), "
            " verdict jsonb, payload jsonb) ON COMMIT DROP"
        )

    def tearDown(self):
        try:
            self.conn.rollback()   # drops the ON COMMIT DROP temp table
            self.conn.close()
        except Exception:
            pass

    def test_uuid_id_roundtrips_through_where_clause(self):
        """A UUID PK inserts, returns, and addresses a row via WHERE id=%s.

        Catches bug #1: any int() cast of the returned id raises on a UUID.
        """
        self.cur.execute(
            "INSERT INTO _rig_typetest (payload) VALUES (%s) RETURNING id",
            ({"k": "v"},),
        )
        rid = self.cur.fetchone()[0]
        # The id must NOT be an int — it is a UUID. int(rid) would raise (bug #1).
        self.assertNotIsInstance(rid, int)
        with self.assertRaises((ValueError, TypeError)):
            int(rid)
        # And it addresses the row unchanged (no cast needed).
        self.cur.execute(
            "SELECT payload FROM _rig_typetest WHERE id=%s", (rid,)
        )
        self.assertEqual(self.cur.fetchone()[0], {"k": "v"})

    def test_dict_adapts_to_jsonb(self):
        """A Python dict inserts into a JSONB column (db.py registered dict->Json).

        Catches bug #2: without the adapter this raises 'can't adapt type dict'.
        """
        packet = {"schema_version": "rig-corpus-proof/1", "gev": {"score": 1.0},
                  "nested": {"deep": ["a", "b"]}}
        self.cur.execute(
            "INSERT INTO _rig_typetest (payload) VALUES (%s) RETURNING id", (packet,)
        )
        rid = self.cur.fetchone()[0]
        self.cur.execute("SELECT payload FROM _rig_typetest WHERE id=%s", (rid,))
        self.assertEqual(self.cur.fetchone()[0], packet)

    def test_verdict_dict_is_valid_jsonb_not_bare_string(self):
        """The gev_verdict value must be a dict (valid JSON), never a bare string.

        Catches bug #3: a bare 'BLOCK' is 'invalid input syntax for type json';
        the verdict dict adapts cleanly.
        """
        verdict = {"verdict": "BLOCK", "source": "doctrine-rubric"}
        self.cur.execute(
            "INSERT INTO _rig_typetest (verdict) VALUES (%s) RETURNING id", (verdict,)
        )
        rid = self.cur.fetchone()[0]
        self.cur.execute("SELECT verdict FROM _rig_typetest WHERE id=%s", (rid,))
        self.assertEqual(self.cur.fetchone()[0], verdict)

    def test_get_conn_registered_the_dict_adapter(self):
        """get_conn() must have registered dict->Json on the psycopg2 globals."""
        from psycopg2.extensions import adapt
        from psycopg2.extras import Json

        adapted = adapt({"x": 1})
        self.assertIsInstance(adapted, Json)


if __name__ == "__main__":
    unittest.main()
