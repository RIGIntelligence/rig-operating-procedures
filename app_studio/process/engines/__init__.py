"""app_studio.process.engines — the IQRSQPI stage packet generators (Phase 6B).

Deterministic, offline GENERATE side of the loop: each engine turns structured input into a
typed packet (contracts/v1) that passes the v1000 harness. The iqrsqpi run_loop ENFORCES the
chain; these engines PRODUCE the packets that flow through it.

  GLIM       → QuestionLedgerPacket   (grill-loop ≥3)
  ESC        → ResearchPacket         (sourced claims)
  SPECTRA    → SpecPacket             (3-5 critical capabilities)
  FLOWFRAME  → UXWorkflowPacket       (no orphan screens)
  PLANFORGE  → PlanPacket             (independently-verifiable chunks)
  VERIFY-UX  → TestPlanPacket         (executable checks)
"""
from ._base import EngineError
from .esc import esc_generate
from .flowframe import flowframe_generate
from .glim import glim_generate
from .planforge_engine import planforge_generate
from .spectra import spectra_generate
from .verify_ux import verify_ux_generate

__all__ = [
    "glim_generate", "esc_generate", "spectra_generate",
    "flowframe_generate", "planforge_generate", "verify_ux_generate",
    "EngineError",
]
