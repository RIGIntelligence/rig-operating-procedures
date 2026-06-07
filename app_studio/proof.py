"""proof.py — self-contained ProofPacket schema + generate/store (P3 proof backbone).

Implements docs/iqrsqpi/02-spec/04-proof-kpi-gates.md §5 (ProofPacket v2) and §5.1
(the DoD AND is COMPUTED, not asserted). This module is intentionally self-contained:
it depends ONLY on the standard library and `determinism.artifact_tree_sha256` — never
on any external `services.*` proof module — so a generated artifact's proof is anchored
to the same canonical byte hash the generator already emits.

Hard laws honored here (MF-5 / MF-6):
  - A gate result is content-bound: `bound_to` names the artifact hash it verified.
  - SKIP is a distinct status, NEVER counted as PASS. The DoD AND only passes on a
    hard AND of blocking gates each reporting `pass` (with a real exit_code 0).
  - DOCKER_UNAVAILABLE is an honest skip, never a fake pass.
  - The deterministic gate is the SOLE pass-grantor; this module records verdicts, it
    does not "upgrade" them — `dod.done` is a pure boolean AND over recorded results.

Lane: D3-RIG-APP-STUDIO-V1 (P3 — proof backbone).
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from .determinism import artifact_tree_sha256

# ── Status vocabulary ──────────────────────────────────────────────────────────
# Every gate reports exactly one of these. SKIP and DOCKER_UNAVAILABLE are honest
# non-pass statuses; only PASS (with exit_code 0) ever satisfies a blocking AND.
STATUS_PASS = "pass"
STATUS_FAIL = "fail"
STATUS_SKIP = "skip"
STATUS_ERROR = "error"
STATUS_DOCKER_UNAVAILABLE = "docker_unavailable"
# Tool-absent honest skips for the executed gates (G06 k6, G17 mutmut). Each is a
# DISTINCT non-pass status so a CI log can tell "tool not installed → couldn't run"
# apart from "ran and failed" — neither ever greens a blocking AND (the doctrine: an
# honest skip is NEVER a fake pass).
STATUS_K6_UNAVAILABLE = "k6_unavailable"
STATUS_MUTMUT_UNAVAILABLE = "mutmut_unavailable"
# Frontend toolchain (node_modules + tsc/vite) absent → the executed frontend-build
# gate (G09) could not RUN. A DISTINCT non-pass status: "couldn't run the real compile"
# is never the same as "compiled clean". Never greens a blocking AND.
STATUS_TSC_UNAVAILABLE = "frontend_toolchain_unavailable"
# Visual-proof capture (Interceptor browser harness + a runnable app) absent → the
# critical-process visual gate (G12) could not CAPTURE. A DISTINCT non-pass status:
# "couldn't run the real browser capture" is never the same as "captured + verified".
# Never greens a blocking AND — a critical process cannot seal on an un-captured proof.
STATUS_VISUAL_PROOF_UNAVAILABLE = "visual_proof_unavailable"

# The non-pass statuses, for clarity at the call sites. A blocking gate in any of
# these states makes the DoD AND false.
NON_PASS = (
    STATUS_FAIL, STATUS_SKIP, STATUS_ERROR, STATUS_DOCKER_UNAVAILABLE,
    STATUS_K6_UNAVAILABLE, STATUS_MUTMUT_UNAVAILABLE, STATUS_TSC_UNAVAILABLE,
    STATUS_VISUAL_PROOF_UNAVAILABLE,
)

PROOFPACKET_SCHEMA_VERSION = "2.0.0"
DOD_VERSION = "2.0.0"

# Where the ProofPacket is written, relative to the generated artifact's target_dir.
PROOFPACKET_REL_PATH = ".rig/proofpacket.json"


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _canonical_json(obj: Any) -> str:
    """Canonical byte-form (04 §5.1 / 02 §9): sorted keys, tight separators."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


# ── GateResult — the contract every gate obeys (04 §1) ──────────────────────────


