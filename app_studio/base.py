"""
Minimal Studio contract. Every peer studio (Strategy, Design, Prospect, ...)
implements this interface so the mesh can dispatch / verify uniformly.

Design rules:
  - Stateless studios. State lives in artifacts on disk.
  - Inputs / outputs are plain dicts (typed at the edges). No hidden globals.
  - run() must be deterministic given the same input AND model output —
    randomness must come only from the LLM call, not from the studio's wrapper.
  - Failure surfaces as a StudioOutput with status="error", never a raw raise
    out of run() (the caller cannot swallow exceptions reliably across the
    queue boundary).
"""
from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field
from typing import Any, Optional


class StudioError(Exception):
    """Raised internally to short-circuit run(); caught and converted to
    a StudioOutput error envelope by run() itself."""


@dataclass
class StudioInput:
    """Generic input. Subclasses can add fields via `extra`."""
    studio_id: str
    payload: dict[str, Any]
    correlation_id: str = ""


@dataclass
class StudioOutput:
    """Generic output envelope. status in {ok, error, blocked}."""
    studio_id: str
    status: str
    payload: dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    output_hash: str = ""
    elapsed_ms: float = 0.0
    generated_at_iso: str = ""

    @staticmethod
    def now_iso() -> str:
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

    @staticmethod
    def hash_payload(payload: dict) -> str:
        return hashlib.sha256(
            json.dumps(payload, sort_keys=True, default=str).encode()
        ).hexdigest()[:16]


class Studio:
    """Base class for peer studios. Subclasses implement `execute`."""

    studio_id: str = ""

    def validate_input(self, payload: dict) -> dict:
        """Validate + normalize input. Raise StudioError on invalid input.
        Returns normalized payload.
        """
        return dict(payload)

    def execute(self, payload: dict) -> dict:
        """Do the work. Returns output payload (without envelope).
        Raise StudioError to surface a known failure mode.
        """
        raise NotImplementedError

    def run(self, payload: dict, correlation_id: str = "") -> StudioOutput:
        """Public entry. Catches StudioError, builds the output envelope."""
        t0 = time.time()
        try:
            normalized = self.validate_input(payload)
            output_payload = self.execute(normalized)
            out = StudioOutput(
                studio_id=self.studio_id,
                status="ok",
                payload=output_payload,
                elapsed_ms=round((time.time() - t0) * 1000, 2),
                generated_at_iso=StudioOutput.now_iso(),
            )
            out.output_hash = StudioOutput.hash_payload(output_payload)
            return out
        except StudioError as e:
            return StudioOutput(
                studio_id=self.studio_id,
                status="error",
                error=str(e),
                elapsed_ms=round((time.time() - t0) * 1000, 2),
                generated_at_iso=StudioOutput.now_iso(),
            )
        except Exception as e:  # unexpected — still wrap so callers don't crash
            return StudioOutput(
                studio_id=self.studio_id,
                status="error",
                error=f"{type(e).__name__}: {e}",
                elapsed_ms=round((time.time() - t0) * 1000, 2),
                generated_at_iso=StudioOutput.now_iso(),
            )

    def to_dict(self, out: StudioOutput) -> dict:
        """Serialize a StudioOutput for JSON persistence."""
        return {
            "studio_id": out.studio_id,
            "status": out.status,
            "payload": out.payload,
            "error": out.error,
            "output_hash": out.output_hash,
            "elapsed_ms": out.elapsed_ms,
            "generated_at_iso": out.generated_at_iso,
        }


__all__ = ["Studio", "StudioInput", "StudioOutput", "StudioError"]
