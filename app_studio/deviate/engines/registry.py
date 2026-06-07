"""deviate/engines/registry.py — the canonical 40-engine roster (Master Build Card §1.4, §5.2).

All 40 engines as data-driven DeviationEngine instances across 3 layers:
  L1 Cognitive 01–20 (OUTPUT, soft σ≥3)   L2 Nature 21–30 (PROCESS, soft σ≥3)
  L3 Physics  31–40 (STATE, HARD gates — a True predicate short-circuits the pipeline)

Soft engines use a weighted blend over a feature dict (0–100 features). Card-given weights are
verbatim (MechanismFurnace, Rupture, CollisionCollider); others use principled equal weights over
the engine's named components. Physics engines use literal state-invariant predicates from §5.2
(FineTuning ratio, Hawking volume/entropy, Bell |S|>2, Vacuum variance, etc.).

A shared synthetic generic baseline (centred ~50/100, the "generic median" anchor) lets σ be
computed deterministically; the production baseline corpus (§9, 10 types × 40 engines) is the
recalibration target — a documented Phase-7B item, not a fabricated history.
"""
from __future__ import annotations

from ..core.base import (
    LAYER_COGNITIVE, LAYER_NATURE, LAYER_PHYSICS, DeviationEngine, weighted_blend,
)

# Generic baseline anchor: default-LLM outputs cluster around the 0σ "generic median" (~50/100)
# with modest spread. Used for every soft engine until the real corpus (§9) is built (7B).
GENERIC_BASELINE = (38.0, 44.0, 47.0, 50.0, 50.0, 52.0, 55.0, 58.0, 61.0, 64.0)


def _eq(*features: str) -> dict[str, float]:
    """Equal weights over named features (sum to 1.0)."""
    w = round(1.0 / len(features), 6)
    return {f: w for f in features}


