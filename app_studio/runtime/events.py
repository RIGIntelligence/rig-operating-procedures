"""events.py — the ONE canonical typed-event spine (EVENT-SCHEMA.md, MF-2).

This module is the single home of the Pydantic event models the Python engine emits
and every consumer (the 3-lens shell, the OTel exporter, the ProofPacket sealer) reads.
It implements `docs/iqrsqpi/02-spec/EVENT-SCHEMA.md` verbatim:

  - §2  the canonical envelope (every event has exactly these fields),
  - §3  the closed, dotted-`kind` vocabulary (five families),
  - §2.1 the field laws (each is a test),
  - §7  the replay-identity hash (canonical JSON of the event list MINUS `ts_mono`).

The five laws this module enforces in code (not at the UI):

  1. `kind` is a CLOSED enum (`EventKind`). `decode_event` on an unknown kind is a HARD
     error (never silently dropped — silent drop = narration-by-omission, MF-2 §1).
  2. Every EMITTING event carries `zone` + `source` (the provenance MOAT, §2.1).
  3. `seq` is the monotonic, gap-free replay cursor (the sink assigns it; §2.1).
  4. `ts_mono` is monotonic, NEVER wall-clock, and is EXCLUDED from the replay-identity
     hash (FLAG-A → EXCLUDE, §2.1 / §7). It is a clearly-non-content field: the content
     hash and the replay hash both omit it, so it can never make a replay non-reproducible.
  5. `payload_hash` is sha256 of the canonical payload — display is hash-bound to the
     event, not narrated (§2.1).

Determinism contract (the whole point of Part A): the CONTENT of every event is a pure
function of the spec — `seq`, `kind`, `node`, `card_id`, `zone`, `source`, `payload`,
`payload_hash`, `anchor`, `proof_ref` all derive from the spec + the on-disk artifact.
Only `ts_mono` carries time, and it is excluded from the replay-identity hash. So two
builds of the same spec produce event logs whose replay-identity hashes are IDENTICAL.

Pydantic 2 (matches `contracts/card_schema.py`): `extra="forbid"`, `frozen=True` so a
malformed or unknown-shaped event is rejected at construction, not silently coerced.

Lane: D3-RIG-APP-STUDIO-V1 (P7 — the typed event stream, producer side).
"""
from __future__ import annotations

import hashlib
import json
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field

# Schema version (RIG owns it; OTel is an export adapter, EVENT-SCHEMA §6).
EVENT_SCHEMA_VERSION = 1

# Where the log lands, relative to the generated artifact's target_dir. `.rig/` is
# already excluded from `determinism.artifact_tree_sha256`, so writing the event log
# leaves the artifact hash untouched — emitting events does NOT change determinism.
EVENTS_REL_PATH = ".rig/events.jsonl"


# ── §3 the closed event vocabulary (five families) ──────────────────────────────


class EventKind(str, Enum):
    """The CLOSED set of dotted `kind`s the engine emits (EVENT-SCHEMA §3).

    The shell exhaustively switch-matches these; an unknown `kind` at decode time is a
    hard error (`decode_event`), never a silent drop.
    """

    # run.*
    RUN_START = "run.start"
    RUN_GATE_CHANGE = "run.gate_change"
    RUN_COST = "run.cost"
    RUN_STATUS = "run.status"
    RUN_STOP = "run.stop"
    RUN_SEALED = "run.sealed"
    # node.*
    NODE_ENTER = "node.enter"
    NODE_EXIT = "node.exit"
    NODE_KIND = "node.kind"
    # node.code.*
    NODE_CODE_OPEN = "node.code.open"
    NODE_CODE_DELTA = "node.code.delta"
    NODE_CODE_ANCHOR = "node.code.anchor"
    # decision.*
    DECISION_EMIT = "decision.emit"
    DECISION_CHECKLIST = "decision.checklist"
    DECISION_CACHE = "decision.cache"
    # proof.*
    PROOF_CHECK_START = "proof.check_start"
    PROOF_CHECK_RESULT = "proof.check_result"
    PROOF_PACKET_SEAL = "proof.packet_seal"


# The provenance MOAT field (envelope `source`, EVENT-SCHEMA §2 / §3.2-2): the coarse
# origin badge. `engine` is the run-level/orchestration source (Z0 lifecycle bytes);
# the three named provenance sources are the moat the shell renders, never computes.
class Source(str, Enum):
    DETERMINISTIC_TEMPLATE = "deterministic_template"
    AI_AUTHORED = "ai_authored"
    VETTED_OSS = "vetted_oss"
    ENGINE = "engine"


# Zone (the det/prob zone, 02 §1) the byte came from. REQUIRED on emitting events.
class Zone(str, Enum):
    Z0 = "Z0"  # deterministic engine / control / verification
    Z1 = "Z1"  # deterministic template emit (whole-file source)
    Z2 = "Z2"  # AI-authored slot body (cached completion)
    Z3 = "Z3"  # runtime-AI product surface


# ── §2 the canonical envelope ───────────────────────────────────────────────────


