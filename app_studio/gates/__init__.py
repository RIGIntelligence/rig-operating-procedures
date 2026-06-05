"""gates — the DoD gate runner (P3 proof backbone).

Each gate is a content-bound, exit-code-bound check that returns a `GateResult`
(see app_studio/proof.py). The runner (`runner.py`) computes the hard-AND DoD over
the blocking gates and emits the ProofPacket.

Gate modules (per the P3 directive):
  g01_typecheck     — generated server .py all compile (py_compile, real exit code)
  g02_lint          — generated source is lint-clean of forbidden patterns (own lint)
  g03_no_secrets    — .env.example is keys-only; no secret literal in source
  g04_ephemeral_boot — Docker+Postgres boot gate (real boot OR honest docker_unavailable)
  g05_determinism   — same spec builds byte-identically twice (Tier-1 floor)
  g06_exact_pins    — deps are exact-pinned (no ^/~/latest/range)
  g07_schema_valid  — OpenAPI 3.1 seam is valid + unique operationIds

HARD LAW (MF-5/MF-6): SKIP is a distinct status, NEVER counted as PASS. The
deterministic gates are the sole pass-grantors; no gate upgrades another's verdict.
"""
from __future__ import annotations

from ..proof import GateResult  # re-export for gate modules

__all__ = ["GateResult"]
