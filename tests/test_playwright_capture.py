"""test_playwright_capture — the real headless-Chromium CaptureFn (Phase 5 → 6).

Proves the visual-proof adapter is REAL and non-vacuous:
  * a real browser screenshots a served page → genuine PNG bytes + a parseable trace,
  * capture_visual_proof writes + hash-binds them, verify_visual_proof confirms (== []),
  * tampering the screenshot on disk flips verify RED (hash mismatch),
  * with no adapter, capture is honestly UNAVAILABLE (never a fabricated green).

The browser-driving tests SKIP honestly when Playwright or its browser is unavailable —
a skip is not a pass. The honesty test (no adapter) always runs.
"""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from app_studio.process.visual_proof import (
    VisualProofRequest,
    capture_visual_proof,
    verify_visual_proof,
)

_PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

_INDEX_HTML = """<!doctype html>
<html><head><meta charset="utf-8"><title>RIG critical proof</title></head>
<body style="background:#0b0b0b;color:#c8a96e;font:48px system-ui;padding:48px">
<h1>generated app — visual proof target</h1></body></html>
"""


def _browser_available() -> bool:
    """True iff Playwright + a chromium browser can actually launch."""
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        return False
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(headless=True)
            b.close()
        return True
    except Exception:
        return False


class TestNoAdapterIsUnavailable(unittest.TestCase):
    """No capture_fn → honest UNAVAILABLE, never a fake green. Always runs."""

    def test_missing_adapter_reports_unavailable(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            req = VisualProofRequest(process_id="p1", target="", steps=())
            proof = capture_visual_proof(req, d, capture_fn=None)
            self.assertFalse(proof.available)
            self.assertIn("adapter", proof.reason.lower())


@unittest.skipUnless(_browser_available(), "Playwright chromium not installed")
class TestRealCapture(unittest.TestCase):
    """Drive a real browser against a served page and hash-bind the screenshot."""

    def _capture(self, mission_dir: str):
        from app_studio.process.playwright_capture import playwright_capture, serve_dir

        served = Path(mission_dir) / "_app"
        served.mkdir(parents=True, exist_ok=True)
        (served / "index.html").write_text(_INDEX_HTML, encoding="utf-8")
        with serve_dir(served) as url:
            req = VisualProofRequest(process_id="render-ok", target=url, steps=("load home",))
            return capture_visual_proof(req, mission_dir, capture_fn=playwright_capture)

    def test_real_png_and_trace_then_verified(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            proof = self._capture(d)
            self.assertTrue(proof.available, proof.reason)
            shot = Path(d) / proof.screenshot_rel
            trace = Path(d) / proof.trace_rel
            # real PNG bytes
            self.assertTrue(shot.read_bytes().startswith(_PNG_MAGIC))
            # parseable trace bound to the right process + a 200 goto
            t = json.loads(trace.read_text(encoding="utf-8"))
            self.assertEqual(t["processId"], "render-ok")
            self.assertEqual(t["steps"][0]["action"], "goto")
            self.assertEqual(t["steps"][0]["status"], 200)
            # hash-bind verifies clean
            self.assertEqual(verify_visual_proof(proof, d), [])

    def test_tamper_flips_red(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            proof = self._capture(d)
            self.assertTrue(proof.available, proof.reason)
            shot = Path(d) / proof.screenshot_rel
            shot.write_bytes(_PNG_MAGIC + b"tampered")  # overwrite captured bytes
            failures = verify_visual_proof(proof, d)
            self.assertTrue(failures, "tampered screenshot must fail verification")


if __name__ == "__main__":
    unittest.main()
