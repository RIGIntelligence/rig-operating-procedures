"""operate — the arm / disarm / arm-status verbs (P5, Gate-D operate lane).

This package owns the SEPARATE, Gate-D-gated arming step — the only outward concept in the
studio. Generation (app_studio/agents/operate) emits a DORMANT ops bundle; THIS package
flips a target DORMANT→ARMED, gated behind a typed ``APPROVE <run_id>`` (no --yes bypass),
and emits a ProofPacket with ``outward_action_taken=false`` (arm UNLOCKS; it never deploys).

Lane: D3-RIG-APP-STUDIO-V1 (P5 — dormant operate lane + arm verb).
"""
from .arm import (
    arm,
    disarm,
    arm_status,
    ArmResult,
    ApprovalRequired,
    ArmError,
    expected_approval_phrase,
)

__all__ = [
    "arm",
    "disarm",
    "arm_status",
    "ArmResult",
    "ApprovalRequired",
    "ArmError",
    "expected_approval_phrase",
]
