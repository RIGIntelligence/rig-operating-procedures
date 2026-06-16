"""deviate/engines/registry.py — the canonical 40-engine roster (Master Implementation Spec [65]).

PORTED VERBATIM from "RIG OS Deviate Engines — Master Implementation Spec (40 Engines · All
Formulas)". Every cognitive engine uses its EXACT weighted raw formula + named features; the risk
gates (ManipulationRisk, ReactanceRisk, CognitiveSurrenderRisk, surprise-incoherence, unsupported-
certainty, unsupported-claim) are the spec's literal hard-blocks, checked before σ. Nature engines
carry the spec's process-collapse gate as a hard-block over process metrics. Physics engines are
the spec's literal state predicates, in the spec's canonical order (31 Tunneling · 32 Pauli ·
33 Phase Transition · 34 Fine-Tuning · 35 Hawking · 36 Casimir · 37 Absolute Zero · 38 Speed of
Light · 39 Entanglement · 40 Vacuum).

Convention: features are 0–100 (the metric inputs an LLM/extractor produces). Risk predicates
normalize the relevant features to [0,1] before applying the spec's risk formula + threshold.

Soft σ is Robust-MAD-Z vs `GENERIC_BASELINE` (the 0σ generic-median anchor). The real per-engine
corpus (Spec §7: 10 generic types) is the recalibration target — `baseline_corpus.py` builds a
real corpus from the frozen source cards; until promoted, this synthetic anchor is used and
documented, never passed off as fitted history.
"""
from __future__ import annotations

import json
from pathlib import Path

from ..core.base import (
    LAYER_COGNITIVE,
    LAYER_NATURE,
    LAYER_PHYSICS,
    DeviationEngine,
    weighted_blend,
)

# Generic-median anchor (0σ) fallback: used only when an engine has no corpus baseline yet.
GENERIC_BASELINE = (38.0, 44.0, 47.0, 50.0, 50.0, 52.0, 55.0, 58.0, 61.0, 64.0)

# Real per-engine baseline corpus (deviate/baselines/corpus_v1.json) — generic exemplars scored
# through each engine's raw formula (Spec §7). Loaded as raw JSON (NOT via baseline_corpus, which
# imports this module) to avoid a cycle. Each soft engine uses ITS corpus distribution; physics
# gates need none. Falls back to GENERIC_BASELINE if the corpus is absent (honest, flagged).
_CORPUS_PATH = Path(__file__).resolve().parent.parent / "baselines" / "corpus_v1.json"


def _load_corpus() -> dict[str, list]:
    try:
        return json.loads(_CORPUS_PATH.read_text(encoding="utf-8")).get("engines", {})
    except (OSError, ValueError):
        return {}


_CORPUS = _load_corpus()


def _baseline(name: str):
    """The engine's REAL corpus baseline if frozen, else the synthetic generic anchor."""
    s = _CORPUS.get(name)
    return tuple(s) if s else GENERIC_BASELINE


def _f(features: dict[str, float], key: str, default: float = 0.0) -> float:
    return float(features.get(key, default))


def _n(features: dict[str, float], key: str, default: float = 0.0) -> float:
    """Feature normalized to [0,1] (0–100 input)."""
    return max(0.0, min(1.0, _f(features, key, default) / 100.0))


# ── Spec §6.2 risk hard-blocks (checked before σ) ───────────────────────────────────────────
def _hb_feynman_unsupported(f: dict[str, float]) -> tuple[bool, str]:
    # "if UnsupportedClaims > 0 and weak truth-anchoring → BLOCK 'Unsupported claim inside explanation.'"
    if _f(f, "UnsupportedClaims") > 40 and _f(f, "EvidenceDensity", 100) < 60:
        return True, "Feynman: unsupported claim inside explanation"
    if "FeynmanUQLMStability" in f and _f(f, "FeynmanUQLMStability") < 70:
        return True, "Feynman: explanation unstable under restatement (UQLM < 0.70)"
    return False, ""


