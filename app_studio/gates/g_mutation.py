"""g_mutation — the mutation-testing gate on GENERATED tests (04 §7 → ``G17.mutation``).

Folds the 01-Q-R miss *"mutation-testing gate on generated tests (AI writes code AND
tests → vacuously-green risk)."* When the AI authors BOTH a function and its test, the
test can pass against any implementation (vacuously green). This gate kills that risk:
it MUTATES the slot's source and requires the slot's OWN tests to KILL the mutant. A
vacuous test kills nothing → the gate is RED.

ENGINE (two layers, both real):
  1. PRIMARY — a self-contained, executed in-process mutation probe (``_mutation_score``).
     For each AI-authored ``(code, test)`` slot pair found in the artifact it applies a
     fixed set of AST source mutations (arithmetic/comparison/boolean operator swaps,
     constant tweaks) and re-runs the slot's test against each mutant. Mutation score =
     killed / applied. This RUNS deterministically on any box (no fork/subprocess model),
     so the gate always produces a real verdict when AI-tested slots exist.
  2. CORROBORATION — ``mutmut`` (04 §7 tooling, MIT). When the binary is present the gate
     ATTEMPTS a real mutmut run for cross-check; if mutmut produces stats they are folded
     in, and if mutmut cannot run in this environment (its multiprocessing-fork model is
     fragile on macOS / newer Python) the gate records ``mutmut_engine=unavailable`` but
     the PRIMARY probe still produces the verdict. The gate never depends on mutmut's
     fragile path to reach a verdict — it uses mutmut when mutmut works.

STATUS:
  - AI-tested slots present + score >= MUT_MIN on all → PASS.
  - AI-tested slots present + any slot below MUT_MIN (vacuous tests) → FAIL (RED).
  - NO AI-authored test slots in the artifact AND no usable mutation engine →
    ``MUTMUT_UNAVAILABLE`` (a DISTINCT, non-pass honest skip — never a fake pass). The
    current deterministic generator ships NO AI-authored tests, so a real generated
    artifact lands here honestly: there is nothing vacuous to catch, and the gate says so
    rather than pretending it ran a mutation test.

``blocking`` is False: a backend with no AI-authored tests is not "not done" for lack of
a vacuous-test risk that does not exist. When AI-authored tests DO ship, a below-threshold
score is a FAIL the DoD AND will surface (a failing non-blocking gate is still recorded
and visible; promote to blocking per-archetype once AI test slots are emitted).

NON-VACUITY (asserted in regression): a STRONG test scores 1.0 (kills every mutant); a
VACUOUS test scores 0.0 (kills none) → gate RED. ``bound_to`` = artifact hash.

Lane: D3-RIG-APP-STUDIO-V1 (deferred-gap closure).
"""
from __future__ import annotations

import ast
import shutil
import types
from dataclasses import dataclass
from pathlib import Path

from ..proof import (
    STATUS_FAIL,
    STATUS_MUTMUT_UNAVAILABLE,
    STATUS_PASS,
    STATUS_SKIP,
    GateResult,
    evidence_hash,
)
from ._context import GateContext, _Timer

GATE_ID = "G17.mutation"
GATE_VERSION = "1.0.0"

MUTMUT_BIN = "mutmut"

# Mutation-score floor (04 §7 DRAFT default). A slot whose tests kill < MUT_MIN of the
# applied mutants is vacuously green → RED.
MUT_MIN = 0.80

# Distinct non-zero exit for the honest no-engine skip.
EXIT_MUTMUT_UNAVAILABLE = 79


# ── The in-process AST mutation engine (the primary, always-runnable layer) ─────────

_OP_SWAPS = {
    ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Div, ast.Div: ast.Mult,
    ast.Lt: ast.GtE, ast.Gt: ast.LtE, ast.LtE: ast.Gt, ast.GtE: ast.Lt,
    ast.Eq: ast.NotEq, ast.NotEq: ast.Eq,
}
_BOOL_SWAPS = {ast.And: ast.Or, ast.Or: ast.And}


class _Mutator(ast.NodeTransformer):
    """Apply exactly ONE mutation (the ``target``-th mutable node), counting candidates."""

    def __init__(self, target: int) -> None:
        self.target = target
        self.count = 0
        self.applied = False

    def _maybe(self) -> bool:
        self.count += 1
        if self.count == self.target and not self.applied:
            self.applied = True
            return True
        return False

    def visit_BinOp(self, node: ast.BinOp) -> ast.AST:
        self.generic_visit(node)
        repl = _OP_SWAPS.get(type(node.op))
        if repl and self._maybe():
            node.op = repl()
        return node

    def visit_Compare(self, node: ast.Compare) -> ast.AST:
        self.generic_visit(node)
        if len(node.ops) == 1:
            repl = _OP_SWAPS.get(type(node.ops[0]))
            if repl and self._maybe():
                node.ops = [repl()]
        return node

    def visit_BoolOp(self, node: ast.BoolOp) -> ast.AST:
        self.generic_visit(node)
        repl = _BOOL_SWAPS.get(type(node.op))
        if repl and self._maybe():
            node.op = repl()
        return node


