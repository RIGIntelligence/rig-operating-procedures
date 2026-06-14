"""corpus — p1-gev-intake: deterministic GEV scorer, promotion state machine, telemetry.

Public surface:
  - gev.score_candidate / gev.evaluate_doctrine  — Generate→Evaluate scoring.
  - promotion.evaluate_and_promote               — state machine + proof sealing.
  - telemetry.status_breakdown / promotion_rate  — promotion-rate telemetry.

All DB I/O is via an injected connection; the proof seal REUSES the one
proof/hash-chain implementation (no second hash-chain).
"""
from __future__ import annotations

from . import fill, gev, job_runner, promotion, telemetry

__all__ = ["fill", "gev", "job_runner", "promotion", "telemetry"]