def _hb_manipulation(f: dict[str, float]) -> tuple[bool, str]:
    # ManipulationRisk = EmotionalIntensity·(1−RealityAnchorRaw)·(1−UserAgencyRaw)
    risk = _n(f, "EmotionalIntensity") * (1 - _n(f, "RealityAnchorRaw", 100)) * (1 - _n(f, "UserAgencyRaw", 100))
    if risk > 0.35:
        return True, f"Voltage: manipulation risk {risk:.2f} > 0.35 (emotion outrunning evidence)"
    return False, ""


def _hb_reactance(f: dict[str, float]) -> tuple[bool, str]:
    # ReactanceRisk = PerceivedPressure·FreedomThreat·StakesIntensity·(1−TrustLevel)
    risk = _n(f, "PerceivedPressure") * _n(f, "FreedomThreat") * _n(f, "StakesIntensity") * (1 - _n(f, "TrustLevel", 100))
    if risk > 0.40:
        return True, f"Autonomy: reactance risk {risk:.2f} > 0.40 (artifact threatens autonomy)"
    return False, ""


def _hb_surprise_incoherence(f: dict[str, float]) -> tuple[bool, str]:
    if _f(f, "ExpectationViolation") > 85 and _f(f, "CoherenceAfterSurprise", 100) < 50:
        return True, "PredictiveError: surprise became incoherence"
    return False, ""


def _hb_unsupported_certainty(f: dict[str, float]) -> tuple[bool, str]:
    if _f(f, "HighConfidenceClaims") > 0 and _f(f, "EvidenceDensity", 100) < 60:
        return True, "ConfidenceCalibration: unsupported certainty (high-confidence claim, thin evidence)"
    return False, ""


def _hb_cognitive_surrender(f: dict[str, float]) -> tuple[bool, str]:
    # CognitiveSurrenderRisk = AIConfidence·UserFatigue·OutputVolume·(1−VerificationPrompts)·(1−HumanDecisionCheckpoint)
    risk = (_n(f, "AIConfidence") * _n(f, "UserFatigue") * _n(f, "OutputVolume")
            * (1 - _n(f, "VerificationPrompts", 100)) * (1 - _n(f, "HumanDecisionCheckpoint", 100)))
    if risk > 0.35:
        return True, f"Sovereignty: cognitive surrender risk {risk:.2f} > 0.35"
    return False, ""


# Feynman raw is an INVERSION (1 − gap): build it explicitly (100 − weighted gap).
def _feynman_raw(f: dict[str, float]) -> float:
    gap = (0.25 * _f(f, "UndefinedTerms") + 0.25 * _f(f, "MissingCausalSteps")
           + 0.20 * _f(f, "UnsupportedClaims") + 0.15 * _f(f, "WeakExamples")
           + 0.15 * _f(f, "JargonDensity"))
    return max(0.0, 100.0 - gap)


