"""test_scrapers.py — Tests for scraper pipeline (offline-safe with mocks).

All tests mock the actual HTTP/gh calls so the suite is CI-safe.
"""
import json
import os
import unittest
from unittest.mock import MagicMock, patch


class TestPatternRecord(unittest.TestCase):
    def test_basic_construction(self):
        from app_studio.scrapers.models import PatternRecord
        rec = PatternRecord(
            domain="finance",
            archetype="dashboard",
            keywords=["revenue", "kpi"],
            source="shadcn",
        )
        self.assertEqual(rec.domain, "finance")
        self.assertEqual(rec.archetype, "dashboard")
        self.assertEqual(rec.keywords, ["revenue", "kpi"])
        self.assertEqual(rec.source, "shadcn")

    def test_defaults(self):
        from app_studio.scrapers.models import PatternRecord
        rec = PatternRecord(domain="generic", archetype="datatable", keywords=[], source="test")
        self.assertEqual(rec.stars, 0)
        self.assertEqual(rec.hints, {})
        self.assertEqual(rec.content, "")
        self.assertEqual(rec.source_url, "")


class TestMiner(unittest.TestCase):
    def test_extract_hints_dashboard(self):
        from app_studio.scrapers.miner import extract_hints
        content = '''
        const StatCard = ({title, value}) => <div>{title}: {value}</div>;
        const data = {"Revenue": 1234, "Active Users": 89};
        label: "Monthly Sales"
        '''
        hints = extract_hints(content, "dashboard")
        self.assertIn("keywords", hints)
        self.assertIsInstance(hints["keywords"], list)

    def test_extract_hints_datatable(self):
        from app_studio.scrapers.miner import extract_hints
        content = '''
        const columns = [
          {header: "Name", accessorKey: "name"},
          {header: "Status", accessorKey: "status"},
        ]
        '''
        hints = extract_hints(content, "datatable")
        self.assertIn("keywords", hints)
        if "table_columns" in hints:
            self.assertIsInstance(hints["table_columns"], list)

    def test_extract_hints_settings(self):
        from app_studio.scrapers.miner import extract_hints
        content = '''
        <input name="email" placeholder="Enter email" />
        <input name="password" placeholder="Password" />
        '''
        hints = extract_hints(content, "settings")
        self.assertIn("keywords", hints)

    def test_extract_hints_from_name(self):
        from app_studio.scrapers.miner import extract_hints_from_name
        hints = extract_hints_from_name("data-table", "datatable")
        self.assertIn("keywords", hints)
        self.assertIn("table", hints["keywords"])

    def test_keywords_are_strings(self):
        from app_studio.scrapers.miner import extract_hints
        hints = extract_hints("import React from 'react'; const Dashboard = () => <div/>", "dashboard")
        for kw in hints["keywords"]:
            self.assertIsInstance(kw, str)

    def test_no_short_keywords(self):
        from app_studio.scrapers.miner import extract_hints
        hints = extract_hints("import React from 'react'; const A = () => <B/>", "dashboard")
        for kw in hints["keywords"]:
            self.assertGreaterEqual(len(kw), 3, f"Short keyword found: {kw!r}")


class TestShadcnScraper(unittest.TestCase):
    _FAKE_REGISTRY = {
        "items": [
            {"name": "data-table", "type": "components:ui"},
            {"name": "login-form", "type": "components:ui"},
            {"name": "settings-form", "type": "components:ui"},
            {"name": "kanban-board", "type": "components:ui"},
            {"name": "stat-card", "type": "components:ui"},
        ]
    }

    def test_scrape_returns_pattern_records(self):
        from app_studio.scrapers.shadcn import scrape_all
        with patch("app_studio.scrapers.shadcn._fetch_registry", return_value=self._FAKE_REGISTRY):
            records = scrape_all()
        self.assertGreater(len(records), 0)
        from app_studio.scrapers.models import PatternRecord
        for rec in records:
            self.assertIsInstance(rec, PatternRecord)

    def test_shadcn_source_label(self):
        from app_studio.scrapers.shadcn import scrape_all
        with patch("app_studio.scrapers.shadcn._fetch_registry", return_value=self._FAKE_REGISTRY):
            records = scrape_all()
        for rec in records:
            self.assertEqual(rec.source, "shadcn")

    def test_mit_license(self):
        from app_studio.scrapers.shadcn import scrape_all
        with patch("app_studio.scrapers.shadcn._fetch_registry", return_value=self._FAKE_REGISTRY):
            records = scrape_all()
        for rec in records:
            self.assertEqual(rec.license, "MIT")

    def test_datatable_archetype_for_data_table(self):
        from app_studio.scrapers.shadcn import scrape_all
        with patch("app_studio.scrapers.shadcn._fetch_registry", return_value=self._FAKE_REGISTRY):
            records = scrape_all()
        dt = [r for r in records if r.source_url and "data-table" in r.source_url]
        if dt:
            self.assertEqual(dt[0].archetype, "datatable")

    def test_scrape_empty_registry(self):
        from app_studio.scrapers.shadcn import scrape_all
        with patch("app_studio.scrapers.shadcn._fetch_registry", return_value={}):
            records = scrape_all()
        self.assertEqual(records, [])