# ── L1 Cognitive 01–20 (OUTPUT, ±20σ) ───────────────────────────────────────────────────────
_COGNITIVE: list[DeviationEngine] = [
    DeviationEngine(1, "GravityEscape", LAYER_COGNITIVE, "output",
                    raw_fn=weighted_blend(_eq("DistanceFromGenericCenter", "Specificity", "NonObviousness")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(2, "RealityAnchor", LAYER_COGNITIVE, "output",
                    raw_fn=weighted_blend(_eq("GroundednessInFacts", "VerifiableClaims", "ConcreteReferents")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(3, "FeynmanXRay", LAYER_COGNITIVE, "output",
                    raw_fn=weighted_blend(_eq("ExplanatoryDepth", "FirstPrinciplesClarity", "JargonRemoval")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(4, "MechanismFurnace", LAYER_COGNITIVE, "output",
                    raw_fn=weighted_blend({  # §5.2 verbatim weights
                        "CausalLinkDensity": 0.25, "FeedbackLoopClarity": 0.20,
                        "ConstraintVisibility": 0.20, "FailureModeCoverage": 0.15,
                        "OperationalSpecificity": 0.10, "Testability": 0.10}),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(5, "RuptureEngine", LAYER_COGNITIVE, "output",
                    raw_fn=weighted_blend({  # §5.2 verbatim
                        "AssumptionRemoval": 0.25, "CategoryFrameBreak": 0.20,
                        "OrthodoxyViolation": 0.20, "ReframeStrength": 0.15,
                        "FirstPrinciplesRebuild": 0.10, "IrreversibilityOfInsight": 0.10}),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(6, "CollisionCollider", LAYER_COGNITIVE, "output",
                    raw_fn=weighted_blend({  # §5.2 verbatim
                        "DomainDistance": 0.25, "StructuralAlignment": 0.25,
                        "PracticalTransfer": 0.20, "EmergentPropertyCreation": 0.15,
                        "MetaphorNonDecorativeness": 0.15}),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(7, "VoltageReactor", LAYER_COGNITIVE, "output",
                    raw_fn=weighted_blend(_eq("TensionHeld", "ProvocationStrength", "ChargeRetention")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(8, "EvolutionaryMemoryFlywheel", LAYER_COGNITIVE, "output",
                    raw_fn=weighted_blend(_eq("CompoundingReuse", "PriorArtIntegration", "IterationGain")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(9, "MemoryResidue", LAYER_COGNITIVE, "output",
                    raw_fn=weighted_blend(_eq("Stickiness", "Distinctiveness", "RecallTrigger")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(10, "TemporalHorizonIntegrity", LAYER_COGNITIVE, "output",
                    raw_fn=weighted_blend(_eq("LongRangeCoherence", "DurabilityOfClaim", "NonFaddishness")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(11, "AutonomyCalibration", LAYER_COGNITIVE, "output",
                    raw_fn=weighted_blend(_eq("SelfDirection", "DependencyMinimization", "AgencyClarity")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(12, "PredictiveErrorCalibration", LAYER_COGNITIVE, "output",
                    raw_fn=weighted_blend(_eq("PredictionPrecision", "ErrorAcknowledgement", "UpdateDiscipline")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(13, "AntiSlopAuditor", LAYER_COGNITIVE, "output",
                    raw_fn=weighted_blend(_eq("MedianPhrasingAbsence", "FillerRemoval", "ClicheAbsence")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(14, "SpecificityGate", LAYER_COGNITIVE, "output",
                    raw_fn=weighted_blend(_eq("ConcreteDetail", "NamedEntities", "QuantifiedClaims")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(15, "SourcePerClaim", LAYER_COGNITIVE, "output",
                    raw_fn=weighted_blend(_eq("ClaimSourceCoverage", "SourceQuality", "TraceabilityHash")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(16, "FalsificationPreRegister", LAYER_COGNITIVE, "output",
                    raw_fn=weighted_blend(_eq("FalsifiableConditions", "PreRegistrationClarity", "Testability")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(17, "DissentRecorder", LAYER_COGNITIVE, "output",
                    raw_fn=weighted_blend(_eq("CounterArgumentCoverage", "DissentPreserved", "SteelmanStrength")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(18, "BrierCalibrator", LAYER_COGNITIVE, "output",
                    raw_fn=weighted_blend(_eq("ConfidenceCalibration", "PredictedVsRealized", "OverconfidenceAbsence")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(19, "CognitiveSovereignty", LAYER_COGNITIVE, "output",
                    raw_fn=weighted_blend(_eq("IndependentReasoning", "AuthorityNonDeference", "OriginalSynthesis")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(20, "CompoundingEdge", LAYER_COGNITIVE, "output",
                    raw_fn=weighted_blend(_eq("MoatStrength", "CompoundingRate", "DefensibilityOverTime")),
                    baseline=GENERIC_BASELINE),
]

# ── L2 Nature 21–30 (PROCESS, ±20σ) ─────────────────────────────────────────────────────────
_NATURE: list[DeviationEngine] = [
    DeviationEngine(21, "AntColonyPheromone", LAYER_NATURE, "process",
                    raw_fn=weighted_blend(_eq("PathReinforcement", "PheromoneDecayBalance", "ConvergenceQuality")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(22, "BeeForagingAllocator", LAYER_NATURE, "process",
                    raw_fn=weighted_blend(_eq("ExploitExploreBalance", "ResourceYield", "RecruitmentEfficiency")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(23, "SlimeMoldNetwork", LAYER_NATURE, "process",
                    raw_fn=weighted_blend(_eq("NetworkEfficiency", "FaultTolerance", "AdaptiveRerouting")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(24, "GeneticDiversityPump", LAYER_NATURE, "process",
                    raw_fn=weighted_blend(_eq("PopulationDiversity", "MutationBalance", "SelectionPressure")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(25, "ParticleSwarmCohesion", LAYER_NATURE, "process",
                    raw_fn=weighted_blend(_eq("SwarmCohesion", "VelocityConvergence", "LocalGlobalBalance")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(26, "FireflySynchronization", LAYER_NATURE, "process",
                    raw_fn=weighted_blend(_eq("SyncQuality", "CouplingStrength", "PhaseCoherence")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(27, "ResourceAllocator", LAYER_NATURE, "process",
                    raw_fn=weighted_blend(_eq("NeedAlignment", "TrustWeighting", "AllocationEfficiency")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(28, "WhaleSpiral", LAYER_NATURE, "process",
                    raw_fn=weighted_blend(_eq("SpiralConvergence", "EncirclementQuality", "AnnealingSchedule")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(29, "CuckooParasite", LAYER_NATURE, "process",
                    raw_fn=weighted_blend(_eq("LevyFlightExploration", "AbandonmentRate", "DiscoveryQuality")),
                    baseline=GENERIC_BASELINE),
    DeviationEngine(30, "CoralReefEvolver", LAYER_NATURE, "process",
                    raw_fn=weighted_blend(_eq("ReefDiversity", "SettlementQuality", "DepredationBalance")),
                    baseline=GENERIC_BASELINE),
]


# ── L3 Physics 31–40 (STATE, ±30σ HARD GATES) ──────────────────────────────────────────────
# Literal state-invariant predicates (§5.2). A True return is a short-circuit BLOCK.
def _g_quantum_tunneling(f: dict[str, float]) -> tuple[bool, str]:
    # barrier must be penetrable only with real evidence-energy; opaque barrier with no transmission
    if f.get("BarrierHeight", 0) > 0 and f.get("TransmissionCoefficient", 1) <= 0:
        return True, "Quantum Tunneling: impenetrable barrier, no evidence transmission"
    return False, ""


def _g_pauli_exclusion(f: dict[str, float]) -> tuple[bool, str]:
    if f.get("IdenticalStateOccupancy", 0) > 1:
        return True, "Pauli Exclusion: two artifacts occupy the identical state (duplication)"
    return False, ""


def _g_casimir(f: dict[str, float]) -> tuple[bool, str]:
    if f.get("PlateSeparation", 1.0) <= 0:
        return True, "Casimir: degenerate separation (collapsed constraint)"
    return False, ""


def _g_fine_tuning(f: dict[str, float]) -> tuple[bool, str]:
    # §5.2: FineTuningRatio = ViableBand / ParameterSpace; >0.10 → generic, not fine-tuned
    space = f.get("ParameterSpace", 1.0) or 1.0
    ratio = f.get("ViableBand", 0.0) / space
    if ratio > 0.10:
        return True, f"Fine-Tuning: ratio {ratio:.3f} > 0.10 — parameters generic, not fine-tuned"
    return False, ""


def _g_hawking(f: dict[str, float]) -> tuple[bool, str]:
    # §5.2: InternalVolume > 10·SurfaceArea → black box; ObservedEntropy < 0.4·Expected → block
    if f.get("InternalVolume", 0) > 10 * f.get("SurfaceArea", 0):
        return True, "Hawking Radiation: black-box artifact (InternalVolume > 10·SurfaceArea)"
    if f.get("ObservedEntropy", 1.0) < 0.4 * f.get("ExpectedEntropy", 0.0):
        return True, "Hawking Radiation: information not escaping (entropy too low)"
    return False, ""


def _g_speed_of_light(f: dict[str, float]) -> tuple[bool, str]:
    if f.get("EffectBeforeCause", 0) > 0:
        return True, "Causality: effect precedes cause (acausal claim)"
    return False, ""


def _g_absolute_zero(f: dict[str, float]) -> tuple[bool, str]:
    if f.get("ClaimedActivity", 0) > 0 and f.get("EnergyFloor", 1.0) <= 0:
        return True, "Absolute Zero: claimed activity at zero energy floor"
    return False, ""


def _g_phase_transition(f: dict[str, float]) -> tuple[bool, str]:
    # require hysteresis evidence for a claimed phase change
    if f.get("PhaseChangeClaimed", 0) > 0 and f.get("HysteresisEvidence", 0) <= 0:
        return True, "Phase Transition: claimed transition without hysteresis evidence"
    return False, ""


def _g_bell(f: dict[str, float]) -> tuple[bool, str]:
    # §5.2: coupled-systems claim with |BellS| ≤ 2 is classical correlation, not entanglement
    if f.get("CouplingClaimed", 0) > 0 and abs(f.get("BellS", 0.0)) <= 2:
        return True, f"Bell: |S|={abs(f.get('BellS', 0.0)):.2f} ≤ 2 — classical correlation, not entanglement"
    return False, ""


def _g_vacuum(f: dict[str, float]) -> tuple[bool, str]:
    # §5.2: system claims operating but baseline variance below ε → artificially silent telemetry
    if f.get("SystemOperating", 0) > 0 and f.get("BaselineVariance", 1.0) < f.get("EpsilonVacuum", 1e-6):
        return True, "Vacuum Fluctuation: artificially silent telemetry"
    return False, ""


_PHYSICS: list[DeviationEngine] = [
    DeviationEngine(31, "QuantumTunneling", LAYER_PHYSICS, "state", hard_gate=_g_quantum_tunneling),
    DeviationEngine(32, "PauliExclusion", LAYER_PHYSICS, "state", hard_gate=_g_pauli_exclusion),
    DeviationEngine(33, "CasimirPressure", LAYER_PHYSICS, "state", hard_gate=_g_casimir),
    DeviationEngine(34, "FineTuning", LAYER_PHYSICS, "state", hard_gate=_g_fine_tuning),
    DeviationEngine(35, "HawkingRadiation", LAYER_PHYSICS, "state", hard_gate=_g_hawking),
    DeviationEngine(36, "SpeedOfLightCausality", LAYER_PHYSICS, "state", hard_gate=_g_speed_of_light),
    DeviationEngine(37, "AbsoluteZeroFloor", LAYER_PHYSICS, "state", hard_gate=_g_absolute_zero),
    DeviationEngine(38, "PhaseTransition", LAYER_PHYSICS, "state", hard_gate=_g_phase_transition),
    DeviationEngine(39, "BellEntanglement", LAYER_PHYSICS, "state", hard_gate=_g_bell),
    DeviationEngine(40, "VacuumFluctuation", LAYER_PHYSICS, "state", hard_gate=_g_vacuum),
]

ALL_ENGINES: list[DeviationEngine] = _COGNITIVE + _NATURE + _PHYSICS
ENGINES_BY_ID: dict[int, DeviationEngine] = {e.id: e for e in ALL_ENGINES}
ENGINES_BY_NAME: dict[str, DeviationEngine] = {e.name: e for e in ALL_ENGINES}

# §6.2 review modes — which engines run at each depth.
QUICK_ENGINE_IDS = (1, 2, 9)                       # GravityEscape, RealityAnchor, MemoryResidue
STANDARD_ENGINE_IDS = tuple(range(1, 11))          # Cognitive 01–10
DOCTRINE_ENGINE_IDS = tuple(range(1, 41))          # all 40


def resolve_engines(mode: str) -> list[DeviationEngine]:
    ids = {"quick": QUICK_ENGINE_IDS, "standard": STANDARD_ENGINE_IDS, "doctrine": DOCTRINE_ENGINE_IDS}
    if mode not in ids:
        raise ValueError(f"unknown review mode {mode!r} (quick|standard|doctrine)")
    return [ENGINES_BY_ID[i] for i in ids[mode]]


__all__ = [
    "GENERIC_BASELINE", "ALL_ENGINES", "ENGINES_BY_ID", "ENGINES_BY_NAME",
    "QUICK_ENGINE_IDS", "STANDARD_ENGINE_IDS", "DOCTRINE_ENGINE_IDS", "resolve_engines",
]
