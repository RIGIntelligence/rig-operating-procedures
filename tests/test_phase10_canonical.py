"""Phase 10 — canonical DES formulas ported from Master Implementation Spec [65].

Proves the port is faithful: exact engine roster + names, the spec's risk hard-blocks fire on a
planted breach (non-vacuous), the verbatim weights produce the expected raw score, and the physics
layer is in the spec's canonical order.
"""
import unittest

from app_studio.deviate.core.base import weighted_blend
from app_studio.deviate.engines.registry import (
    ALL_ENGINES, ENGINES_BY_ID, ENGINES_BY_NAME, resolve_engines,
)


class TestRoster(unittest.TestCase):
    def test_forty_engines_three_layers(self):
        self.assertEqual(len(ALL_ENGINES), 40)
        layers = {"cognitive": 0, "nature": 0, "physics": 0}
        for e in ALL_ENGINES:
            layers[e.layer] += 1
        self.assertEqual(layers, {"cognitive": 20, "nature": 10, "physics": 10})

    def test_canonical_cognitive_names_13_to_20(self):
        # Spec [65] §2 — the engines that differ from the old roster
        for eid, name in ((13, "ZeigarnikResidue"), (14, "SomaticMarker"), (15, "OpponentProcess"),
                          (16, "SignalToNoiseDiscriminability"), (17, "HedonicAdaptationResistance"),
                          (18, "KolmogorovOriginality"), (19, "ConfidenceCalibration"),
                          (20, "CognitiveSovereigntyShield")):
            self.assertEqual(ENGINES_BY_ID[eid].name, name)

    def test_physics_canonical_order(self):
        # Spec [65] §4 order: 33 Phase Transition · 36 Casimir · 38 Speed of Light
        self.assertEqual(ENGINES_BY_ID[33].name, "PhaseTransition")
        self.assertEqual(ENGINES_BY_ID[36].name, "CasimirEffect")
        self.assertEqual(ENGINES_BY_ID[38].name, "SpeedOfLight")


class TestVerbatimWeights(unittest.TestCase):
    def test_mechanism_furnace_weights(self):
        # 0.25·CausalLinkDensity + 0.20·FeedbackLoopClarity + … (Spec §2 Engine 04)
        e = ENGINES_BY_NAME["MechanismFurnace"]
        raw = e.raw_fn({"CausalLinkDensity": 100})  # only the 0.25 term contributes
        self.assertAlmostEqual(raw, 25.0, places=3)

    def test_gravity_escape_weights(self):
        e = ENGINES_BY_NAME["GravityEscape"]
        raw = e.raw_fn({"SemanticDistanceFromGenericCenter": 100})  # 0.30 term
        self.assertAlmostEqual(raw, 30.0, places=3)

    def test_feynman_is_inversion(self):
        e = ENGINES_BY_NAME["FeynmanXRay"]
        clean = e.raw_fn({})                       # no gaps → raw 100
        gappy = e.raw_fn({"UndefinedTerms": 100, "MissingCausalSteps": 100})  # 0.25+0.25 gap=50
        self.assertAlmostEqual(clean, 100.0, places=3)
        self.assertAlmostEqual(gappy, 50.0, places=3)


