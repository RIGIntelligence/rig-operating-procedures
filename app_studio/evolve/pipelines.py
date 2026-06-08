"""evolve/pipelines.py — the EVOLVE pipelines V1–V4 + hotfix as registerable descriptors.

The router (`router.py`) resolves WHICH profile a change is (B1-B4/hotfix). This module carries the
build-time detail of each profile from the EVOLVE Pipeline cards: the shared EVOLVE spine, the
profile's E_build weight profile (verbatim from the cards), its specific gate set, and its ship
threshold + DevOps lifecycle. Each descriptor is Archon-registerable (the card: "register each as an
Archon workflow YAML, like the studios").

Per-profile E_build weights are VERBATIM from the pipeline cards:
  B2 (V1)  velocity, guard interface          B3 (V2)  blast-radius is king
  B4 (V4)  reversibility + integrity dominate hotfix (V3) reversibility above all
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

# The EVOLVE spine — same stages for every profile; the gates differ (EVOLVE Build Loop card §spine).
SPINE: tuple[str, ...] = (
    "E:Establish (DoneContract + repo state; resolve risk profile)",
    "V:Verify-intent (triple Q/R grill-loop; ledger empty before code)",
    "O:Outline (architecture, interfaces, data contracts, blast-radius map, test plan)",
    "L:Lay tests (failing acceptance+unit tests FIRST; DoneContract executable)",
    "V:Vet (predict E_build BEFORE implementing; reject high-energy designs)",
    "E:Execute (isolated worktree; smallest reversible commits)",
    "G:Validate→Evaluate→Verify (GEV; no generator verifies itself)",
    "P:Promote (Plan→Code→Build→Test→Release→Deploy→Operate→Monitor)",
)


@dataclass(frozen=True)
class Pipeline:
    profile: str
    name: str
    e_build_weights: dict[str, float]
    gates: tuple[str, ...]
    ship_threshold: str
    devops: str
    spine: tuple[str, ...] = SPINE

    def e_build(self, signals: dict[str, float]) -> float:
        """Profile-specific build energy = Σ wᵢ·signalᵢ over THIS profile's weight profile (0–100)."""
        return round(sum(w * float(signals.get(k, 0.0)) for k, w in self.e_build_weights.items()), 3)

    def descriptor(self) -> dict[str, Any]:
        """An Archon-registerable workflow descriptor (emit as YAML/JSON)."""
        return {
            "profile": self.profile, "name": self.name, "spine": list(self.spine),
            "eBuildWeights": self.e_build_weights, "gates": list(self.gates),
            "shipThreshold": self.ship_threshold, "devops": self.devops,
        }


PIPELINES: dict[str, Pipeline] = {
    "B1": Pipeline(
        "B1", "Trivial (config/copy/docs/isolated pure fn)",
        e_build_weights={"complexity_delta": 0.5, "test_risk": 0.5},
        gates=("spec_executable", "tests_green"),
        ship_threshold="fast path: spec→test→impl→verify",
        devops="direct to main behind review; no staged promotion needed"),
    "B2": Pipeline(
        "B2", "Greenfield Feature (additive new module)",
        e_build_weights={"complexity_delta": 0.30, "test_risk": 0.25, "spec_drift": 0.20,
                         "interface_quality": 0.15, "rollback_difficulty": 0.10},
        gates=("additive_only_assertion", "interface_review", "coverage_floor",
               "feature_flag", "no_secrets", "tests_green"),
        ship_threshold="standard; high interface_quality energy (leaky public API) blocks",
        devops="staged promotion; CI lint+security; feature-flagged; smoke in staging before flag flip"),
    "B3": Pipeline(
        "B3", "Brownfield Change (modifies existing code/contracts)",
        e_build_weights={"blast_radius": 0.35, "regression_risk": 0.25, "rollback_difficulty": 0.15,
                         "spec_drift": 0.15, "complexity_delta": 0.10},
        gates=("characterization_tests_first", "blast_radius_map", "contract_tests",
               "regression_replay", "compat_shim_or_versioned", "canary", "rollback_tested", "tests_green"),
        ship_threshold="standard + blast-radius under B3 ceiling (else reroute B4)",
        devops="staged promotion with canary; full regression+contract suites; auto-rollback on regression"),
    "B4": Pipeline(
        "B4", "Migration/Refactor (high-blast structural change)",
        e_build_weights={"rollback_difficulty": 0.30, "data_integrity_risk": 0.25, "blast_radius": 0.20,
                         "irreversibility": 0.15, "complexity_delta": 0.10},
        gates=("backup_verified_restorable", "expand_contract_only", "dual_write_backfill_verify",
               "rollback_rehearsal", "change_advisory_gate", "human_approval_gate_d",
               "soak_windows", "hard_ceiling", "tests_green"),
        ship_threshold="all non-negotiables green; no same-day expand→contract",
        devops="IaC-described, Git-reviewed; phased promotion w/ independent rollback per phase; parity monitors"),
    "hotfix": Pipeline(
        "hotfix", "Hotfix (compressed loop for production incidents)",
        e_build_weights={"rollback_difficulty": 0.45, "blast_radius": 0.30, "incident_worsening_risk": 0.25},
        gates=("incident_reproduction_test", "rollback_first", "minimal_diff", "fast_track_canary",
               "mandatory_tail_grill_retro_permanent_test", "human_notified", "tests_green"),
        ship_threshold="urgency cannot override the hard ceiling: no irreversible action w/o tested rollback",
        devops="fast-track promotion + canary + auto-rollback armed; error-budget watch post-deploy"),
}


def resolve_pipeline(profile: str) -> Pipeline:
    if profile not in PIPELINES:
        raise ValueError(f"unknown EVOLVE profile {profile!r} (one of {sorted(PIPELINES)})")
    return PIPELINES[profile]


def descriptor(profile: str) -> dict[str, Any]:
    return resolve_pipeline(profile).descriptor()


__all__ = ["SPINE", "Pipeline", "PIPELINES", "resolve_pipeline", "descriptor"]
