"""app_studio.process — process enforcement primitives (Phase 2+).

Guard (fail-closed stage order), next-action, the one rules loader, and the Phase-3 enforcement
layer (doctrine linter, Gate-D approval service, doctor)."""
from .guard import Guard, GuardDecision
from .next_action import NextAction, next_action, STAGE_COMMAND
from .rules import load_rules, packet_order, outward_actions, default_rules_path
from .doctrine_linter import lint, LintReport, RuleResult
from .approval import (
    ApprovalDecision, verify_approval, grant_approval, required_phrase,
    planned_outward, resolve_mission_id,
)
from .doctor import doctor, DoctorResult
from .visual_proof import (
    VisualProofRequest, VisualProof, capture_visual_proof, verify_visual_proof,
)
from .critical_spotlight import (
    CRITICAL_P_FLOOR, identify_critical, prove_critical,
    CriticalIdentifyResult, CriticalProveResult,
)
from .iqrsqpi import run_loop, LoopReport, StageResult

__all__ = [
    "Guard", "GuardDecision",
    "NextAction", "next_action", "STAGE_COMMAND",
    "load_rules", "packet_order", "outward_actions", "default_rules_path",
    "lint", "LintReport", "RuleResult",
    "ApprovalDecision", "verify_approval", "grant_approval", "required_phrase",
    "planned_outward", "resolve_mission_id",
    "doctor", "DoctorResult",
    "VisualProofRequest", "VisualProof", "capture_visual_proof", "verify_visual_proof",
    "CRITICAL_P_FLOOR", "identify_critical", "prove_critical",
    "CriticalIdentifyResult", "CriticalProveResult",
    "run_loop", "LoopReport", "StageResult",
]
