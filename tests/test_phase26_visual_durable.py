"""Phase 26 — the visual seal is DURABLE: its binding record persists to disk and re-verifies
from disk alone, independent of the ephemeral run that produced it.

Non-vacuous: after a clean capture + manifest write, `verify_visual_manifest` is (True, []). Tamper
a sealed screenshot on disk → it flips to (True, [mismatch]) — RED. Restore → green again. With no
manifest, it is an honest (False, unavailable), never a fake pass.
"""
import json
import tempfile
import unittest
from pathlib import Path

from app_studio.process.visual_proof import (
    VISUAL_MANIFEST,
    VisualProof,
    VisualProofRequest,
    capture_visual_proof,
    load_visual_manifest,
    verify_visual_manifest,
    write_visual_manifest,
)

_PNG = b"\x89PNG\r\n\x1a\n" + b"real-screenshot-bytes-" * 8       # real bytes (not a browser, but bound)
_TRACE = json.dumps({"engine": "fake/test", "steps": []}).encode("utf-8")


def _fake_capture(_req: VisualProofRequest) -> tuple[bytes, bytes]:
    return _PNG, _TRACE


class TestVisualDurable(unittest.TestCase):
    def _capture_two(self, mission: Path) -> dict[str, VisualProof]:
        proofs = {
            pid: capture_visual_proof(VisualProofRequest(pid, target="http://x/"), mission, capture_fn=_fake_capture)
            for pid in ("proc-a", "proc-b")
        }
        write_visual_manifest(mission, proofs)
        return proofs

    def test_manifest_persists_and_reverifies_from_disk(self):
        with tempfile.TemporaryDirectory() as d:
            mission = Path(d)
            self._capture_two(mission)
            # manifest is actually on disk
            self.assertTrue((mission / VISUAL_MANIFEST).exists())
            # round-trips the recorded sha
            loaded = load_visual_manifest(mission)
            self.assertEqual(set(loaded), {"proc-a", "proc-b"})
            self.assertTrue(all(vp.available and vp.screenshot_sha256 for vp in loaded.values()))
            # re-verifies from disk alone
            available, failures = verify_visual_manifest(mission)
            self.assertTrue(available)
            self.assertEqual(failures, [])

    def test_tamper_a_sealed_screenshot_flips_red(self):
        with tempfile.TemporaryDirectory() as d:
            mission = Path(d)
            self._capture_two(mission)
            shot = mission / "proof/screenshots/proc-a.png"
            original = shot.read_bytes()
            # PLANT: overwrite the sealed screenshot with different bytes
            shot.write_bytes(_PNG + b"-tampered")
            available, failures = verify_visual_manifest(mission)
            self.assertTrue(available)                      # manifest still present
            self.assertTrue(any("proc-a" in f and "tamper" in f for f in failures))  # RED, named
            # RESTORE → green again (proves the gate tracks the bytes, not just presence)
            shot.write_bytes(original)
            available2, failures2 = verify_visual_manifest(mission)
            self.assertTrue(available2)
            self.assertEqual(failures2, [])

    def test_missing_sealed_screenshot_flips_red(self):
        with tempfile.TemporaryDirectory() as d:
            mission = Path(d)
            self._capture_two(mission)
            (mission / "proof/screenshots/proc-b.png").unlink()
            available, failures = verify_visual_manifest(mission)
            self.assertTrue(available)
            self.assertTrue(any("proc-b" in f and "missing" in f for f in failures))

    def test_no_manifest_is_honest_unavailable_not_fake_pass(self):
        with tempfile.TemporaryDirectory() as d:
            available, failures = verify_visual_manifest(Path(d))
            self.assertFalse(available)            # NOT a pass
            self.assertTrue(failures)              # surfaces the gap

    def test_unavailable_capture_recorded_not_dropped(self):
        # an unavailable proof (no adapter) is still written to the manifest (honest), and the
        # manifest as a whole is an honest non-pass (no available capture to verify).
        with tempfile.TemporaryDirectory() as d:
            mission = Path(d)
            proofs = {"proc-a": capture_visual_proof(VisualProofRequest("proc-a", target=""), mission, capture_fn=None)}
            write_visual_manifest(mission, proofs)
            loaded = load_visual_manifest(mission)
            self.assertIn("proc-a", loaded)
            self.assertFalse(loaded["proc-a"].available)
            available, failures = verify_visual_manifest(mission)
            self.assertFalse(available)
            self.assertTrue(failures)


if __name__ == "__main__":
    unittest.main()