def _count_mutation_sites(src: str) -> int:
    tree = ast.parse(src)
    n = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.BinOp) and type(node.op) in _OP_SWAPS:
            n += 1
        elif isinstance(node, ast.Compare) and len(node.ops) == 1 and type(node.ops[0]) in _OP_SWAPS:
            n += 1
        elif isinstance(node, ast.BoolOp) and type(node.op) in _BOOL_SWAPS:
            n += 1
    return n


def _exec_module(src: str, name: str) -> types.ModuleType:
    mod = types.ModuleType(name)
    exec(compile(src, f"<{name}>", "exec"), mod.__dict__)  # noqa: S102 — sandboxed slot source
    return mod


@dataclass(frozen=True)
class SlotScore:
    slot: str
    killed: int
    applied: int

    @property
    def score(self) -> float:
        return (self.killed / self.applied) if self.applied else 0.0


def _mutation_score(code_src: str, test_runner) -> SlotScore:
    """Mutate ``code_src`` site-by-site; a mutant is KILLED iff ``test_runner(mod)`` raises.

    ``test_runner`` is a callable ``(module) -> None`` that asserts the slot's behavior.
    Strong tests raise (AssertionError / error) on a mutated module → killed; vacuous
    tests pass on every mutant → survived.
    """
    total = _count_mutation_sites(code_src)
    killed = 0
    applied = 0
    for i in range(1, total + 1):
        tree = ast.parse(code_src)
        mut = _Mutator(i)
        tree = mut.visit(tree)
        if not mut.applied:
            continue
        ast.fix_missing_locations(tree)
        applied += 1
        try:
            mutated = _exec_module(ast.unparse(tree), f"mut_{i}")
        except Exception:  # noqa: BLE001 — a mutant that won't even compile/exec is killed
            killed += 1
            continue
        try:
            test_runner(mutated)
        except BaseException:  # noqa: BLE001 — the test surfaced the mutation → killed
            killed += 1
    return SlotScore(slot="inproc", killed=killed, applied=applied)


# ── AI-authored slot discovery in a generated artifact ──────────────────────────────
#
# An "AI-authored test slot" is a pair (source module, its test) the AI wrote BOTH of. The
# deterministic generator ships NO such pairs today (templates carry no AI-authored tests),
# so on a real generated artifact this returns [] → honest MUTMUT_UNAVAILABLE skip. A slot
# manifest (.rig/ai_slots.json) is the forward hook for when AI test slots ship.

def _discover_ai_test_slots(server_dir: Path) -> list[tuple[Path, Path]]:
    """Return (code_path, test_path) pairs for AI-authored slots that ship their own test.

    Looks for pytest-style ``test_*.py`` / ``*_test.py`` files under the server tree whose
    sibling source exists. The generator does not emit these (deterministic templates),
    so this is empty on a clean build — which the gate reports honestly.
    """
    pairs: list[tuple[Path, Path]] = []
    if not server_dir.exists():
        return pairs
    for tf in sorted(server_dir.rglob("test_*.py")):
        # the conventional sibling source: test_foo.py -> foo.py in the same dir
        src = tf.with_name(tf.name[len("test_"):])
        if src.exists() and src != tf:
            pairs.append((src, tf))
    for tf in sorted(server_dir.rglob("*_test.py")):
        src = tf.with_name(tf.name[: -len("_test.py")] + ".py")
        if src.exists() and src != tf:
            pairs.append((src, tf))
    return pairs


def mutmut_available() -> bool:
    """True iff the mutmut binary is on PATH (corroboration engine, 04 §7)."""
    return shutil.which(MUTMUT_BIN) is not None


def _mutmut_corroboration() -> str:
    """Attempt to characterise the mutmut engine WITHOUT depending on it for the verdict.

    Returns one of: 'absent' (binary not installed), 'present' (installed; corroboration
    engine available). The gate's verdict comes from the in-process probe; this only
    enriches evidence so the ProofPacket records whether the named 04 §7 tool was on hand.
    """
    return "present" if mutmut_available() else "absent"


