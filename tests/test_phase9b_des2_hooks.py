"""Phase 9B — DES² amplifiers + Hermes hooks.

Non-vacuous: a mechanism-free / unsourced / generic artifact hard-blocks at tier ≥ client; the
circuit breaker blocks a physics violation and a sub-floor RIG-L; adversarial_review blocks a
self-review. A strong artifact passes and amplifies.
"""
import unittest

from app_studio.deviate.amplifiers import apply_des2, run_des2
from app_studio.deviate import hooks


def _strong_evidence():
    return {
        "mechanismMap": ["input→A", "A→B", "B→output"],
        "totalClaims": 4, "sourcedClaims": 4,
        "falsificationConditions": ["if X then score wrong"],
        "specificity": 88,
        "predictedSigma": 5.0, "realizedSigma": 4.5,
    }


# A feature set that scores high σ on the cognitive engines (well above the +3 floor). Canonical
# Spec [65] feature names; every engine reads all 95s → high raw → high σ. FeynmanXRay is an
# inversion (raw = 100 − gap), so its gap features are LOW (0) to make the inverted raw high.
def _strong_features():
    high = {k: 95 for k in (
        "SemanticDistanceFromGenericCenter", "StructuralDistanceFromMedian", "ClicheAvoidance",
        "CategoryConventionBreak", "IdentitySpecificity",
        "ClaimVerifiability", "EvidenceDensity", "SourceReliability", "ContradictionHandling",
        "UncertaintyDisclosure", "Falsifiability",
        "CausalLinkDensity", "FeedbackLoopClarity", "ConstraintVisibility",
        "FailureModeCoverage", "OperationalSpecificity", "Testability",
        "AssumptionRemoval", "CategoryFrameBreak", "OrthodoxyViolation",
        "ReframeStrength", "FirstPrinciplesRebuild", "IrreversibilityOfInsight",
        "DomainDistance", "StructuralAlignment", "PracticalTransfer",
        "EmergentPropertyCreation", "MetaphorNonDecorativeness",
        "EmotionalSalience", "StakesClarity", "ContrastVoltage", "NarrativeTension",
        "ReliefArc", "PeakEndStrength", "DesireMomentum",
        "CandidateBreadth", "MutationDistance", "SelectionPressure", "QualityDiversity",
        "NoveltySearchSignal", "VisibleRejections",
        "NamedMechanismCount", "PhraseDensity", "RecallHookStrength", "DiagramMemorability",
        "SpacedRepetitionFitness", "CallbackPotential",
        "DeadlinePresence", "ForecastQuality", "KillCriteriaClarity", "OptionalityVisibility",
        "CompoundingLoopExposure", "TimeHorizonBalance",
        "RealityAnchorRaw", "UserAgencyRaw",  # keep manipulation risk low for VoltageReactor
    )}
    names = ["GravityEscape", "RealityAnchor", "FeynmanXRay", "MechanismFurnace", "RuptureEngine",
             "CollisionCollider", "VoltageReactor", "EvolutionaryMemoryFlywheel", "MemoryResidue",
             "TemporalHorizonIntegrity"]
    return {n: dict(high) for n in names}


class TestDES2(unittest.TestCase):
    def test_strong_evidence_amplifies(self):
        r = run_des2(_strong_evidence(), tier="client")
        self.assertTrue(r.ok)
        self.assertGreater(r.amplification, 6.0)  # ~1.5·1.4·1.6·1.3·1.5 ≈ 6.55

    def test_mechanism_free_hard_blocks_at_client(self):  # planted RED
        ev = _strong_evidence(); ev["mechanismMap"] = []
        r = run_des2(ev, tier="client")
        self.assertFalse(r.ok)
        self.assertTrue(any("mechanism" in b.lower() for b in r.hard_blocks))

    def test_unsourced_hard_blocks_at_client(self):  # planted RED
        ev = _strong_evidence(); ev["sourcedClaims"] = 1
        self.assertFalse(run_des2(ev, tier="client").ok)

    def test_generic_specificity_hard_blocks(self):  # planted RED — anti-generic floor
        ev = _strong_evidence(); ev["specificity"] = 50
        self.assertFalse(run_des2(ev, tier="client").ok)

    def test_internal_tier_does_not_hard_block_on_missing_source(self):
        ev = _strong_evidence(); ev["sourcedClaims"] = 0; ev["specificity"] = 78
        # internal_note tier: source/mechanism are soft; specificity floor 75 still met
        self.assertTrue(run_des2(ev, tier="internal_note").ok)

    def test_apply_overlay_downgrades_on_hard_block(self):  # planted RED
        base = {"status": "pass", "tier": "client", "rigL": 6.0}
        ev = _strong_evidence(); ev["specificity"] = 10
        out = apply_des2(base, ev, tier="client")
        self.assertEqual(out["status"], "block")
        self.assertIn("des2", out)


class TestHooks(unittest.TestCase):
    def test_completion_scorer_returns_scorecard(self):
        out = hooks.completion_scorer(_strong_features(), mission_id="m1", tier="client", mode="standard")
        self.assertEqual(out["hook"], "completion_scorer")
        self.assertIn("rigL", out)

    def test_circuit_breaker_blocks_physics_violation(self):  # planted RED
        feats = {"FineTuning": {"ViableBand": 90, "ParameterSpace": 100}}  # ratio 0.9 > 0.10 → BLOCK
        out = hooks.circuit_breaker(feats, tier="client", mode="doctrine")
        self.assertTrue(out["block"])
        self.assertIn("physics", out["reason"].lower())

    def test_circuit_breaker_blocks_subfloor_rigl(self):  # planted RED — empty features → low σ
        out = hooks.circuit_breaker({}, tier="published", mode="standard")
        self.assertTrue(out["block"])

    def test_circuit_breaker_clears_strong_artifact(self):
        out = hooks.circuit_breaker(_strong_features(), tier="client", mode="standard")
        self.assertFalse(out["block"])

    def test_adversarial_review_blocks_self_review(self):  # planted RED
        out = hooks.adversarial_review(_strong_features(), generator="claude", verifier="claude",
                                       reviewer="claude", tier="published", mode="standard")
        self.assertTrue(out["block"])
        self.assertFalse(out["independent"])

    def test_adversarial_review_clears_independent_strong(self):
        out = hooks.adversarial_review(_strong_features(), generator="claude", verifier="codex",
                                       reviewer="hermes", tier="published", mode="standard")
        self.assertFalse(out["block"])

    def test_cron_recalibrates_corpus_deterministically(self):
        out = hooks.cron()
        self.assertEqual(out["hook"], "cron")
        self.assertEqual(out["desCorpusRecal"]["status"], "recalibrated")
        # deterministic: rebuilding from the same exemplars does not move the frozen corpus
        self.assertFalse(out["desCorpusRecal"]["changed"])
        self.assertTrue(out["pending"])  # the two real-history items are still honestly pending

    def test_kanban_promotes_only_high_rigl(self):
        weak = hooks.kanban_event({}, mission_id="m")
        self.assertFalse(weak["promote"])


if __name__ == "__main__":
    unittest.main()