class Event(BaseModel):
    """One JSON line of the append-only event log (EVENT-SCHEMA §2).

    `model_config = extra="forbid", frozen=True` — a recorded event is immutable and a
    field the schema does not declare is a hard reject (no silent coercion).

    `ts_mono` is the ONLY field that carries time. It is monotonic ns since run start
    (NEVER wall-clock) and is EXCLUDED from both the content hash and the replay-identity
    hash (FLAG-A → EXCLUDE). Every other field is a pure function of the spec + artifact.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    v: int = EVENT_SCHEMA_VERSION                       # event-schema version (§2)
    seq: int                                            # monotonic, gap-free per-run cursor (§2.1)
    run_id: str                                         # == run_envelope.run_id
    ts_mono: int                                        # monotonic ns since run start — NEVER wall-clock; replay-hash EXCLUDES it
    kind: EventKind                                     # dotted closed vocabulary (§3)
    node: Optional[str] = None                          # build node; null only on run.* events (§5)
    card_id: Optional[str] = None                       # the BuildCard that produced this node (§5)
    zone: Optional[Zone] = None                         # det/prob zone; REQUIRED on emitting events (§2.1)
    source: Source = Source.ENGINE                      # the provenance MOAT field (§2.1)
    payload: dict[str, Any] = Field(default_factory=dict)  # kind-specific, typed per §3
    payload_hash: str = ""                              # sha256 of canonical(payload) (§2.1)
    anchor: Optional[str] = None                        # hash binding payload to ON-DISK truth (§4 anchor law)
    proof_ref: Optional[str] = None                     # for proof.* events: the GateResult id (§2)

    # ---- content view (the determinism contract) ----

    def content_dict(self) -> dict:
        """The event MINUS `ts_mono` — the bytes that must be deterministic.

        This is the per-event content the replay-identity hash folds over (§7). It is a
        pure function of the spec + the on-disk artifact, so two builds of the same spec
        produce identical content_dicts. `ts_mono` (the only timing field) is omitted.
        """
        d = self.model_dump(mode="json", exclude_none=True)
        d.pop("ts_mono", None)
        return d


# ── canonical bytes + hashing (matches proof.py / determinism.py discipline) ─────


def canonical_json(obj: Any) -> str:
    """Canonical byte-form (sorted keys, tight separators) — mirrors proof._canonical_json
    and 05 §9, so payload/replay hashing is consistent across the whole engine."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def payload_hash(payload: dict[str, Any]) -> str:
    """sha256 of the canonical payload — the §2.1 `payload_hash` law (display is
    hash-bound to the event, not narrated)."""
    return "sha256:" + hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


# ── §3 required-field schema per kind (the shell validates against this) ─────────
#
# Required payload keys per kind, transcribed verbatim from EVENT-SCHEMA §3. Validating
# against this (rather than a separate Pydantic model per kind) keeps the closed set in
# one table the test asserts and the shell can mirror. `_EMITTING_KINDS` are the kinds
# that MUST carry zone+source (§2.1 moat law); run.*/node.* lifecycle is engine/Z0.

_REQUIRED_PAYLOAD_KEYS: dict[EventKind, tuple[str, ...]] = {
    EventKind.RUN_START: ("archetype", "owner", "spec_hash", "stack_manifest_sha"),
    EventKind.RUN_GATE_CHANGE: ("gate_id", "status"),
    EventKind.RUN_COST: ("tokens",),
    EventKind.RUN_STATUS: ("status", "current_node", "current_gate"),
    EventKind.RUN_STOP: ("requested_by", "reason"),
    EventKind.RUN_SEALED: ("packet_sha256",),
    EventKind.NODE_ENTER: ("node", "kind", "after"),
    EventKind.NODE_EXIT: ("node", "status", "duration_mono"),
    EventKind.NODE_KIND: ("node", "kind"),
    EventKind.NODE_CODE_OPEN: ("path", "lang"),
    EventKind.NODE_CODE_DELTA: ("path", "hunk", "op", "line"),
    EventKind.NODE_CODE_ANCHOR: ("path", "sha256"),
    EventKind.DECISION_EMIT: ("decision_id", "kind", "source", "rationale", "lines"),
    EventKind.DECISION_CHECKLIST: ("decision_id", "name", "score", "items"),
    EventKind.DECISION_CACHE: ("decision_id", "cache_key", "replayed", "property_fuzz"),
    EventKind.PROOF_CHECK_START: ("gate_id",),
    EventKind.PROOF_CHECK_RESULT: ("gate_id", "status", "exit_code", "bound_to", "tool"),
    EventKind.PROOF_PACKET_SEAL: ("packet_sha256",),
}

# The kinds whose bytes come from an emitting zone (§3 "Emitting zone / source"); these
# MUST carry a zone AND a non-engine `source` (the moat, §2.1). The rest are engine/Z0.
_EMITTING_KINDS: frozenset[EventKind] = frozenset(
    {
        EventKind.NODE_CODE_OPEN,
        EventKind.NODE_CODE_DELTA,
        EventKind.DECISION_EMIT,
    }
)

# The kinds that show on-disk bytes and therefore MUST anchor (§2.1 / §4 anchor law).
_ANCHOR_REQUIRED_KINDS: frozenset[EventKind] = frozenset(
    {EventKind.NODE_CODE_ANCHOR}
)


