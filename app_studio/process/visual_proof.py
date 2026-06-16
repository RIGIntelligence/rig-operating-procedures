"""process/visual_proof.py — capture + verify visual proof for a critical process (Phase 5).

A critical process must be SEEN to work, not just asserted. This module captures a screenshot
+ trace by driving a browser harness (the **Interceptor** skill in production) over a running
app, writes them under the mission's proof store, and content-binds them so the ProofPacket
carries a tamper-evident visual artifact.

HONESTY (mirrors g09's toolchain-unavailable discipline): this module never fabricates a
screenshot. The actual capture is performed by an injected `capture_fn` adapter (the Interceptor
bridge). When no adapter is available — headless CI, no running app, no browser — capture
returns `available=False` and the g12 gate reports VISUAL_PROOF_UNAVAILABLE (a distinct non-pass,
never a fake green). A captured proof is only PASS-eligible if its files exist AND their hashes
match what was recorded (re-capture/tamper → mismatch → RED).

Proof store layout (mirrors the generator's proof/screenshots + proof/traces):
    <mission>/proof/screenshots/<process_id>.png
    <mission>/proof/traces/<process_id>.json
"""
from __future__ import annotations

import hashlib
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SCREENSHOT_DIR = "proof/screenshots"
TRACE_DIR = "proof/traces"

# A capture adapter takes a request and returns raw (screenshot_bytes, trace_bytes). The
# Interceptor bridge supplies a real one; tests supply a deterministic fake that writes real
# bytes (so the binding/verify logic is exercised without a browser).
CaptureFn = Callable[["VisualProofRequest"], tuple[bytes, bytes]]


@dataclass(frozen=True)
class VisualProofRequest:
    process_id: str
    target: str               # URL or app entrypoint the harness drives
    steps: tuple[str, ...] = ()   # human-readable steps the harness runs


@dataclass(frozen=True)
class VisualProof:
    process_id: str
    available: bool
    screenshot_rel: str | None = None
    trace_rel: str | None = None
    screenshot_sha256: str | None = None
    trace_sha256: str | None = None
    reason: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "processId": self.process_id, "available": self.available,
            "screenshot": self.screenshot_rel, "trace": self.trace_rel,
            "screenshotSha256": self.screenshot_sha256, "traceSha256": self.trace_sha256,
            "reason": self.reason,
        }


def _sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def capture_visual_proof(
    request: VisualProofRequest,
    mission_dir: str | Path,
    capture_fn: CaptureFn | None = None,
) -> VisualProof:
    """Capture a screenshot + trace for one critical process. With no adapter → honest
    unavailable (never a fabricated capture)."""
    if capture_fn is None:
        return VisualProof(
            request.process_id, available=False,
            reason="no visual-proof adapter (Interceptor) available — cannot capture",
        )
    try:
        shot_bytes, trace_bytes = capture_fn(request)
    except Exception as exc:  # a harness crash is unavailable, never a silent pass
        return VisualProof(request.process_id, available=False, reason=f"capture failed: {exc!r}")

    mission = Path(mission_dir)
    shot_rel = f"{SCREENSHOT_DIR}/{request.process_id}.png"
    trace_rel = f"{TRACE_DIR}/{request.process_id}.json"
    for rel, data in ((shot_rel, shot_bytes), (trace_rel, trace_bytes)):
        p = mission / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)

    return VisualProof(
        request.process_id, available=True,
        screenshot_rel=shot_rel, trace_rel=trace_rel,
        screenshot_sha256=_sha256_bytes(shot_bytes), trace_sha256=_sha256_bytes(trace_bytes),
        reason="captured",
    )


def verify_visual_proof(proof: VisualProof, mission_dir: str | Path) -> list[str]:
    """Re-hash the captured files and confirm they match what was recorded. Returns failure
    strings ([] == verified). An un-captured (unavailable) proof is reported as such — the gate
    decides blocking; here we just say it isn't a verified capture."""
    if not proof.available:
        return [f"{proof.process_id}: visual proof unavailable — {proof.reason}"]
    mission = Path(mission_dir)
    failures: list[str] = []
    for rel, recorded in ((proof.screenshot_rel, proof.screenshot_sha256),
                          (proof.trace_rel, proof.trace_sha256)):
        if not rel:
            failures.append(f"{proof.process_id}: missing artifact path")
            continue
        fp = mission / rel
        if not fp.exists():
            failures.append(f"{proof.process_id}: {rel} missing on disk")
        elif _sha256_bytes(fp.read_bytes()) != recorded:
            failures.append(f"{proof.process_id}: {rel} hash mismatch — visual proof tampered")
    return failures


__all__ = [
    "VisualProofRequest", "VisualProof", "CaptureFn",
    "capture_visual_proof", "verify_visual_proof", "SCREENSHOT_DIR", "TRACE_DIR",
]
