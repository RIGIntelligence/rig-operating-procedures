"""evolve/router.py — compute the EVOLVE risk profile + gate-set from build energy.

The senior-engineer instinct ("this will break") made computable (EVOLVE card §"Where JEPA helps"):

    E_build = w1·test_risk + w2·blast_radius + w3·complexity_delta
            + w4·spec_drift + w5·rollback_difficulty + w6·review_history_risk

Low E = ship-safe; high E = slow down / escalate / decompose. The risk profile is then resolved by:

  1. HARD CEILING (DevOps non-negotiables = infinite energy = BLOCK before execution):
       irreversible migration w/o backup · secret in commit · untested path to prod.
  2. HARD TRIGGERS (computed, force B4): schema migration · auth · payments · infra · public-API break.
  3. hotfix flag (production incident) → compressed hotfix lane.
  4. brownfield (touches existing contracts) → at least B3.
  5. otherwise BAND E_build: low→B1, moderate→B2, elevated→B3, high→B4.

Each profile carries its V1–V4 gate-set (the pipeline cards): the concrete requirements a mission
on that profile must satisfy before it may seal.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

# E_build weights (EVOLVE card default profile; sums to 1.0). Per-profile cards (e.g. V1/B2) tune
# these — exposed so a pipeline can override, but the default is the honest senior-engineer blend.
E_BUILD_WEIGHTS: dict[str, float] = {
    "test_risk": 0.25,
    "blast_radius": 0.25,
    "complexity_delta": 0.20,
    "spec_drift": 0.15,
    "rollback_difficulty": 0.10,
    "review_history_risk": 0.05,
}

# Energy bands → profile (only reached when no hard trigger fired). 0–100 E_build scale.
_BAND_B1 = 20.0     # ≤ trivial
_BAND_B2 = 45.0     # ≤ greenfield feature
_BAND_B3 = 70.0     # ≤ brownfield change; above → B4

# Per-profile gate-sets (EVOLVE Pipelines V1–V4 + Hotfix). A mission on a profile must satisfy
# every gate id in its set before it may seal (the CLI/harness checks them; this names them).
GATE_SETS: dict[str, tuple[str, ...]] = {
    "B1": ("spec_executable", "tests_green"),
    "B2": ("grill_ledger_empty", "additive_only_assertion", "interface_review",
           "coverage_floor", "feature_flag", "no_secrets", "tests_green"),
    "B3": ("grill_ledger_empty", "blast_radius_map", "contract_tests", "regression_replay",
           "coverage_floor", "no_secrets", "rollback_tested", "tests_green"),
    "B4": ("grill_ledger_empty", "blast_radius_map", "contract_tests", "regression_replay",
           "expand_contract_migration", "rollback_rehearsal", "change_advisory_gate",
           "human_approval_gate_d", "no_secrets", "tests_green"),
    "hotfix": ("compressed_grill", "tests_green", "rollback_tested",
               "post_hoc_full_grill", "post_hoc_retro"),
}

# Change types that FORCE B4 regardless of energy (computed hard triggers, EVOLVE card B4 row).
_B4_TRIGGERS = ("schema_migration", "auth_change", "payments", "infra_change", "public_api_break")


@dataclass(frozen=True)
class ChangeSignals:
    """The measurable signals a verifier/extractor produces about a candidate change. Energy inputs
    are 0–100; the rest are booleans the router treats as hard triggers / ceiling breaches."""
    # energy inputs (0–100)
    test_risk: float = 0.0
    blast_radius: float = 0.0
    complexity_delta: float = 0.0
    spec_drift: float = 0.0
    rollback_difficulty: float = 0.0
    review_history_risk: float = 0.0
    # hard triggers (force B4)
    schema_migration: bool = False
    auth_change: bool = False
    payments: bool = False
    infra_change: bool = False
    public_api_break: bool = False
    # routing context
    touches_existing_contracts: bool = False   # → at least B3 (brownfield)
    is_hotfix: bool = False                     # production incident → hotfix lane
    # hard ceiling (infinite energy → BLOCK)
    irreversible_migration_without_backup: bool = False
    secret_in_commit: bool = False
    untested_path_to_prod: bool = False

    def b4_triggers(self) -> list[str]:
        return [t for t in _B4_TRIGGERS if getattr(self, t)]

    def ceiling_breaches(self) -> list[str]:
        out = []
        if self.irreversible_migration_without_backup:
            out.append("irreversible migration without backup")
        if self.secret_in_commit:
            out.append("secret in commit")
        if self.untested_path_to_prod:
            out.append("untested path to prod")
        return out


def e_build(sig: ChangeSignals, weights: dict[str, float] | None = None) -> float:
    """Composite build energy on a 0–100 scale (low = ship-safe)."""
    w = weights or E_BUILD_WEIGHTS
    return round(sum(w[k] * float(getattr(sig, k)) for k in w), 3)


@dataclass(frozen=True)
class EvolveRoute:
    profile: str                 # B1 | B2 | B3 | B4 | hotfix | BLOCK
    e_build: float
    reason: str
    gate_set: tuple[str, ...]
    blocked: bool
    ceiling_breaches: tuple[str, ...] = field(default_factory=tuple)

    @property
    def ok(self) -> bool:
        return not self.blocked

    def to_dict(self) -> dict[str, Any]:
        return {
            "profile": self.profile, "eBuild": self.e_build, "reason": self.reason,
            "gateSet": list(self.gate_set), "blocked": self.blocked,
            "ceilingBreaches": list(self.ceiling_breaches), "ok": self.ok,
        }


def resolve_route(sig: ChangeSignals, weights: dict[str, float] | None = None) -> EvolveRoute:
    """Resolve the EVOLVE profile + gate-set. Ceiling → BLOCK; triggers → B4; hotfix → hotfix;
    brownfield raises the floor to B3; otherwise band E_build."""
    energy = e_build(sig, weights)

    breaches = sig.ceiling_breaches()
    if breaches:
        return EvolveRoute("BLOCK", energy,
                           "hard ceiling breached (infinite energy): " + "; ".join(breaches),
                           (), blocked=True, ceiling_breaches=tuple(breaches))

    triggers = sig.b4_triggers()
    if triggers:
        return EvolveRoute("B4", energy,
                           f"B4 hard trigger(s): {triggers} — mandatory approval + rollback rehearsal",
                           GATE_SETS["B4"], blocked=False)

    if sig.is_hotfix:
        return EvolveRoute("hotfix", energy,
                           "production incident — compressed lane; mandatory post-hoc full grill + retro",
                           GATE_SETS["hotfix"], blocked=False)

    # banded resolution, with brownfield raising the floor to B3
    if energy <= _BAND_B1 and not sig.touches_existing_contracts:
        profile = "B1"
    elif energy <= _BAND_B2 and not sig.touches_existing_contracts:
        profile = "B2"
    elif energy <= _BAND_B3:
        profile = "B3"
    else:
        profile = "B4"
    if sig.touches_existing_contracts and profile in ("B1", "B2"):
        profile = "B3"  # brownfield is never trivial/additive-only

    reason = (f"E_build={energy} banded → {profile}"
              + ("; brownfield (touches existing contracts) raised floor to B3"
                 if sig.touches_existing_contracts and profile == "B3" else ""))
    return EvolveRoute(profile, energy, reason, GATE_SETS[profile], blocked=False)


__all__ = [
    "E_BUILD_WEIGHTS", "GATE_SETS", "ChangeSignals", "EvolveRoute", "e_build", "resolve_route",
]
