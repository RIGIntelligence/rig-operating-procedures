"""energy.py — E_plan: a computable plan-chunk risk score (the anti-big-bang gate).

From the RIG PLANFORGE process: "a plan is only as safe as its riskiest chunk."
``plan_energy = max(chunk_energy)``; if the worst chunk exceeds the threshold it must be
SPLIT before build. This catches the App Studio's top failure mode — a structurally-valid
but oversized chunk (many layers/files, contract edits, no tests, no rollback) that turns
into a cascade failure.

Deliberately heuristic and offline: fixed weights + a tunable threshold, NO learned/Brier
model (that's the deferred JEPA layer). Pure-stdlib so it can gate inside the offline path.
"""
from __future__ import annotations

from dataclasses import dataclass, field


# Heuristic weights — tune by hand from incidents; do NOT pretend these are learned.
W_LAYERS = 1.0          # distinct architecture layers a chunk touches (ui/api/schema/infra/...)
W_FILES = 0.5           # files the chunk edits
W_CONTRACT = 3.0        # edits to shared contracts/schemas/public APIs (high blast radius)
W_NO_TESTS = 4.0        # chunk ships code without tests-first
W_NO_ROLLBACK = 2.0     # chunk has no defined rollback point

# A chunk at/under this is "small enough to build safely"; above → must split.
DEFAULT_THRESHOLD = 6.0


@dataclass
class PlanChunk:
    """One independently-verifiable build chunk (mirrors the v1000 PlanPacket chunk shape,
    adds the risk inputs needed to score it)."""
    id: str
    objective: str = ""
    files_touched: list[str] = field(default_factory=list)
    layers: list[str] = field(default_factory=list)   # e.g. ["ui","api","schema"]
    contract_edits: int = 0                            # count of contract/schema/public-API edits
    tests_first: bool = False
    rollback_point: bool = False


@dataclass(frozen=True)
class EnergyResult:
    ok: bool
    plan_energy: float
    threshold: float
    worst_chunk: str
    detail: str
    per_chunk: tuple[tuple[str, float], ...]


def chunk_energy(chunk: PlanChunk) -> float:
    """Risk magnitude of a single chunk. Higher = riskier = more likely to need splitting."""
    return (
        W_LAYERS * len(set(chunk.layers))
        + W_FILES * len(chunk.files_touched)
        + W_CONTRACT * chunk.contract_edits
        + W_NO_TESTS * (0.0 if chunk.tests_first else 1.0)
        + W_NO_ROLLBACK * (0.0 if chunk.rollback_point else 1.0)
    )


def plan_energy(chunks: list[PlanChunk]) -> float:
    """A plan is only as safe as its riskiest chunk."""
    return max((chunk_energy(c) for c in chunks), default=0.0)


def e_plan_gate(chunks: list[PlanChunk], threshold: float = DEFAULT_THRESHOLD) -> EnergyResult:
    """PASS iff every chunk is at/under threshold. FAIL names the worst chunk to split."""
    per = tuple((c.id, round(chunk_energy(c), 3)) for c in chunks)
    if not chunks:
        return EnergyResult(False, 0.0, threshold, "", "empty plan: no chunks to build", per)
    worst_id, worst_e = max(per, key=lambda kv: kv[1])
    ok = worst_e <= threshold
    detail = (
        f"all {len(chunks)} chunks ≤ {threshold} (worst: {worst_id}={worst_e})"
        if ok else
        f"chunk '{worst_id}' energy {worst_e} > {threshold} — SPLIT it before build"
    )
    return EnergyResult(ok, worst_e, threshold, worst_id, detail, per)