@dataclass(frozen=True)
class GateResult:
    """One gate's verdict. Frozen: a recorded verdict is never mutated, only
    superseded by a fresh run (immutability — coding-style rule)."""

    gate_id: str
    gate_version: str
    status: str  # pass | fail | skip | error | docker_unavailable
    blocking: bool
    exit_code: int
    bound_to: str  # the artifact_sha256 this gate ran against (MANDATORY, 04 §1 law 2)
    started_at: str = field(default_factory=_now_iso)
    duration_ms: int = 0
    evidence_sha256: str = ""
    tool_name: str = ""
    tool_version: str = ""
    notes: str = ""

    @property
    def passed(self) -> bool:
        """A gate counts as passed ONLY if status is pass AND exit_code is 0.

        This is the MF-5 honesty floor: a status string alone can never grant a
        pass — the real exit code must agree. SKIP/DOCKER_UNAVAILABLE/ERROR/FAIL
        are all non-pass.
        """
        return self.status == STATUS_PASS and self.exit_code == 0

    def to_dict(self) -> dict:
        return {
            "gate_id": self.gate_id,
            "gate_version": self.gate_version,
            "status": self.status,
            "blocking": self.blocking,
            "exit_code": self.exit_code,
            "bound_to": self.bound_to,
            "started_at": self.started_at,
            "duration_ms": self.duration_ms,
            "evidence_sha256": self.evidence_sha256,
            "tool": {"name": self.tool_name, "version": self.tool_version},
            "notes": self.notes,
        }


def evidence_hash(*parts: str) -> str:
    """sha256 over a gate's captured stdout/stderr/manifest (04 §1 evidence_sha256)."""
    digest = hashlib.sha256()
    for p in parts:
        digest.update((p or "").encode("utf-8"))
        digest.update(b"\0")
    return digest.hexdigest()


# ── DoD computation (04 §5.1 — the AND is COMPUTED, not asserted) ───────────────


def compute_dod(
    gates: list[GateResult],
    artifact_sha256: str,
    tier1_match: bool,
) -> dict:
    """Compute the hard-AND DoD verdict from the recorded gate results.

    `done` is true iff EVERY blocking gate passed (status==pass AND exit_code==0)
    AND every blocking gate's bound_to equals the run's artifact_sha256 (or a
    declared non-artifact scope prefixed 'boot:' for runtime gates) AND the Tier-1
    byte-reproducibility match holds. This is a pure boolean reduction — no gate
    verdict is ever upgraded here (MF-6).

    A blocking gate whose bound_to does not match the artifact (and is not a
    declared boot-scope) is treated as a self-reference ERROR — "hash-bound" is
    enforceable, not decorative (04 §5.1).
    """
    blocking = [g for g in gates if g.blocking]
    first_failure: Optional[str] = None
    all_ok = True

    for g in blocking:
        bound_ok = (g.bound_to == artifact_sha256) or g.bound_to.startswith("boot:")
        gate_ok = g.passed and bound_ok
        if not gate_ok and first_failure is None:
            first_failure = g.gate_id
        all_ok = all_ok and gate_ok

    done = all_ok and bool(tier1_match)
    if not tier1_match and first_failure is None:
        first_failure = "reproducibility.tier1_byte"

    return {
        "version": DOD_VERSION,
        "blocking_gates_total": len(blocking),
        "blocking_gates_passed": sum(1 for g in blocking if g.passed),
        "done": done,
        "first_failure": first_failure,
    }


# ── ProofPacket generation + storage ───────────────────────────────────────────


