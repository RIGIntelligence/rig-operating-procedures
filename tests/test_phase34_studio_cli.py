"""test_phase34_studio_cli — Phase 10: Standalone AI lift CLI (Gap #7).

Tests:
 01. rigapp studio generate --help exits 0
 02. rigapp studio generate writes files to output dir
 03. rigapp studio generate writes at least one .tsx page
 04. rigapp studio generate writes package.json
 05. rigapp studio generate output JSON contains "ok": true
 06. rigapp studio generate output JSON contains filesWritten count > 0
 07. rigapp studio generate output JSON contains app name
 08. rigapp studio generate --output to existing dir succeeds (idempotent)
 09. rigapp studio generate without --output exits non-zero
 10. rigapp studio generate --ai without API key falls back gracefully (no error)
 11. rigapp studio generate --ai flag appears in receipt JSON
 12. rigapp studio generate is deterministic (two runs same spec → same file count)
 13. rigapp studio generate page count ≥ 1
 14. rigapp studio generate for multi-page spec writes multiple pages
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _run(argv: list[str], capture_output: bool = True):
    """Invoke cli.main() with argv and capture stdout as parsed JSON."""
    import io
    from app_studio.rigapp.cli import main

    old_stdout = sys.stdout
    buf = io.StringIO()
    try:
        sys.stdout = buf
        exit_code = main(argv)
    except SystemExit as exc:
        exit_code = exc.code
    finally:
        sys.stdout = old_stdout

    raw = buf.getvalue()
    try:
        output = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        output = {"raw": raw}
    return exit_code, output


class TestStudioGenerateCLI(unittest.TestCase):

    def _generate(self, spec_text: str, extra_args: list[str] | None = None) -> tuple[int, dict, Path]:
        """Run studio generate and return (exit_code, output_json, output_dir)."""
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "app"
            argv = ["studio", "generate", spec_text, "--output", str(out_dir)] + (extra_args or [])
            code, output = _run(argv)
            # Snapshot generated files before temp dir is cleaned up
            files: dict[str, str] = {}
            if out_dir.exists():
                for f in out_dir.rglob("*"):
                    if f.is_file():
                        try:
                            files[str(f.relative_to(out_dir))] = f.read_text(encoding="utf-8")
                        except Exception:
                            files[str(f.relative_to(out_dir))] = ""
            return code, output, files

    def test_01_help_exits_zero(self):
        code, _ = _run(["studio", "generate", "--help"])
        # argparse --help exits 0
        self.assertEqual(code, 0)

    def test_02_generates_files(self):
        code, out, files = self._generate("A simple task management app with dashboard and task list.")
        self.assertEqual(code, 0, f"Expected exit 0, got {code}: {out}")
        self.assertTrue(len(files) > 0, "No files generated")

    def test_03_writes_tsx_page(self):
        _, _, files = self._generate("A CRM with dashboard and contacts list.")
        tsx_files = [k for k in files if k.endswith(".tsx") and "pages" in k]
        self.assertTrue(len(tsx_files) >= 1, f"No page .tsx files: {list(files.keys())}")

    def test_04_writes_package_json(self):
        _, _, files = self._generate("An e-commerce dashboard app.")
        self.assertIn("package.json", files, f"package.json missing from: {list(files.keys())}")

    def test_05_output_ok_true(self):
        code, out, _ = self._generate("A finance tracker app.")
        self.assertEqual(code, 0)
        self.assertTrue(out.get("ok"), f"Expected ok=true: {out}")

    def test_06_output_files_written_positive(self):
        _, out, _ = self._generate("An HR dashboard app.")
        self.assertGreater(out.get("filesWritten", 0), 0, f"filesWritten should be > 0: {out}")

    def test_07_output_contains_app_name(self):
        _, out, _ = self._generate("A project management app.")
        self.assertIn("app", out, f"Expected 'app' key in output: {out}")
        self.assertIsInstance(out["app"], str)
        self.assertTrue(len(out["app"]) > 0)

    def test_08_existing_output_dir_idempotent(self):
        """Running twice into the same directory should succeed."""
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "myapp"
            out_dir.mkdir()
            spec = "A simple analytics dashboard."
            argv1 = ["studio", "generate", spec, "--output", str(out_dir)]
            argv2 = ["studio", "generate", spec, "--output", str(out_dir)]
            code1, _ = _run(argv1)
            code2, _ = _run(argv2)
            self.assertEqual(code1, 0)
            self.assertEqual(code2, 0)

    def test_09_missing_output_flag_exits_nonzero(self):
        code, _ = _run(["studio", "generate", "A task app."])
        self.assertNotEqual(code, 0, "Expected non-zero exit when --output is missing")

    def test_10_ai_flag_without_key_falls_back(self):
        """--ai with no API key should fall back gracefully, not crash."""
        env = os.environ.copy()
        env.pop("ANTHROPIC_API_KEY", None)
        # Temporarily unset the key
        saved = os.environ.pop("ANTHROPIC_API_KEY", None)
        try:
            code, out, files = self._generate(
                "A task management app.", extra_args=["--ai"]
            )
            self.assertEqual(code, 0, f"Expected exit 0 even with no API key: {out}")
            self.assertTrue(len(files) > 0, "Expected files even after fallback")
        finally:
            if saved is not None:
                os.environ["ANTHROPIC_API_KEY"] = saved

    def test_11_ai_field_in_output(self):
        """--ai flag causes aiLift key in output JSON."""
        code, out, _ = self._generate("A CRM app.", extra_args=["--ai"])
        self.assertEqual(code, 0)
        self.assertIn("aiLift", out, f"aiLift not in output: {out}")
        ai_lift = out["aiLift"]
        self.assertIn("status", ai_lift, f"Expected status in aiLift: {ai_lift}")

    def test_12_deterministic_file_count(self):
        spec = "A logistics management app with dashboard and shipment list."
        with tempfile.TemporaryDirectory() as tmp1:
            d1 = Path(tmp1) / "app1"
            _run(["studio", "generate", spec, "--output", str(d1)])
            count1 = sum(1 for f in d1.rglob("*") if f.is_file())

        with tempfile.TemporaryDirectory() as tmp2:
            d2 = Path(tmp2) / "app2"
            _run(["studio", "generate", spec, "--output", str(d2)])
            count2 = sum(1 for f in d2.rglob("*") if f.is_file())

        self.assertEqual(count1, count2, "Same spec should produce same file count")

    def test_13_page_count_at_least_one(self):
        _, out, _ = self._generate("A minimal app with a dashboard.")
        self.assertGreaterEqual(out.get("pages", 0), 1, f"Expected ≥1 page: {out}")

    def test_14_multi_page_spec_writes_multiple_pages(self):
        spec = (
            "An enterprise SaaS platform with a Dashboard overview, "
            "a User Management table, an Analytics page, and Account Settings."
        )
        _, out, files = self._generate(spec)
        page_tsx = [k for k in files if k.endswith(".tsx") and "pages" in k]
        self.assertGreaterEqual(len(page_tsx), 2,
                                f"Expected ≥2 page files for multi-page spec: {page_tsx}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
