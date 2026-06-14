"""test_job_lanes.py — p3-job-lanes: the unattended scrape job runner + accounting.

HERMETIC. Reuses tests/_fakedb.py (extended with a scrape_runs accounting table +
an advisory/overlap lock). NO live DB, NO real scheduler (pg_cron / launchd), NO
network. The runner's scrape -> stage -> promote path is exercised entirely against
the injected fake connection; the source's scraper is dependency-injected so no
external fetch ever happens.

What the runner MUST prove (each is a planted-failure-verified gate):
  1. A clean run writes a `completed` scrape_runs row whose counts EQUAL a DB
     read-back (items_seen / items_staged / items_promoted), not loop counters.
  2. A kill_switch_check that flips True MID-RUN HALTS the run, writing
     status='killed' with honest PARTIAL counts (not the full intended batch).
  3. A cost_cap is enforced: once cost_spent would exceed the cap the run stops
     with status='cost_capped'.
  4. An overlap lock REFUSES / no-ops a second concurrent run of the same source
     (the first run holds the lock; the second sees 'running' and backs off).
  5. Counts are READ-BACK, not attempt counters: inject a partial stage failure
     and assert items_staged reflects the DB rows actually committed, not the
     number of records attempted.

now_fn is injected throughout so there is zero wall-clock dependence in tests.
"""
from __future__ import annotations

import unittest

from app_studio.corpus import job_runner
from app_studio.scrapers.models import PatternRecord

from tests._fakedb import FakeConn


# A fixed, deterministic clock. Each call returns the next ISO timestamp so
# started_at < finished_at without touching the wall clock.
class _Clock:
    def __init__(self):
        self._t = 0

    def __call__(self) -> str:
        self._t += 1
        return f"2026-01-01T00:00:{self._t:02d}Z"


def _records(n: int, source: str = "shadcn", *, start: int = 0) -> list[PatternRecord]:
    """n promotable PatternRecords for the given source."""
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
        for i in range(start, start + n)
    ]


def _promotable_artifact(rec: PatternRecord) -> dict:
    """An artifact dict that clears every GEV gate (license + score + doctrine)."""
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


def _scraper(records):
    """A dependency-injected scraper: returns a fixed record list, no network."""
    def fn():
        return list(records)
    return fn


def _pass_llm(prompt: str, model: str) -> str:
    """A hermetic stand-in LLM that always returns a PASS verdict — NO network.

    Injected into the runner so evaluate_doctrine never reaches Ollama Cloud.
    """
    return '{"verdict": "PASS_TO_VERIFIER", "rationale": "test stub"}'


class TestCleanRunAccounting(unittest.TestCase):
    def test_clean_run_writes_completed_row_with_readback_counts(self):
        """A clean run finalizes status='completed' and counts match a DB read-back."""
        recs = _records(4)
        fake = FakeConn()
        clock = _Clock()

        result = job_runner.run_source(
            "shadcn",
            fake,
            scraper=_scraper(recs),
            artifact_fn=_promotable_artifact,
            mission_id="agentforge-1000x",
            approval="APPROVE agentforge-1000x",
            kill_switch_check=lambda: False,
            llm=_pass_llm,
            now_fn=clock,
        )

        # The run row exists, completed, and is durable.
        run = fake.scrape_run(result["run_id"])
        self.assertIsNotNone(run, "a scrape_runs row must be written")
        self.assertEqual(run["status"], "completed")
        self.assertEqual(run["source"], "shadcn")
        self.assertIsNotNone(run["finished_at"])
        self.assertFalse(run["kill_switched"])

        # Counts must equal an independent DB read-back, not loop counters.
        staged_in_db = fake._count_rag(("shadcn",), "SELECT COUNT(*) FROM rag_patterns WHERE source=%s")
        self.assertEqual(run["items_staged"], staged_in_db)
        self.assertEqual(run["items_staged"], 4)
        # All 4 are promotable -> 4 promoted, read back from status.
        self.assertEqual(run["items_promoted"], 4)
        self.assertEqual(run["items_seen"], 4)


class TestKillSwitchHaltsMidRun(unittest.TestCase):
    def test_kill_switch_flips_true_midrun_halts_with_partial_counts(self):
        """A kill switch that trips mid-run stops the run honestly (status='killed')."""
        recs = _records(6)
        fake = FakeConn()
        clock = _Clock()

        # Trip the kill switch after the 2nd promotion has been observed.
        calls = {"n": 0}

        def killer() -> bool:
            calls["n"] += 1
            # False for the first 2 checks, True thereafter -> halts partway.
            return calls["n"] > 2

        result = job_runner.run_source(
            "shadcn",
            fake,
            scraper=_scraper(recs),
            artifact_fn=_promotable_artifact,
            mission_id="agentforge-1000x",
            approval="APPROVE agentforge-1000x",
            kill_switch_check=killer,
            llm=_pass_llm,
            now_fn=clock,
        )

        run = fake.scrape_run(result["run_id"])
        self.assertEqual(run["status"], "killed", "a tripped kill switch must HALT")
        self.assertTrue(run["kill_switched"])
        self.assertIsNotNone(run["finished_at"], "a killed run must still be finalized")

        # Honest PARTIAL counts: fewer than the full 6 were promoted, and the
        # number recorded equals the rows actually promoted in the DB.
        promoted_in_db = fake.count_status("promoted")
        self.assertEqual(run["items_promoted"], promoted_in_db)
        self.assertLess(run["items_promoted"], 6, "kill must stop before the full batch")
        self.assertGreaterEqual(run["items_promoted"], 1, "some work landed before the halt")


