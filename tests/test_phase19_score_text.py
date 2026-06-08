"""Phase 19 — DES scores raw TEXT deterministically (no LLM).

Non-vacuous: generic marketing prose is BLOCKED (below +3σ RIG-L) while a specific, mechanistic,
measured artifact PASSES — the whole point of DES, now demonstrated on raw text. Deterministic
(same text → same verdict); the extracted features are returned as an audit trail.
"""
import unittest

from app_studio.deviate.score_text import features_from_text, score_text

GENERIC = ("Unlock the power of our seamless, all-in-one platform to transform your business and "
           "scale effortlessly. Leverage cutting-edge synergy and best-in-class solutions. "
           "Get started today and take it to the next level.")

STRONG = ("The retry storm happened because tsc runs stacked: edits fire every 5-10s but each tsc "
          "takes 30-60s, so N processes accumulate. The fix is --incremental (reuse .tsbuildinfo, "
          "1-3s) plus timeout 60 so a stuck checker is reaped by the OS. Measured: 47 orphaned "
          "processes before, 0 after. Failure mode: if the buildinfo path is omitted, --noEmit "
          "suppresses the write and incremental silently no-ops.")


class TestScoreText(unittest.TestCase):
    def test_generic_text_blocks(self):  # planted RED — generic prose must fail
        r = score_text(GENERIC, mode="standard", tier="client")
        self.assertEqual(r["status"], "block")
        self.assertLess(r["rigL"], 3.0)

    def test_strong_text_passes_and_outscores_generic(self):
        strong = score_text(STRONG, mode="standard", tier="client")
        generic = score_text(GENERIC, mode="standard", tier="client")
        self.assertGreater(strong["rigL"], generic["rigL"])
        self.assertEqual(strong["status"], "pass")

    def test_deterministic(self):
        a = score_text(STRONG, mode="standard")["rigL"]
        b = score_text(STRONG, mode="standard")["rigL"]
        self.assertEqual(a, b)

    def test_extracted_features_are_returned(self):
        r = score_text(STRONG, mode="quick")
        self.assertIn("extractedFeatures", r)
        self.assertTrue(r["extractedFeatures"])  # non-empty audit trail
        self.assertIn("physicsNote", r)

    def test_physics_only_scored_on_supplied_state(self):
        # a fine-tuning violation supplied as state features short-circuits; text alone does not
        r = score_text(STRONG, mode="doctrine",
                       state_features={"FineTuning": {"ViableBand": 90, "ParameterSpace": 100}})
        self.assertTrue(r["shortCircuited"])
        self.assertEqual(r["weakestGate"], "FineTuning")

    def test_features_from_text_skips_physics_without_state(self):
        by_engine, source = features_from_text(STRONG, mode="doctrine")
        # physics engines (no raw_fn, no supplied state) are absent from the extracted map
        self.assertNotIn("FineTuning", by_engine)
        self.assertIn("MechanismFurnace", by_engine)
        self.assertEqual(source, "deterministic")

    def test_completion_scorer_accepts_text(self):
        from app_studio.deviate.hooks import completion_scorer
        r = completion_scorer(text=GENERIC, mode="standard", tier="client")
        self.assertEqual(r["hook"], "completion_scorer")
        self.assertEqual(r["status"], "block")  # generic text blocks through the hook too


if __name__ == "__main__":
    unittest.main()
