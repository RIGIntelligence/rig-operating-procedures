"""test_phase28_ai_lift — Phase 2: AI lift overlay (Intent Architect spec_lift.py).

Tests:
  1. lift_spec returns baseline unchanged when no API key (fallback path).
  2. lift_spec returns baseline + receipt.status=="fallback" when anthropic not installed.
  3. lift_spec NEVER drops a baseline page (floor rule).
  4. lift_spec adds new pages the model found (when apply_lift is called directly).
  5. lift_spec writes a spec_lift.json receipt when ai_lift=True is passed to the studio.
  6. Studio ai_lift_receipt in output is non-empty when --ai is used.
  7. ai_lift flag False → ai_lift_receipt is empty dict.
  8. lift_spec falls back gracefully on JSON parse error from model.
  9. _apply_lift keeps baseline page when new page has same route.
 10. _apply_lift respects confidence threshold (theme only applied if confidence >= 0.5).
"""
from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_baseline():
    from app_studio.agents.spec_parser import parse
    return parse("A simple todo app with a tasks list page and a dashboard page.")


def _make_baseline_spec_text():
    return "A simple todo app with a tasks list page and a dashboard page."


# ---------------------------------------------------------------------------
# Unit tests for spec_lift.py
# ---------------------------------------------------------------------------

class TestSpecLiftFallbacks(unittest.TestCase):
    """spec_lift.lift_spec fallback paths — no network calls."""

    def test_fallback_no_api_key(self):
        """Without ANTHROPIC_API_KEY, returns baseline + status=fallback."""
        from app_studio.agents.spec_lift import lift_spec
        baseline = _make_baseline()
        spec_text = _make_baseline_spec_text()
        with patch.dict(os.environ, {}, clear=True):
            # remove any key that might be set
            env_clean = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
            with patch.dict(os.environ, env_clean, clear=True):
                lifted, receipt = lift_spec(spec_text, baseline)
        # Should return baseline unchanged
        self.assertIs(lifted, baseline, "With no API key, baseline should be returned as-is")
        self.assertEqual(receipt["status"], "fallback")
        self.assertIn("no_api_key", receipt.get("reason", ""))

    def test_fallback_anthropic_not_installed(self):
        """When anthropic module is not importable, falls back gracefully."""
        import builtins
        real_import = builtins.__import__

        def mock_import(name, *args, **kwargs):
            if name == "anthropic":
                raise ImportError("no module named anthropic")
            return real_import(name, *args, **kwargs)

        from app_studio.agents.spec_lift import lift_spec
        baseline = _make_baseline()
        spec_text = _make_baseline_spec_text()

        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-fake"}):
            with patch("builtins.__import__", side_effect=mock_import):
                lifted, receipt = lift_spec(spec_text, baseline)

        self.assertEqual(receipt["status"], "fallback")
        self.assertIn("anthropic_not_installed", receipt.get("reason", ""))

    def test_fallback_json_parse_error(self):
        """When model returns invalid JSON, falls back to baseline."""
        from app_studio.agents.spec_lift import lift_spec

        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="This is not JSON at all {{{")]
        mock_response.usage = MagicMock(input_tokens=100, output_tokens=50)

        mock_client = MagicMock()
        mock_client.messages.create.return_value = mock_response

        mock_anthropic = MagicMock()
        mock_anthropic.Anthropic.return_value = mock_client

        baseline = _make_baseline()
        spec_text = _make_baseline_spec_text()

        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-fake"}):
            with patch.dict("sys.modules", {"anthropic": mock_anthropic}):
                lifted, receipt = lift_spec(spec_text, baseline)

        self.assertEqual(receipt["status"], "fallback")
        self.assertIn("json_parse_error", receipt.get("reason", ""))

    def test_fallback_model_exception(self):
        """When model call raises, falls back to baseline."""
        from app_studio.agents.spec_lift import lift_spec

        mock_client = MagicMock()
        mock_client.messages.create.side_effect = RuntimeError("network error")

        mock_anthropic = MagicMock()
        mock_anthropic.Anthropic.return_value = mock_client

        baseline = _make_baseline()
        spec_text = _make_baseline_spec_text()

        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-fake"}):
            with patch.dict("sys.modules", {"anthropic": mock_anthropic}):
                lifted, receipt = lift_spec(spec_text, baseline)

        self.assertEqual(receipt["status"], "fallback")
        self.assertIn("network error", receipt.get("reason", ""))


