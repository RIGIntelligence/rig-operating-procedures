"""test_migrate_runner.py — fill-the-brain: the forward-only migration runner.

HERMETIC. Reuses tests/_fakedb.py (extended with a schema_migrations version
ledger + a faithful model of the grandfather UPDATE). NO live DB, NO network.
The runner's apply / status / idempotent-reapply paths are exercised entirely
against the injected FakeConn.

ABSOLUTE CONSTRAINT under test: the runner is the ONLY way migrations are
applied, it is forward-only and idempotent, and applying the full set must NEVER
reduce the count of rows visible to the promoted-only retriever (THE GRANDFATHER
invariant — the legacy corpus must survive the introduction of the status column).

What the runner MUST prove (each planted-failure-verified):
  1. OFFLINE = NO-OP. With no connection (offline), migrate is a clean no-op,
     exit 0, applies nothing, and reports zero applied.
  2. IDEMPOTENT RE-APPLY. Running migrate twice applies each file exactly once;
     the second run is a no-op (applied=[]), and schema_migrations is unchanged.
  3. STATUS LISTS PENDING WITHOUT APPLYING. `--status` reports applied vs pending
     and applies NOTHING (schema_migrations untouched, no data mutated).
  4. THE GRANDFATHER. A fake DB preloaded with legacy rows that predate the
     status column: after migrate, EVERY legacy row is 'promoted' and visible to
     the promoted-only retriever — the visible count does NOT drop.
"""
from __future__ import annotations

import unittest

from app_studio import migrations
from tests._fakedb import FakeConn


def _legacy_rows(n: int):
    """n pre-existing rag_patterns rows in the LEGACY shape — no status column.

    These model the corpus that existed BEFORE migration 0002 introduced status.
    The grandfather migration must make them all visible (promoted), not hide them.
    """
    rows = []
    for i in range(n):
        rows.append({
            "domain": "finance",
            "archetype": "dashboard",
            "keywords": ["kw", "revenue"],
            "source": "legacy",
            "source_url": f"legacy://corpus/{i:08d}",
            "license": "MIT",
            "stars": 1000,
            "hints": {},
            "content": f"legacy pattern {i}",
            # NOTE: deliberately NO "status" key — these predate migration 0002.
        })
    return rows


def _promoted_visible_count(conn) -> int:
    """How many rows the promoted-only retriever can see (status='promoted')."""
    cur = conn.cursor()
    cur.execute(
        "SELECT domain, archetype, keywords, hints, 0.0 FROM rag_patterns "
        "WHERE status='promoted'"
    )
    return len(cur.fetchall())


class TestOfflineNoOp(unittest.TestCase):
    def test_offline_is_clean_noop_exit_zero(self):
        """With no connection the runner applies nothing and reports a clean no-op."""
        result = migrations.migrate(conn=None)
        self.assertTrue(result["offline"])
        self.assertEqual(result["applied"], [])
        self.assertEqual(result["exit_code"], 0)


class TestIdempotentReapply(unittest.TestCase):
    def test_second_run_is_a_noop(self):
        """Running migrate twice applies each file once; the second run is empty."""
        fake = FakeConn()

        first = migrations.migrate(conn=fake)
        self.assertGreater(len(first["applied"]), 0, "first run applies the pending files")
        applied_versions = set(first["applied"])

        # Every shipped migration file is now recorded as applied.
        recorded = set(migrations.applied_versions(fake))
        self.assertEqual(recorded, applied_versions)

        # Re-apply: nothing new is applied, the ledger is unchanged.
        second = migrations.migrate(conn=fake)
        self.assertEqual(second["applied"], [], "a re-apply must apply NOTHING")
        self.assertEqual(set(migrations.applied_versions(fake)), applied_versions)


class TestStatusListsPendingWithoutApplying(unittest.TestCase):
    def test_status_reports_pending_and_applies_nothing(self):
        """--status lists applied vs pending and mutates NOTHING."""
        fake = FakeConn()
        st = migrations.status(conn=fake)

        # Before any apply: everything is pending, nothing applied.
        self.assertEqual(st["applied"], [])
        self.assertGreater(len(st["pending"]), 0)
        # And status itself recorded no migration in the ledger.
        self.assertEqual(migrations.applied_versions(fake), [])

        # Plant-failure: prove status would have caught a partial apply. Apply the
        # first migration, then status must show it applied and the rest pending.
        all_versions = [v for v, _ in migrations.discover()]
        # Manually mark only the first as applied to simulate a partial state.
        migrations._record_applied(fake, all_versions[0])
        fake.commit()
        st2 = migrations.status(conn=fake)
        self.assertIn(all_versions[0], st2["applied"])
        self.assertNotIn(all_versions[0], st2["pending"])
        self.assertEqual(len(st2["applied"]) + len(st2["pending"]), len(all_versions))


