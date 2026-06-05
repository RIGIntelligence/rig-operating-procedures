"""event_sink.py — the producer side of the typed event stream (EVENT-SCHEMA §1/§4).

`EventSink` is the ONE emitter the engine calls. It:

  - assigns the monotonic, gap-free per-run `seq` (the replay cursor, §2.1),
  - computes `payload_hash` over the canonical payload (§2.1),
  - stamps a monotonic `ts_mono` (ns since sink start — NEVER wall-clock, §2.1),
  - validates every event against the closed EVENT-SCHEMA §3 contract,
  - appends one validated JSONL line to `target_dir/.rig/events.jsonl` and flushes.

The file is the state; the sink is otherwise stateless except for the `seq` counter and
the `ts_mono` origin (EVENT-SCHEMA §4 "Stateless; the file is the state").

Determinism (the Part A contract): the sink's deterministic mode (`monotonic=False`,
the DEFAULT) derives `ts_mono` from the `seq` counter (`ts_mono = seq`), so the WHOLE
file — including `ts_mono` — is a pure function of the emitted content. That means two
builds of the same spec produce byte-identical event logs. (A real wall-clock-tailed run
can pass `monotonic=True` for live UX timing; `ts_mono` is excluded from the replay hash
either way, so determinism of the REPLAY identity holds in both modes — but the default
is fully deterministic so the regression test can assert byte-equality.)

`.rig/` is excluded from `determinism.artifact_tree_sha256`, so emitting the event log
NEVER changes the artifact hash — the determinism guarantee stays intact (§2.4 / D3).

Lane: D3-RIG-APP-STUDIO-V1 (P7 — the typed event stream, producer side).
"""
from __future__ import annotations

import time
from pathlib import Path
from typing import Any, Optional

from .events import (
    EVENTS_REL_PATH,
    Event,
    EventKind,
    Source,
    Zone,
    canonical_json,
    payload_hash,
    validate_event,
)


class EventSink:
    """Append-only emitter of the typed event log for one run.

    Parameters
    ----------
    target_dir : Path
        The generated artifact directory. The log lands at ``target_dir/.rig/events.jsonl``.
    run_id : str
        == run_envelope.run_id; stamped on every event.
    monotonic : bool
        False (DEFAULT) → `ts_mono = seq` (fully deterministic file; byte-stable across
        runs of the same spec). True → real monotonic ns since sink start (live UX timing;
        non-deterministic file, but the replay-identity hash still excludes `ts_mono`).
    """

    def __init__(self, target_dir: Path, run_id: str, *, monotonic: bool = False) -> None:
        self._target_dir = Path(target_dir)
        self._run_id = run_id
        self._monotonic = monotonic
        self._path = self._target_dir / EVENTS_REL_PATH
        self._seq = 0
        self._t0_ns = time.monotonic_ns() if monotonic else 0
        self._closed = False
        self._path.parent.mkdir(parents=True, exist_ok=True)
        # Truncate/overwrite: one run == one fresh log. The artifact hash excludes .rig.
        self._path.write_text("", encoding="utf-8")

    # ---- internals ----

    def _next_seq(self) -> int:
        seq = self._seq
        self._seq += 1
        return seq

    def _ts_mono(self, seq: int) -> int:
        """`ts_mono` for this event. Deterministic mode: `ts_mono = seq` (content-bound,
        byte-stable). Monotonic mode: ns since sink start (live UX only)."""
        if self._monotonic:
            return time.monotonic_ns() - self._t0_ns
        return seq

    def emit(
        self,
        kind: EventKind,
        payload: dict[str, Any],
        *,
        node: Optional[str] = None,
        card_id: Optional[str] = None,
        zone: Optional[Zone] = None,
        source: Source = Source.ENGINE,
        anchor: Optional[str] = None,
        proof_ref: Optional[str] = None,
    ) -> Event:
        """Validate + append one event; return the constructed Event.

        Assigns `seq`, stamps `ts_mono`, computes `payload_hash`. Raises ValueError (via
        `validate_event`) on any EVENT-SCHEMA §3 violation BEFORE writing — an invalid
        event is never appended (no half-truths in the log).
        """
        if self._closed:
            raise RuntimeError("EventSink is closed; cannot emit after close()")
        seq = self._next_seq()
        ev = Event(
            seq=seq,
            run_id=self._run_id,
            ts_mono=self._ts_mono(seq),
            kind=kind,
            node=node,
            card_id=card_id,
            zone=zone,
            source=source,
            payload=payload,
            payload_hash=payload_hash(payload),
            anchor=anchor,
            proof_ref=proof_ref,
        )
        validate_event(ev)  # hard-reject an out-of-contract event before it touches disk
        line = canonical_json(ev.model_dump(mode="json", exclude_none=True))
        with self._path.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")
            fh.flush()
        return ev

    def close(self) -> None:
        """Idempotent close. The file is already flushed per-emit; this just seals the
        sink so a late emit is a hard error rather than a silent append."""
        self._closed = True

    # ---- accessors ----

    @property
    def path(self) -> Path:
        return self._path

    @property
    def run_id(self) -> str:
        return self._run_id

    @property
    def count(self) -> int:
        """Number of events emitted so far (== the next seq)."""
        return self._seq


__all__ = ["EventSink"]