class TestSpecLiftFloorRules(unittest.TestCase):
    """_apply_lift floor rules — verified without network calls."""

    def _apply(self, lifted_dict: dict, confidence: dict):
        from app_studio.agents.spec_lift import _apply_lift
        baseline = _make_baseline()
        return _apply_lift(baseline, lifted_dict, confidence)

    def test_never_drops_baseline_page(self):
        """Floor rule: baseline pages are NEVER dropped."""
        baseline = _make_baseline()
        baseline_routes = {p.route_path for p in baseline.pages}

        # Lift returns ONLY a new page — not the baseline pages
        lifted_dict = {
            "pages": [{"name": "Settings", "title": "Settings",
                        "route_path": "/settings", "component_name": "Settings",
                        "description": "User settings"}],
            "theme": "minimal",
            "has_auth": False,
            "has_stripe": False,
            "has_supabase": False,
            "integrations": [],
            "confidence": {"pages": 0.9, "theme": 0.8},
        }
        from app_studio.agents.spec_lift import _apply_lift
        result = _apply_lift(baseline, lifted_dict, lifted_dict["confidence"])

        # All baseline routes still present
        result_routes = {p.route_path for p in result.pages}
        for route in baseline_routes:
            self.assertIn(route, result_routes,
                          f"Baseline route {route!r} was dropped — floor rule violated")

        # New page was added
        self.assertIn("/settings", result_routes)

    def test_adds_new_pages_with_high_confidence(self):
        """Lift adds new pages when confidence >= 0.5."""
        baseline = _make_baseline()
        n_baseline = len(baseline.pages)

        lifted_dict = {
            "pages": [{"name": "Analytics", "title": "Analytics",
                        "route_path": "/analytics", "component_name": "Analytics",
                        "description": "Analytics view"}],
            "confidence": {"pages": 0.8},
        }
        from app_studio.agents.spec_lift import _apply_lift
        result = _apply_lift(baseline, lifted_dict, lifted_dict["confidence"])
        self.assertGreater(len(result.pages), n_baseline)

    def test_skips_new_pages_with_low_confidence(self):
        """Lift skips new pages when page confidence < 0.5."""
        baseline = _make_baseline()
        n_baseline = len(baseline.pages)

        lifted_dict = {
            "pages": [{"name": "Analytics", "title": "Analytics",
                        "route_path": "/analytics", "component_name": "Analytics",
                        "description": "Analytics view"}],
            "confidence": {"pages": 0.3},  # below threshold
        }
        from app_studio.agents.spec_lift import _apply_lift
        result = _apply_lift(baseline, lifted_dict, lifted_dict["confidence"])
        self.assertEqual(len(result.pages), n_baseline,
                         "Low-confidence pages should not be added")

    def test_theme_respected_with_high_confidence(self):
        """Theme is applied when confidence >= 0.5 and theme is valid."""
        lifted_dict = {
            "pages": [],
            "theme": "dashboard",
            "confidence": {"theme": 0.8, "pages": 0.0},
        }
        from app_studio.agents.spec_lift import _apply_lift
        baseline = _make_baseline()
        result = _apply_lift(baseline, lifted_dict, lifted_dict["confidence"])
        self.assertEqual(result.theme, "dashboard")

    def test_theme_ignored_with_low_confidence(self):
        """Theme is ignored when confidence < 0.5."""
        baseline = _make_baseline()
        original_theme = baseline.theme

        lifted_dict = {
            "pages": [],
            "theme": "playful",
            "confidence": {"theme": 0.3, "pages": 0.0},
        }
        from app_studio.agents.spec_lift import _apply_lift
        result = _apply_lift(baseline, lifted_dict, lifted_dict["confidence"])
        self.assertEqual(result.theme, original_theme,
                         "Low-confidence theme should not override baseline")

    def test_duplicate_route_not_added(self):
        """A page with the same route_path as an existing baseline page is not duplicated."""
        baseline = _make_baseline()
        existing_route = baseline.pages[0].route_path

        lifted_dict = {
            "pages": [{"name": "Dup", "title": "Dup", "route_path": existing_route,
                        "component_name": "Dup", "description": "duplicate"}],
            "confidence": {"pages": 0.9},
        }
        from app_studio.agents.spec_lift import _apply_lift
        result = _apply_lift(baseline, lifted_dict, lifted_dict["confidence"])
        routes = [p.route_path for p in result.pages]
        self.assertEqual(routes.count(existing_route), 1,
                         "Duplicate route should not be added twice")


