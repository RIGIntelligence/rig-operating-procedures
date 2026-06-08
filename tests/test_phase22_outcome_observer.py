"""Phase 22 — the §8 Outcome Observer + Brier learning loop.

Non-vacuous: an overconfident prediction (predicted pass, realized fail) is flagged + drives the
'be more conservative' weight signal; a well-calibrated set scores a low Brier; pending predictions
are reported as pending, not scored (never fabricated).
"""
import tempfile
import unittest
from pathlib import Path

from app_studio.deviate.outcome_observer import (
    OutcomeRecord, observe, pass_probability, record_prediction, record_realized,
)


class TestPassProbability(unittest.TestCase):
    def test_maps_rigl_to_0_1(self):
        self.assertEqual(pass_probability(10), 1.0)
        self.assertEqual(pass_probability(0), 0.0)
        self.assertEqual(pass_probability(5), 0.5)


class TestOutcomeLoop(unittest.TestCase):
    def test_record_realize_observe(self):
        with tempfile.TemporaryDirectory() as d:
            record_prediction(OutcomeRecord("m1", "spec", predicted_rig_l=8.0), ledger_dir=d)
            self.assertTrue(record_realized("m1", "spec", 1, ledger_dir=d))
            rep = observe(d)
            self.assertEqual(rep.scored, 1)
            self.assertEqual(rep.pending, 0)
            self.assertIsNotNone(rep.brier)

    def test_pending_not_scored(self):
        with tempfile.TemporaryDirectory() as d:
            record_prediction(OutcomeRecord("m1", "spec", predicted_rig_l=8.0), ledger_dir=d)
            rep = observe(d)
            self.assertEqual(rep.pending, 1)
            self.assertEqual(rep.scored, 0)
            self.assertIsNone(rep.brier)          # nothing realized → no fake Brier

    def test_overconfident_flagged_and_drives_conservative_signal(self):  # planted RED-ish
        with tempfile.TemporaryDirectory() as d:
            # predicted strong (RIG-L 9 → p 0.9) but it failed in reality
            record_prediction(OutcomeRecord("m1", "a", predicted_rig_l=9.0), ledger_dir=d)
            record_realized("m1", "a", 0, ledger_dir=d)
            rep = observe(d)
            self.assertTrue(rep.overconfident)
            self.assertIn("OVERCONFIDENT", rep.weight_signal)
            self.assertGreater(rep.brier, 0.5)    # 0.9 vs 0 → (0.9)^2 = 0.81

    def test_well_calibrated_low_brier(self):
        with tempfile.TemporaryDirectory() as d:
            record_prediction(OutcomeRecord("m1", "a", predicted_rig_l=9.0), ledger_dir=d)
            record_realized("m1", "a", 1, ledger_dir=d)        # predicted pass, held
            record_prediction(OutcomeRecord("m2", "b", predicted_rig_l=1.0), ledger_dir=d)
            record_realized("m2", "b", 0, ledger_dir=d)        # predicted block, failed
            rep = observe(d)
            self.assertLessEqual(rep.brier, 0.1)
            self.assertIn("well-calibrated", rep.weight_signal)


if __name__ == "__main__":
    unittest.main()
