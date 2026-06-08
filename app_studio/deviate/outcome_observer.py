"""deviate/outcome_observer.py — the §8 Outcome Observer + Brier learning loop.

DES predicts an artifact's quality (RIG-L / σ). The Outcome Observer closes the loop: it records each
prediction, later attaches the REALIZED outcome, and computes a Brier score over predicted-vs-realized
pass-probabilities. Drift (predicted-confident but realized-poor = overconfident, or the reverse)
becomes a signal to re-tune engine weights — the system gets more conservative where it has been burned
(EVOLVE card §"Drift = energy divergence"; Master Card §8 outcome_observer).

Deterministic + honest: the LOOP is real (append-only ledger, real Brier math). The realized outcomes
must come from the caller (a real ship/no-ship, incident, or human verdict) — never fabricated. A
prediction without a realized outcome is reported as `pending`, not scored.

    pass-probability p = clamp(RIG-L / 10, 0, 1)   (RIG-L 10 = certain pass; 0 = certain block)
    realized r ∈ {0, 1}                            (did it actually hold up?)
    Brier = mean( (p − r)² )                        (0 = perfect calibration, 1 = worst)
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

OUTCOME_LEDGER = "outcomes.jsonl"


def pass_probability(rig_l: float) -> float:
    return max(0.0, min(1.0, rig_l / 10.0))


@dataclass(frozen=True)
class OutcomeRecord:
    mission_id: str
    artifact: str
    predicted_rig_l: float
    tier: str = "client"
    realized: Optional[int] = None         # 1 = held up, 0 = did not; None = pending
    note: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {"missionId": self.mission_id, "artifact": self.artifact,
                "predictedRigL": self.predicted_rig_l, "tier": self.tier,
                "realized": self.realized, "note": self.note}

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "OutcomeRecord":
        return cls(mission_id=d["missionId"], artifact=d["artifact"],
                   predicted_rig_l=float(d["predictedRigL"]), tier=d.get("tier", "client"),
                   realized=d.get("realized"), note=d.get("note", ""))


def record_prediction(rec: OutcomeRecord, *, ledger_dir: str | Path = ".") -> None:
    p = Path(ledger_dir) / OUTCOME_LEDGER
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec.to_dict(), sort_keys=True) + "\n")


def load_outcomes(ledger_dir: str | Path = ".") -> list[OutcomeRecord]:
    p = Path(ledger_dir) / OUTCOME_LEDGER
    if not p.exists():
        return []
    return [OutcomeRecord.from_dict(json.loads(line)) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def record_realized(mission_id: str, artifact: str, realized: int, *, ledger_dir: str | Path = ".") -> bool:
    """Attach a realized outcome to a pending prediction (rewrites the ledger). Returns True if matched."""
    recs = load_outcomes(ledger_dir)
    matched = False
    out: list[OutcomeRecord] = []
    for r in recs:
        if not matched and r.mission_id == mission_id and r.artifact == artifact and r.realized is None:
            out.append(OutcomeRecord(r.mission_id, r.artifact, r.predicted_rig_l, r.tier,
                                     realized=int(realized), note=r.note))
            matched = True
        else:
            out.append(r)
    p = Path(ledger_dir) / OUTCOME_LEDGER
    p.write_text("".join(json.dumps(r.to_dict(), sort_keys=True) + "\n" for r in out), encoding="utf-8")
    return matched


@dataclass
class ObservationReport:
    total: int = 0
    scored: int = 0
    pending: int = 0
    brier: Optional[float] = None
    overconfident: list[str] = field(default_factory=list)   # predicted pass, realized fail
    underconfident: list[str] = field(default_factory=list)  # predicted block, realized held
    weight_signal: str = "insufficient data"

    def to_dict(self) -> dict[str, Any]:
        return {"total": self.total, "scored": self.scored, "pending": self.pending,
                "brier": (round(self.brier, 4) if self.brier is not None else None),
                "overconfident": self.overconfident, "underconfident": self.underconfident,
                "weightSignal": self.weight_signal}


def observe(ledger_dir: str | Path = ".") -> ObservationReport:
    """Aggregate predicted-vs-realized into a Brier score + a re-tune direction signal."""
    recs = load_outcomes(ledger_dir)
    rep = ObservationReport(total=len(recs))
    scored = [r for r in recs if r.realized is not None]
    rep.scored, rep.pending = len(scored), len(recs) - len(scored)
    if not scored:
        return rep
    sq = 0.0
    for r in scored:
        p = pass_probability(r.predicted_rig_l)
        sq += (p - r.realized) ** 2
        if p >= 0.5 and r.realized == 0:
            rep.overconfident.append(f"{r.mission_id}/{r.artifact} (p={p:.2f}, realized fail)")
        if p < 0.3 and r.realized == 1:
            rep.underconfident.append(f"{r.mission_id}/{r.artifact} (p={p:.2f}, realized held)")
    rep.brier = sq / len(scored)
    # Drift signal (EVOLVE card): overconfidence → tighten (raise thresholds); underconfidence → loosen.
    if rep.brier <= 0.1:
        rep.weight_signal = "well-calibrated — no weight change"
    elif len(rep.overconfident) > len(rep.underconfident):
        rep.weight_signal = "OVERCONFIDENT — raise thresholds / weight the failed engines down (be more conservative)"
    elif len(rep.underconfident) > len(rep.overconfident):
        rep.weight_signal = "UNDERCONFIDENT — relax thresholds where real work was blocked"
    else:
        rep.weight_signal = f"miscalibrated (Brier {rep.brier:.2f}) — review engine weights"
    return rep


__all__ = [
    "OUTCOME_LEDGER", "pass_probability", "OutcomeRecord",
    "record_prediction", "load_outcomes", "record_realized", "ObservationReport", "observe",
]
