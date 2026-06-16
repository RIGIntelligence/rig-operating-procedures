"""evolve — the build-time EVOLVE loop router (EVOLVE Build Loop card + Pipelines V1–V4).

IQRSQPI decides *what should exist and why*; EVOLVE governs *how it gets built safely*. One spine,
four risk profiles (B1–B4) + a compressed hotfix lane, each a gate-set over the same spine. The
risk profile is COMPUTED from a build-energy `E_build`, never guessed (card §"Risk profile = energy
band"), with hard triggers (migration/auth/payments/infra/public-API) forcing B4 and a hard ceiling
(irreversible migration w/o backup · secret in commit · untested path to prod) forcing BLOCK.
"""
from .pipelines import PIPELINES, SPINE, Pipeline, descriptor, resolve_pipeline
from .router import (
    E_BUILD_WEIGHTS,
    GATE_SETS,
    ChangeSignals,
    EvolveRoute,
    e_build,
    resolve_route,
)

__all__ = [
    "ChangeSignals", "EvolveRoute", "E_BUILD_WEIGHTS", "GATE_SETS", "e_build", "resolve_route",
    "SPINE", "Pipeline", "PIPELINES", "resolve_pipeline", "descriptor",
]
