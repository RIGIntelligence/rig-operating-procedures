"""Tests for the v2 GraphRAG + lattice layers. DB-touching tests skip without a connection."""
import unittest

from rig_ops import graph_rag as gr
from rig_ops import lattice as L
from rig_ops import migrate

try:
    from app_studio.db import get_conn
    _CONN = get_conn()
except Exception:
    _CONN = None

_DB = unittest.skipUnless(_CONN is not None, "no live Supabase connection")
SCOPE = "test:graph"


class TestExtractor(unittest.TestCase):
    def test_entities_and_is_a(self):
        ents, rels = gr.extract("IdeaWake is a B2B SaaS platform. AbbVie and Kroger are buyers.")
        self.assertIn("IdeaWake", ents)
        self.assertTrue(any(r[1] == "is_a" for r in rels))

    def test_co_occurrence_edges(self):
        _, rels = gr.extract("Jacob and Coby and AbbVie appear together here.")
        self.assertTrue(any(r[1] == "co_occurs" for r in rels))

    def test_stopwords_excluded(self):
        ents, _ = gr.extract("The We They It")  # all stopwords
        self.assertEqual(ents, [])


class TestLatticeGate(unittest.TestCase):
    def test_episode_requires_proofpacket(self):
        with self.assertRaises(L.GateError):
            L.write_episode(None, procedure="p", kind="run", scope="s", summary="x", proofpacket="")

    def test_bad_kind_rejected(self):
        with self.assertRaises(ValueError):
            L.write_episode(None, procedure="p", kind="bogus", scope="s", summary="x", proofpacket="pp")


@_DB
class TestLiveGraphLattice(unittest.TestCase):
    def setUp(self):
        migrate.apply_all(_CONN)
        self._clean()
        cur = _CONN.cursor()
        cur.execute("INSERT INTO rig_ops.documents (source,scope,provenance,gate_hash,content) "
                    "VALUES (%s,%s,%s,%s,%s) RETURNING id",
                    ("t", SCOPE, "unit", "h", "Falcon Eagle Hawk are connected birds in a chain."))
        doc = cur.fetchone()[0]
        cur.execute("INSERT INTO rig_ops.chunks (document_id,idx,scope,content) VALUES (%s,0,%s,%s) RETURNING id",
                    (doc, SCOPE, "Falcon Eagle Hawk are connected birds in the chain."))
        self.chunk = cur.fetchone()[0]
        _CONN.commit(); cur.close()

    def tearDown(self):
        self._clean()

    def _clean(self):
        cur = _CONN.cursor()
        for t in ("documents", "entities", "episodes"):
            cur.execute(f"DELETE FROM rig_ops.{t} WHERE scope=%s", (SCOPE,))
        cur.execute("DELETE FROM rig_ops.improvement_log WHERE procedure=%s", ("test-proc-xyz",))
        _CONN.commit(); cur.close()

    def test_graph_ingest_and_multihop(self):
        # lowercase connectors so each proper noun is a separate entity (as real docs read)
        gr.ingest_graph(_CONN, chunk_id=str(self.chunk), scope=SCOPE, provenance="unit",
                        content="Falcon connects to Eagle and to Hawk and to Sparrow.")
        nbrs = {n["name"] for n in gr.neighbors(_CONN, "Falcon", SCOPE, hops=2)}
        self.assertTrue(nbrs, "expected multi-hop neighbors")
        self.assertIn("Eagle", nbrs)

    def test_episode_and_improvement_persist(self):
        eid = L.write_episode(_CONN, procedure="p", kind="run", scope=SCOPE,
                              summary="ok", proofpacket="pp:1")
        self.assertTrue(eid)
        pkt = L.record_improvement(_CONN, procedure="test-proc-xyz", primary_metric="solve_rate",
                                   before=0.1, after=0.6)
        self.assertTrue(pkt.met)


if __name__ == "__main__":
    unittest.main()
