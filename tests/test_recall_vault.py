"""test_recall_vault.py — Tests for Recall vault parser, vault, and sync.

Offline-safe: DB sync tests skip when JIB_DATABASE_URL is unset or DB is down.
Parser tests use the real Recall export path (or a temp dir fallback).
"""
import os
import tempfile
import textwrap
import unittest
from pathlib import Path


class TestVaultDocParser(unittest.TestCase):
    def _make_export(self, tmp: str, docs: dict[str, str]) -> Path:
        p = Path(tmp)
        for fname, content in docs.items():
            (p / fname).write_text(content, encoding="utf-8")
        return p

    def test_parse_doc_with_frontmatter(self):
        from app_studio.recall.parser import parse_doc
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "test.md"
            md.write_text(textwrap.dedent("""\
                ---
                title: My Test Doc
                tags:
                  - "Build Cards"
                  - "Software Development"
                createdAt: Mon Jun 09 2026
                ---

                ## Body
                This is the body content.
                > A doctrine quote.
            """), encoding="utf-8")
            doc = parse_doc(md)
        self.assertEqual(doc.title, "My Test Doc")
        self.assertIn("Build Cards", doc.tags)
        self.assertIn("Software Development", doc.tags)
        self.assertIn("Body", doc.content)

    def test_parse_doc_no_frontmatter(self):
        from app_studio.recall.parser import parse_doc
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "plain.md"
            md.write_text("# Just a title\nBody text.", encoding="utf-8")
            doc = parse_doc(md)
        self.assertIn("plain", doc.title)
        self.assertIn("Body text", doc.content)

    def test_iter_docs_empty_dir(self):
        from app_studio.recall.parser import iter_docs
        with tempfile.TemporaryDirectory() as tmp:
            docs = list(iter_docs(Path(tmp)))
        self.assertEqual(docs, [])

    def test_iter_docs_missing_dir(self):
        from app_studio.recall.parser import iter_docs
        docs = list(iter_docs(Path("/nonexistent/path/does/not/exist")))
        self.assertEqual(docs, [])

    def test_load_all_returns_list(self):
        from app_studio.recall.parser import load_all
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "a.md").write_text("---\ntitle: A\ntags:\n  - \"Tag\"\n---\nbody", encoding="utf-8")
            (Path(tmp) / "b.md").write_text("# B\nbody2", encoding="utf-8")
            docs = load_all(Path(tmp))
        self.assertEqual(len(docs), 2)

    def test_tags_are_tuple(self):
        from app_studio.recall.parser import parse_doc
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "t.md"
            md.write_text("---\ntitle: T\ntags:\n  - \"X\"\n  - \"Y\"\n---\nbody", encoding="utf-8")
            doc = parse_doc(md)
        self.assertIsInstance(doc.tags, tuple)


class TestVaultSnippetGen(unittest.TestCase):
    def _make_vault(self, tmp: str) -> Path:
        p = Path(tmp)
        # Simulate Vehicle Card 2 (always-include)
        (p / "Vehicle Card 2.md").write_text(textwrap.dedent("""\
            ---
            title: AUTHORED EXPERIENCE — Vehicle Card 2: The Experience IS the App
            tags:
              - "Build Cards"
              - "Authored Experience"
            ---
            > The EXPERIENCE is the app.
            - **Arc**: competence/confidence curve.
            - **Contract**: product tone contract.
        """), encoding="utf-8")
        # Simulate HERMES BUILD CARD (always-include)
        (p / "HERMES BUILD CARD.md").write_text(textwrap.dedent("""\
            ---
            title: HERMES APPLICATION BUILD CARD — The Shipped Transformation IS the Build
            tags:
              - "Build Cards"
              - "Software Development"
            ---
            > The shipped transformation is the build.
            - **Capability Gate**: ships meaningful capability.
        """), encoding="utf-8")
        # Extra doc (not always-include)
        (p / "other.md").write_text(textwrap.dedent("""\
            ---
            title: Some Other Card
            tags:
              - "Design Studio"
            ---
            Some other content.
        """), encoding="utf-8")
        return p

    def test_snippet_not_empty_with_vault(self):
        from app_studio.recall.vault import get_doctrine_snippet, load_vault
        load_vault.cache_clear()
        with tempfile.TemporaryDirectory() as tmp:
            export_dir = self._make_vault(tmp)
            # Patch the parser to load from our tmp dir
            import app_studio.recall.vault as vmod
            original_load = vmod.load_all

            def patched_load():
                from app_studio.recall.parser import load_all
                return load_all(export_dir)

            vmod.load_all = patched_load
            load_vault.cache_clear()
            try:
                snippet = get_doctrine_snippet(archetype="dashboard")
            finally:
                vmod.load_all = original_load
                load_vault.cache_clear()
        self.assertIsInstance(snippet, str)
        self.assertGreater(len(snippet), 10)

    def test_snippet_empty_when_no_docs(self):
        from app_studio.recall.vault import get_doctrine_snippet, load_vault
        import app_studio.recall.vault as vmod
        original_load = vmod.load_all
        vmod.load_all = lambda: []
        load_vault.cache_clear()
        try:
            snippet = get_doctrine_snippet()
        finally:
            vmod.load_all = original_load
            load_vault.cache_clear()
        self.assertEqual(snippet, "")

    def test_snippet_contains_always_include(self):
        from app_studio.recall.vault import get_doctrine_snippet, load_vault
        import app_studio.recall.vault as vmod
        import app_studio.recall.parser as pmod
        original_load = vmod.load_all
        with tempfile.TemporaryDirectory() as tmp:
            export_dir = self._make_vault(tmp)

            def patched():
                return pmod.load_all(export_dir)

            vmod.load_all = patched
            load_vault.cache_clear()
            try:
                snippet = get_doctrine_snippet()
            finally:
                vmod.load_all = original_load
                load_vault.cache_clear()
        self.assertIn("Vehicle Card 2", snippet)