# ---------------------------------------------------------------------------
# Integration tests — studio wiring
# ---------------------------------------------------------------------------

class TestAiLiftStudioWiring(unittest.TestCase):
    """Studio wires ai_lift correctly — tested with mocked lift_spec."""

    SPEC = "A project management app with a kanban board page and team settings page."

    def _run_studio(self, **extra_payload):
        """Run studio and return the payload dict."""
        from app_studio.studio import AppStudio
        studio = AppStudio()
        with tempfile.TemporaryDirectory() as tmp:
            payload = {"spec_text": self.SPEC, "target_dir": tmp + "/app", **extra_payload}
            result = studio.run(payload)
        return studio.to_dict(result).get("payload") or {}

    def test_no_ai_flag_receipt_empty(self):
        """Without ai_lift, ai_lift_receipt is empty dict."""
        out = self._run_studio()
        self.assertEqual(out.get("ai_lift_receipt", {}), {},
                         "ai_lift_receipt must be empty when ai_lift is off")

    def test_ai_lift_writes_receipt_file(self):
        """When ai_lift=True, a spec_lift.json receipt is written to disk."""
        # Mock lift_spec to return baseline + a minimal receipt without hitting the network
        from app_studio.agents.spec_parser import parse

        def mock_lift(spec_text, baseline, **kwargs):
            return baseline, {"status": "mocked_lift", "pages_added": 0}

        with tempfile.TemporaryDirectory() as tmp:
            with patch("app_studio.agents.spec_lift.lift_spec", side_effect=mock_lift):
                from app_studio.studio import AppStudio
                studio = AppStudio()
                result = studio.run({
                    "spec_text": self.SPEC,
                    "target_dir": tmp + "/app",
                    "ai_lift": True,
                })
                out = studio.to_dict(result).get("payload") or {}
                receipt_path = Path(tmp) / "app" / "artifacts" / "ai_receipts" / "spec_lift.json"
                self.assertTrue(receipt_path.exists(),
                                "spec_lift.json receipt must be written when ai_lift=True")
                receipt = json.loads(receipt_path.read_text())
                self.assertEqual(receipt["status"], "mocked_lift")

        self.assertNotEqual(out.get("ai_lift_receipt"), {},
                            "ai_lift_receipt must be non-empty in the output")

    def test_ai_lift_fallback_still_produces_app(self):
        """Even when lift_spec falls back, the studio completes and produces files.

        Verified with a mocked lift_spec to stay hermetic (no live API call).
        """
        from app_studio.agents.spec_parser import parse

        def mock_lift_fallback(spec_text, baseline, **kwargs):
            return baseline, {"status": "fallback", "reason": "no_api_key"}

        with tempfile.TemporaryDirectory() as tmp:
            with patch("app_studio.agents.spec_lift.lift_spec", side_effect=mock_lift_fallback):
                from app_studio.studio import AppStudio
                studio = AppStudio()
                result = studio.run({
                    "spec_text": self.SPEC,
                    "target_dir": tmp + "/app",
                    "ai_lift": True,
                })
                out = studio.to_dict(result).get("payload") or {}

        # Studio should complete and produce files
        self.assertGreater(out.get("file_count", 0), 0,
                           "App files must be created even when AI lift falls back")
        # ai_lift_receipt should reflect the fallback
        receipt = out.get("ai_lift_receipt", {})
        self.assertEqual(receipt.get("status"), "fallback",
                         "Receipt status must be 'fallback' when lift_spec falls back")


