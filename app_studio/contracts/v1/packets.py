"""contracts/v1/packets.py — typed models for every RIG packet (Phase 1 spine).

Each model serializes (via BasePacket.to_packet_dict, by_alias) to the exact camelCase JSON
the v1000 harness (`checks/rig_v1000_harness.py`) reads. Field shapes are taken verbatim from
`examples/rig-v1000-mission/*.json`. See base.py for the design laws (L1 shape-not-policy,
L2 mechanical camel aliases, L3 reuse proof's canonical form).

Sub-models (Claim, Screen, PlanChunk, ...) are plain pydantic models with the same config as
BasePacket so nested dumps are camelCase too.

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from .base import BasePacket, RouteLiteral

# Sub-models share BasePacket's wire config (camel aliases, forbid-extra, frozen) but are not
# themselves top-level packets, so they subclass BaseModel with the same ConfigDict.
_SUB_CONFIG = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, alias_generator=to_camel)


# ── IntentPacket ──────────────────────────────────────────────────────────────────────────
class RouteNotes(BaseModel):
    model_config = _SUB_CONFIG
    primary: str
    fallback: str = "none"


class IntentPacket(BasePacket):
    packet: Literal["IntentPacket"] = "IntentPacket"
    mission_id: str
    owner: str
    objective: str
    success_criteria: list[str]                       # rules.json requires this non-empty
    non_goals: list[str] = []
    route_notes: Optional[RouteNotes] = None


# ── QuestionLedgerPacket ──────────────────────────────────────────────────────────────────
class GrillCycle(BaseModel):
    model_config = _SUB_CONFIG
    cycle: int
    questions: list[str]
    answers: list[str]


class OpenQuestion(BaseModel):
    model_config = _SUB_CONFIG
    id: Optional[str] = None
    question: Optional[str] = None
    disposition: str = ""
    escalated_to: Optional[str] = None


class QuestionLedgerPacket(BasePacket):
    packet: Literal["QuestionLedgerPacket"] = "QuestionLedgerPacket"
    mission_id: str
    # COUNT threshold (>= minCycles) is policy and lives in rules.json (L1); the model only
    # types the shape. The harness blocks a chain with too few cycles.
    grill_loops: list[GrillCycle] = []
    open_questions: list[OpenQuestion] = []


# ── ResearchPacket ────────────────────────────────────────────────────────────────────────
class Claim(BaseModel):
    model_config = _SUB_CONFIG
    claim: str
    source: str
    confidence: float = Field(ge=0.0, le=1.0)         # intrinsic field constraint, not a policy threshold


class ResearchPacket(BasePacket):
    packet: Literal["ResearchPacket"] = "ResearchPacket"
    mission_id: str
    claims: list[Claim] = []                          # non-empty is enforced by rules.json/harness (L1)


# ── SpecPacket ────────────────────────────────────────────────────────────────────────────
class DeterministicBoundary(BaseModel):
    model_config = _SUB_CONFIG
    deterministic: list[str] = []
    agentic: list[str] = []


class CriticalCapability(BaseModel):
    """Wire-identical to app_studio.critical.CriticalCapability.to_dict()
    (id / statement / verifyCommand). The critical/ dataclass drives the gate; this pydantic
    twin lets a SpecPacket be built typed. test_packet_spine asserts the two wire shapes agree."""
    model_config = _SUB_CONFIG
    id: str
    statement: str
    verify_command: str


class SpecPacket(BasePacket):
    packet: Literal["SpecPacket"] = "SpecPacket"
    mission_id: str
    acceptance_criteria: list[str] = []
    deterministic_boundary: DeterministicBoundary = DeterministicBoundary()
    planned_outward_actions: list[str] = []
    critical_capabilities: list[CriticalCapability] = []   # 3-5 bound is policy (rules.json criticalSet)


# ── UXWorkflowPacket ──────────────────────────────────────────────────────────────────────
class Screen(BaseModel):
    model_config = _SUB_CONFIG
    id: str
    name: str = ""
    state_transition: str


class Transition(BaseModel):
    model_config = _SUB_CONFIG
    # `from`/`to` are JSON keys but Python keywords — explicit aliases override the generator (L2).
    from_: str = Field(alias="from")
    to_: str = Field(alias="to")
    event: str = ""


class Workflow(BaseModel):
    model_config = _SUB_CONFIG
    id: str
    transitions: list[Transition] = []


class UXWorkflowPacket(BasePacket):
    packet: Literal["UXWorkflowPacket"] = "UXWorkflowPacket"
    mission_id: str
    screens: list[Screen] = []
    workflows: list[Workflow] = []


# ── PlanPacket ────────────────────────────────────────────────────────────────────────────
class PlanChunk(BaseModel):
    model_config = _SUB_CONFIG
    id: str
    description: str = ""
    acceptance_check: str
    proof_command: str
    independently_verifiable: bool = False            # harness requires True; model keeps it shape
    # File-boundary declaration (Phase 8, additive — defaults keep every existing PlanPacket valid).
    # g10_file_boundary reads these: a chunk's diff may touch only files_allowed, never files_forbidden.
    files_allowed: list[str] = []
    files_forbidden: list[str] = []


class PlanPacket(BasePacket):
    packet: Literal["PlanPacket"] = "PlanPacket"
    mission_id: str
    route: RouteLiteral
    planned_outward_actions: list[str] = []
    chunks: list[PlanChunk] = []


# ── TestPlanPacket ────────────────────────────────────────────────────────────────────────
class TestCheck(BaseModel):
    model_config = _SUB_CONFIG
    id: str
    command: str
    expected: str


class TestPlanPacket(BasePacket):
    packet: Literal["TestPlanPacket"] = "TestPlanPacket"
    mission_id: str
    checks: list[TestCheck] = []


# ── EvolveRoutePacket ─────────────────────────────────────────────────────────────────────
class EvolveRoutePacket(BasePacket):
    packet: Literal["EvolveRoutePacket"] = "EvolveRoutePacket"
    mission_id: str
    route: RouteLiteral
    reason: str
    planned_outward_actions: list[str] = []
    risk_band: str = ""


# ── ProofPacket ───────────────────────────────────────────────────────────────────────────
class CommandOutput(BaseModel):
    model_config = _SUB_CONFIG
    command: str
    exit_code: int
    stdout_sha256: str
    notes: str = ""


class ArtifactHash(BaseModel):
    model_config = _SUB_CONFIG
    path: str
    sha256: str


class HashChain(BaseModel):
    model_config = _SUB_CONFIG
    previous: Optional[str] = None
    current: str


class CriticalResult(BaseModel):
    """Wire-identical to app_studio.critical.CriticalResult.to_dict()
    (id / passed / exitCode / evidenceSha256)."""
    model_config = _SUB_CONFIG
    id: str
    passed: bool
    exit_code: int = 0
    evidence_sha256: str = ""


class ProofPacket(BasePacket):
    packet: Literal["ProofPacket"] = "ProofPacket"
    mission_id: str
    status: str
    command_outputs: list[CommandOutput] = []
    artifact_hashes: list[ArtifactHash] = []
    hash_chain: HashChain
    critical_results: list[CriticalResult] = []


# ── CriticalProcessPacket (NEW — Phase 5 forward-declared) ────────────────────────────────
# Richer than SpecPacket.criticalCapabilities: adds the tighter energy SLA + visual-proof
# requirement that PLANFORGE (own chunk per critical process) and g12_critical_visual consume.
# Each item.id maps 1:1 to a SpecPacket criticalCapability id. NOT in the v1000 packetOrder, so
# the existing harness is unaffected; Phase 5's g12 gate reads it.
class CriticalGateSla(BaseModel):
    model_config = _SUB_CONFIG
    p_floor: float = Field(gt=0.0, le=1.0)            # tighter energy floor for a critical process
    requires_dedicated_tests: bool = True


class CriticalProcessItem(BaseModel):
    model_config = _SUB_CONFIG
    id: str
    name: str
    why_critical: str
    done_test: str
    gate_sla: CriticalGateSla
    visual_proof_required: bool = True


class CriticalProcessPacket(BasePacket):
    packet: Literal["CriticalProcessPacket"] = "CriticalProcessPacket"
    mission_id: str
    processes: list[CriticalProcessItem] = []         # 3-5 bound is policy (Phase 5 gate)


# ── P1 Missing Proprietary Processes (Missing Processes Map card) ────────────────────────────
# Each missing process becomes: packet schema → validator → EVOLVE gate → ProofPacket evidence.
# These are ADDITIVE governance packets (not in the v1000 packetOrder); a mission seals them when
# its EVOLVE route demands them (B4 → ADR + ThreatModel + Release + Observability).

class DecisionOption(BaseModel):
    model_config = _SUB_CONFIG
    name: str
    tradeoffs: str = ""
    rejected_reason: str = ""


class ArchitectureDecisionPacket(BasePacket):
    """ADR/RFC — why one architecture was chosen over another (Missing Processes Map §1)."""
    packet: Literal["ArchitectureDecisionPacket"] = "ArchitectureDecisionPacket"
    mission_id: str
    title: str
    context: str
    options_considered: list[DecisionOption] = []
    chosen: str                                   # must match one option name (validator)
    rationale: str
    consequences: str = ""
    reversible: bool = True


class Threat(BaseModel):
    model_config = _SUB_CONFIG
    id: str
    category: str                                 # STRIDE: spoofing/tampering/repudiation/...
    description: str
    mitigation: str = ""                          # empty mitigation is a validator FAIL


class ThreatModelPacket(BasePacket):
    """Security/Privacy/Threat model (Missing Processes Map §3) — before auth/payments/PII/uploads."""
    packet: Literal["ThreatModelPacket"] = "ThreatModelPacket"
    mission_id: str
    assets: list[str] = []
    trust_boundaries: list[str] = []
    threats: list[Threat] = []
    residual_risks: list[str] = []
    pii_handled: bool = False


class ReleaseChangePacket(BasePacket):
    """Release/Change management (Missing Processes Map §4) — flags, environments, rollback."""
    packet: Literal["ReleaseChangePacket"] = "ReleaseChangePacket"
    mission_id: str
    change_type: str                              # feature | fix | migration | infra
    feature_flag: str = ""
    environments: list[str] = []
    approval_ref: str = ""                        # ApprovalPacket id for B3/B4 (validator)
    rollback_plan: str = ""                       # empty on a high-blast change is a FAIL
    changelog_entry: str = ""


class Slo(BaseModel):
    model_config = _SUB_CONFIG
    name: str
    target: str                                   # e.g. "p95 < 200ms", "99.9% availability"
    alert: str = ""                               # empty alert on an SLO is a validator FAIL


class ObservabilityPacket(BasePacket):
    """Observability/Operations (Missing Processes Map §5) — logs, metrics, traces, SLOs, runbook."""
    packet: Literal["ObservabilityPacket"] = "ObservabilityPacket"
    mission_id: str
    slos: list[Slo] = []
    metrics: list[str] = []
    has_logging: bool = False
    has_tracing: bool = False
    dashboards: list[str] = []
    runbook_ref: str = ""


# ── Registry ──────────────────────────────────────────────────────────────────────────────
# Maps the harness packet filename -> typed model. Keyed by the names in rules.json packetOrder
# (DoneContract.md is prose, not a JSON packet; CriticalProcessPacket is additive, not in the
# v1000 order). Phase 2's rigapp CLI + packet_store use this to load/validate by name.
PACKET_BY_FILENAME: dict[str, type[BasePacket]] = {
    "IntentPacket.json": IntentPacket,
    "QuestionLedgerPacket.json": QuestionLedgerPacket,
    "ResearchPacket.json": ResearchPacket,
    "SpecPacket.json": SpecPacket,
    "UXWorkflowPacket.json": UXWorkflowPacket,
    "PlanPacket.json": PlanPacket,
    "TestPlanPacket.json": TestPlanPacket,
    "EvolveRoutePacket.json": EvolveRoutePacket,
    "ProofPacket.json": ProofPacket,
}

# Additive governance packets (not in the v1000 packetOrder; sealed when the EVOLVE route demands).
_GOVERNANCE_PACKETS = (
    ArchitectureDecisionPacket, ThreatModelPacket, ReleaseChangePacket, ObservabilityPacket,
)

# Keyed by the `packet` discriminator literal (no .json), incl. additive CriticalProcess + governance.
PACKET_BY_NAME: dict[str, type[BasePacket]] = {
    cls.model_fields["packet"].default: cls  # type: ignore[union-attr]
    for cls in (*PACKET_BY_FILENAME.values(), CriticalProcessPacket, *_GOVERNANCE_PACKETS)
}

__all__ = [
    "RouteNotes", "IntentPacket",
    "GrillCycle", "OpenQuestion", "QuestionLedgerPacket",
    "Claim", "ResearchPacket",
    "DeterministicBoundary", "CriticalCapability", "SpecPacket",
    "Screen", "Transition", "Workflow", "UXWorkflowPacket",
    "PlanChunk", "PlanPacket",
    "TestCheck", "TestPlanPacket",
    "EvolveRoutePacket",
    "CommandOutput", "ArtifactHash", "HashChain", "CriticalResult", "ProofPacket",
    "CriticalGateSla", "CriticalProcessItem", "CriticalProcessPacket",
    "DecisionOption", "ArchitectureDecisionPacket", "Threat", "ThreatModelPacket",
    "ReleaseChangePacket", "Slo", "ObservabilityPacket",
    "PACKET_BY_FILENAME", "PACKET_BY_NAME",
]
