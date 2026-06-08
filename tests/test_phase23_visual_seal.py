"""Phase 23 — the VISUAL seal: golden mission driven to a fully-verified seal with a REAL app.

Completes the last 'not built' item. A tiny real app (examples/golden-mission/app) is served and
headless Chromium captures a genuine screenshot per critical process, so the g12 visual-proof gate
PASSES and the IQRSQPI loop reaches a verified seal — not the honest-UNAVAILABLE non-pass it reports
without an app.

Guarded: skips cleanly if Playwright or its Chromium browser is unavailable (CI without browsers),
because an honest skip is correct there — never a fake green.
"""
import shutil
import tempfile
import unittest
from pathlib import Path

GOLDEN = Path(__file__).resolve().parent.parent / "examples" / "golden-mission"


def _playwright_available() -> bool:
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch(headless=True)
            b.close()
        return True
    except Exception:
        return False


@unittest.skipUnless(_playwright_available(), "Playwright/Chromium not available — honest skip")
class TestVisualSeal(unittest.TestCase):
    def test_golden_mission_reaches_verified_visual_seal(self):
        from app_studio.process.iqrsqpi import run_loop
        from app_studio.process.playwright_capture import playwright_capture, serve_dir

        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "golden"
            shutil.copytree(GOLDEN, dest)
            shutil.rmtree(dest / ".rig", ignore_errors=True)
            shutil.rmtree(dest / "proof", ignore_errors=True)
            with serve_dir(dest / "app") as url:
                rep = run_loop(dest, capture_fn=playwright_capture, target_base=url)
            # the loop reached a real verified seal (not VISUAL_PROOF_UNAVAILABLE)
            self.assertEqual(rep.gates["cps_prove"]["status"], "pass")
            self.assertIn("sealed + verified", rep.detail)
            # genuine screenshots were captured + hash-bound into the proof store
            shots = list((dest / "proof").rglob("*.png"))
            self.assertGreaterEqual(len(shots), 3)
            for s in shots:
                self.assertGreater(s.stat().st_size, 0)   # real bytes, not an empty placeholder


if __name__ == "__main__":
    unittest.main()
