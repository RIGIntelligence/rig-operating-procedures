"""conformance.py — RIG Operating Procedure Standard v2 conformance engine.

The prime law: a procedure missing ANY of the SIX mandatory components is non-conformant
and MUST NOT RUN. This module makes that law executable — `check()` is what a CI step (or
the runtime, before dispatch) calls to accept or reject a procedure's spec.

The six components (v1 1-4 + v2 5-6):
  1 goal_loop · 2 harness · 3 deviate_engines · 4 transmission
  5 data_stack (Supabase + GraphRAG + L1-L4 memory lattice + Argus ingestion)
  6 evolution_loop (self-healing + self-learning + +5x/week improvement contract)

Doctrine: docs/process/RIG-OP-STANDARD-v2.md.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

COMPONENTS: tuple[str, ...] = (
    "goal_loop", "harness", "deviate_engines", "transmission", "data_stack", "evolution_loop",
)

# Minimal required sub-keys per component (a declaration missing these is invalid, not just present).
REQUIRED_SUBKEYS: dict[str, tuple[str, ...]] = {
    "goal_loop": ("done_contract",),
    "harness": ("sealed_files",),
    "deviate_engines": ("engine_subset", "gate_order", "anti_generic_floor"),
    "transmission": ("gears_allowed", "gear_ceiling", "bms_shift"),
    "data_stack": ("supabase", "graph_rag", "memory_lattice", "ingestion"),
    "evolution_loop": ("self_healing", "self_learning", "improvement_contract"),
}

ANTI_GENERIC_FLOOR = 80
MEMORY_LAYERS = ("L1_working", "L2_episodic", "L3_semantic", "L4_procedural")
CANONICAL_GATE_ORDER = ("physics", "cognitive", "nature", "rig_l", "detonation")


@dataclass(frozen=True)
class ComponentVerdict:
    component: str
    present: bool
    valid: bool
    issues: tuple[str, ...] = ()


@dataclass(frozen=True)
class ConformanceResult:
    conformant: bool
    must_not_run: bool
    missing: tuple[str, ...]
    invalid: tuple[str, ...]
    warnings: tuple[str, ...]
    verdicts: tuple[ComponentVerdict, ...]

    def summary(self) -> str:
        if self.conformant:
            return "CONFORMANT (all six components present + valid)"
        bits = []
        if self.missing:
            bits.append(f"MISSING: {', '.join(self.missing)}")
        if self.invalid:
            bits.append(f"INVALID: {', '.join(self.invalid)}")
        return "NON-CONFORMANT — " + " | ".join(bits) + "  (MUST NOT RUN)"


def _validate_component(name: str, decl: Any) -> ComponentVerdict:
    if decl in (None, {}, [], ""):
        return ComponentVerdict(name, present=False, valid=False, issues=("not declared",))
    if not isinstance(decl, dict):
        return ComponentVerdict(name, present=True, valid=False, issues=("must be a mapping",))
    issues: list[str] = []
    for k in REQUIRED_SUBKEYS[name]:
        if k not in decl or decl[k] in (None, "", [], {}):
            issues.append(f"missing sub-key: {k}")

    # deeper, component-specific checks
    if name == "deviate_engines" and "anti_generic_floor" in decl:
        try:
            if float(decl["anti_generic_floor"]) < ANTI_GENERIC_FLOOR:
                issues.append(f"anti_generic_floor < {ANTI_GENERIC_FLOOR}")
        except (TypeError, ValueError):
            issues.append("anti_generic_floor not numeric")
        order = decl.get("gate_order")
        if isinstance(order, (list, tuple)) and tuple(order) != CANONICAL_GATE_ORDER:
            issues.append(f"gate_order not canonical {list(CANONICAL_GATE_ORDER)}")
    if name == "data_stack":
        lattice = decl.get("memory_lattice")
        if isinstance(lattice, dict):
            for layer in MEMORY_LAYERS:
                if layer not in lattice:
                    issues.append(f"memory_lattice missing {layer}")
    if name == "evolution_loop":
        ic = decl.get("improvement_contract")
        if isinstance(ic, dict):
            for k in ("primary_metric", "target", "proof"):
                if k not in ic or ic[k] in (None, ""):
                    issues.append(f"improvement_contract missing {k}")
        sh = decl.get("self_healing")
        if isinstance(sh, dict) and not sh.get("ladder"):
            issues.append("self_healing missing repair ladder")

    return ComponentVerdict(name, present=True, valid=not issues, issues=tuple(issues))


def check(spec: dict) -> ConformanceResult:
    """Evaluate a procedure spec against the v2 six-component standard.

    `spec` is the spec.yaml conformance block as a dict. Returns a verdict; if any component is
    missing or invalid, `conformant` is False and `must_not_run` is True (the prime law)."""
    verdicts = tuple(_validate_component(c, spec.get(c)) for c in COMPONENTS)
    missing = tuple(v.component for v in verdicts if not v.present)
    invalid = tuple(v.component for v in verdicts if v.present and not v.valid)
    warnings: list[str] = []
    # shared-field advisories (non-blocking)
    for shared in ("coordinate", "done_contract", "approval"):
        if shared not in spec:
            warnings.append(f"shared field '{shared}' not declared")
    conformant = not missing and not invalid
    return ConformanceResult(
        conformant=conformant,
        must_not_run=not conformant,
        missing=missing,
        invalid=invalid,
        warnings=tuple(warnings),
        verdicts=verdicts,
    )


def default_v2_spec(
    procedure: str,
    primary_metric: str = "solve_rate",
    coordinate: str = "L1-D1-A1",
    approval: str = "none",
) -> dict:
    """A fully-conformant v2 spec template — the shape a retrofitted procedure declares."""
    return {
        "coordinate": coordinate,
        "approval": approval,
        "done_contract": "executable tests pass",
        "goal_loop": {"done_contract": "outcome verifier confirms stop-condition"},
        "harness": {"sealed_files": ["soul", "identity", "output-contract", "workflows", "gates"]},
        "deviate_engines": {
            "engine_subset": ["physics", "cognitive"],
            "gate_order": list(CANONICAL_GATE_ORDER),
            "anti_generic_floor": ANTI_GENERIC_FLOOR,
        },
        "transmission": {"gears_allowed": ["/cot", "/tot", "/got"], "gear_ceiling": "/got",
                         "bms_shift": "confidence-based"},
        "data_stack": {
            "supabase": {"schema": "documents->chunks->embeddings", "index": "hnsw",
                         "retrieval": "hybrid", "rls": "per-scope"},
            "graph_rag": {"engine": "Mem0+FalkorDB", "vectors": "Qdrant",
                          "retrieval": "a*semantic+b*recency+g*graph_proximity+d*procedural_match"},
            "memory_lattice": {layer: "declared" for layer in MEMORY_LAYERS},
            "ingestion": {"sources": ["web", "clients", "competitors"], "membrane": "one-way provenance"},
        },
        "evolution_loop": {
            "self_healing": {"ladder": list(range(1, 11)),
                             "laws": ["never hide failures", "never broaden scope", "never delete tests to pass"]},
            "self_learning": {"online_evals": True, "case_gen": True, "crystallize": True},
            "improvement_contract": {"primary_metric": primary_metric, "target": "5x_per_week",
                                     "proof": "weekly ImprovementProofPacket"},
        },
    }
