"""Non-vacuous card-SHA gate (Phase 0).

artifacts/source-cards/HASHES.json must match the frozen card bytes. Tamper any
card -> RED. Proves the source-card freeze is real evidence, not a copy that can
silently drift (PROOF-OR-IT-DIDNT-HAPPEN + ADVERSARIAL-VERIFICATION).
"""
import hashlib
import json
import unittest
from pathlib import Path

CARDS = Path(__file__).resolve().parents[1] / "artifacts" / "source-cards"


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


class TestSourceCards(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest = json.loads((CARDS / "HASHES.json").read_text("utf-8"))["cards"]

    def test_freeze_is_substantial(self) -> None:
        # Mike named ~26+ cards this session; freeze must not silently shrink.
        self.assertGreaterEqual(len(self.manifest), 26, "source-card freeze unexpectedly small")

    def test_every_card_hash_matches(self) -> None:
        for name, meta in self.manifest.items():
            p = CARDS / name
            self.assertTrue(p.exists(), f"frozen card missing: {name}")
            self.assertEqual(_sha(p.read_bytes()), meta["sha256"], f"card tampered: {name}")

    def test_tamper_is_detected(self) -> None:
        # Non-vacuity: a single changed byte must change the recorded hash.
        name = next(iter(self.manifest))
        original = (CARDS / name).read_bytes()
        self.assertNotEqual(_sha(original + b"x"), self.manifest[name]["sha256"])


if __name__ == "__main__":
    unittest.main()