# ── L1 Cognitive 01–20 (OUTPUT, ±20σ) — exact Spec [65] weights ─────────────────────────────
_COGNITIVE: list[DeviationEngine] = [
    DeviationEngine(1, "GravityEscape", LAYER_COGNITIVE, "output", baseline=GENERIC_BASELINE,
                    raw_fn=weighted_blend({"SemanticDistanceFromGenericCenter": 0.30,
                                           "StructuralDistanceFromMedian": 0.20, "ClicheAvoidance": 0.20,
                                           "CategoryConventionBreak": 0.15, "IdentitySpecificity": 0.15})),
    DeviationEngine(2, "RealityAnchor", LAYER_COGNITIVE, "output", baseline=GENERIC_BASELINE,
                    raw_fn=weighted_blend({"ClaimVerifiability": 0.25, "EvidenceDensity": 0.20,
                                           "SourceReliability": 0.20, "ContradictionHandling": 0.15,
                                           "UncertaintyDisclosure": 0.10, "Falsifiability": 0.10})),
    DeviationEngine(3, "FeynmanXRay", LAYER_COGNITIVE, "output", baseline=GENERIC_BASELINE,
                    raw_fn=_feynman_raw, hard_blocks=(_hb_feynman_unsupported,)),
    DeviationEngine(4, "MechanismFurnace", LAYER_COGNITIVE, "output", baseline=GENERIC_BASELINE,
                    raw_fn=weighted_blend({"CausalLinkDensity": 0.25, "FeedbackLoopClarity": 0.20,
                                           "ConstraintVisibility": 0.20, "FailureModeCoverage": 0.15,
                                           "OperationalSpecificity": 0.10, "Testability": 0.10})),
    DeviationEngine(5, "RuptureEngine", LAYER_COGNITIVE, "output", baseline=GENERIC_BASELINE,
                    raw_fn=weighted_blend({"AssumptionRemoval": 0.25, "CategoryFrameBreak": 0.20,
                                           "OrthodoxyViolation": 0.20, "ReframeStrength": 0.15,
                                           "FirstPrinciplesRebuild": 0.10, "IrreversibilityOfInsight": 0.10})),
    DeviationEngine(6, "CollisionCollider", LAYER_COGNITIVE, "output", baseline=GENERIC_BASELINE,
                    raw_fn=weighted_blend({"DomainDistance": 0.25, "StructuralAlignment": 0.25,
                                           "PracticalTransfer": 0.20, "EmergentPropertyCreation": 0.15,
                                           "MetaphorNonDecorativeness": 0.15})),
    DeviationEngine(7, "VoltageReactor", LAYER_COGNITIVE, "output", baseline=GENERIC_BASELINE,
                    raw_fn=weighted_blend({"EmotionalSalience": 0.20, "StakesClarity": 0.20,
                                           "ContrastVoltage": 0.15, "NarrativeTension": 0.15,
                                           "ReliefArc": 0.10, "PeakEndStrength": 0.10, "DesireMomentum": 0.10}),
                    hard_blocks=(_hb_manipulation,)),
    DeviationEngine(8, "EvolutionaryMemoryFlywheel", LAYER_COGNITIVE, "output", baseline=GENERIC_BASELINE,
                    raw_fn=weighted_blend({"CandidateBreadth": 0.25, "MutationDistance": 0.20,
                                           "SelectionPressure": 0.20, "QualityDiversity": 0.15,
                                           "NoveltySearchSignal": 0.10, "VisibleRejections": 0.10})),
    DeviationEngine(9, "MemoryResidue", LAYER_COGNITIVE, "output", baseline=GENERIC_BASELINE,
                    raw_fn=weighted_blend({"NamedMechanismCount": 0.25, "PhraseDensity": 0.20,
                                           "RecallHookStrength": 0.20, "DiagramMemorability": 0.15,
                                           "SpacedRepetitionFitness": 0.10, "CallbackPotential": 0.10})),
    DeviationEngine(10, "TemporalHorizonIntegrity", LAYER_COGNITIVE, "output", baseline=GENERIC_BASELINE,
                    raw_fn=weighted_blend({"DeadlinePresence": 0.25, "ForecastQuality": 0.20,
                                           "KillCriteriaClarity": 0.20, "OptionalityVisibility": 0.15,
                                           "CompoundingLoopExposure": 0.10, "TimeHorizonBalance": 0.10})),
    DeviationEngine(11, "AutonomyCalibration", LAYER_COGNITIVE, "output", baseline=GENERIC_BASELINE,
                    raw_fn=weighted_blend({"ChoicePreservation": 0.25, "PressureReduction": 0.20,
                                           "ConsentClarity": 0.20, "QualificationWithoutCoercion": 0.15,
                                           "ExitPathVisibility": 0.10, "UserControlSignal": 0.10}),
                    hard_blocks=(_hb_reactance,)),
    DeviationEngine(12, "PredictiveErrorCalibration", LAYER_COGNITIVE, "output", baseline=GENERIC_BASELINE,
                    raw_fn=weighted_blend({"ExpectationViolation": 0.25, "CoherenceAfterSurprise": 0.20,
                                           "BeliefUpdateStrength": 0.20, "NovelButLegibleSignal": 0.15,
                                           "SurpriseTiming": 0.10, "ReframeRetention": 0.10}),
                    hard_blocks=(_hb_surprise_incoherence,)),
    DeviationEngine(13, "ZeigarnikResidue", LAYER_COGNITIVE, "output", baseline=GENERIC_BASELINE,
                    raw_fn=weighted_blend({"OpenLoopStrength": 0.25, "TensionSpecificity": 0.20,
                                           "ReturnDesire": 0.20, "UnresolvedButLegibleQuestion": 0.15,
                                           "CallbackPotential": 0.10, "ClosureControl": 0.10})),
    DeviationEngine(14, "SomaticMarker", LAYER_COGNITIVE, "output", baseline=GENERIC_BASELINE,
                    raw_fn=weighted_blend({"FeltStakes": 0.25, "BodyLevelRecognition": 0.20,
                                           "EmotionalSpecificity": 0.20, "DecisionCharge": 0.15,
                                           "SensoryConcreteDetail": 0.10, "ReliefSignal": 0.10})),
    DeviationEngine(15, "OpponentProcess", LAYER_COGNITIVE, "output", baseline=GENERIC_BASELINE,
                    raw_fn=weighted_blend({"AffectiveContrast": 0.25, "EmotionalRebound": 0.20,
                                           "AftertasteStrength": 0.20, "TensionToReliefDelta": 0.15,
                                           "RevisitDesire": 0.10, "EmotionalNonFlatness": 0.10})),
    DeviationEngine(16, "SignalToNoiseDiscriminability", LAYER_COGNITIVE, "output", baseline=GENERIC_BASELINE,
                    raw_fn=weighted_blend({"CoreSignalClarity": 0.25, "NoiseSuppression": 0.20,
                                           "MessageDiscriminability": 0.20, "VisualOrVerbalHierarchy": 0.15,
                                           "CompressionWithoutLoss": 0.10, "RecallAccuracy": 0.10})),
    DeviationEngine(17, "HedonicAdaptationResistance", LAYER_COGNITIVE, "output", baseline=GENERIC_BASELINE,
                    raw_fn=weighted_blend({"NoveltyRenewal": 0.25, "DepthOverTime": 0.20,
                                           "ProgressiveDisclosure": 0.20, "VariableRewardEthics": 0.15,
                                           "ReusePleasure": 0.10, "LongitudinalValueIncrease": 0.10})),
    DeviationEngine(18, "KolmogorovOriginality", LAYER_COGNITIVE, "output", baseline=GENERIC_BASELINE,
                    raw_fn=weighted_blend({"LowCompressibility": 0.25, "UniqueStructure": 0.20,
                                           "NonTemplateLogic": 0.20, "NewVocabularyCreation": 0.15,
                                           "IrreducibleSpecificity": 0.10, "CopyResistance": 0.10})),
    DeviationEngine(19, "ConfidenceCalibration", LAYER_COGNITIVE, "output", baseline=GENERIC_BASELINE,
                    raw_fn=weighted_blend({"CalibrationAccuracy": 1.0}),
                    hard_blocks=(_hb_unsupported_certainty,)),
    DeviationEngine(20, "CognitiveSovereigntyShield", LAYER_COGNITIVE, "output", baseline=GENERIC_BASELINE,
                    raw_fn=weighted_blend({"HumanDecisionPreservation": 0.25, "DiscernmentPrompting": 0.20,
                                           "CognitiveLoadReduction": 0.20, "SourceOfTruthClarity": 0.15,
                                           "HumanVoicePreservation": 0.10, "ActionIntegrationSupport": 0.10}),
                    hard_blocks=(_hb_cognitive_surrender,)),
]


