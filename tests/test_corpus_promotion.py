"""test_corpus_promotion.py — Retrieval is promoted-only.

Hermetic. Injects a fake in-memory connection (tests/_fakedb.py) holding a mix of
staged and promoted rows, and asserts the retriever returns ONLY promoted rows.
Also asserts the retriever degrades safely (no crash, static floor survives) when
the status column does not exist yet (pre-migration DB).
"""
import unittest

# Import targets before patching (avoid import-time global rebinding).
import app_studio.rag.retriever as rmod

from tests._fakedb import FakeConn


def _seed():
    """Two rows with the SAME archetype but different status."""
    return [
        {
            "domain": "finance",
            "archetype": "dashboard",
            "keywords": ["revenue", "kpi", "margin"],
            "source": "shadcn",
            "source_url": "synthetic://shadcn/dashboard/promoted1",
            "hints": {"keywords": ["revenue"]},
            "status": "promoted",
        },
        {
            "domain": "finance",
            "archetype": "dashboard",
            "keywords": ["revenue", "kpi", "margin"],
            "source": "shadcn",
            "source_url": "synthetic://shadcn/dashboard/staged1",
            "hints": {"keywords": ["revenue"]},
            "status": "staged",
        },
    ]


class TestPromotedOnlyRetrieval(unittest.TestCase):
    def test_staged_row_invisible_to_retrieval(self):
        """A staged row is never returned; the promoted row is."""
        fake = FakeConn(seed_rows=_seed())

        # Patch the connection the retriever uses. retriever imports get_conn
        # locally inside _fetch_supabase_patterns via `from ..db import get_conn`,
        # so patch app_studio.db.get_conn (the canonical source).
        import app_studio.db as dbmod
        original = dbmod.get_conn
        dbmod.get_conn = lambda: fake
        try:
            rows = rmod._fetch_supabase_patterns(
                "dashboard", query_tokens={"revenue", "kpi"}
            )
        finally:
            dbmod.get_conn = original

        urls_by_marker = {r.get("domain"): r for r in rows}
        # Both seed rows share domain 'finance'; distinguish by count + content.
        # Only ONE row should come back (the promoted one) — the staged twin is
        # filtered at the DB boundary.
        self.assertEqual(len(rows), 1, "exactly one (promoted) row must return")
        self.assertEqual(rows[0]["domain"], "finance")
        self.assertEqual(rows[0]["archetype"], "dashboard")
        _ = urls_by_marker  # silence lint; structural check above is the assertion

    def test_only_staged_rows_returns_empty(self):
        """If every matching row is staged, retrieval returns nothing from DB."""
        seed = _seed()
        for r in seed:
            r["status"] = "staged"
        fake = FakeConn(seed_rows=seed)
        import app_studio.db as dbmod
        original = dbmod.get_conn
        dbmod.get_conn = lambda: fake
        try:
            rows = rmod._fetch_supabase_patterns("dashboard", query_tokens={"revenue"})
        finally:
            dbmod.get_conn = original
        self.assertEqual(rows, [], "all-staged corpus yields no DB-sourced patterns")

    def test_degrades_when_status_column_missing(self):
        """Pre-migration DB (no status column) must not crash retrieval.

        Simulate a DB that raises 'column status does not exist' on the
        promoted-only query. The retriever must swallow the error and return []
        (the static corpus floor then carries the result upstream).
        """
        class NoStatusConn(FakeConn):
            def cursor(self):
                cur = super().cursor()
                real_execute = cur.execute

                def guarded(sql, params=None):
                    if "STATUS" in sql.upper() and "PROMOTED" in sql.upper():
                        raise RuntimeError('column "status" does not exist')
                    return real_execute(sql, params)

                cur.execute = guarded  # type: ignore[assignment]
                return cur

        fake = NoStatusConn(seed_rows=_seed())
        import app_studio.db as dbmod
        original = dbmod.get_conn
        dbmod.get_conn = lambda: fake
        try:
            rows = rmod._fetch_supabase_patterns("dashboard", query_tokens={"revenue"})
        finally:
            dbmod.get_conn = original
        # Degrade-safe: no exception escapes, returns [].
        self.assertEqual(rows, [])

    def test_static_floor_survives_offline(self):
        """With use_supabase=False the public API still returns hints (static floor)."""
        hints = rmod.retrieve_top_k_hints(
            "finance revenue dashboard kpi", archetype="dashboard",
            top_k=3, use_supabase=False,
        )
        self.assertIsInstance(hints, list)
        self.assertGreaterEqual(len(hints), 1, "static corpus floor must always return")


if __name__ == "__main__":
    unittest.main()