def generate_proof(
    *,
    target_dir: Path,
    archetype: str,
    owner: str,
    gates: list[GateResult],
    run_id: str = "",
    spec_hash: str = "",
    runtime_ai: bool = False,
    tier1_byte: Optional[dict] = None,
    tier2_ai_slots: Optional[dict] = None,
    economics: Optional[dict] = None,
    supply_chain: Optional[dict] = None,
) -> dict:
    """Build the ProofPacket v2 (04 §5) for a generated artifact.

    `artifact_sha256` is recomputed here from the live tree via the canonical
    determinism hash — the packet is ABOUT the bytes on disk, not a number passed
    in. The DoD AND is computed from the recorded gate results; `packet_sha256` is
    computed LAST over the canonical packet minus that field (self-verifying).
    """
    target_dir = Path(target_dir)
    artifact_sha256 = artifact_tree_sha256(target_dir)

    files = [
        p for p in target_dir.rglob("*")
        if p.is_file() and not p.is_symlink()
        and "node_modules" not in p.parts and ".git" not in p.parts
        and "__pycache__" not in p.parts and "dist" not in p.parts
        and ".rig" not in p.parts
    ]
    load_bearing_present = (target_dir / "server" / "app" / "main.py").exists() or (
        target_dir / "package.json"
    ).exists()

    tier1 = tier1_byte or {
        "expected_sha256": "",
        "replay_sha256": "",
        "match": False,
        "covered_globs": ["frontend/**", "server/app/**"],
    }
    tier2 = tier2_ai_slots or {
        "slots": [],
        "all_cache_hits": True,
        "all_properties_passed": True,
    }

    dod = compute_dod(gates, artifact_sha256, bool(tier1.get("match", False)))

    packet = {
        "schema_version": PROOFPACKET_SCHEMA_VERSION,
        "studio": "rig-app-studio",
        "lane": "D3-RIG-APP-STUDIO-V1",
        "archetype": archetype,
        "owner": owner,
        "runtime_ai": runtime_ai,
        "run_id": run_id,
        "spec_hash": spec_hash,
        "generated_at_iso": _now_iso(),
        "artifact": {
            "artifact_sha256": artifact_sha256,
            "file_count": len(files),
            "load_bearing_present": load_bearing_present,
        },
        "reproducibility": {
            "tier1_byte": tier1,
            "tier2_ai_slots": tier2,
        },
        "gates": [g.to_dict() for g in gates],
        "dod": dod,
        "economics": economics or {
            "wall_ms": 0, "llm_tokens_in": 0, "llm_tokens_out": 0,
            "llm_calls": 0, "est_cost_usd": 0.0,
        },
        "supply_chain": supply_chain or {
            "base_image_digests": {},
            "generator_lock_sha256": "",
            "canary": {"ran": False, "correctly_rejected": False},
        },
    }

    # packet_sha256 computed LAST over the canonical packet MINUS this field.
    packet["packet_sha256"] = hashlib.sha256(
        _canonical_json(packet).encode("utf-8")
    ).hexdigest()
    return packet


def verify_packet_sha256(packet: dict) -> bool:
    """Recompute packet_sha256 over the packet minus that field; True iff it matches
    the stored value. Makes the packet tamper-evident (04 §5.1)."""
    stored = packet.get("packet_sha256", "")
    minus = {k: v for k, v in packet.items() if k != "packet_sha256"}
    recomputed = hashlib.sha256(_canonical_json(minus).encode("utf-8")).hexdigest()
    return bool(stored) and stored == recomputed


def store_proof(packet: dict, target_dir: Path) -> Path:
    """Write the ProofPacket to target_dir/.rig/proofpacket.json. Returns the path.

    Pretty-printed for human/audit readability; the self-integrity hash was computed
    over the CANONICAL form, so file formatting does not affect verifiability.
    """
    target_dir = Path(target_dir)
    out = target_dir / PROOFPACKET_REL_PATH
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(packet, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return out


def load_proof(target_dir: Path) -> dict:
    """Read back a stored ProofPacket. Raises FileNotFoundError if absent — an
    absent packet is an honest 'no proof', never a silent empty pass."""
    path = Path(target_dir) / PROOFPACKET_REL_PATH
    return json.loads(path.read_text(encoding="utf-8"))


__all__ = [
    "GateResult",
    "compute_dod",
    "generate_proof",
    "store_proof",
    "load_proof",
    "verify_packet_sha256",
    "evidence_hash",
    "STATUS_PASS",
    "STATUS_FAIL",
    "STATUS_SKIP",
    "STATUS_ERROR",
    "STATUS_DOCKER_UNAVAILABLE",
    "STATUS_K6_UNAVAILABLE",
    "STATUS_MUTMUT_UNAVAILABLE",
    "STATUS_VISUAL_PROOF_UNAVAILABLE",
    "NON_PASS",
    "PROOFPACKET_REL_PATH",
    "PROOFPACKET_SCHEMA_VERSION",
]
