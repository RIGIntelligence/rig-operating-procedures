"""test_corpus_fill.py — fill-the-brain: the corpus fill orchestrator.

HERMETIC. Reuses tests/_fakedb.py + the REAL gev/promotion/job_runner path (no
forked scoring). NO live DB, NO network. The fill orchestrator runs, per enabled
source: scrape -> stage(writer) -> GEV score -> promote via the p3 job_runner,
records a scrape_runs row, and reports per-source staged/promoted counts +
promotion_rate.

What fill MUST prove (each planted-failure-verified):
  1. FILL stages + scores + promotes a fixture source through the REAL gev /
     promotion path; a scrape_runs row is recorded; promotion_rate is computed.
  2. --dry-run scrapes + scores but writes NOTHING (no rag_patterns rows, no
     scrape_runs row), reporting what it WOULD stage/promote.
  3. --source filters to a single source; a disabled / unrequested source does
     not run.
  4. A GPL / low-score fixture is STAGED-NOT-PROMOTED (the GEV gates hold inside
     fill exactly as in promotion.py — license + score are hard gates).
"""
from __future__ import annotations

import unittest

from app_studio.corpus import fill
from app_studio.scrapers.models import PatternRecord
from tests._fakedb import FakeConn


# ── deterministic injected clock (no wall-clock dependence) ──────────────────
class _Clock:
    def __init__(self):
        self._t = 0

    def __call__(self) -> str:
        self._t += 1
        return f"2026-01-01T00:00:{self._t:02d}Z"


def _pass_llm(prompt: str, model: str) -> str:
    """Hermetic PASS-verdict LLM — NO network."""
    return '{"verdict": "PASS_TO_VERIFIER", "rationale": "test stub"}'


# ── promotable fixture source ────────────────────────────────────────────────
def _promotable_records(n: int, source: str):
    return [
        PatternRecord(
            domain="finance",
            archetype="dashboard",
            keywords=[f"kw{i}", "revenue"],
            source=source,
            source_url=f"synthetic://{source}/dashboard/{i:08d}",
            license="MIT",
            stars=2000,
            content=f"pattern {i}",
        )
        for i in range(n)
    ]


def _promotable_artifact(rec: PatternRecord) -> dict:
    return {
        "source_url": rec.source_url,
        "domain": rec.domain,
        "archetype": rec.archetype,
        "keywords": list(rec.keywords),
        "license": rec.license,
        "stars": rec.stars,
        "tests_exist": True,
        "readme_quality": 1.0,
        "recency_days": 1,
        "dedup_distance": 1.0,
        "content": rec.content,
    }


# ── GPL / low-score fixture source (must stage, never promote) ───────────────
def _gpl_records(n: int, source: str):
    return [
        PatternRecord(
            domain="finance",
            archetype="dashboard",
            keywords=[f"gpl{i}"],
            source=source,
            source_url=f"synthetic://{source}/gpl/{i:08d}",
            license="GPL-3.0",        # hard license block
            stars=1,                  # low score
            content=f"gpl pattern {i}",
        )
        for i in range(n)
    ]


def _gpl_artifact(rec: PatternRecord) -> dict:
    return {
        "source_url": rec.source_url,
        "domain": rec.domain,
        "archetype": rec.archetype,
        "keywords": list(rec.keywords),
        "license": rec.license,        # GPL-3.0 — license_ok=False
        "stars": rec.stars,
        "tests_exist": False,
        "readme_quality": 0.0,
        "recency_days": 4000,
        "dedup_distance": 0.0,
        "content": rec.content,
    }


def _make_source(name, records, artifact_fn):
    """A FillSource: an injected scraper + artifact_fn + an 'enabled' flag.

    Mirrors the registry CorpusSource seam but adds the scrape/score callables the
    fill orchestrator needs, dependency-injected so NO network or live DB is hit.
    """
    return fill.FillSource(
        name=name,
        scraper=lambda: list(records),
        artifact_fn=artifact_fn,
        enabled=True,
    )


_MISSION = "agentforge-1000x"
_APPROVAL = "APPROVE agentforge-1000x"


class TestFillPromotesThroughRealPath(unittest.TestCase):
    def test_fill_stages_scores_promotes_and_records_run(self):
        """A promotable source fills end-to-end through the real GEV/promotion path."""
        fake = FakeConn()
        clock = _Clock()
        src = _make_source("shadcn", _promotable_records(4, "shadcn"), _promotable_artifact)

        report = fill.fill(
            [src],
            conn=fake,
            mission_id=_MISSION,
            approval=_APPROVAL,
            dry_run=False,
            llm=_pass_llm,
            now_fn=clock,
        )

        self.assertFalse(report["dry_run"])
        per = report["sources"]["shadcn"]
        self.assertEqual(per["staged"], 4)
        self.assertEqual(per["promoted"], 4)

        # A durable scrape_runs row was recorded for the source.
        runs = [r for r in fake.scrape_runs() if r["source"] == "shadcn"]
        self.assertEqual(len(runs), 1)
        self.assertEqual(runs[0]["status"], "completed")
        self.assertEqual(runs[0]["items_promoted"], 4)

        # promotion_rate is computed (4 promoted / 4 scored = 1.0).
        self.assertAlmostEqual(report["promotion_rate"], 1.0, places=6)
        # The DB actually holds 4 promoted rows (real effect, not a report claim).
        self.assertEqual(fake.count_status("promoted"), 4)