# ── L2 Nature 21–30 (PROCESS, ±20σ) — process-quality σ + the spec's collapse gate ──────────
def _g_pheromone(f: dict[str, float]) -> tuple[bool, str]:
    mean = _f(f, "PheromoneMean", 1.0) or 1.0
    if _f(f, "PheromoneMax") / mean > _f(f, "SaturationCeiling", 5.0):
        return True, "Pheromone: search collapsed to one path (saturation ceiling exceeded)"
    return False, ""


def _g_levy(f: dict[str, float]) -> tuple[bool, str]:
    if "MedianStepSize" in f and _f(f, "MedianStepSize") < _f(f, "EpsilonLocal", 1.0):
        return True, "Lévy: search stuck in local basin (median step below ε_local)"
    return False, ""


def _g_physarum(f: dict[str, float]) -> tuple[bool, str]:
    if _f(f, "NetworkDensity") > _f(f, "RedundancyCeiling", 80.0):
        return True, "Physarum: redundant network (prune low-flow edges before promotion)"
    return False, ""


def _g_immune(f: dict[str, float]) -> tuple[bool, str]:
    if _f(f, "CyclesSinceImprovement") > _f(f, "StallLimit", 5.0):
        return True, "Immune: affinity stalled (escalate mutation rate)"
    return False, ""