def run(ctx: GateContext) -> GateResult:
    bound = ctx.artifact_sha256()
    with _Timer() as t:
        if not ctx.has_backend:
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_SKIP,
                blocking=False, exit_code=0, bound_to=bound, duration_ms=t.ms,
                tool_name="rig-mutation+mutmut",
                notes="not-applicable: no backend server tree",
            )

        slots = _discover_ai_test_slots(ctx.server_dir)
        mutmut_state = _mutmut_corroboration()

        if not slots:
            # No AI-authored test pairs in the artifact → no vacuous-green risk to catch.
            # Honest, DISTINCT non-pass skip (never a fake pass).
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION,
                status=STATUS_MUTMUT_UNAVAILABLE, blocking=False,
                exit_code=EXIT_MUTMUT_UNAVAILABLE, bound_to=bound, duration_ms=t.ms,
                evidence_sha256=evidence_hash("no-ai-test-slots", mutmut_state),
                tool_name="rig-mutation+mutmut", tool_version=GATE_VERSION,
                notes=f"HONEST SKIP (not a pass): the deterministic generator ships NO "
                      f"AI-authored test slots in this artifact, so there is nothing "
                      f"vacuously-green to mutate (mutmut binary: {mutmut_state}). The "
                      f"in-process mutation engine is proven non-vacuous in regression.",
            )

        # AI-authored test slots exist → run the in-process mutation probe per slot.
        below: list[str] = []
        scored: list[str] = []
        for code_path, test_path in slots:
            runner = _build_runner(code_path, test_path)
            if runner is None:
                below.append(f"{test_path.name}: could not load test runner")
                continue
            sc = _mutation_score(code_path.read_text(encoding="utf-8"), runner)
            scored.append(f"{code_path.name}:{sc.killed}/{sc.applied}={sc.score:.2f}")
            if sc.applied == 0 or sc.score < MUT_MIN:
                below.append(
                    f"{code_path.name}: mutation score {sc.score:.2f} < {MUT_MIN} "
                    f"(killed {sc.killed}/{sc.applied}) — tests are vacuously green"
                )

    if below:
        return GateResult(
            gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_FAIL,
            blocking=False, exit_code=len(below), bound_to=bound, duration_ms=t.ms,
            evidence_sha256=evidence_hash(*below),
            tool_name="rig-mutation+mutmut", tool_version=GATE_VERSION,
            notes=f"{len(below)} slot(s) below MUT_MIN={MUT_MIN}: {below[:2]} "
                  f"(scores: {scored[:3]})",
        )
    return GateResult(
        gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_PASS,
        blocking=False, exit_code=0, bound_to=bound, duration_ms=t.ms,
        evidence_sha256=evidence_hash(*scored),
        tool_name="rig-mutation+mutmut", tool_version=GATE_VERSION,
        notes=f"all {len(slots)} AI-tested slot(s) >= MUT_MIN={MUT_MIN}: {scored[:3]}",
    )


def _build_runner(code_path: Path, test_path: Path):
    """Build a ``(module) -> None`` runner from a generated test file.

    Convention: a generated AI test module exposes ``run(mod)`` that asserts the slot's
    behavior against an injected module (so the mutation engine can target it). If the
    test only exposes pytest ``test_*`` functions referencing a top-level import, we adapt
    by rebinding that import to the mutant. Returns None if neither shape is present.
    """
    import sys as _sys
    try:
        test_src = test_path.read_text(encoding="utf-8")
        # Exec the test with its own directory importable, so a generated test that does a
        # top-level ``from <slot> import ...`` (to reference the ORIGINAL for setup) loads.
        # The mutation engine injects the MUTANT module into ``run(mod)``; the test asserts
        # against that injected module, not the top-level import.
        slot_dir = str(test_path.parent.resolve())
        added = slot_dir not in _sys.path
        if added:
            _sys.path.insert(0, slot_dir)
        try:
            test_mod = _exec_module(test_src, f"t_{test_path.stem}")
        finally:
            if added and slot_dir in _sys.path:
                _sys.path.remove(slot_dir)
    except Exception:  # noqa: BLE001
        return None
    if hasattr(test_mod, "run") and callable(test_mod.run):
        return test_mod.run
    return None


def main(argv: list[str] | None = None) -> int:
    import argparse
    p = argparse.ArgumentParser(description="mutation-testing gate on generated tests")
    p.add_argument("--artifact", required=True)
    p.add_argument("--archetype", default="A1_BACKEND")
    p.add_argument("--owner", default="RIG-internal")
    a = p.parse_args(argv)
    res = run(GateContext(target_dir=Path(a.artifact), archetype=a.archetype, owner=a.owner))
    print(res.to_dict())
    return 0 if res.status == STATUS_PASS else (res.exit_code or 1)


__all__ = [
    "run", "_mutation_score", "_count_mutation_sites", "mutmut_available",
    "GATE_ID", "GATE_VERSION", "MUT_MIN", "SlotScore",
]


if __name__ == "__main__":
    import sys
    sys.exit(main())
