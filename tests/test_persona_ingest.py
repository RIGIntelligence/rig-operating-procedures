"""test_persona_ingest — the ingestion membrane is provenance-clean and feeds grounded recall.

Proves: every ingested chunk is sourced (anchored to the artifact sha256), chunk hashes are
stable + per-chunk, ingestion is scope-bound, and what's ingested is recallable + grounded.
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from app_studio.persona import (
    LocalEvidenceStore,
    PersonaRegistry,
    governed_recall,
    ingest_file,
    ingest_text,
    spawn,
)

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "app_studio" / "persona" / "registries" / "persona_registry.yaml"

_DOC = """The Toyota Production System reduces waste through jidoka and just-in-time.

Deming's PDSA cycle drives continuous improvement.

ProofPacket binds every claim to a source by sha256."""


class TestIngestionMembrane(unittest.TestCase):
    def test_chunks_are_sourced_and_scoped(self) -> None:
        store = LocalEvidenceStore()
        chunks = ingest_text(_DOC, source_kind="book", source_pointer="book://lean/ch1",
                             store=store, scope="experts/coder-generator/experience_library")
        self.assertEqual(len(chunks), 3)
        for ch in chunks:
            self.assertTrue(ch.claim.grounded)               # every chunk sourced
            self.assertEqual(ch.source_pointer, "book://lean/ch1")
            self.assertEqual(len(ch.chunk_sha256), 64)

    def test_chunk_hashes_are_per_chunk_and_stable(self) -> None:
        store = LocalEvidenceStore()
        a = ingest_text(_DOC, source_kind="book", source_pointer="b://x", store=store, scope="s")
        b = ingest_text(_DOC, source_kind="book", source_pointer="b://x",
                        store=LocalEvidenceStore(), scope="s")
        self.assertEqual([c.chunk_sha256 for c in a], [c.chunk_sha256 for c in b])  # stable
        self.assertEqual(len({c.chunk_sha256 for c in a}), 3)                        # per-chunk

    def test_ingested_then_recallable_grounded(self) -> None:
        reg = PersonaRegistry.load(REGISTRY)
        persona = spawn("coder-generator", reg)
        store = LocalEvidenceStore()
        ingest_text(_DOC, source_kind="book", source_pointer="book://lean/ch1",
                    store=store, scope=persona.harness.memory_scope)
        out = governed_recall(persona, store, "ProofPacket", query_type="build")
        self.assertEqual(len(out), 1)
        self.assertTrue(out[0].grounded)

    def test_ingest_file_from_receptacle(self) -> None:
        store = LocalEvidenceStore()
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "sop.md"
            f.write_text(_DOC, encoding="utf-8")
            chunks = ingest_file(f, source_kind="sop", store=store, scope="s")
            self.assertEqual(len(chunks), 3)
            self.assertEqual(f.read_text(encoding="utf-8"), _DOC)  # one-way: source unmutated

    def test_missing_receptacle_file_raises(self) -> None:
        with self.assertRaises(FileNotFoundError):
            ingest_file("/nope/missing.md", source_kind="sop",
                        store=LocalEvidenceStore(), scope="s")


if __name__ == "__main__":
    unittest.main()