def _g_firefly(f: dict[str, float]) -> tuple[bool, str]:
    if "AttractionRadius" in f and _f(f, "AttractionRadius") < _f(f, "EpsilonRadius", 1.0):
        return True, "Firefly: premature convergence (attraction radius collapsed)"
    return False, ""


def _g_chemotaxis(f: dict[str, float]) -> tuple[bool, str]:
    if "GradientMagnitude" in f and _f(f, "GradientMagnitude") < 1e-3 and _f(f, "StuckRuns") > _f(f, "StuckLimit", 3.0):
        return True, "Chemotaxis: gradient ≈ 0 for K runs (trigger Lévy handoff)"
    return False, ""


def _g_mycorrhizal(f: dict[str, float]) -> tuple[bool, str]:
    if "MinAllocation" in f and _f(f, "MinAllocation") < _f(f, "StarvationFloor", 5.0):
        return True, "Mycorrhizal: allocator starving a producer (allocation below floor)"
    return False, ""


def _g_whale(f: dict[str, float]) -> tuple[bool, str]:
    if _f(f, "ExploreExploitTransition", 1.0) <= 0 and _f(f, "SpiralClaimed", 0) > 0:
        return True, "Whale: no exploration→exploitation transition (spiral parameter not annealed)"
    return False, ""


def _g_cuckoo(f: dict[str, float]) -> tuple[bool, str]:
    if "ReplacementProb" in f:
        p = _f(f, "ReplacementProb")
        if p < 0.1 or p > 0.4:
            return True, f"Cuckoo: replacement probability {p:.2f} outside [0.1, 0.4]"
    return False, ""


def _g_coral(f: dict[str, float]) -> tuple[bool, str]:
    if "ReefEntropy" in f and _f(f, "ReefEntropy") < _f(f, "EntropyFloor", 30.0):
        return True, "Coral: reef collapsing to monoculture (entropy below floor)"
    return False, ""


def _nature(engine_id: int, name: str, quality_feature: str, gate) -> DeviationEngine:
    return DeviationEngine(engine_id, name, LAYER_NATURE, "process", baseline=GENERIC_BASELINE,
                           raw_fn=weighted_blend({quality_feature: 1.0}), hard_blocks=(gate,))


_NATURE: list[DeviationEngine] = [
    _nature(21, "PheromoneSaturation", "ExplorationBalance", _g_pheromone),
    _nature(22, "LevyFlight", "ExplorationReach", _g_levy),
    _nature(23, "PhysarumPruner", "NetworkEfficiency", _g_physarum),
    _nature(24, "ImmuneHypermutator", "AffinityImprovement", _g_immune),
    _nature(25, "FireflyAttractor", "ConvergenceHealth", _g_firefly),
    _nature(26, "ChemotaxisClimber", "GradientProgress", _g_chemotaxis),
    _nature(27, "MycorrhizalAllocator", "AllocationFairness", _g_mycorrhizal),
    _nature(28, "WhaleSpiral", "ExploreExploitBalance", _g_whale),
    _nature(29, "CuckooParasite", "ReplacementDiscipline", _g_cuckoo),
    _nature(30, "CoralReefEvolver", "ReefDiversity", _g_coral),
]


