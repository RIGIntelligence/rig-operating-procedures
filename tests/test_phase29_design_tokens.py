"""test_phase29_design_tokens — Phase 3: design-system input (--design / design_tokens.py).

Tests:
  1. parse_text parses JSON fenced block correctly.
  2. parse_text parses key:value markdown lines correctly.
  3. Unrecognized keys are silently ignored (no error).
  4. Missing file raises FileNotFoundError (hard error, not silent default).
  5. No --design flag → output_hash unchanged (byte-stable baseline).
  6. Same spec + different primary_color tokens → different tailwind.config.ts.
  7. Same spec + different font_family tokens → different tailwind.config.ts.
  8. DesignTokens.defaults() returns the expected defaults.
  9. parse_text with empty/whitespace-only string → defaults (no exception).
 10. Scaffold generator passes primary_color into index.css via --primary CSS var.
 11. CLI --design PATH sets design_file in payload.
 12. Studio raises StudioError when --design points to missing file.
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


# ---------------------------------------------------------------------------
# Unit tests for design_tokens.py
# ---------------------------------------------------------------------------

class TestDesignTokensParsing(unittest.TestCase):
    """Parser unit tests — no file I/O, no studio."""

    def test_parse_json_fenced_block(self):
        """JSON fenced block is parsed correctly."""
        from app_studio.agents.design_tokens import parse_text, DesignTokens
        text = """\
# My Brand

```json
{
  "primary_color": "#e11d48",
  "font_family_sans": ["Poppins", "Inter"],
  "border_radius": "0.75rem"
}
```
"""
        tokens = parse_text(text)
        self.assertEqual(tokens.primary_color, "#e11d48")
        self.assertEqual(tokens.font_family_sans, ("Poppins", "Inter"))
        self.assertEqual(tokens.border_radius, "0.75rem")

    def test_parse_kv_lines(self):
        """Key:value markdown lines are parsed correctly."""
        from app_studio.agents.design_tokens import parse_text
        text = """\
