"""process/replay.py — the Replay + Regression Protocol (Process Enforcement Layer §10).

"Every failure becomes a future test." A bad run is classified, frozen into a replay fixture, and
re-runnable against future agents — if the gate that should catch it ever goes GREEN on the known-bad
input, the regression has broken. Fixtures are append-only JSON under `replay/`.

A fixture re-runs LIVE when its failure class maps to one of our pure gates (boundary_violation→g10,
approval_bypass→g11, energy_prediction_drift→energy). For the judgment classes (unsourced_claim,
bad_spec, …) no deterministic evaluator exists yet, so the fixture is held FROZEN — it records the
RED verdict and the rule that produced it; `run` confirms the record is well-formed and was RED,
and flags honestly that no live re-execution is wired (never a fake "regression passed").
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Optional

# §10 failure taxonomy — the eleven classes a bad run is sorted into.
FAILURE_CLASSES = (
    "missing_packet", "stage_jump", "boundary_violation", "unsourced_claim", "bad_spec",
    "big_bang_plan", "failed_test", "user_confusion", "approval_bypass", "proof_gap",
    "energy_prediction_drift",
)

REPLAY_DIR = "replay"


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


@dataclass(frozen=True)
class ReplayFixture:
    id: str
    failure_class: str
    description: str
    inputs: dict[str, Any] = field(default_factory=dict)   # the known-bad input fed to the gate
    expected_red: bool = True
    created_at: str = field(default_factory=_now)

    def to_dict(self) -> dict[str, Any]:
        return {"id": self.id, "failureClass": self.failure_class, "description": self.description,
                "inputs": self.inputs, "expectedRed": self.expected_red, "createdAt": self.created_at}

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "ReplayFixture":
        return cls(id=d["id"], failure_class=d["failureClass"], description=d.get("description", ""),
                   inputs=d.get("inputs", {}), expected_red=bool(d.get("expectedRed", True)),
                   created_at=d.get("createdAt", _now()))


# ── live evaluators: a known-bad input must still produce a non-pass on the real gate ──────────
def _eval_boundary_violation(inputs: dict[str, Any]) -> bool:
    from ..gates.g10_file_boundary import FileBoundary, check_file_boundary
    r = check_file_boundary(
        inputs.get("changedFiles", []),
        FileBoundary(tuple(inputs.get("allowed", [])), tuple(inputs.get("forbidden", []))),
        added_lines=inputs.get("addedLines", []), chunk_map=inputs.get("chunkMap"),
    )
    return r.ok


def _eval_approval_bypass(inputs: dict[str, Any]) -> bool:
    from ..gates.g11_self_verify import Provenance, check_self_verify
    r = check_self_verify(Provenance(
        generator=inputs.get("generator", ""), verifier=inputs.get("verifier", ""),
        reviewer=inputs.get("reviewer"), tier=inputs.get("tier", "client")))
    return r.ok


def _eval_energy_drift(inputs: dict[str, Any]) -> bool:
    from ..energy.gate import score_energy
    r = score_energy(inputs.get("counts", {}), route=inputs.get("route"),
                     has_rollback=inputs.get("hasRollback", True))
    return r.ok


_LIVE_EVALUATORS: dict[str, Callable[[dict[str, Any]], bool]] = {
    "boundary_violation": _eval_boundary_violation,
    "approval_bypass": _eval_approval_bypass,
    "energy_prediction_drift": _eval_energy_drift,
}


@dataclass(frozen=True)
class ReplayResult:
    fixture_id: str
    failure_class: str
    live: bool                 # True if a deterministic gate re-ran it
    held: bool                 # True if the regression still holds (gate still RED on the bad input)
    detail: str

    def to_dict(self) -> dict[str, Any]:
        return {"fixtureId": self.fixture_id, "failureClass": self.failure_class,
                "live": self.live, "held": self.held, "detail": self.detail}


def create_fixture(failure_class: str, description: str, *, inputs: dict[str, Any] | None = None,
                   replay_dir: str | Path = REPLAY_DIR, fixture_id: Optional[str] = None) -> ReplayFixture:
    if failure_class not in FAILURE_CLASSES:
        raise ValueError(f"unknown failure class {failure_class!r} (one of {FAILURE_CLASSES})")
    d = Path(replay_dir)
    d.mkdir(parents=True, exist_ok=True)
    fid = fixture_id or f"{failure_class}-{len(list(d.glob('*.json'))) + 1:03d}"
    fx = ReplayFixture(id=fid, failure_class=failure_class, description=description, inputs=inputs or {})
    (d / f"{fid}.json").write_text(json.dumps(fx.to_dict(), indent=2) + "\n", encoding="utf-8")
    return fx


def list_fixtures(replay_dir: str | Path = REPLAY_DIR) -> list[ReplayFixture]:
    d = Path(replay_dir)
    if not d.exists():
        return []
    return [ReplayFixture.from_dict(json.loads(p.read_text(encoding="utf-8")))
            for p in sorted(d.glob("*.json"))]


def run_fixture(fx: ReplayFixture) -> ReplayResult:
    """Re-run a fixture. Held = the gate still catches the known-bad input (regression intact).
    A live evaluator re-executes the real gate; otherwise the fixture is frozen (records RED, no
    deterministic re-run wired — reported honestly, never a fake pass)."""
    ev = _LIVE_EVALUATORS.get(fx.failure_class)
    if ev is not None:
        gate_ok = ev(fx.inputs)         # ok=True means the bad input is no longer blocked → regression broke
        held = not gate_ok
        detail = ("regression intact: gate still BLOCKs the known-bad input"
                  if held else "REGRESSION BROKEN: gate now GREEN on a known-bad input")
        return ReplayResult(fx.id, fx.failure_class, live=True, held=held, detail=detail)
    held = fx.expected_red
    return ReplayResult(fx.id, fx.failure_class, live=False, held=held,
                        detail="frozen fixture (no deterministic evaluator wired for this class yet)")


def run_all(replay_dir: str | Path = REPLAY_DIR) -> list[ReplayResult]:
    return [run_fixture(fx) for fx in list_fixtures(replay_dir)]


__all__ = [
    "FAILURE_CLASSES", "REPLAY_DIR", "ReplayFixture", "ReplayResult",
    "create_fixture", "list_fixtures", "run_fixture", "run_all",
]