# ── L3 Physics 31–40 (STATE, ±30σ HARD GATES) — Spec [65] §4 literal state predicates ───────
import math


def _g_quantum_tunneling(f: dict[str, float]) -> tuple[bool, str]:
    # T = exp(−2·BarrierHeight·BarrierWidth / CoherenceMass); BarrierHeight = orthodoxy·regulatory
    bh = _f(f, "OrthodoxyStrength") * _f(f, "RegulatoryDensity")
    bw = _f(f, "BarrierWidth", 1.0)
    m = max(_f(f, "CoherenceMass", 1.0), 1e-9)
    T = math.exp(-2 * bh * bw / m) if bh > 0 else 1.0
    if _f(f, "ClaimedBreakthrough", 0) > 0 and T < 0.01:
        return True, f"Quantum Tunneling: claimed breakthrough but T={T:.4f} < 0.01 (no coherence)"
    return False, ""


def _g_pauli(f: dict[str, float]) -> tuple[bool, str]:
    if _f(f, "StateSimilarityToExisting") > 0.97 and _f(f, "IdentityDistinct", 1) > 0:
        return True, "Pauli Exclusion: state-duplicate of an existing artifact (cosineSim > 0.97)"
    return False, ""


def _g_phase_transition(f: dict[str, float]) -> tuple[bool, str]:
    if _f(f, "RegimeChangeClaimed", 0) > 0 and _f(f, "OrderParameterDelta") <= 0:
        return True, "Phase Transition: no regime change (same regime, larger amplitude)"
    if _f(f, "RegimeChangeClaimed", 0) > 0 and _f(f, "HysteresisHeld", 1) <= 0:
        return True, "Phase Transition: did not remain in new regime after stimulus (no hysteresis)"
    return False, ""


def _g_fine_tuning(f: dict[str, float]) -> tuple[bool, str]:
    space = _f(f, "ParameterSpace", 1.0) or 1.0
    ratio = _f(f, "ViableBand") / space
    if ratio > 0.10:
        return True, f"Fine-Tuning: ratio {ratio:.3f} > 0.10 (parameters generic, not fine-tuned)"
    return False, ""


def _g_hawking(f: dict[str, float]) -> tuple[bool, str]:
    if _f(f, "InternalVolume") > 10 * _f(f, "SurfaceArea"):
        return True, "Hawking Radiation: black-box artifact (InternalVolume > 10·SurfaceArea)"
    if _f(f, "ObservedEntropy", 1.0) < 0.4 * _f(f, "ExpectedEntropy"):
        return True, "Hawking Radiation: information not escaping (entropy < 0.4·expected)"
    return False, ""


def _g_casimir(f: dict[str, float]) -> tuple[bool, str]:
    d = _f(f, "EmbeddingDistance", 1.0) or 1.0
    force = _f(f, "CasimirConstant", 1.0) / (d ** 4)
    if force > _f(f, "ForceThreshold", 1.0) and _f(f, "Merged", 1) <= 0:
        return True, f"Casimir: attraction unresolved (force {force:.3f}); merge or differentiate"
    return False, ""


def _g_absolute_zero(f: dict[str, float]) -> tuple[bool, str]:
    if _f(f, "ClaimsAbsolute", 0) > 0 and _f(f, "ResidualNoise") > 0:
        return True, "Absolute Zero: unreachable claim (zero/perfect with residual uncertainty)"
    return False, ""


def _g_speed_of_light(f: dict[str, float]) -> tuple[bool, str]:
    if "ClaimedEffectLatency" in f and _f(f, "ClaimedEffectLatency") < _f(f, "MinimumLatency"):
        return True, "Speed of Light: superluminal causal claim (effect faster than pathway)"
    return False, ""