class TestCostCapEnforced(unittest.TestCase):
    def test_cost_cap_stops_run_with_cost_capped_status(self):
        """When cost_spent would exceed cost_cap the run stops (status='cost_capped')."""
        recs = _records(10)
        fake = FakeConn()
        clock = _Clock()

        # Each promoted item costs 1.0; a cap of 3.0 admits at most 3 items.
        result = job_runner.run_source(
            "shadcn",
            fake,
            scraper=_scraper(recs),
            artifact_fn=_promotable_artifact,
            mission_id="agentforge-1000x",
            approval="APPROVE agentforge-1000x",
            kill_switch_check=lambda: False,
            cost_cap=3.0,
            cost_per_item=1.0,
            llm=_pass_llm,
            now_fn=clock,
        )

        run = fake.scrape_run(result["run_id"])
        self.assertEqual(run["status"], "cost_capped")
        self.assertIsNotNone(run["finished_at"])
        # cost_spent never exceeds the cap, and fewer than all 10 promoted.
        self.assertLessEqual(float(run["cost_spent"]), 3.0)
        self.assertLess(run["items_promoted"], 10)
        # The recorded promotion count equals the DB read-back (honest).
        self.assertEqual(run["items_promoted"], fake.count_status("promoted"))


class TestOverlapLock(unittest.TestCase):
    def test_second_concurrent_run_of_same_source_is_refused(self):
        """A second run of the same source while one is 'running' is refused/no-op."""
        fake = FakeConn()
        clock = _Clock()

        # Open a first run and HOLD it (do not finalize) by acquiring the lock.
        token = job_runner.acquire_overlap_lock(fake, "shadcn", now_fn=clock)
        self.assertIsNotNone(token, "the first run must acquire the overlap lock")

        # A second concurrent run of the SAME source must be refused.
        result2 = job_runner.run_source(
            "shadcn",
            fake,
            scraper=_scraper(_records(3)),
            artifact_fn=_promotable_artifact,
            mission_id="agentforge-1000x",
            approval="APPROVE agentforge-1000x",
            kill_switch_check=lambda: False,
            llm=_pass_llm,
            now_fn=clock,
        )
        self.assertEqual(
            result2["status"], "refused_overlap",
            "a concurrent run of the same source must back off, not double-run",
        )
        self.assertEqual(result2.get("items_promoted", 0), 0, "the refused run does no work")

        # A different source is NOT blocked by shadcn's lock.
        result_other = job_runner.run_source(
            "github",
            fake,
            scraper=_scraper(_records(2, source="github")),
            artifact_fn=_promotable_artifact,
            mission_id="agentforge-1000x",
            approval="APPROVE agentforge-1000x",
            kill_switch_check=lambda: False,
            llm=_pass_llm,
            now_fn=clock,
        )
        self.assertNotEqual(result_other["status"], "refused_overlap")

        # Releasing shadcn's lock lets a fresh shadcn run proceed.
        job_runner.release_overlap_lock(fake, token)
        result3 = job_runner.run_source(
            "shadcn",
            fake,
            scraper=_scraper(_records(2)),
            artifact_fn=_promotable_artifact,
            mission_id="agentforge-1000x",
            approval="APPROVE agentforge-1000x",
            kill_switch_check=lambda: False,
            llm=_pass_llm,
            now_fn=clock,
        )
        self.assertEqual(result3["status"], "completed")


class TestCountsAreReadBackNotAttempts(unittest.TestCase):
    def test_partial_stage_failure_counts_reflect_db_not_attempts(self):
        """Inject a poisoned stage record; items_staged must equal the DB read-back."""
        recs = _records(5)
        # Poison the 3rd record at the writer's SAVEPOINT layer (index 2).
        fake = FakeConn(raise_on_indices={2})
        clock = _Clock()

        result = job_runner.run_source(
            "shadcn",
            fake,
            scraper=_scraper(recs),
            artifact_fn=_promotable_artifact,
            mission_id="agentforge-1000x",
            approval="APPROVE agentforge-1000x",
            kill_switch_check=lambda: False,
            llm=_pass_llm,
            now_fn=clock,
        )

        run = fake.scrape_run(result["run_id"])
        # 5 attempted, 1 poisoned -> 4 actually staged in the DB.
        staged_in_db = fake._count_rag(("shadcn",), "SELECT COUNT(*) FROM rag_patterns WHERE source=%s")
        self.assertEqual(staged_in_db, 4, "the poisoned record must not persist")
        self.assertEqual(run["items_staged"], 4, "items_staged must be the DB read-back")
        self.assertNotEqual(run["items_staged"], 5, "must NOT report the attempt counter")
        # items_seen is honest about what the scraper produced (5 attempted).
        self.assertEqual(run["items_seen"], 5)
        # Only the 4 staged rows can be promoted.
        self.assertEqual(run["items_promoted"], fake.count_status("promoted"))
        self.assertLessEqual(run["items_promoted"], 4)


if __name__ == "__main__":
    unittest.main()
