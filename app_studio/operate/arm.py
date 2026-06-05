"""arm.py — the arm / disarm / arm-status verbs (P5, the ONLY outward concept).

The arm verb is the SEPARATE, Gate-D-gated step the generate/operate split is built on:

  - GENERATION emits a DORMANT ops bundle (app_studio/agents/operate). It arms nothing.
  - ARMING flips ONE target DORMANT→ARMED in ops.manifest.json. It is gated behind a TYPED
    ``APPROVE <run_id>`` (Gate D). There is NO --yes / non-interactive bypass: the human MUST
    type the exact phrase. Arming UNLOCKS the outward path; **it never itself deploys** — the
    emitted ProofPacket records ``outward_action_taken=false``.
  - DISARM flips a target back ARMED→DORMANT.
  - ARM-STATUS reports the bundle's current arm state (read-only).

Hard constraints honored:
  - No bypass flag. `arm()` REFUSES unless `approval` equals the exact ``APPROVE <run_id>``
    phrase (a typed, run-bound approval — RIG Gate D doctrine).
  - Arm UNLOCKS only. It edits ops.manifest.json + writes a ProofPacket; it makes ZERO
    outward calls (`outward_action_taken=false`). The actual deploy is a later, manual,
    human act gated by the now-armed artifacts (RIG_ARMED, apply.sh, the deploy workflow).
  - Fail-closed: an unknown target, a missing bundle, or a wrong approval phrase all REFUSE.

Lane: D3-RIG-APP-STUDIO-V1 (P5).
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from ..agents.operate import ops_manifest as _ops

# The arm-event sidecar (records WHO armed WHAT, WHEN, under WHICH approval). It is NOT
# part of the byte-determinism tree — it lives under .rig/ (already excluded from the
# determinism hash by construction, same as the ProofPacket).
ARM_EVENT_REL = ".rig/arm.events.jsonl"
ARM_PROOF_REL = ".rig/arm.proofpacket.json"

# The exact approval phrase shape. There is deliberately no alternative, no flag, no token.
_APPROVE_PREFIX = "APPROVE "


class ArmError(Exception):
    """A refused arm/disarm operation (fail-closed). Never a silent no-op."""


class ApprovalRequired(ArmError):
    """The typed APPROVE <run_id> approval was missing or wrong. There is no bypass."""


@dataclass(frozen=True)
class ArmResult:
    """The outcome of an arm/disarm/status call. Immutable."""

    ok: bool
    action: str            # "arm" | "disarm" | "arm-status"
    target: str
    arm_state: str         # DORMANT | ARMED (the target's new/current state)
    bundle_state: str      # DORMANT | ARMED (the whole bundle)
    run_id: str
    outward_action_taken: bool
    proofpacket_path: str
    message: str

    def to_dict(self) -> dict:
        return {
            "ok": self.ok,
            "action": self.action,
            "target": self.target,
            "arm_state": self.arm_state,
            "bundle_state": self.bundle_state,
            "run_id": self.run_id,
            "outward_action_taken": self.outward_action_taken,
            "proofpacket_path": self.proofpacket_path,
            "message": self.message,
        }


def expected_approval_phrase(run_id: str) -> str:
    """The exact phrase a human MUST type to arm a run. Run-bound (Gate D)."""
    return f"{_APPROVE_PREFIX}{run_id}"


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _resolve_run_id(manifest: dict, run_id: Optional[str]) -> str:
    """The run id the approval binds to: the explicit one if given, else the app slug.

    Run-bound approval means the human approves THIS bundle, not a generic 'yes'."""
    if run_id:
        return run_id
    return manifest.get("app", "") or "unknown"


def _validate_approval(approval: Optional[str], run_id: str) -> None:
    """Fail-closed approval check. REFUSES unless `approval` == 'APPROVE <run_id>' exactly.

    There is no --yes, no env override, no non-interactive bypass: the ONLY way through is
    the exact typed phrase bound to this run id.

    The match is EXACT — not `.strip()`-normalized. A whitespace-padded variant
    (``"APPROVE api "`` / ``" APPROVE api"``) is REFUSED: the spec requires a typed
    ``APPROVE <run_id>`` exactly, and silently accepting padded variants would widen the
    Gate-D phrase into a fuzzy match. The CLI strips only the trailing newline the Enter
    key adds (``readline().rstrip("\\n")``), which is the keypress, not part of the phrase —
    so an exact comparison here is what the human actually typed.
    """
    expected = expected_approval_phrase(run_id)
    if not approval or approval != expected:
        raise ApprovalRequired(
            f"Gate D: arming requires the typed approval phrase. "
            f"Type exactly:  {expected}  (no --yes / bypass exists)."
        )


def _load_manifest_or_refuse(app_dir: Path) -> dict:
    try:
        return _ops.load_manifest(app_dir)
    except FileNotFoundError as exc:
        raise ArmError(
            f"no ops bundle at {app_dir} (ops.manifest.json absent) — generate first."
        ) from exc


def _validate_target(target: str) -> None:
    if target not in _ops.ARM_TARGETS:
        raise ArmError(
            f"unknown arm target {target!r}; valid targets: {', '.join(_ops.ARM_TARGETS)}"
        )


def _apply_target_state(manifest: dict, target: str, new_state: str) -> dict:
    """Return a NEW manifest with `target` set to `new_state` and every artifact whose
    kind maps to that target updated to match. Pure (no in-place mutation — immutability)."""
    updated = json.loads(_canonical_json(manifest))  # deep copy via canonical round-trip
    updated["targets"] = dict(updated.get("targets", {}))
    updated["targets"][target] = new_state

    new_artifacts = []
    for rec in updated.get("artifacts", []):
        rec = dict(rec)
        if _ops.target_for_kind(rec.get("kind", "")) == target:
            rec["arm_state"] = new_state
        new_artifacts.append(rec)
    updated["artifacts"] = new_artifacts
    updated["bundle_state"] = _ops.recompute_bundle_state(updated)
    return updated


def _write_arm_event(app_dir: Path, event: dict) -> None:
    path = Path(app_dir) / ARM_EVENT_REL
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(_canonical_json(event) + "\n")


def _emit_arm_proofpacket(app_dir: Path, *, action: str, target: str, run_id: str,
                          approval: str, before: str, after: str, bundle_state: str) -> str:
    """Write a ProofPacket recording the arm/disarm act. Crucially records
    ``outward_action_taken=false`` — arming UNLOCKS, it does not deploy. Self-verifying."""
    import hashlib

    packet = {
        "schema_version": "1.0.0",
        "kind": "arm_proofpacket",
        "studio": "rig-app-studio",
        "lane": "D3-RIG-APP-STUDIO-V1",
        "action": action,                       # arm | disarm
        "target": target,
        "run_id": run_id,
        "approval_phrase_matched": True,         # we only reach here AFTER a typed match
        "approval_run_bound": approval == expected_approval_phrase(run_id),
        "arm_state_before": before,
        "arm_state_after": after,
        "bundle_state": bundle_state,
        "outward_action_taken": False,           # arm UNLOCKS; it never itself deploys
        "generated_at_iso": _now_iso(),
    }
    packet["packet_sha256"] = hashlib.sha256(
        _canonical_json(packet).encode("utf-8")
    ).hexdigest()

    out = Path(app_dir) / ARM_PROOF_REL
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(packet, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return str(out)


# ── The verbs ───────────────────────────────────────────────────────────────────


def arm(app_dir: Path, target: str, approval: Optional[str] = None,
        run_id: Optional[str] = None) -> ArmResult:
    """Arm one operate target: flip it DORMANT→ARMED in ops.manifest.json.

    REQUIRES a typed ``APPROVE <run_id>`` (Gate D) — there is no bypass. Arming UNLOCKS the
    outward path; it makes ZERO outward calls and the emitted ProofPacket records
    ``outward_action_taken=false``. Fail-closed on a missing bundle / unknown target / wrong
    approval.
    """
    app_dir = Path(app_dir)
    manifest = _load_manifest_or_refuse(app_dir)
    _validate_target(target)
    resolved_run = _resolve_run_id(manifest, run_id)
    _validate_approval(approval, resolved_run)   # raises ApprovalRequired if not exact

    before = manifest.get("targets", {}).get(target, _ops.ARM_DORMANT)
    updated = _apply_target_state(manifest, target, _ops.ARM_ARMED)
    _ops.write_manifest(updated, app_dir)

    proof_path = _emit_arm_proofpacket(
        app_dir, action="arm", target=target, run_id=resolved_run,
        approval=approval or "", before=before, after=_ops.ARM_ARMED,
        bundle_state=updated["bundle_state"],
    )
    _write_arm_event(app_dir, {
        "action": "arm", "target": target, "run_id": resolved_run,
        "before": before, "after": _ops.ARM_ARMED, "outward_action_taken": False,
        "at": _now_iso(),
    })

    return ArmResult(
        ok=True, action="arm", target=target, arm_state=_ops.ARM_ARMED,
        bundle_state=updated["bundle_state"], run_id=resolved_run,
        outward_action_taken=False, proofpacket_path=proof_path,
        message=(f"target {target!r} ARMED for run {resolved_run}. This UNLOCKS the outward "
                 f"path; nothing was deployed. ProofPacket: {proof_path}"),
    )


def disarm(app_dir: Path, target: str, run_id: Optional[str] = None) -> ArmResult:
    """Disarm one operate target: flip it ARMED→DORMANT. No approval needed to make
    something SAFER (fail-closed bias). Emits a ProofPacket (outward_action_taken=false)."""
    app_dir = Path(app_dir)
    manifest = _load_manifest_or_refuse(app_dir)
    _validate_target(target)
    resolved_run = _resolve_run_id(manifest, run_id)

    before = manifest.get("targets", {}).get(target, _ops.ARM_DORMANT)
    updated = _apply_target_state(manifest, target, _ops.ARM_DORMANT)
    _ops.write_manifest(updated, app_dir)

    proof_path = _emit_arm_proofpacket(
        app_dir, action="disarm", target=target, run_id=resolved_run,
        approval=expected_approval_phrase(resolved_run), before=before,
        after=_ops.ARM_DORMANT, bundle_state=updated["bundle_state"],
    )
    _write_arm_event(app_dir, {
        "action": "disarm", "target": target, "run_id": resolved_run,
        "before": before, "after": _ops.ARM_DORMANT, "outward_action_taken": False,
        "at": _now_iso(),
    })

    return ArmResult(
        ok=True, action="disarm", target=target, arm_state=_ops.ARM_DORMANT,
        bundle_state=updated["bundle_state"], run_id=resolved_run,
        outward_action_taken=False, proofpacket_path=proof_path,
        message=f"target {target!r} DISARMED. The outward path is locked again.",
    )


def arm_status(app_dir: Path) -> ArmResult:
    """Report the bundle's current arm state (read-only; no approval, no write)."""
    app_dir = Path(app_dir)
    manifest = _load_manifest_or_refuse(app_dir)
    bundle_state = _ops.recompute_bundle_state(manifest)
    targets = manifest.get("targets", {})
    armed = sorted(t for t, s in targets.items() if s == _ops.ARM_ARMED)
    run_id = _resolve_run_id(manifest, None)

    return ArmResult(
        ok=True, action="arm-status", target="*", arm_state=bundle_state,
        bundle_state=bundle_state, run_id=run_id, outward_action_taken=False,
        proofpacket_path="",
        message=(f"bundle is {bundle_state}. "
                 f"armed targets: {armed or 'none'} "
                 f"(of {', '.join(_ops.ARM_TARGETS)})."),
    )


__all__ = [
    "arm",
    "disarm",
    "arm_status",
    "ArmResult",
    "ArmError",
    "ApprovalRequired",
    "expected_approval_phrase",
    "ARM_EVENT_REL",
    "ARM_PROOF_REL",
]
