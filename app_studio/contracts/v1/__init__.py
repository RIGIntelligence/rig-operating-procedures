"""contracts/v1 — typed RIG packet models (Phase 1 spine).

Public surface: the BasePacket, every packet model, and the name->model registries. Import
from here, not the submodules. See base.py for the design laws."""
from .base import BasePacket, RouteLiteral
from .packets import (
    RouteNotes, IntentPacket,
    GrillCycle, OpenQuestion, QuestionLedgerPacket,
    Claim, ResearchPacket,
    DeterministicBoundary, CriticalCapability, SpecPacket,
    Screen, Transition, Workflow, UXWorkflowPacket,
    PlanChunk, PlanPacket,
    TestCheck, TestPlanPacket,
    EvolveRoutePacket,
    CommandOutput, ArtifactHash, HashChain, CriticalResult, ProofPacket,
    CriticalGateSla, CriticalProcessItem, CriticalProcessPacket,
    DecisionOption, ArchitectureDecisionPacket, Threat, ThreatModelPacket,
    ReleaseChangePacket, Slo, ObservabilityPacket,
    PACKET_BY_FILENAME, PACKET_BY_NAME,
)

__all__ = [
    "BasePacket", "RouteLiteral",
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