class TestRiskHardBlocks(unittest.TestCase):
    """Each Spec [65] risk gate must fire on a planted breach (BLOCK before σ)."""

    def test_manipulation_risk_blocks_voltage(self):  # planted RED
        e = ENGINES_BY_NAME["VoltageReactor"]
        s = e.score({"EmotionalSalience": 95, "StakesClarity": 95, "EmotionalIntensity": 100,
                     "RealityAnchorRaw": 0, "UserAgencyRaw": 0})  # risk = 1·1·1 = 1.0 > 0.35
        self.assertEqual(s.status, "BLOCK")
        self.assertIn("manipulation", s.reason.lower())

    def test_reactance_risk_blocks_autonomy(self):  # planted RED
        e = ENGINES_BY_NAME["AutonomyCalibration"]
        s = e.score({"PerceivedPressure": 100, "FreedomThreat": 100, "StakesIntensity": 100,
                     "TrustLevel": 0})  # risk = 1.0 > 0.40
        self.assertEqual(s.status, "BLOCK")
        self.assertIn("reactance", s.reason.lower())

    def test_cognitive_surrender_blocks_sovereignty(self):  # planted RED
        e = ENGINES_BY_NAME["CognitiveSovereigntyShield"]
        s = e.score({"AIConfidence": 100, "UserFatigue": 100, "OutputVolume": 100,
                     "VerificationPrompts": 0, "HumanDecisionCheckpoint": 0})  # risk 1.0 > 0.35
        self.assertEqual(s.status, "BLOCK")
        self.assertIn("surrender", s.reason.lower())

    def test_surprise_incoherence_blocks(self):  # planted RED
        e = ENGINES_BY_NAME["PredictiveErrorCalibration"]
        s = e.score({"ExpectationViolation": 95, "CoherenceAfterSurprise": 10})
        self.assertEqual(s.status, "BLOCK")

    def test_unsupported_certainty_blocks(self):  # planted RED
        e = ENGINES_BY_NAME["ConfidenceCalibration"]
        s = e.score({"CalibrationAccuracy": 95, "HighConfidenceClaims": 5, "EvidenceDensity": 20})
        self.assertEqual(s.status, "BLOCK")

    def test_feynman_unsupported_claim_blocks(self):  # planted RED
        e = ENGINES_BY_NAME["FeynmanXRay"]
        s = e.score({"UnsupportedClaims": 80, "EvidenceDensity": 20})
        self.assertEqual(s.status, "BLOCK")

    def test_risk_gates_do_not_fire_when_clean(self):
        e = ENGINES_BY_NAME["VoltageReactor"]
        s = e.score({"EmotionalSalience": 95, "StakesClarity": 95, "ContrastVoltage": 95,
                     "NarrativeTension": 95, "ReliefArc": 95, "PeakEndStrength": 95,
                     "DesireMomentum": 95, "EmotionalIntensity": 50,
                     "RealityAnchorRaw": 95, "UserAgencyRaw": 95})  # risk ≈ 0.5·0.05·0.05 ≈ 0.001
        self.assertEqual(s.status, "PASS")


class TestNatureGates(unittest.TestCase):
    def test_pheromone_saturation_blocks(self):  # planted RED
        e = ENGINES_BY_NAME["PheromoneSaturation"]
        s = e.score({"ExplorationBalance": 90, "PheromoneMax": 100, "PheromoneMean": 10,
                     "SaturationCeiling": 5})  # 100/10 = 10 > 5
        self.assertEqual(s.status, "BLOCK")

    def test_coral_monoculture_blocks(self):  # planted RED
        e = ENGINES_BY_NAME["CoralReefEvolver"]
        s = e.score({"ReefDiversity": 90, "ReefEntropy": 10, "EntropyFloor": 30})
        self.assertEqual(s.status, "BLOCK")

    def test_cuckoo_out_of_band_blocks(self):  # planted RED
        e = ENGINES_BY_NAME["CuckooParasite"]
        s = e.score({"ReplacementDiscipline": 90, "ReplacementProb": 0.9})  # > 0.4
        self.assertEqual(s.status, "BLOCK")


class TestPhysicsCanonical(unittest.TestCase):
    def test_tunneling_blocks_claimed_breakthrough_no_coherence(self):  # planted RED
        e = ENGINES_BY_NAME["QuantumTunneling"]
        s = e.score({"OrthodoxyStrength": 50, "RegulatoryDensity": 50, "BarrierWidth": 5,
                     "CoherenceMass": 1, "ClaimedBreakthrough": 1})  # huge barrier → T≈0 < 0.01
        self.assertEqual(s.status, "BLOCK")

    def test_pauli_duplicate_blocks(self):  # planted RED
        e = ENGINES_BY_NAME["PauliExclusion"]
        s = e.score({"StateSimilarityToExisting": 0.99, "IdentityDistinct": 1})
        self.assertEqual(s.status, "BLOCK")

    def test_absolute_zero_blocks(self):  # planted RED
        e = ENGINES_BY_NAME["AbsoluteZero"]
        s = e.score({"ClaimsAbsolute": 1, "ResidualNoise": 5})
        self.assertEqual(s.status, "BLOCK")

    def test_clean_physics_passes(self):
        for eid in range(31, 41):
            self.assertEqual(ENGINES_BY_ID[eid].score({}).status, "PASS")


if __name__ == "__main__":
    unittest.main()
