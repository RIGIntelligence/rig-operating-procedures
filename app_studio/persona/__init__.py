"""RIG Persona OS — the sealed-harness spine.

A persona is a sealed, versioned harness on the rig-app-studio governance kernel, not a prompt.
Public API: load + validate a harness (schema), resolve it via the signed registry, and spawn it
under the law (loader) — every spawn emitting a ProofPacket.
"""
from .delivery import DeliveryProof, GateNotPassed, UngroundedDelivery, deliver
from .engage import Engagement, engage
from .evidence import (
    BeliefWriteRejected,
    Claim,
    EvidenceStore,
    LocalEvidenceStore,
    PersistentEvidenceStore,
    ScopeViolation,
    Source,
    UnsourcedClaim,
    ground,
    provenance_path,
    read_scoped,
    write_belief,
)
from .ingest import IngestedChunk, ingest_file, ingest_text
from .loader import AuthorityOverreach, SealedPersona, SpawnProof, spawn
from .memory import (
    MemoryStack,
    OrgContext,
    WorkingMemory,
    memory_stack,
    read_episodes,
    record_episode,
)
from .phi_gate import GATE_NAME as PHI_GATE_NAME
from .phi_gate import phi_leak_gate, phi_scan
from .procedural import Method, apply_method, load_methods, method_names
from .recall import ROUTES, UnknownQueryType, governed_recall, route_for
from .registry import PersonaNotFound, PersonaRegistry, RegistryEntry, RegistryInvalid
from .schema import HarnessInvalid, PersonaHarness, load_harness

__all__ = [
    "PersonaHarness", "HarnessInvalid", "load_harness",
    "PersonaRegistry", "RegistryEntry", "PersonaNotFound", "RegistryInvalid",
    "spawn", "SealedPersona", "SpawnProof", "AuthorityOverreach",
    # EvidenceGraph
    "Source", "Claim", "ground", "provenance_path", "write_belief",
    "EvidenceStore", "LocalEvidenceStore", "PersistentEvidenceStore", "read_scoped",
    "UnsourcedClaim", "BeliefWriteRejected", "ScopeViolation",
    # governed recall (RIG = Retrieval Interleaved Generation)
    "governed_recall", "route_for", "ROUTES", "UnknownQueryType",
    # ingestion membrane
    "ingest_text", "ingest_file", "IngestedChunk",
    # delivery gate (no delivery without a sealed, grounded ProofPacket)
    "deliver", "DeliveryProof", "UngroundedDelivery", "GateNotPassed",
    # PHI-leak hard-fail gate (healthcare)
    "phi_scan", "phi_leak_gate", "PHI_GATE_NAME",
    # L4 procedural memory (methodology archetypes, not impersonations)
    "Method", "load_methods", "method_names", "apply_method",
    # engage — one governed call: a persona does a unit of work, sealed
    "engage", "Engagement",
    # 6-layer memory stack (L1 working, L2 episodic, L5 org + L3/L4/L6 composed)
    "MemoryStack", "memory_stack", "WorkingMemory", "OrgContext", "record_episode", "read_episodes",
]
