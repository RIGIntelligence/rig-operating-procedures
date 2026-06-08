"""Phase 18 — the REAL baseline corpus (Spec §7), replacing the synthetic anchor.

Non-vacuous: a generic exemplar text scored through a mechanism/reality engine lands at/below the
generic median (σ < pass) — i.e. generic text fails the gate it should fail; a strong feature dict
clears it. The corpus is deterministic (rebuild → identical) and per-engine (not one shared tuple),
and the registry actually consumes it.
"""
import unittest

from app_studio.deviate.baseline_corpus import (
    GENERIC_EXEMPLARS, baseline_for, build_corpus, load_corpus,
)
from app_studio.deviate.core.math import robust_mad_z
from app_studio.deviate.engines.registry import ENGINES_BY_NAME, GENERIC_BASELINE
from app_studio.deviate.text_features import extract_features, properties


class TestExtractor(unittest.TestCase):
    def test_generic_text_has_high_cliche_density(self):
        p = properties(GENERIC_EXEMPLARS["saas_landing"])
        self.assertGreater(p["generic"], 0.0)

    def test_inverse_polarity_maps_cliches_to_low_avoidance(self):
        # a cliché-dense text → LOW ClicheAvoidance (inverse mapping)
        feats = extract_features("unlock transform seamless leverage synergy empower elevate",
                                 ["ClicheAvoidance"])
        self.assertLess(feats["ClicheAvoidance"], 100.0)

    def test_extract_is_deterministic(self):
        names = ["CausalLinkDensity", "EvidenceDensity"]
        a = extract_features(GENERIC_EXEMPLARS["consultant"], names)
        b = extract_features(GENERIC_EXEMPLARS["consultant"], names)
        self.assertEqual(a, b)


class TestCorpus(unittest.TestCase):
    def test_corpus_covers_soft_engines(self):
        c = build_corpus()
        self.assertGreaterEqual(len(c), 29)            # 20 cognitive + ~9 nature with raw formulas
        for scores in c.values():
            self.assertEqual(len(scores), len(GENERIC_EXEMPLARS))

    def test_corpus_is_deterministic(self):
        self.assertEqual(build_corpus(), build_corpus())

    def test_baselines_are_per_engine_not_shared(self):
        mech = baseline_for("MechanismFurnace")
        gravity = baseline_for("GravityEscape")
        self.assertIsNotNone(mech)
        self.assertNotEqual(mech, gravity)             # each engine has its own generic distribution
        self.assertNotEqual(mech, GENERIC_BASELINE)    # no longer the synthetic anchor

    def test_registry_consumes_corpus(self):
        # the live engine's baseline IS the corpus distribution
        self.assertEqual(tuple(ENGINES_BY_NAME["MechanismFurnace"].baseline),
                         baseline_for("MechanismFurnace"))


class TestCorpusGating(unittest.TestCase):
    def test_generic_text_fails_mechanism_gate(self):  # the whole point: generic blocks
        e = ENGINES_BY_NAME["MechanismFurnace"]
        feats = extract_features(GENERIC_EXEMPLARS["generic_gpt"], list(e.raw_fn.feature_names))
        s = e.score(feats)
        self.assertEqual(s.status, "BLOCK")            # generic prose has no mechanism → below +3σ

    def test_strong_mechanism_passes_vs_real_corpus(self):
        e = ENGINES_BY_NAME["MechanismFurnace"]
        strong = {k: 95 for k in e.raw_fn.feature_names}
        self.assertGreaterEqual(robust_mad_z(e.raw_fn(strong), e.baseline), 3.0)
        self.assertEqual(e.score(strong).status, "PASS")


if __name__ == "__main__":
    unittest.main()