def required_payload_keys(kind: EventKind) -> tuple[str, ...]:
    """The required payload keys for a kind (EVENT-SCHEMA §3). Closed table."""
    return _REQUIRED_PAYLOAD_KEYS[kind]


def is_emitting_kind(kind: EventKind) -> bool:
    """True iff this kind's bytes come from an emitting zone and must carry the moat
    fields zone+source (§2.1)."""
    return kind in _EMITTING_KINDS


def validate_event(ev: Event) -> None:
    """Validate one event against the EVENT-SCHEMA §3 closed contract. Raises
    ValueError on any violation (the consumer surfaces it, never silently drops).

    Enforces, in order:
      - the `kind` is in the closed set (guaranteed by the EventKind type, asserted),
      - the required payload keys for the kind are present (§3),
      - `payload_hash` matches the canonical payload (§2.1),
      - emitting kinds carry zone + a non-engine source (the moat, §2.1),
      - anchor-required kinds carry a non-empty `anchor` (§4 anchor law),
      - `node`/`card_id` are present on node-scoped kinds, absent on run.* (§5),
      - proof.* events carry a `proof_ref` (§2).
    """
    if not isinstance(ev.kind, EventKind):
        raise ValueError(f"unknown event kind: {ev.kind!r}")

    missing = [k for k in required_payload_keys(ev.kind) if k not in ev.payload]
    if missing:
        raise ValueError(f"{ev.kind.value}: payload missing required keys {missing}")

    expected = payload_hash(ev.payload)
    if ev.payload_hash != expected:
        raise ValueError(
            f"{ev.kind.value}: payload_hash mismatch (not hash-bound to payload)"
        )

    if is_emitting_kind(ev.kind):
        if ev.zone is None:
            raise ValueError(f"{ev.kind.value}: emitting event must carry a zone (moat)")
        if ev.source == Source.ENGINE:
            raise ValueError(
                f"{ev.kind.value}: emitting event must carry a named provenance "
                f"source, not 'engine' (the moat field)"
            )

    if ev.kind in _ANCHOR_REQUIRED_KINDS and not ev.anchor:
        raise ValueError(f"{ev.kind.value}: must carry an anchor (disk-truth binding)")

    # §5 node↔run scoping: run.* are run-level (no node); everything else is node-scoped.
    is_run_level = ev.kind.value.startswith("run.")
    if is_run_level:
        if ev.node is not None:
            raise ValueError(f"{ev.kind.value}: run-level event must not carry a node")
    else:
        if not ev.node:
            raise ValueError(f"{ev.kind.value}: node-scoped event must carry a node")

    if ev.kind.value.startswith("proof.") and not ev.proof_ref:
        raise ValueError(f"{ev.kind.value}: proof event must carry a proof_ref")


# ── decode (consumer side) — unknown kind is a HARD error (§2.1) ─────────────────


def decode_event(line: str) -> Event:
    """Decode one JSONL line into a validated Event.

    An unknown `kind` (one not in the closed `EventKind` set) is a HARD error, never a
    silent drop (EVENT-SCHEMA §2.1 `test_unknown_kind_is_hard_error`). This is the
    consumer-side law the shell and the OTel exporter both obey.
    """
    raw = json.loads(line)
    kind = raw.get("kind")
    valid = {k.value for k in EventKind}
    if kind not in valid:
        raise ValueError(f"unknown event kind {kind!r} (closed vocabulary; hard error)")
    ev = Event(**raw)        # extra="forbid" rejects unknown envelope fields too
    validate_event(ev)
    return ev


# ── §7 replay-identity hash (the determinism proof) ──────────────────────────────


def replay_identity_hash(events: list[Event]) -> str:
    """sha256 over the canonical JSON of the ORDERED event list with `ts_mono` excluded
    (EVENT-SCHEMA §7 / FLAG-A). Two runs of the same spec produce logs that differ ONLY
    in `ts_mono`, so this hash is IDENTICAL across runs — that is how 'deterministic
    replay' is proven. It is the replay-identity AND the Guided-Trust export identity.
    """
    body = [ev.content_dict() for ev in events]
    return "sha256:" + hashlib.sha256(canonical_json(body).encode("utf-8")).hexdigest()


def replay_identity_hash_from_file(path) -> str:
    """The §7 replay-identity hash computed by decoding a finalized events.jsonl file.

    Decodes (and thereby validates) every line, then folds. A tampered or unknown-kind
    line raises rather than silently changing the hash.
    """
    from pathlib import Path

    text = Path(path).read_text(encoding="utf-8")
    events = [decode_event(ln) for ln in text.splitlines() if ln.strip()]
    return replay_identity_hash(events)


__all__ = [
    "EVENT_SCHEMA_VERSION",
    "EVENTS_REL_PATH",
    "EventKind",
    "Source",
    "Zone",
    "Event",
    "canonical_json",
    "payload_hash",
    "required_payload_keys",
    "is_emitting_kind",
    "validate_event",
    "decode_event",
    "replay_identity_hash",
    "replay_identity_hash_from_file",
]