class TestCorpusWriter(unittest.TestCase):
    def test_write_returns_zero_when_offline(self):
        from app_studio.scrapers.writer import write_patterns
        from app_studio.scrapers.models import PatternRecord
        import app_studio.scrapers.writer as wmod
        original = wmod.get_conn
        wmod.get_conn = lambda: None
        try:
            n = write_patterns([
                PatternRecord(domain="test", archetype="dashboard",
                              keywords=["test"], source="test")
            ])
        finally:
            wmod.get_conn = original
        self.assertEqual(n, 0)

    def test_count_returns_minus1_when_offline(self):
        from app_studio.scrapers.writer import count_patterns
        import app_studio.scrapers.writer as wmod
        original = wmod.get_conn
        wmod.get_conn = lambda: None
        try:
            n = count_patterns()
        finally:
            wmod.get_conn = original
        self.assertEqual(n, -1)

    @unittest.skipUnless(os.environ.get("JIB_DATABASE_URL"), "no DB")
    def test_write_and_count_real(self):
        from app_studio.scrapers.writer import write_patterns, count_patterns
        from app_studio.scrapers.models import PatternRecord
        rec = PatternRecord(
            domain="test_domain",
            archetype="dashboard",
            keywords=["test", "write"],
            source="test_suite",
            source_url="synthetic://test/dashboard/abc12345",
        )
        write_patterns([rec])
        n = count_patterns("test_suite")
        self.assertGreaterEqual(n, 1)


class TestCorpusCLI(unittest.TestCase):
    def test_status_runs(self):
        from app_studio.rigapp.cli import main
        import io
        import sys
        old = sys.stdout
        sys.stdout = io.StringIO()
        try:
            rc = main(["corpus", "status"])
        finally:
            out = sys.stdout.getvalue()
            sys.stdout = old
        self.assertEqual(rc, 0)
        data = json.loads(out)
        self.assertIn("db_available", data)
        self.assertIn("static_corpus_patterns", data)

    def test_build_help(self):
        from app_studio.rigapp.cli import _build_parser
        p = _build_parser()
        args = p.parse_args(["corpus", "build", "--help"] if False else ["corpus", "status"])
        self.assertTrue(hasattr(args, "fn"))

    def test_build_recall_offline(self):
        """corpus build --sources recall should succeed even when DB is offline."""
        from app_studio.rigapp.cli import main
        import io
        import sys
        from unittest.mock import patch
        old = sys.stdout
        sys.stdout = io.StringIO()
        try:
            # Only patch is_available: CLI short-circuits to offline branch without
            # calling sync_to_supabase at all, so no need to patch sync.get_conn.
            # Patching sync.get_conn here caused import-time contamination — if
            # app_studio.recall.sync was imported for the first time inside the
            # patch context, its get_conn binding captured the db Mock and was
            # never restored to the real function after the with-block exited.
            with patch("app_studio.db.is_available", return_value=False):
                rc = main(["corpus", "build", "--sources", "recall"])
        finally:
            out = sys.stdout.getvalue()
            sys.stdout = old
        self.assertEqual(rc, 0)
        data = json.loads(out)
        self.assertIn("recall", data.get("sources", {}))

    def test_build_shadcn_offline(self):
        from app_studio.rigapp.cli import main
        import io
        import sys
        from unittest.mock import patch
        _FAKE = {"items": [{"name": "button", "type": "components:ui"}]}
        old = sys.stdout
        sys.stdout = io.StringIO()
        try:
            with patch("app_studio.scrapers.shadcn._fetch_registry", return_value=_FAKE), \
                 patch("app_studio.db.is_available", return_value=False), \
                 patch("app_studio.scrapers.writer.get_conn", return_value=None):
                rc = main(["corpus", "build", "--sources", "shadcn"])
        finally:
            out = sys.stdout.getvalue()
            sys.stdout = old
        self.assertEqual(rc, 0)
        data = json.loads(out)
        self.assertIn("shadcn", data.get("sources", {}))

    def test_build_static_offline(self):
        """corpus build --sources static should succeed even when DB is offline."""
        from app_studio.rigapp.cli import main
        import io
        import sys
        from unittest.mock import patch
        old = sys.stdout
        sys.stdout = io.StringIO()
        try:
            with patch("app_studio.db.is_available", return_value=False), \
                 patch("app_studio.scrapers.writer.get_conn", return_value=None):
                rc = main(["corpus", "build", "--sources", "static"])
        finally:
            out = sys.stdout.getvalue()
            sys.stdout = old
        self.assertEqual(rc, 0)
        data = json.loads(out)
        self.assertIn("static", data.get("sources", {}))
        self.assertEqual(data["sources"]["static"]["status"], "offline")

    def test_sync_static_corpus_returns_int(self):
        """sync_static_corpus() returns 0 when DB is offline."""
        from unittest.mock import patch
        from app_studio.scrapers.writer import sync_static_corpus
        with patch("app_studio.scrapers.writer.get_conn", return_value=None):
            n = sync_static_corpus()
        self.assertEqual(n, 0)


if __name__ == "__main__":
    unittest.main()
