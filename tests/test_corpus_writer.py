"""test_corpus_writer.py — Writer honesty: SAVEPOINT isolation + read-back counts.

Hermetic. Injects a fake in-memory connection (tests/_fakedb.py) via the existing
patch seam (app_studio.scrapers.writer.get_conn). No live Supabase required.

Regression target (the documented bug):
  Old writer wrapped the whole batch in one try; one bad record -> conn.rollback()
  discarded EVERY record, yet write_patterns still returned the Python attempt
  counter (a positive "success" count over an empty table). That is fake-green.

The fixed writer must:
  1. Wrap each record in its OWN SAVEPOINT so a bad record is skipped, not the batch.
  2. Report inserted/updated/failed by READING BACK from the DB, never from a loop
     attempt counter.
  3. Never leak the DSN/connection string into a logged exception.
"""
import logging
import unittest

# Import the target module BEFORE any patching (lesson from test_scrapers.py:210):
# importing inside a patch context can permanently rebind module globals.
import app_studio.scrapers.writer as wmod
from app_studio.scrapers.models import PatternRecord

from tests._fakedb import FakeConn


def _records(n: int) -> list:
    return [
        PatternRecord(
            domain="finance",
            archetype="dashboard",
            keywords=[f"kw{i}", "revenue"],
            source="testsrc",
            source_url=f"synthetic://testsrc/dashboard/{i:08d}",
            content=f"pattern {i}",
        )
        for i in range(n)
    ]


class TestWriterSavepointAndReadback(unittest.TestCase):
    def test_planted_bad_record_savepoint_and_readback(self):
        """One poisoned record must NOT roll back the whole batch.

        Plant a failure at record index 2 of 5. The good records (0,1,3,4) must
        persist, and the reported counts must equal a DB read-back (4 committed),
        not the attempt counter (which would be 5) and not 0 (full rollback).
        """
        records = _records(5)
        fake = FakeConn(raise_on_indices={2})

        original = wmod.get_conn
        wmod.get_conn = lambda: fake
        try:
            result = wmod.write_patterns(records)
        finally:
            wmod.get_conn = original

        # Read-back truth: 4 of 5 records actually committed.
        committed = fake._count_rag(None, "SELECT COUNT(*) FROM rag_patterns")
        self.assertEqual(committed, 4, "good records must survive a poisoned sibling")

        # The poisoned record's source_url must be absent (it was rolled back).
        self.assertNotIn(
            "synthetic://testsrc/dashboard/00000002", fake._store,
            "the bad record must not have persisted",
        )
        # The good records must be present.
        self.assertIn("synthetic://testsrc/dashboard/00000000", fake._store)
        self.assertIn("synthetic://testsrc/dashboard/00000004", fake._store)

        # The connection must have COMMITTED (not rolled the whole batch back).
        self.assertTrue(fake.committed, "the batch must commit, not full-rollback")

        # Reported counts must be truthful (read-back), not attempt counters.
        total = _result_total(result)
        failed = _result_failed(result)
        self.assertEqual(total, 4, "reported written count must equal DB read-back (4)")
        self.assertEqual(failed, 1, "exactly one record must be reported as failed")
        # Crucially NOT the attempt count of 5, and NOT 0.
        self.assertNotEqual(total, 5, "must not report the attempt counter as success")
        self.assertNotEqual(total, 0, "must not report a full rollback when 4 survived")

    def test_all_good_records_readback(self):
        """No failures -> read-back equals the batch size."""
        records = _records(3)
        fake = FakeConn()
        original = wmod.get_conn
        wmod.get_conn = lambda: fake
        try:
            result = wmod.write_patterns(records)
        finally:
            wmod.get_conn = original
        self.assertEqual(_result_total(result), 3)
        self.assertEqual(_result_failed(result), 0)
        self.assertEqual(len(fake._store), 3)

    def test_offline_still_returns_zero(self):
        """Preserve the existing offline contract: get_conn() is None -> 0."""
        original = wmod.get_conn
        wmod.get_conn = lambda: None
        try:
            result = wmod.write_patterns(_records(2))
        finally:
            wmod.get_conn = original
        self.assertEqual(_result_total(result), 0)

    def test_dsn_never_logged_on_exception(self):
        """A logged exception must never contain the DB connection string."""
        secret_dsn = "postgresql://user:SUPERSECRET@db.example.com:5432/jib"

        class ExplodingConn(FakeConn):
            def cursor(self):
                # Raise an error whose text embeds the DSN, simulating a driver
                # error that includes the connection string.
                raise RuntimeError(f"connection failed for {secret_dsn}")

        fake = ExplodingConn()
        original = wmod.get_conn
        wmod.get_conn = lambda: fake
        with self.assertLogs("app_studio.scrapers.writer", level="DEBUG") as cm:
            wmod.get_conn = lambda: fake
            try:
                wmod.write_patterns(_records(1))
            finally:
                wmod.get_conn = original
        joined = "\n".join(cm.output)
        self.assertNotIn("SUPERSECRET", joined, "DSN password must never be logged")
        self.assertNotIn(secret_dsn, joined, "full DSN must never be logged")


def _result_total(result) -> int:
    """Accept either an int (back-compat) or a dict with written/inserted counts."""
    if isinstance(result, int):
        return result
    if isinstance(result, dict):
        for k in ("written", "committed", "total", "inserted_plus_updated"):
            if k in result:
                return int(result[k])
        # inserted + updated fallback
        return int(result.get("inserted", 0)) + int(result.get("updated", 0))
    # object with attributes
    for k in ("written", "committed", "total"):
        if hasattr(result, k):
            return int(getattr(result, k))
    raise AssertionError(f"cannot read total from result: {result!r}")


def _result_failed(result) -> int:
    # When write_patterns keeps its back-compat int return, the failed breakdown
    # is published on the function attribute last_result.
    if isinstance(result, int):
        f = wmod.write_patterns.last_result.get("failed", [])
        return len(f) if isinstance(f, (list, tuple)) else int(f)
    if isinstance(result, dict):
        f = result.get("failed", 0)
        return len(f) if isinstance(f, (list, tuple)) else int(f)
    if hasattr(result, "failed"):
        f = getattr(result, "failed")
        return len(f) if isinstance(f, (list, tuple)) else int(f)
    return 0


if __name__ == "__main__":
    unittest.main()
