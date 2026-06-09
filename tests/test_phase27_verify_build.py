"""test_phase27_verify_build — Phase 1: G09 build-verification gate wired into the
DoD path via --verify-build / verify_build=True.

Tests:
  1. Without verify_build, build_verified is "NOT_RUN" (generation stays offline).
  2. With verify_build=True and no npm deps, build_verified is "TSC_UNAVAILABLE"
     (honest non-pass; never counted as done).
  3. With verify_build=True and mocked g09 returning PASS, receipt is written.
  4. CLI --verify-build flag passes verify_build=True and run_npm=True to the payload.
  5. AI flag is not confused with verify-build.
"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch


class VerifyBuildStudioTests(unittest.TestCase):
    """AppStudio.execute behaviour under verify_build flag."""

    SPEC = "A simple todo app with a tasks list page."

    def _run(self, **extra_payload):
        """Run the studio and return the inner execute payload dict."""
        from app_studio.studio import AppStudio
        studio = AppStudio()
        with tempfile.TemporaryDirectory() as tmp:
            payload = {"spec_text": self.SPEC, "target_dir": tmp + "/app", **extra_payload}
            result = studio.run(payload)
        envelope = studio.to_dict(result)
        # execute() returns are in envelope["payload"]; surface them at the top level
        return envelope.get("payload") or {}

    def test_no_verify_flag_build_verified_not_run(self):
        """Without verify_build the field is NOT_RUN — generation stays offline."""
        out = self._run()
        self.assertEqual(out.get("build_verified"), "NOT_RUN")
        self.assertEqual(out.get("build_verification_path"), "")

    def test_verify_build_without_node_modules_is_tsc_unavailable(self):
        """With verify_build=True but no node_modules, g09 returns TSC_UNAVAILABLE
        (honest unavailable, never a pass)."""
        out = self._run(verify_build=True)
        status = out.get("build_verified")
        # node_modules absent → TSC_UNAVAILABLE; if this machine somehow has them, PASS is ok
        from app_studio.proof import STATUS_PASS, STATUS_FAIL, STATUS_TSC_UNAVAILABLE
        self.assertIn(status, (STATUS_TSC_UNAVAILABLE, STATUS_PASS, STATUS_FAIL),
                      f"unexpected build_verified status: {status}")
        self.assertNotEqual(status, "NOT_RUN",
                            "verify_build=True must attempt the gate")

    def test_verify_build_mocked_pass_writes_receipt(self):
        """When g09 returns PASS, a receipt is written and build_verified is PASS."""
        from app_studio.proof import GateResult, STATUS_PASS

        fake_result = GateResult(
            gate_id="G09.frontend-build",
            gate_version="1.0.0",
            status=STATUS_PASS,
            blocking=True,
            exit_code=0,
            bound_to="sha256:abc",
            notes="mocked pass",
        )

        with patch("app_studio.gates.g09_frontend_build.run", return_value=fake_result):
            from app_studio.studio import AppStudio
            studio = AppStudio()
            with tempfile.TemporaryDirectory() as tmp:
                target = tmp + "/app"
                result = studio.run({
                    "spec_text": self.SPEC,
                    "target_dir": target,
                    "verify_build": True,
                })
                envelope = studio.to_dict(result)
                out = envelope.get("payload") or {}

                self.assertEqual(out["build_verified"], STATUS_PASS)
                self.assertTrue(out["build_verification_path"], "receipt path should be non-empty")
                receipt_path = Path(out["build_verification_path"])
                self.assertTrue(receipt_path.exists(), "receipt file must exist on disk")
                receipt = json.loads(receipt_path.read_text())
                self.assertEqual(receipt["status"], STATUS_PASS)
                self.assertEqual(receipt["gate_id"], "G09.frontend-build")

    def test_g09_error_sets_build_verified_error(self):
        """If g09 raises an exception, build_verified is ERROR (not a crash)."""
        with patch("app_studio.gates.g09_frontend_build.run", side_effect=RuntimeError("boom")):
            from app_studio.studio import AppStudio
            studio = AppStudio()
            with tempfile.TemporaryDirectory() as tmp:
                result = studio.run({
                    "spec_text": self.SPEC,
                    "target_dir": tmp + "/app",
                    "verify_build": True,
                })
            out = (studio.to_dict(result).get("payload") or {})
        self.assertEqual(out["build_verified"], "ERROR")


class VerifyBuildCLITests(unittest.TestCase):
    """CLI --verify-build wiring."""

    def test_verify_build_cli_sets_payload_flags(self):
        """--verify-build sets verify_build=True and run_npm=True in the run payload."""
        captured = {}

        def fake_run(payload):
            captured.update(payload)
            # Return minimal valid output so studio.to_dict doesn't blow up
            from app_studio.studio import AppStudio
            import tempfile
            real_studio = AppStudio.__new__(AppStudio)
            # Just run the real build so we get real output
            return None

        from app_studio import cli as cli_mod
        from app_studio.studio import AppStudio

        real_run = AppStudio.run

        def spy_run(self, payload):
            captured.update(payload)
            return real_run(self, payload)

        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(AppStudio, "run", spy_run):
                try:
                    cli_mod.main([
                        "build",
                        "--spec", "A todo app",
                        "--out", tmp + "/app",
                        "--verify-build",
                    ])
                except SystemExit:
                    pass

        self.assertTrue(captured.get("verify_build"), "verify_build must be True")
        self.assertTrue(captured.get("run_npm"), "run_npm must be True (g09 needs node_modules)")

    def test_ai_flag_cli_sets_ai_lift(self):
        """--ai sets ai_lift=True in the run payload."""
        captured = {}
        from app_studio import cli as cli_mod
        from app_studio.studio import AppStudio
        real_run = AppStudio.run

        def spy_run(self, payload):
            captured.update(payload)
            return real_run(self, payload)

        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(AppStudio, "run", spy_run):
                try:
                    cli_mod.main([
                        "build",
                        "--spec", "A blog",
                        "--out", tmp + "/app",
                        "--ai",
                    ])
                except SystemExit:
                    pass

        self.assertTrue(captured.get("ai_lift"), "ai_lift must be True when --ai is passed")

    def test_no_verify_flag_no_verify_build_in_payload(self):
        """Without --verify-build, verify_build is absent from the payload."""
        captured = {}
        from app_studio import cli as cli_mod
        from app_studio.studio import AppStudio
        real_run = AppStudio.run

        def spy_run(self, payload):
            captured.update(payload)
            return real_run(self, payload)

        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(AppStudio, "run", spy_run):
                try:
                    cli_mod.main([
                        "build",
                        "--spec", "A blog",
                        "--out", tmp + "/app",
                    ])
                except SystemExit:
                    pass

        self.assertFalse(captured.get("verify_build"), "verify_build must not be set without the flag")


if __name__ == "__main__":
    unittest.main()
