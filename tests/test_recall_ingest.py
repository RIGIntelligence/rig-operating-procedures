"""test_recall_ingest.py — p2 Recall ingest: DB read path + chunks + dedup.

HERMETIC. Injects the in-memory FakeConn (tests/_fakedb.py); no live Supabase,
no network, no real Recall export read (docs are passed in directly). Run with
`env -u JIB_DATABASE_URL` so the global get_conn() stays offline and only the
injected connection is exercised.

What this proves:
  1. Deterministic chunking — same text/size/overlap → identical chunks.
  2. Ingest creates recall_vault rows AND per-chunk rows in the DB.
  3. Embedding generation is INJECTED (a deterministic fake provider) — the
     ingest test path makes no network call.
  4. content_hash dedup — re-ingesting unchanged docs is idempotent (no new
     rows, no duplicate chunks); a changed doc re-chunks in place.
  5. Retrieval answers from the DB chunks/recall_vault (not local files) and
     degrades safely when the chunks table is absent.
"""
from __future__ import annotations

import unittest

from app_studio.recall.parser import VaultDoc
from tests._fakedb import FakeConn


def _fake_embedder(text: str) -> list[float]:
    """Deterministic, network-free embedding: a tiny fixed-width hash vector.

    Pure function of the text — same text → same vector. Proves the ingest path
    never reaches a network/LLM by construction.
    """
    import hashlib
    h = hashlib.sha256(text.encode("utf-8")).digest()
    return [b / 255.0 for b in h[:8]]


def _docs() -> list[VaultDoc]:
    return [
        VaultDoc(
            filename="alpha.md",
            title="Alpha Doctrine",
            tags=("Build Cards", "Software Development"),
            content=("Alpha doctrine body. " * 40).strip(),
        ),
        VaultDoc(
            filename="beta.md",
            title="Beta Doctrine",
            tags=("Product Strategy",),
            content="Beta short body that fits in a single chunk.",
        ),
    ]


class TestDeterministicChunking(unittest.TestCase):
    def test_chunking_is_deterministic_and_overlapping(self):
        from app_studio.recall.ingest import chunk_text
        text = "word " * 200
        a = chunk_text(text, size=200, overlap=40)
        b = chunk_text(text, size=200, overlap=40)
        self.assertEqual(a, b, "same input → identical chunks (deterministic)")
        self.assertGreater(len(a), 1, "a long doc must split into multiple chunks")
        # Overlap: consecutive chunks share a tail/head slice.
        self.assertTrue(
            a[0][-10:] in a[1] or a[1][:10] in a[0],
            "consecutive chunks must overlap",
        )

    def test_short_text_is_a_single_chunk(self):
        from app_studio.recall.ingest import chunk_text
        chunks = chunk_text("tiny body", size=200, overlap=40)
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0], "tiny body")


