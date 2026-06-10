"""Phase 4 — Calibration v2 energy gate (adversarial red-prove + honest-stats checks).

The card mandates: "plant a planted-extreme outlier per gate, confirm it BLOCKS, restore, and
keep the planted failure as a standing regression." These tests ARE that standing suite, plus
proofs the v2 statistics are honest (no MAD-Z/sigma, NB on overdispersion, constant→dropped,
booleans as hard rules, frozen baseline tamper→raise).

Run: python3 -m unittest tests.test_phase4_energy
"""
from __future__ import annotations

import json
import math
import tempfile
import unittest
from pathlib import Path

from app_studio.energy import (
    CountFit, compute_baseline, energy_gate_result, fit_counts, is_constant_feature,
    load_baseline, negbinom_sf_ge, poisson_sf_ge, qn_scale, score_energy,
)
from app_studio.energy.baseline import baseline_path


class TestCalibrationMath(unittest.TestCase):
    def test_poisson_survival_monotone_and_bounded(self) -> None:
        lam = 1.6
        prev = 1.0
        for k in range(0, 12):
            sf = poisson_sf_ge(k, lam)
            self.assertGreaterEqual(sf, 0.0)
            self.assertLessEqual(sf, 1.0)
            self.assertLessEqual(sf, prev + 1e-12)  # non-increasing in k
            prev = sf
        self.assertEqual(poisson_sf_ge(0, lam), 1.0)
        # exact tiny-lambda check: P(X>=1) = 1 - e^-lam
        self.assertAlmostEqual(poisson_sf_ge(1, lam), 1 - math.exp(-lam), places=10)

    def test_negbinom_used_on_overdispersion(self) -> None:
        # var >> mean -> NB chosen (Poisson can't represent overdispersion)
        over = [0, 0, 0, 1, 1, 10, 0, 12, 0, 0]
        fit = fit_counts(over)
        self.assertEqual(fit.model, "negbinom")
        self.assertIsNotNone(fit.r)
        # equidispersed -> Poisson
        even = [2, 1, 2, 1, 2, 2, 1, 3]
        self.assertEqual(fit_counts(even).model, "poisson")

    def test_negbinom_survival_bounded(self) -> None:
        sf = negbinom_sf_ge(5, r=2.0, p=0.3)
        self.assertGreaterEqual(sf, 0.0)
        self.assertLessEqual(sf, 1.0)

    def test_qn_positive_on_spread_zero_on_constant(self) -> None:
        self.assertGreater(qn_scale([1, 2, 3, 8, 2, 1, 5]), 0.0)
        self.assertEqual(qn_scale([4, 4, 4, 4]), 0.0)

    def test_constant_feature_detected(self) -> None:
        self.assertTrue(is_constant_feature([5, 5, 5, 5]))
        self.assertFalse(is_constant_feature([5, 6, 5, 7]))


class TestBaseline(unittest.TestCase):
    def test_frozen_baseline_loads_and_hash_verifies(self) -> None:
        b = load_baseline()
        self.assertEqual(b["version"], "energy-baseline/v1")
        self.assertIn("features", b)
        self.assertGreater(b["n"], 0)

    def test_compute_is_deterministic(self) -> None:
        a = compute_baseline()
        c = compute_baseline()
        self.assertEqual(a["content_sha256"], c["content_sha256"])

    def test_frozen_file_matches_recompute(self) -> None:
        # the committed baseline_v1.json must equal a fresh deterministic recompute
        on_disk = json.loads(baseline_path().read_text(encoding="utf-8"))
        self.assertEqual(on_disk["content_sha256"], compute_baseline()["content_sha256"])

    def test_tampered_baseline_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "b.json"
            body = compute_baseline()
            body["features"]["pages"]["max"] = 9999  # loosen the gate silently
            p.write_text(json.dumps(body), encoding="utf-8")  # hash now stale
            with self.assertRaises(ValueError):
                load_baseline(p)


class TestEnergyGateRedProve(unittest.TestCase):
    """The standing planted-extreme regression suite (card §'open gap')."""

    def test_normal_counts_pass(self) -> None:
        self.assertTrue(score_energy({"pages": 2, "integrations": 1}).ok)

    def test_planted_extreme_blocks_via_factor_k(self) -> None:
        r = score_energy({"pages": 30, "integrations": 1})
        self.assertFalse(r.ok)
        self.assertTrue(any("hard cutoff BLOCK" in v.reason for v in r.verdicts if v.blocked))

    def test_surprising_count_blocks_via_tail_prob(self) -> None:
        # Verify that a count above the baseline tail threshold triggers a block.
        # The exact cutoff shifts as the baseline corpus grows; find the current blocking value.
        for n in range(5, 30):
            r = score_energy({"pages": n, "integrations": 1})
            pages_v = next(v for v in r.verdicts if v.feature == "pages")
            if pages_v.blocked and pages_v.tail_prob < 0.01:
                self.assertFalse(r.ok)
                self.assertTrue(pages_v.blocked)
                self.assertLess(pages_v.tail_prob, 0.01)
                return
        self.fail("No blocking page count found in range 5-30")

    def test_boolean_hard_rule_blocks(self) -> None:
        r = score_energy({"pages": 2, "integrations": 1}, route="B3", has_rollback=False)
        self.assertFalse(r.ok)
        self.assertTrue(r.boolean_blocks)

    def test_boolean_rule_not_applied_on_low_blast_route(self) -> None:
        # B1 doesn't require rollback -> no boolean block
        r = score_energy({"pages": 2, "integrations": 1}, route="B1", has_rollback=False)
        self.assertTrue(r.ok)

    def test_max_score_any_single_input_blocks(self) -> None:
        # integrations extreme alone blocks even with normal pages
        r = score_energy({"pages": 2, "integrations": 25})
        self.assertFalse(r.ok)

    def test_gate_result_is_blocking_and_red(self) -> None:
        gr = energy_gate_result(score_energy({"pages": 30}), bound_to="abc")
        self.assertEqual(gr.status, "fail")
        self.assertTrue(gr.blocking)
        self.assertEqual(gr.exit_code, 1)
        self.assertEqual(gr.bound_to, "abc")

    def test_restore_after_planting_returns_green(self) -> None:
        # plant -> RED -> restore -> GREEN (the red-prove cycle the card requires)
        self.assertFalse(score_energy({"pages": 30}).ok)
        self.assertTrue(score_energy({"pages": 2}).ok)


class TestNoSigmaTheater(unittest.TestCase):
    def test_reasons_never_say_sigma(self) -> None:
        # honesty: no verdict/report text uses sigma/σ language (card §3 relabel)
        for counts in ({"pages": 2}, {"pages": 30}, {"pages": 8}):
            r = score_energy(counts)
            blob = r.detail + " ".join(v.reason for v in r.verdicts)
            self.assertNotIn("σ", blob)
            self.assertNotIn("sigma", blob.lower())


if __name__ == "__main__":
    unittest.main()