class TestDryRunWritesNothing(unittest.TestCase):
    def test_dry_run_scores_but_writes_nothing(self):
        """--dry-run scrapes + scores but writes NOTHING to the DB."""
        fake = FakeConn()
        clock = _Clock()
        src = _make_source("shadcn", _promotable_records(4, "shadcn"), _promotable_artifact)

        report = fill.fill(
            [src],
            conn=fake,
            mission_id=_MISSION,
            approval=_APPROVAL,
            dry_run=True,
            llm=_pass_llm,
            now_fn=clock,
        )

        self.assertTrue(report["dry_run"])
        per = report["sources"]["shadcn"]
        # It REPORTS what it WOULD stage/promote.
        self.assertEqual(per["would_stage"], 4)
        self.assertEqual(per["would_promote"], 4)

        # NOTHING was written: no rag_patterns rows, no scrape_runs row, no proofs.
        self.assertEqual(fake._count_rag((), "SELECT COUNT(*) FROM rag_patterns"), 0)
        self.assertEqual(len(fake.scrape_runs()), 0)
        self.assertEqual(fake.count_proofs(), 0)
        self.assertFalse(fake.committed, "dry-run must not commit any write")


class TestSourceFilter(unittest.TestCase):
    def test_only_requested_source_runs(self):
        """--source filters to one source; the others do not run."""
        fake = FakeConn()
        clock = _Clock()
        a = _make_source("shadcn", _promotable_records(3, "shadcn"), _promotable_artifact)
        b = _make_source("github", _promotable_records(2, "github"), _promotable_artifact)

        report = fill.fill(
            [a, b],
            conn=fake,
            mission_id=_MISSION,
            approval=_APPROVAL,
            dry_run=False,
            only="shadcn",
            llm=_pass_llm,
            now_fn=clock,
        )

        self.assertIn("shadcn", report["sources"])
        self.assertNotIn("github", report["sources"], "filtered-out source must not run")
        # Only shadcn rows exist in the DB.
        self.assertEqual(
            fake._count_rag(("github",), "SELECT COUNT(*) FROM rag_patterns WHERE source=%s"),
            0,
        )
        self.assertEqual(
            fake._count_rag(("shadcn",), "SELECT COUNT(*) FROM rag_patterns WHERE source=%s"),
            3,
        )

    def test_disabled_source_does_not_run(self):
        """A source with enabled=False is skipped even when not filtered out."""
        fake = FakeConn()
        clock = _Clock()
        src = fill.FillSource(
            name="shadcn",
            scraper=lambda: _promotable_records(3, "shadcn"),
            artifact_fn=_promotable_artifact,
            enabled=False,
        )
        report = fill.fill(
            [src], conn=fake, mission_id=_MISSION, approval=_APPROVAL,
            dry_run=False, llm=_pass_llm, now_fn=clock,
        )
        self.assertNotIn("shadcn", report["sources"])
        self.assertEqual(fake._count_rag((), "SELECT COUNT(*) FROM rag_patterns"), 0)


class TestGplLowScoreStagedNotPromoted(unittest.TestCase):
    def test_gpl_fixture_is_staged_not_promoted(self):
        """A GPL / low-score source is STAGED but NEVER promoted (GEV gates hold)."""
        fake = FakeConn()
        clock = _Clock()
        src = _make_source("gplsrc", _gpl_records(3, "gplsrc"), _gpl_artifact)

        report = fill.fill(
            [src],
            conn=fake,
            mission_id=_MISSION,
            approval=_APPROVAL,
            dry_run=False,
            llm=_pass_llm,
            now_fn=clock,
        )

        per = report["sources"]["gplsrc"]
        self.assertEqual(per["staged"], 3, "GPL rows still STAGE (land in the DB)")
        self.assertEqual(per["promoted"], 0, "GPL / low-score must NEVER promote")

        # The DB confirms: rows exist but none are promoted; none visible.
        self.assertEqual(fake.count_status("promoted"), 0)
        self.assertEqual(
            fake._count_rag(("gplsrc",), "SELECT COUNT(*) FROM rag_patterns WHERE source=%s"),
            3,
        )
        # promotion_rate is 0.0 (0 promoted / 3 scored).
        self.assertAlmostEqual(report["promotion_rate"], 0.0, places=6)


class TestFillCliOffline(unittest.TestCase):
    """The `rigapp corpus fill` verb is wired and offline-safe (no live DB)."""

    def test_cli_fill_offline_live_is_noop(self):
        import os
        from app_studio.rigapp import cli

        saved = os.environ.pop("JIB_DATABASE_URL", None)
        try:
            # Live (no --dry-run) with no DB → offline no-op, exit 0, no writes.
            rc = cli.main(["corpus", "fill"])
            self.assertEqual(rc, 0)
            # Dry-run with no DB → still runs, scrapes nothing enabled, exit 0.
            rc_dry = cli.main(["corpus", "fill", "--dry-run", "--source", "shadcn"])
            self.assertEqual(rc_dry, 0)
        finally:
            if saved is not None:
                os.environ["JIB_DATABASE_URL"] = saved


if __name__ == "__main__":
    unittest.main()