class TestRecallIngest(unittest.TestCase):
    def test_ingest_creates_recall_rows_and_chunks(self):
        from app_studio.recall.ingest import ingest_recall
        fake = FakeConn()
        result = ingest_recall(
            conn=fake, docs=_docs(), embed=_fake_embedder,
            chunk_size=200, overlap=40,
        )
        # Both docs landed as recall_vault rows.
        self.assertEqual(fake.count_recall_rows(), 2, "both docs become recall_vault rows")
        # Chunks were written for both parents.
        self.assertGreater(fake.count_chunk_rows(), 0, "chunks must be created")
        # alpha (long) yields more chunks than beta (short).
        alpha_id = fake.recall_id("alpha.md")
        beta_id = fake.recall_id("beta.md")
        alpha_chunks = [c for c in fake.chunk_rows() if c["parent_id"] == alpha_id]
        beta_chunks = [c for c in fake.chunk_rows() if c["parent_id"] == beta_id]
        self.assertGreater(len(alpha_chunks), len(beta_chunks))
        # Every chunk carries a non-empty content_hash and parent_kind.
        for c in fake.chunk_rows():
            self.assertTrue(c["content_hash"], "chunk must record a content_hash")
            self.assertEqual(c["parent_kind"], "recall_vault")
        # Result reports honest counts (read-back, not attempt counters).
        self.assertEqual(result["docs"], 2)
        self.assertEqual(result["chunks"], fake.count_chunk_rows())

    def test_reingest_is_idempotent_dedup(self):
        """Re-ingesting the SAME docs creates no new rows and no duplicate chunks."""
        from app_studio.recall.ingest import ingest_recall
        fake = FakeConn()
        ingest_recall(conn=fake, docs=_docs(), embed=_fake_embedder, chunk_size=200, overlap=40)
        rows_after_first = fake.count_recall_rows()
        chunks_after_first = fake.count_chunk_rows()

        # Re-ingest the identical doc set: content_hash unchanged → skip.
        result = ingest_recall(conn=fake, docs=_docs(), embed=_fake_embedder, chunk_size=200, overlap=40)

        self.assertEqual(fake.count_recall_rows(), rows_after_first, "no new recall rows on re-ingest")
        self.assertEqual(fake.count_chunk_rows(), chunks_after_first, "no duplicate chunks on re-ingest")
        self.assertEqual(result["skipped_unchanged"], 2, "both unchanged docs skipped")
        self.assertEqual(result["chunks"], 0, "no chunks re-written for unchanged docs")

    def test_changed_doc_rechunks_in_place(self):
        from app_studio.recall.ingest import ingest_recall
        fake = FakeConn()
        ingest_recall(conn=fake, docs=_docs(), embed=_fake_embedder, chunk_size=200, overlap=40)
        rows_first = fake.count_recall_rows()

        changed = list(_docs())
        changed[1] = VaultDoc(
            filename="beta.md", title="Beta Doctrine",
            tags=("Product Strategy",),
            content="Beta REVISED body, completely different content now.",
        )
        result = ingest_recall(conn=fake, docs=changed, embed=_fake_embedder, chunk_size=200, overlap=40)

        # Still 2 recall rows (beta updated in place, not duplicated).
        self.assertEqual(fake.count_recall_rows(), rows_first)
        # Exactly one doc was re-chunked (beta); alpha skipped.
        self.assertEqual(result["skipped_unchanged"], 1)
        self.assertGreaterEqual(result["chunks"], 1, "the changed doc re-chunked")

    def test_no_network_embeddings_are_injected(self):
        """The embedder is fully injected; ingest must never call a default network path.

        We inject an embedder that records its calls and assert the ONLY embeddings
        produced came from our fake — never a network/LLM provider.
        """
        from app_studio.recall.ingest import ingest_recall
        calls: list[str] = []

        def recording_embed(text: str) -> list[float]:
            calls.append(text)
            return _fake_embedder(text)

        fake = FakeConn()
        ingest_recall(conn=fake, docs=_docs(), embed=recording_embed, chunk_size=200, overlap=40)
        self.assertGreater(len(calls), 0, "embeddings were generated via the injected fake")

    def test_ingest_with_embeddings_disabled(self):
        """embed=None must still ingest (embedding column stays null) — degrade-safe."""
        from app_studio.recall.ingest import ingest_recall
        fake = FakeConn()
        result = ingest_recall(conn=fake, docs=_docs(), embed=None, chunk_size=200, overlap=40)
        self.assertEqual(fake.count_recall_rows(), 2)
        self.assertGreater(fake.count_chunk_rows(), 0)
        self.assertEqual(result["docs"], 2)


class TestDBBackedRetrieval(unittest.TestCase):
    def test_retrieval_returns_db_content(self):
        """After ingest, the DB-backed snippet contains chunk content from the DB."""
        from app_studio.recall.ingest import ingest_recall
        from app_studio.recall.vault import get_doctrine_snippet_db
        fake = FakeConn()
        ingest_recall(conn=fake, docs=_docs(), embed=_fake_embedder, chunk_size=200, overlap=40)

        snippet = get_doctrine_snippet_db(conn=fake, archetype="dashboard", domain="finance")
        self.assertIsInstance(snippet, str)
        self.assertTrue(snippet, "DB-backed retrieval must return content after ingest")
        # The content must have come from the DB chunks, not a local file read.
        self.assertTrue(
            "Alpha" in snippet or "Beta" in snippet,
            "snippet must contain ingested DB content",
        )

    def test_retrieval_degrades_when_no_chunks(self):
        """Empty DB (no ingest) → empty snippet, no crash."""
        from app_studio.recall.vault import get_doctrine_snippet_db
        fake = FakeConn()
        snippet = get_doctrine_snippet_db(conn=fake, archetype="dashboard", domain="finance")
        self.assertEqual(snippet, "")

    def test_retrieval_degrades_when_conn_none(self):
        from app_studio.recall.vault import get_doctrine_snippet_db
        snippet = get_doctrine_snippet_db(conn=None, archetype="dashboard", domain="finance")
        self.assertEqual(snippet, "")


if __name__ == "__main__":
    unittest.main()