primary_color: #10b981
font_family_sans: Montserrat, Inter
border_radius: 1rem
"""
        tokens = parse_text(text)
        self.assertEqual(tokens.primary_color, "#10b981")
        self.assertIn("Montserrat", tokens.font_family_sans)
        self.assertEqual(tokens.border_radius, "1rem")

    def test_alias_primary(self):
        """Alias 'primary' is accepted for primary_color."""
        from app_studio.agents.design_tokens import parse_text
        tokens = parse_text("primary: #ff6600\n")
        self.assertEqual(tokens.primary_color, "#ff6600")

    def test_alias_font(self):
        """Alias 'font' is accepted for font_family_sans."""
        from app_studio.agents.design_tokens import parse_text
        tokens = parse_text("font: Raleway\n")
        self.assertIn("Raleway", tokens.font_family_sans)

    def test_unrecognized_keys_ignored(self):
        """Unrecognized keys do not raise errors."""
        from app_studio.agents.design_tokens import parse_text, DesignTokens
        tokens = parse_text("foobar: xyz\nbaz: 123\n")
        self.assertEqual(tokens, DesignTokens.defaults())

    def test_empty_string_returns_defaults(self):
        """Empty / whitespace-only text returns defaults without raising."""
        from app_studio.agents.design_tokens import parse_text, DesignTokens
        self.assertEqual(parse_text(""), DesignTokens.defaults())
        self.assertEqual(parse_text("  \n  \n"), DesignTokens.defaults())

    def test_defaults(self):
        """DesignTokens.defaults() returns the expected baseline values."""
        from app_studio.agents.design_tokens import DesignTokens
        d = DesignTokens.defaults()
        self.assertTrue(d.primary_color.startswith("#"))
        self.assertTrue(len(d.font_family_sans) >= 1)
        self.assertIsInstance(d.border_radius, str)

    def test_parse_file_raises_on_missing(self):
        """parse_file raises FileNotFoundError for a missing path."""
        from app_studio.agents.design_tokens import parse_file
        with self.assertRaises(FileNotFoundError):
            parse_file(Path("/tmp/no-such-design-token-file-xyz.md"))

    def test_parse_file_works_with_real_file(self):
        """parse_file reads and parses a real temp file."""
        from app_studio.agents.design_tokens import parse_file
        content = "primary_color: #aa1122\nborder_radius: 8px\n"
        with tempfile.NamedTemporaryFile(suffix=".md", mode="w", delete=False) as f:
            f.write(content)
            p = Path(f.name)
        try:
            tokens = parse_file(p)
            self.assertEqual(tokens.primary_color, "#aa1122")
            self.assertEqual(tokens.border_radius, "8px")
        finally:
            p.unlink()

    def test_to_dict(self):
        """DesignTokens.to_dict() is serialisable and round-trippable."""
        from app_studio.agents.design_tokens import parse_text
        tokens = parse_text("primary: #bada55\n")
        d = tokens.to_dict()
        self.assertEqual(d["primary_color"], "#bada55")
        self.assertIsInstance(d["font_family_sans"], list)


# ---------------------------------------------------------------------------
# Integration tests — scaffold output changes with tokens
# ---------------------------------------------------------------------------

class TestDesignTokensScaffoldOutput(unittest.TestCase):
    """Verify that tokens are wired through scaffold_generator into the output."""

    SPEC = "A portfolio site with a Projects page and a Contact page."

    def _build(self, extra_payload: dict | None = None) -> dict:
        from app_studio.studio import AppStudio
        studio = AppStudio()
        with tempfile.TemporaryDirectory() as tmp:
            payload = {
                "spec_text": self.SPEC,
                "target_dir": tmp + "/app",
                **(extra_payload or {}),
            }
            result = studio.run(payload)
            out = studio.to_dict(result).get("payload") or {}
            target = tmp + "/app"
            # Read specific files before tempdir is cleaned up
            tailwind = (Path(target) / "tailwind.config.ts").read_text()
            css = (Path(target) / "src" / "index.css").read_text()
        return {"tailwind": tailwind, "css": css, **out}

    def test_different_primary_changes_tailwind(self):
        """Two builds with different primary_color tokens produce different tailwind.config.ts."""
        from app_studio.agents.design_tokens import DesignTokens
        tokens_a = DesignTokens(primary_color="#e11d48")
        tokens_b = DesignTokens(primary_color="#2563eb")

        from app_studio.studio import AppStudio
        with tempfile.TemporaryDirectory() as tmp:
            studio = AppStudio()
            # Build A
            r_a = studio.run({"spec_text": self.SPEC, "target_dir": tmp + "/a",
                              "design_text": "primary: #e11d48"})
            tailwind_a = (Path(tmp) / "a" / "tailwind.config.ts").read_text()
            # Build B
            r_b = studio.run({"spec_text": self.SPEC, "target_dir": tmp + "/b",
                              "design_text": "primary: #2563eb"})
            tailwind_b = (Path(tmp) / "b" / "tailwind.config.ts").read_text()

        self.assertIn("#e11d48", tailwind_a, "Token primary color must appear in tailwind.config.ts")
        self.assertIn("#2563eb", tailwind_b, "Token primary color must appear in tailwind.config.ts")
        self.assertNotEqual(tailwind_a, tailwind_b, "Different tokens must produce different tailwind output")

    def test_different_font_changes_tailwind(self):
        """Two builds with different font tokens produce different tailwind.config.ts."""
        from app_studio.studio import AppStudio
        with tempfile.TemporaryDirectory() as tmp:
            studio = AppStudio()
            r_a = studio.run({"spec_text": self.SPEC, "target_dir": tmp + "/a",
                              "design_text": "font: Lato"})
            tailwind_a = (Path(tmp) / "a" / "tailwind.config.ts").read_text()
            r_b = studio.run({"spec_text": self.SPEC, "target_dir": tmp + "/b",
                              "design_text": "font: Raleway"})
            tailwind_b = (Path(tmp) / "b" / "tailwind.config.ts").read_text()

        self.assertIn("Lato", tailwind_a)
        self.assertIn("Raleway", tailwind_b)
        self.assertNotEqual(tailwind_a, tailwind_b)

    def test_primary_appears_in_index_css(self):
        """The primary_color from tokens appears as --primary in src/index.css."""
        from app_studio.studio import AppStudio
        with tempfile.TemporaryDirectory() as tmp:
            studio = AppStudio()
            studio.run({"spec_text": self.SPEC, "target_dir": tmp + "/app",
                        "design_text": "primary: #ff6600"})
            css = (Path(tmp) / "app" / "src" / "index.css").read_text()
        self.assertIn("--primary: #ff6600", css,
                      "Token primary_color must appear as --primary CSS var in index.css")

    def test_no_design_arg_output_stable(self):
        """Without design_text/design_file, artifact_sha256 is stable across two runs."""
        from app_studio.studio import AppStudio
        with tempfile.TemporaryDirectory() as tmp:
            studio = AppStudio()
            r1 = studio.run({"spec_text": self.SPEC, "target_dir": tmp + "/a"})
            hash1 = (studio.to_dict(r1).get("payload") or {}).get("artifact_sha256")
            r2 = studio.run({"spec_text": self.SPEC, "target_dir": tmp + "/b"})
            hash2 = (studio.to_dict(r2).get("payload") or {}).get("artifact_sha256")
        self.assertEqual(hash1, hash2, "Without --design, artifact_sha256 must be stable across two runs")

    def test_studio_raises_on_missing_design_file(self):
        """Studio returns an error envelope when design_file points to a missing path."""
        from app_studio.studio import AppStudio
        studio = AppStudio()
        with tempfile.TemporaryDirectory() as tmp:
            result = studio.run({
                "spec_text": self.SPEC,
                "target_dir": tmp + "/app",
                "design_file": "/tmp/no-such-file-xyzabc.md",
            })
            out = studio.to_dict(result)
        self.assertEqual(out.get("status"), "error",
                         "Studio must return status='error' when design_file is missing")
        self.assertIn("design", out.get("error", "").lower(),
                      "Error message must mention design")

    def test_design_tokens_appear_in_studio_output(self):
        """When design_text is set, design_tokens_used is non-empty in the output."""
        from app_studio.studio import AppStudio
        studio = AppStudio()
        with tempfile.TemporaryDirectory() as tmp:
            result = studio.run({
                "spec_text": self.SPEC,
                "target_dir": tmp + "/app",
                "design_text": "primary: #abcdef\n",
            })
            out = studio.to_dict(result).get("payload") or {}
        self.assertNotEqual(out.get("design_tokens_used", {}), {},
                            "design_tokens_used must be non-empty when tokens are provided")
        self.assertEqual(out["design_tokens_used"]["primary_color"], "#abcdef")


class TestDesignTokensCLI(unittest.TestCase):
    """CLI --design flag wiring."""

    def test_design_cli_sets_design_file_in_payload(self):
        """--design PATH sets design_file in the run payload."""
        captured = {}
        from app_studio import cli as cli_mod
        from app_studio.studio import AppStudio
        real_run = AppStudio.run

        def spy_run(self, payload):
            captured.update(payload)
            return real_run(self, payload)

        with tempfile.TemporaryDirectory() as tmp:
            # Create a real token file so the studio doesn't raise on missing file
            token_file = Path(tmp) / "design.md"
            token_file.write_text("primary: #123456\n")

            with patch.object(AppStudio, "run", spy_run):
                try:
                    cli_mod.main([
                        "build",
                        "--spec", "A blog with a Home page",
                        "--out", tmp + "/app",
                        "--design", str(token_file),
                    ])
                except SystemExit:
                    pass

        self.assertEqual(captured.get("design_file"), str(token_file),
                         "CLI --design must set design_file in the run payload")


if __name__ == "__main__":
    unittest.main()