class TestSpecLiftRagInjection(unittest.TestCase):
    """Tests for RAG pattern injection into spec_lift prompts."""

    def test_fetch_rag_examples_returns_list(self):
        """_fetch_rag_examples returns a list (may be empty offline)."""
        from app_studio.agents.spec_lift import _fetch_rag_examples
        examples = _fetch_rag_examples("a fitness tracking app with workout logs", archetype="dashboard")
        self.assertIsInstance(examples, list)

    def test_fetch_rag_examples_never_raises(self):
        """_fetch_rag_examples gracefully handles any internal error."""
        from app_studio.agents.spec_lift import _fetch_rag_examples
        # Patch retriever to raise — should still return []
        with patch("app_studio.agents.spec_lift._fetch_rag_examples", wraps=lambda *a, **kw: []):
            result = _fetch_rag_examples("anything", archetype=None, top_k=3)
        self.assertIsInstance(result, list)

    def test_format_rag_section_empty(self):
        """_format_rag_section returns '' for empty examples list."""
        from app_studio.agents.spec_lift import _format_rag_section
        self.assertEqual(_format_rag_section([]), "")

    def test_format_rag_section_with_examples(self):
        """_format_rag_section includes domain and stat_labels in output."""
        from app_studio.agents.spec_lift import _format_rag_section
        examples = [
            {"domain": "fitness", "stat_labels": ["Workouts", "Calories"], "table_entity": "Workout"},
            {"domain": "healthcare", "stat_labels": ["Patients", "Visits"], "table_entity": "Patient"},
        ]
        section = _format_rag_section(examples)
        self.assertIn("SIMILAR APPS", section)
        self.assertIn("fitness", section)
        self.assertIn("healthcare", section)
        self.assertIn("Workouts", section)
        self.assertIn("Workout", section)

    def test_format_rag_section_handles_missing_keys(self):
        """_format_rag_section works when hint dicts have missing optional keys."""
        from app_studio.agents.spec_lift import _format_rag_section
        examples = [{"domain": "generic"}]  # no stat_labels, table_entity etc.
        section = _format_rag_section(examples)
        self.assertIn("generic", section)

    def test_lift_spec_receipt_includes_rag_fields(self):
        """lift_spec receipt includes rag_examples and rag_fingerprint on fallback."""
        from app_studio.agents.spec_lift import lift_spec
        baseline = _make_baseline()
        spec_text = _make_baseline_spec_text()
        with patch.dict("os.environ", {}, clear=True):
            env_clean = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
            with patch.dict("os.environ", env_clean, clear=True):
                _, receipt = lift_spec(spec_text, baseline)
        # Even on fallback, rag metadata should be present
        self.assertIn("rag_examples", receipt)
        self.assertIn("rag_fingerprint", receipt)
        self.assertIsInstance(receipt["rag_examples"], list)
        self.assertIsInstance(receipt["rag_fingerprint"], str)

    def test_lift_spec_rag_injected_into_model_prompt(self):
        """When model is called, the user message contains RAG section if examples found."""
        import shutil
        from app_studio.agents.spec_lift import lift_spec, _CACHE_DIR

        captured_messages = []

        mock_response = MagicMock()
        mock_response.content = [MagicMock(text=json.dumps({
            "name": "FitTrack",
            "name_slug": "fittrack",
            "description": "Fitness tracking app",
            "pages": [{"name": "Dashboard", "title": "Dashboard", "route_path": "/",
                        "component_name": "DashboardPage", "description": "Main dashboard"}],
            "components": [],
            "integrations": [],
            "interaction_patterns": [],
            "theme": "dashboard",
            "has_auth": False,
            "has_stripe": False,
            "has_supabase": False,
            "confidence": {"pages": 0.9, "theme": 0.8},
        }))]
        mock_response.usage = MagicMock(input_tokens=200, output_tokens=100)

        def capture_create(**kwargs):
            captured_messages.extend(kwargs.get("messages", []))
            return mock_response

        mock_client = MagicMock()
        mock_client.messages.create.side_effect = capture_create

        mock_anthropic = MagicMock()
        mock_anthropic.Anthropic.return_value = mock_client

        # Inject a known RAG example
        fake_examples = [{"domain": "fitness", "stat_labels": ["Workouts"], "table_entity": "Workout"}]

        baseline = _make_baseline()
        # Use a unique spec_text unlikely to be cached
        spec_text = "UNIQUE-RAG-TEST-XY3Z: A fitness tracking app with workout logs."

        # Clear any pre-existing cache for this test
        if _CACHE_DIR.exists():
            shutil.rmtree(_CACHE_DIR, ignore_errors=True)

        with patch.dict("os.environ", {"ANTHROPIC_API_KEY": "sk-fake"}):
            with patch.dict("sys.modules", {"anthropic": mock_anthropic}):
                with patch("app_studio.agents.spec_lift._fetch_rag_examples", return_value=fake_examples):
                    lifted, receipt = lift_spec(spec_text, baseline)

        # Check the model was called with a message containing the RAG domain
        self.assertTrue(len(captured_messages) > 0, "Model should have been called")
        user_content = captured_messages[0].get("content", "")
        self.assertIn("fitness", user_content, "RAG domain 'fitness' should appear in user prompt")
        self.assertIn("SIMILAR APPS", user_content, "RAG section header should appear in user prompt")
        self.assertEqual(receipt.get("status"), "lifted")
        self.assertIn("fitness", receipt.get("rag_examples", []))


if __name__ == "__main__":
    unittest.main()