class TestRecallSync(unittest.TestCase):
    def _db_available(self) -> bool:
        from app_studio.db import is_available
        return is_available()

    def test_sync_returns_zero_when_offline(self):
        from app_studio.recall.sync import sync_to_supabase
        import app_studio.recall.sync as smod
        original = smod.get_conn
        smod.get_conn = lambda: None
        try:
            n = sync_to_supabase(docs=[])
        finally:
            smod.get_conn = original
        self.assertEqual(n, 0)

    def test_count_in_db_minus1_when_offline(self):
        from app_studio.recall.sync import count_in_db
        import app_studio.recall.sync as smod
        original = smod.get_conn
        smod.get_conn = lambda: None
        try:
            n = count_in_db()
        finally:
            smod.get_conn = original
        self.assertEqual(n, -1)

    @unittest.skipUnless(os.environ.get("JIB_DATABASE_URL"), "no DB")
    def test_sync_real_docs(self):
        from app_studio.recall.sync import sync_to_supabase, count_in_db
        from app_studio.recall.parser import VaultDoc
        docs = [VaultDoc(
            filename="_test_sync_doc.md",
            title="Test Sync Doc",
            tags=("Test",),
            content="test content",
        )]
        n = sync_to_supabase(docs)
        self.assertGreaterEqual(n, 1)
        total = count_in_db()
        self.assertGreater(total, 0)


class TestRealRecallExport(unittest.TestCase):
    """Smoke test against the real Recall export — skips if not present."""

    EXPORT_DIR = Path.home() / "Downloads" / "Recall_export_2026-06-09T21-54-09"

    @unittest.skipUnless(
        (Path.home() / "Downloads" / "Recall_export_2026-06-09T21-54-09").exists(),
        "Recall export not present"
    )
    def test_load_all_real_docs(self):
        from app_studio.recall.parser import load_all
        docs = load_all(self.EXPORT_DIR)
        self.assertGreaterEqual(len(docs), 10)

    @unittest.skipUnless(
        (Path.home() / "Downloads" / "Recall_export_2026-06-09T21-54-09").exists(),
        "Recall export not present"
    )
    def test_vehicle_card_2_is_present(self):
        from app_studio.recall.parser import load_all
        docs = load_all(self.EXPORT_DIR)
        titles = [d.title for d in docs]
        vc2 = [t for t in titles if "Vehicle Card 2" in t]
        self.assertEqual(len(vc2), 1)

    @unittest.skipUnless(
        (Path.home() / "Downloads" / "Recall_export_2026-06-09T21-54-09").exists(),
        "Recall export not present"
    )
    def test_all_docs_have_content(self):
        from app_studio.recall.parser import load_all
        docs = load_all(self.EXPORT_DIR)
        for doc in docs:
            self.assertIsInstance(doc.content, str, f"{doc.filename} has no content")


if __name__ == "__main__":
    unittest.main()