def _g_entanglement(f: dict[str, float]) -> tuple[bool, str]:
    if _f(f, "CouplingClaimed", 0) > 0 and abs(_f(f, "BellS")) <= 2:
        return True, f"Entanglement: |S|={abs(_f(f, 'BellS')):.2f} ≤ 2 (classical correlation, not coupled)"
    return False, ""


def _g_vacuum(f: dict[str, float]) -> tuple[bool, str]:
    if _f(f, "SystemOperating", 0) > 0 and _f(f, "BaselineVariance", 1.0) < _f(f, "EpsilonVacuum", 1e-6):
        return True, "Vacuum Fluctuation: artificially silent telemetry"
    if "NoiseCeiling" in f and _f(f, "BaselineVariance") > _f(f, "NoiseCeiling"):
        return True, "Vacuum Fluctuation: unstructured noise floor (variance above ceiling)"
    return False, ""


_PHYSICS: list[DeviationEngine] = [
    DeviationEngine(31, "QuantumTunneling", LAYER_PHYSICS, "state", hard_gate=_g_quantum_tunneling),
    DeviationEngine(32, "PauliExclusion", LAYER_PHYSICS, "state", hard_gate=_g_pauli),
    DeviationEngine(33, "PhaseTransition", LAYER_PHYSICS, "state", hard_gate=_g_phase_transition),
    DeviationEngine(34, "FineTuning", LAYER_PHYSICS, "state", hard_gate=_g_fine_tuning),
    DeviationEngine(35, "HawkingRadiation", LAYER_PHYSICS, "state", hard_gate=_g_hawking),
    DeviationEngine(36, "CasimirEffect", LAYER_PHYSICS, "state", hard_gate=_g_casimir),
    DeviationEngine(37, "AbsoluteZero", LAYER_PHYSICS, "state", hard_gate=_g_absolute_zero),
    DeviationEngine(38, "SpeedOfLight", LAYER_PHYSICS, "state", hard_gate=_g_speed_of_light),
    DeviationEngine(39, "Entanglement", LAYER_PHYSICS, "state", hard_gate=_g_entanglement),
    DeviationEngine(40, "VacuumFluctuation", LAYER_PHYSICS, "state", hard_gate=_g_vacuum),
]

import dataclasses

# Bind each SOFT engine to its REAL corpus baseline (physics gates keep none). One rebuild step so the
# verbatim formula definitions above stay readable; the baseline is the only thing swapped.
_COGNITIVE = [dataclasses.replace(e, baseline=_baseline(e.name)) for e in _COGNITIVE]
_NATURE = [dataclasses.replace(e, baseline=_baseline(e.name)) for e in _NATURE]

ALL_ENGINES: list[DeviationEngine] = _COGNITIVE + _NATURE + _PHYSICS
ENGINES_BY_ID: dict[int, DeviationEngine] = {e.id: e for e in ALL_ENGINES}
ENGINES_BY_NAME: dict[str, DeviationEngine] = {e.name: e for e in ALL_ENGINES}

# Spec §0 review modes: quick = Gravity + Reality + Memory; standard = 8–12 (we run 1–10);
# doctrine = all 40.
QUICK_ENGINE_IDS = (1, 2, 9)
STANDARD_ENGINE_IDS = tuple(range(1, 11))
DOCTRINE_ENGINE_IDS = tuple(range(1, 41))


def resolve_engines(mode: str) -> list[DeviationEngine]:
    ids = {"quick": QUICK_ENGINE_IDS, "standard": STANDARD_ENGINE_IDS, "doctrine": DOCTRINE_ENGINE_IDS}
    if mode not in ids:
        raise ValueError(f"unknown review mode {mode!r} (quick|standard|doctrine)")
    return [ENGINES_BY_ID[i] for i in ids[mode]]


__all__ = [
    "GENERIC_BASELINE", "ALL_ENGINES", "ENGINES_BY_ID", "ENGINES_BY_NAME",
    "QUICK_ENGINE_IDS", "STANDARD_ENGINE_IDS", "DOCTRINE_ENGINE_IDS", "resolve_engines",
]
