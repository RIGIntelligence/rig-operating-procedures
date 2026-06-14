"""Tests for the v2 Component 5 data stack. DB-touching tests skip without JIB_DATABASE_URL."""
import unittest

from rig_ops import data_stack as ds

try:
    from app_studio.db import get_conn
    _CONN = get_conn()
except Exception:
    _CONN = None

_DB = unittest.skipUnless(_CONN is not None, "no live JIB_DATABASE_URL / Supabase connection")
TEST_SCOPE = "test:datastack"


class TestEmbedder(unittest.TestCase):
    def test_dim_and_determinism(self):
        a = ds.embed("the median is the enemy")
        b = ds.embed("the median is the enemy")
        self.assertEqual(len(a), ds.EMBED_DIM)
        self.assertEqual(a, b)  # deterministic

    def test_unit_norm(self):
        import math
        v = ds.embed("deviation is the answer")
        self.assertAlmostEqual(math.sqrt(sum(x * x for x in v)), 1.0, places=5)

    def test_empty_is_zero(self):
        self.assertEqual(ds.embed("   "), [0.0] * ds.EMBED_DIM)


class TestMembrane(unittest.TestCase):
    def test_gate_stamp_stable_and_scoped(self):
        h1 = ds.gate_stamp("x", "client:a", "web")
        h2 = ds.gate_stamp("x", "client:a", "web")
        h3 = ds.gate_stamp("x", "client:b", "web")  # different scope -> different stamp
        self.assertEqual(h1, h2)
        self.assertNotEqual(h1, h3)

    def test_ingest_refuses_unstamped(self):
        with self.assertRaises(ds.MembraneError):
            ds.ingest(None, source="", scope="s", provenance="p", content="c")


class TestChunking(unittest.TestCase):
    def test_short_text_single_chunk(self):
        self.assertEqual(ds.chunk_text("hello world"), ["hello world"])

    def test_long_text_overlaps(self):
        chunks = ds.chunk_text("a" * 2000, size=800, overlap=100)
        self.assertGreater(len(chunks), 1)


@_DB
class TestLiveRoundtrip(unittest.TestCase):
    def setUp(self):
        ds.apply_migration(_CONN)
        self._clean()

    def tearDown(self):
        self._clean()

    def _clean(self):
        cur = _CONN.cursor()
        cur.execute("DELETE FROM rig_ops.documents WHERE scope = %s", (TEST_SCOPE,))
        _CONN.commit(); cur.close()

    def test_ingest_then_hybrid_retrieve(self):
        ds.ingest(_CONN, source="t1", scope=TEST_SCOPE, provenance="unit",
                  content="Jacob is an offensive lineman recruit building a coach outreach pipeline.")
        ds.ingest(_CONN, source="t2", scope=TEST_SCOPE, provenance="unit",
                  content="IdeaWake sells enterprise innovation management to large companies.")
        hits = ds.hybrid_retrieve(_CONN, "offensive lineman recruiting", scope=TEST_SCOPE, k=2)
        self.assertTrue(hits)
        self.assertEqual(hits[0]["source"], "t1")  # the recruiting doc ranks first

    def test_scope_isolation(self):
        ds.ingest(_CONN, source="t3", scope=TEST_SCOPE, provenance="unit", content="scoped secret content")
        # a different scope must not see it
        other = ds.hybrid_retrieve(_CONN, "scoped secret", scope="test:other-scope", k=5)
        self.assertEqual(other, [])

    def test_health_live(self):
        h = ds.health(_CONN)
        self.assertTrue(h["live"])
        self.assertTrue(h["schema_ready"])


if __name__ == "__main__":
    unittest.main()
