"""RIG Persona OS — the sealed-harness spine.

A persona is a sealed, versioned harness on the rig-app-studio governance kernel, not a prompt.
Public API: load + validate a harness (schema), resolve it via the signed registry, and spawn it
under the law (loader) — every spawn emitting a ProofPacket.
"""
from .loader import AuthorityOverreach, SealedPersona, SpawnProof, spawn
from .registry import PersonaNotFound, PersonaRegistry, RegistryEntry, RegistryInvalid
from .schema import HarnessInvalid, PersonaHarness, load_harness

__all__ = [
    "PersonaHarness", "HarnessInvalid", "load_harness",
    "PersonaRegistry", "RegistryEntry", "PersonaNotFound", "RegistryInvalid",
    "spawn", "SealedPersona", "SpawnProof", "AuthorityOverreach",
]
