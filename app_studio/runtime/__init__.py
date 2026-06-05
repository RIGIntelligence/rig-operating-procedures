"""runtime — the producer side of the typed event stream (EVENT-SCHEMA.md, MF-2).

`events` defines the canonical Pydantic event models + the closed vocabulary; `event_sink`
is the one emitter the engine calls. The shell, the OTel exporter, and the ProofPacket
sealer are all consumers of the single `runs/<run_id>/events.jsonl` log this package writes.

Lane: D3-RIG-APP-STUDIO-V1 (P7).
"""
from __future__ import annotations

from .event_sink import EventSink
from .events import (
    EVENT_SCHEMA_VERSION,
    EVENTS_REL_PATH,
    Event,
    EventKind,
    Source,
    Zone,
    decode_event,
    replay_identity_hash,
    replay_identity_hash_from_file,
    validate_event,
)

__all__ = [
    "EventSink",
    "EVENT_SCHEMA_VERSION",
    "EVENTS_REL_PATH",
    "Event",
    "EventKind",
    "Source",
    "Zone",
    "decode_event",
    "validate_event",
    "replay_identity_hash",
    "replay_identity_hash_from_file",
]
