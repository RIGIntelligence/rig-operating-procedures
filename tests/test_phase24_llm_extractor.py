"""Phase 24 — the live LLM feature extractor (Spec §6) with honest fallback.

Non-vacuous: an injected model that returns valid JSON drives `source="llm"`; a model that errors or
returns garbage FALLS BACK to the deterministic extractor (labelled, never a fabricated score). The
fallback path is reproducible. (No network in unit tests — `complete_fn` is injected.)
"""
import unittest

from app_studio.deviate.llm_extractor import llm_extract_features
from app_studio.deviate.score_text import score_text
from app_studio.deviate.text_features import extract_features

NAMES = ["CausalLinkDensity", "FeedbackLoopClarity", "ConstraintVisibility"]


def _good_model(prompt: str, model: str) -> str:
    # answer for whatever features the prompt asked (parse the "FEATURES: a, b, c" line)
    import json as _json
    import re as _re
    m = _re.search(r"FEATURES:\s*(.+)", prompt)
    names = [n.strip() for n in m.group(1).split(",")] if m else []
    return "scores: " + _json.dumps({n: 88 for n in names})


def _garbage_model(prompt: str, model: str) -> str:
    return "I cannot score this artifact."


def _erroring_model(prompt: str, model: str) -> str:
    raise RuntimeError("simulated provider outage")


class TestLlmExtractor(unittest.TestCase):
    def test_valid_json_yields_llm_source(self):
        feats, source = llm_extract_features("some text", NAMES, complete_fn=_good_model)
        self.assertEqual(source, "llm")
        self.assertEqual(feats["CausalLinkDensity"], 88.0)

    def test_garbage_falls_back_deterministic(self):
        feats, source = llm_extract_features("some text", NAMES, complete_fn=_garbage_model)
        self.assertEqual(source, "deterministic-fallback")
        self.assertEqual(feats, extract_features("some text", NAMES))   # exactly the proxy, not faked

    def test_provider_error_falls_back(self):
        feats, source = llm_extract_features("x", NAMES, complete_fn=_erroring_model)
        self.assertEqual(source, "deterministic-fallback")

    def test_clamps_out_of_range_scores(self):
        def over(prompt, model):
            return '{"CausalLinkDensity": 150, "FeedbackLoopClarity": -10, "ConstraintVisibility": 50}'
        feats, _ = llm_extract_features("x", NAMES, complete_fn=over)
        self.assertEqual(feats["CausalLinkDensity"], 100.0)
        self.assertEqual(feats["FeedbackLoopClarity"], 0.0)

    def test_score_text_threads_llm_and_reports_source(self):
        out = score_text("A mechanistic artifact.", mode="quick", complete_fn=_good_model)
        self.assertEqual(out["extractionSource"], "llm")

    def test_score_text_default_is_deterministic(self):
        out = score_text("anything", mode="quick")
        self.assertEqual(out["extractionSource"], "deterministic")


if __name__ == "__main__":
    unittest.main()
