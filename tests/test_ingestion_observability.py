"""Tests for Argus ingestion + the observability/weekly-improvement cron. DB tests skip without a conn."""
import datetime as dt
import tempfile
import unittest
from pathlib import Path

from rig_ops import ingestion, observability as obs, migrate

try:
    from app_studio.db import get_conn
    _CONN = get_conn()
except Exception:
    _CONN = None

_DB = unittest.skipUnless(_CONN is not None, "no live Supabase connection")
SCOPE = "test:ingest"
PROC = "test-proc-obs"


class TestFilesystemAdapter(unittest.TestCase):
    def test_yields_stamped_docs(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "a.md").write_text("Alpha content about IdeaWake.")
            (Path(d) / "b.md").write_text("Beta content about Jacob.")
            (Path(d) / "empty.md").write_text("   ")
            docs = list(ingestion.filesystem_source(d, scope="s", provenance="p"))
            self.assertEqual(len(docs), 2)  # empty skipped
            self.assertTrue(all(x.scope == "s" and x.provenance == "p" for x in docs))

    def test_web_adapter_is_live_and_skips_dead_urls(self):
        # web_source is no longer a seam — it's a live free (trafilatura) adapter. An unreachable
        # host must be skipped (not raise), so a dead link never poisons the membrane.
        docs = list(ingestion.web_source(
            ["http://localhost:1/nope"], scope="s", provenance="p"))
        self.assertEqual(docs, [])

    def test_youtube_adapter_is_live_and_skips_bad_ids(self):
        # youtube_source is live (youtube-transcript-api); a bogus video id is skipped, not fatal.
        docs = list(ingestion.youtube_source(
            ["___not_a_real_video_id___"], scope="s", provenance="p"))
        self.assertEqual(docs, [])


class TestFactorOrientation(unittest.TestCase):
    def test_lower_better_inverts(self):
        # latency dropping 200->40 is a 5x improvement
        b, a = obs._factor("p50_latency", 200, 40)
        self.assertGreater(a / b, 4.9)

    def test_higher_better_normal(self):
        b, a = obs._factor("solve_rate", 0.1, 0.5)
        self.assertEqual((b, a), (0.1, 0.5))


@_DB
class TestLiveIngestionAndCron(unittest.TestCase):
    def setUp(self):
        migrate.apply_all(_CONN)
        self._clean()

    def tearDown(self):
        self._clean()

    def _clean(self):
        cur = _CONN.cursor()
        cur.execute("DELETE FROM rig_ops.documents WHERE scope=%s", (SCOPE,))
        cur.execute("DELETE FROM rig_ops.run_telemetry WHERE procedure=%s", (PROC,))
        cur.execute("DELETE FROM rig_ops.improvement_log WHERE procedure=%s", (PROC,))
        _CONN.commit(); cur.close()

    def test_ingest_membrane_and_idempotency(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "doc.md").write_text("Falcon connects to Eagle in the recruiting pipeline.")
            r1 = ingestion.ingest_corpus(_CONN, d, scope=SCOPE, provenance="unit")
            self.assertEqual(r1["ingested"], 1)
            self.assertGreaterEqual(r1["chunks"], 1)
            r2 = ingestion.ingest_corpus(_CONN, d, scope=SCOPE, provenance="unit")
            self.assertEqual(r2["ingested"], 0)   # idempotent
            self.assertEqual(r2["skipped"], 1)

    def test_membrane_refuses_unstamped(self):
        bad = [ingestion.SourceDoc(source="", content="x", provenance="p", scope=SCOPE)]
        with self.assertRaises(Exception):
            ingestion.ingest_source(_CONN, bad)

    def test_weekly_cron_seals_improvement_from_telemetry(self):
        this_wk = "2026-06-15"
        last_wk = "2026-06-08"
        # last week: 1/10 solved.  this week: 6/10 solved -> ~6x on solve_rate
        for i in range(10):
            obs.record_run(_CONN, procedure=PROC, solved=(i == 0), week=last_wk)
        for i in range(10):
            obs.record_run(_CONN, procedure=PROC, solved=(i < 6), week=this_wk)
        res = obs.run_weekly(_CONN, PROC, "solve_rate", this_wk, last_wk)
        self.assertGreaterEqual(res.packet.factor, 5.0)
        self.assertTrue(res.packet.met)

    def test_metric_pack_aggregates(self):
        wk = "2026-06-15"
        obs.record_run(_CONN, procedure=PROC, solved=True, tokens=100, latency_ms=50, week=wk)
        obs.record_run(_CONN, procedure=PROC, solved=False, tokens=300, latency_ms=150, week=wk)
        mp = obs.metric_pack(_CONN, PROC, wk)
        self.assertEqual(mp["runs"], 2)
        self.assertAlmostEqual(mp["solve_rate"], 0.5, places=3)
        self.assertAlmostEqual(mp["tokens_per_solve"], 200.0, places=1)


if __name__ == "__main__":
    unittest.main()
