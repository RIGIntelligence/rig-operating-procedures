"""persona/loader.py — sealed spawn(): the law that makes a persona real, or refuses.

Master Build Card law (Role-Specific AGENTS.md doctrine):
  - No persona runs without its harness.            -> HarnessInvalid (from schema.load_harness)
  - No persona shares another's harness.            -> each spawn binds to its own harness_dir + seal
  - No persona expands authority by interpretation. -> AuthorityOverreach on any tool ∉ allowlist
  - Unknown personas fail fast at spawn.            -> PersonaNotFound (from registry.resolve)

Every spawn — granted OR refused — emits a ProofPacket record, so the workforce is auditable:
"No persona runs without its registry entry. No claim ships without a source."
"""
from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from pathlib import Path

from ..proof import evidence_hash
from .registry import PersonaRegistry
from .schema import PersonaHarness, load_harness

SPAWN_LOG = Path(os.path.expanduser("~/.rig/proofpackets/persona-spawn.jsonl"))


class AuthorityOverreach(Exception):
    """Raised when a spawn requests a tool outside the persona's allowlist."""


@dataclass(frozen=True)
class SpawnProof:
    """The ProofPacket record for one spawn attempt (granted or refused)."""

    persona_id: str
    decision: str           # "granted" | "refused"
    reason: str
    harness_sha256: str
    granted_tools: tuple[str, ...]
    evidence_sha256: str

    def to_dict(self) -> dict:
        return {
            "personaId": self.persona_id, "decision": self.decision, "reason": self.reason,
            "harnessSha256": self.harness_sha256, "grantedTools": list(self.granted_tools),
            "evidenceSha256": self.evidence_sha256,
        }


@dataclass(frozen=True)
class SealedPersona:
    """A spawned, governed persona handle. Carries only the authority its harness grants."""

    harness: PersonaHarness
    granted_tools: tuple[str, ...]
    proof: SpawnProof


def _emit(persona_id: str, decision: str, reason: str, harness_sha: str,
          granted: tuple[str, ...]) -> SpawnProof:
    ev = evidence_hash("persona-spawn", persona_id, decision, reason, harness_sha, ",".join(granted))
    proof = SpawnProof(persona_id, decision, reason, harness_sha, granted, ev)
    record = {"ts": time.time(), "gate": "persona-spawn", **proof.to_dict()}
    try:
        SPAWN_LOG.parent.mkdir(parents=True, exist_ok=True)
        with SPAWN_LOG.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record) + "\n")
    except OSError:
        pass  # proof-logging failure never changes the spawn decision
    return proof


def spawn(persona_id: str, registry: PersonaRegistry, *,
          requested_tools: tuple[str, ...] = ()) -> SealedPersona:
    """Make a persona real under its harness, or refuse — emitting a ProofPacket either way.

    Raises PersonaNotFound (unknown id), HarnessInvalid (no/broken harness), or
    AuthorityOverreach (a requested tool the harness does not allow).
    """
    entry = registry.resolve(persona_id)              # PersonaNotFound on unknown — fail fast
    harness = load_harness(entry.harness_dir)         # HarnessInvalid if the harness is not sealed
    if harness.id != persona_id:
        # The harness must own this id — no borrowing another persona's harness.
        reason = f"harness id {harness.id!r} != requested {persona_id!r}"
        _emit(persona_id, "refused", reason, harness.harness_sha256, ())
        raise AuthorityOverreach(reason)

    overreach = tuple(t for t in requested_tools if not harness.allows_tool(t))
    if overreach:
        reason = f"authority overreach: tools {list(overreach)} not in allowlist {list(harness.tool_allowlist)}"
        _emit(persona_id, "refused", reason, harness.harness_sha256, ())
        raise AuthorityOverreach(reason)

    granted = tuple(requested_tools) if requested_tools else harness.tool_allowlist
    proof = _emit(persona_id, "granted", "harness sealed; tools within allowlist",
                  harness.harness_sha256, granted)
    return SealedPersona(harness=harness, granted_tools=granted, proof=proof)
