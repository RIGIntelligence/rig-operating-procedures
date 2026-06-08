"""test_persona_persistent — durable evidence survives processes + stays scope-partitioned.

PersistentEvidenceStore writes grounded claims to disk per scope; a fresh store instance reads
them back (durability), different scopes never bleed (firewall at storage), and unsourced claims
never persist.
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from app_studio.persona import Claim, PersistentEvidenceStore, Source, UnsourcedClaim


def _src() -> Source:
    return Source.of("brand", "repo://mike-personal-brand/07-voice.md", content=b"voice")


class TestPersistentStore(unittest.TestCase):
    def test_durable_across_instances(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            PersistentEvidenceStore(root=root).put("experts/x", Claim("the median is the enemy", _src()))
            # a brand-new store instance reads it back from disk
            out = PersistentEvidenceStore(root=root).get("experts/x", "median")
            self.assertEqual(len(out), 1)
            self.assertTrue(out[0].grounded)
            self.assertEqual(out[0].source.pointer, "repo://mike-personal-brand/07-voice.md")

    def test_scopes_partitioned(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            s = PersistentEvidenceStore(root=root)
            s.put("experts/ghostwriter", Claim("deviation is the answer", _src()))
            s.put("experts/chief", Claim("Friday exec report", _src()))
            self.assertEqual(len(s.get("experts/ghostwriter", "deviation")), 1)
            self.assertEqual(s.get("experts/chief", "deviation"), [])  # no bleed across scopes

    def test_unsourced_never_persists(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(UnsourcedClaim):
                PersistentEvidenceStore(root=Path(d)).put("experts/x", Claim("vibe", None))


if __name__ == "__main__":
    unittest.main()