class TestGrandfather(unittest.TestCase):
    def test_legacy_rows_are_grandfathered_visible_after_migrate(self):
        """THE GRANDFATHER: legacy rows survive migration as 'promoted' (visible).

        Preload a fake DB with legacy rows that have NO status column. The
        retriever (promoted-only) sees ZERO before the grandfather runs. After
        migrate, ALL legacy rows are 'promoted' and the visible count does NOT
        drop — it rises from 0 to the full legacy count.
        """
        legacy = _legacy_rows(5)
        fake = FakeConn(seed_rows=legacy, legacy_no_status=True)

        # Total legacy rows present (independent of status).
        total_before = fake._count_rag((), "SELECT COUNT(*) FROM rag_patterns")
        self.assertEqual(total_before, 5)

        # The promoted-only retriever sees NONE of them before grandfathering
        # (a legacy row with no status is NOT 'promoted').
        self.assertEqual(_promoted_visible_count(fake), 0)

        result = migrations.migrate(conn=fake)
        self.assertEqual(result["exit_code"], 0)

        # INVARIANT: the migration did not DROP any row.
        total_after = fake._count_rag((), "SELECT COUNT(*) FROM rag_patterns")
        self.assertEqual(total_after, total_before, "migration must not drop rows")

        # GRANDFATHER: every legacy row is now promoted and visible.
        self.assertEqual(fake.count_status("promoted"), 5)
        self.assertEqual(
            _promoted_visible_count(fake), 5,
            "the visible (promoted) count must NOT drop — legacy corpus survives",
        )

    def test_freshly_scraped_rows_still_stage_not_auto_promote(self):
        """The grandfather is a ONE-TIME backfill: NEW staged rows stay staged.

        After grandfathering the legacy corpus, a freshly-scraped 'staged' row
        inserted AFTER the migration must remain 'staged' (invisible), not be
        swept up. The grandfather UPDATE runs once at migrate time, not on a
        watch trigger.
        """
        legacy = _legacy_rows(2)
        fake = FakeConn(seed_rows=legacy, legacy_no_status=True)
        migrations.migrate(conn=fake)
        self.assertEqual(fake.count_status("promoted"), 2)

        # A new scrape lands a 'staged' row AFTER the migration.
        cur = fake.cursor()
        cur.execute(
            "INSERT INTO rag_patterns (domain, archetype, keywords, source, "
            "source_url, license, stars, hints, content, status, sensitivity, "
            "content_hash, kind, keywords_tsv) VALUES "
            "(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s, to_tsvector(%s))",
            ("crm", "table", ["k"], "shadcn", "synthetic://new/1", "MIT", 10,
             "{}", "new", "staged", "internal", "h", "table", "k"),
        )
        fake.commit()

        # The new row is staged (invisible); the legacy two stay promoted.
        self.assertEqual(fake.count_status("staged"), 1)
        self.assertEqual(fake.count_status("promoted"), 2)
        self.assertEqual(_promoted_visible_count(fake), 2)


class TestMigrateCliOffline(unittest.TestCase):
    """The `rigapp db migrate` verb is wired and offline-safe (no live DB)."""

    def test_cli_migrate_offline_is_noop_exit_zero(self):
        import os
        from app_studio.rigapp import cli

        # Force offline: clear JIB_DATABASE_URL so get_conn() returns None.
        saved = os.environ.pop("JIB_DATABASE_URL", None)
        try:
            rc = cli.main(["db", "migrate"])
            self.assertEqual(rc, 0)
            rc_status = cli.main(["db", "migrate", "--status"])
            self.assertEqual(rc_status, 0)
        finally:
            if saved is not None:
                os.environ["JIB_DATABASE_URL"] = saved


if __name__ == "__main__":
    unittest.main()
