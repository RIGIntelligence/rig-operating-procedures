"""deviate/amplifiers.py — the DES² 25× amplification overlay (Master Build Card §3).

Standard DES scores each engine once. DES² runs a second nested pass gated by five amplifier checks,
each adding rigor (a multiplier when it passes) and, for the two proof-critical ones, a HARD BLOCK
when it fails at tier ≥ client (card §4.2 hard-block list: claims without sources, mechanism-free
recommendations). Product of the five multipliers ≈ 6.55× per axis → 25× compound across the
quality and proof axes.

    | Amplifier          | adds                                            | mult  | hard-block when |
    | Mechanism Map      | named causal chain (inputs → output)            | 1.5×  | tier≥client & absent |
    | Source-Per-Claim   | every claim bound to a source URI + hash        | 1.4×  | tier≥client & uncovered |
    | Falsification      | pre-registered conditions that would disprove   | 1.6×  | (soft) |
    | Anti-Generic       | specificity ≥80 customer / ≥75 internal         | 1.3×  | always when below floor |
    | Brier Confidence   | predicted σ vs realized σ tracked + calibrated  | 1.5×  | (soft) |

This is an OVERLAY: it wraps a DESResult without changing `run_des`'s signature, so the base 40-engine
pipeline + its tests are untouched. A hard amplifier failure downgrades the overlaid status to block.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

# Per-card multipliers.
MULT_MECHANISM = 1.5
MULT_SOURCE = 1.4
MULT_FALSIFICATION = 1.6
MULT_ANTI_GENERIC = 1.3
MULT_BRIER = 1.5

# Anti-Generic specificity floors (§3.1).
SPECIFICITY_FLOOR_CUSTOMER = 80.0
SPECIFICITY_FLOOR_INTERNAL = 75.0

# Tiers at/above which proof-critical amplifiers hard-block on failure.
_CLIENT_PLUS = {"client", "published", "doctrine", "civilization"}
_CUSTOMER_FACING = {"client", "published", "civilization"}


@dataclass(frozen=True)
class AmplifierVerdict:
    name: str
    passed: bool
    multiplier: float          # applied only when passed
    hard_block: bool
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return {"name": self.name, "passed": self.passed, "multiplier": self.multiplier,
                "hardBlock": self.hard_block, "reason": self.reason}


def _amp_mechanism(ev: dict[str, Any], tier: str) -> AmplifierVerdict:
    chain = ev.get("mechanismMap") or ev.get("mechanism_map") or []
    ok = isinstance(chain, list) and len(chain) >= 2     # ≥2 named links = a causal chain, not a claim
    hard = (not ok) and tier in _CLIENT_PLUS
    return AmplifierVerdict("MechanismMap", ok, MULT_MECHANISM, hard,
                            f"{len(chain) if isinstance(chain, list) else 0} named causal links"
                            + ("" if ok else " — mechanism-free" + (" (hard block at tier≥client)" if hard else "")))


def _amp_source(ev: dict[str, Any], tier: str) -> AmplifierVerdict:
    total = int(ev.get("totalClaims", ev.get("total_claims", 0)))
    sourced = int(ev.get("sourcedClaims", ev.get("sourced_claims", 0)))
    coverage = (sourced / total) if total else 1.0
    ok = coverage >= 0.999       # every claim bound to a source URI + hash
    hard = (not ok) and tier in _CLIENT_PLUS
    return AmplifierVerdict("SourcePerClaim", ok, MULT_SOURCE, hard,
                            f"source coverage {coverage:.0%} ({sourced}/{total})"
                            + ("" if ok else " — uncovered claims" + (" (hard block at tier≥client)" if hard else "")))


def _amp_falsification(ev: dict[str, Any], tier: str) -> AmplifierVerdict:
    conds = ev.get("falsificationConditions") or ev.get("falsification_conditions") or []
    ok = isinstance(conds, list) and len(conds) >= 1
    return AmplifierVerdict("Falsification", ok, MULT_FALSIFICATION, False,
                            f"{len(conds) if isinstance(conds, list) else 0} pre-registered falsifiers"
                            + ("" if ok else " — none (soft)"))


def _amp_anti_generic(ev: dict[str, Any], tier: str) -> AmplifierVerdict:
    spec = float(ev.get("specificity", 0.0))
    floor = SPECIFICITY_FLOOR_CUSTOMER if tier in _CUSTOMER_FACING else SPECIFICITY_FLOOR_INTERNAL
    ok = spec >= floor
    hard = not ok                # anti-generic floor is always hard (the whole point of DES)
    return AmplifierVerdict("AntiGeneric", ok, MULT_ANTI_GENERIC, hard,
                            f"specificity {spec:.0f} {'≥' if ok else '<'} floor {floor:.0f}"
                            + ("" if ok else " — generic (hard block)"))


def _amp_brier(ev: dict[str, Any], tier: str) -> AmplifierVerdict:
    pred = ev.get("predictedSigma", ev.get("predicted_sigma"))
    real = ev.get("realizedSigma", ev.get("realized_sigma"))
    if pred is None or real is None:
        return AmplifierVerdict("BrierConfidence", False, MULT_BRIER, False,
                                "no predicted/realized σ recorded (soft)")
    delta = abs(float(pred) - float(real))
    ok = delta <= 2.0            # calibrated within ±2σ
    return AmplifierVerdict("BrierConfidence", ok, MULT_BRIER, False,
                            f"|predicted−realized σ| = {delta:.2f} {'≤' if ok else '>'} 2.0")


_AMPLIFIERS: tuple[Callable[[dict[str, Any], str], AmplifierVerdict], ...] = (
    _amp_mechanism, _amp_source, _amp_falsification, _amp_anti_generic, _amp_brier,
)


@dataclass
class DES2Result:
    tier: str
    verdicts: list[AmplifierVerdict] = field(default_factory=list)
    amplification: float = 1.0      # product of passed multipliers
    hard_blocks: list[str] = field(default_factory=list)
    status: str = "pass"

    @property
    def ok(self) -> bool:
        return self.status == "pass"

    def to_dict(self) -> dict[str, Any]:
        return {"tier": self.tier, "amplification": round(self.amplification, 3),
                "verdicts": [v.to_dict() for v in self.verdicts],
                "hardBlocks": self.hard_blocks, "status": self.status, "ok": self.ok}


def run_des2(evidence: dict[str, Any], *, tier: str = "client") -> DES2Result:
    """Run the five amplifiers over an artifact's amplifier-evidence. Composite amplification is the
    product of the multipliers of the amplifiers that passed; any hard-block downgrades to block."""
    res = DES2Result(tier=tier)
    amp = 1.0
    for fn in _AMPLIFIERS:
        v = fn(evidence, tier)
        res.verdicts.append(v)
        if v.passed:
            amp *= v.multiplier
        if v.hard_block:
            res.hard_blocks.append(v.reason)
    res.amplification = amp
    res.status = "block" if res.hard_blocks else "pass"
    return res


def apply_des2(des_result_dict: dict[str, Any], evidence: dict[str, Any],
               *, tier: str | None = None) -> dict[str, Any]:
    """Overlay DES² onto a DESResult dict (from run_des(...).to_dict()). Attaches the amplification
    factor + amplifier verdicts; a DES² hard-block downgrades the combined status to block."""
    t = tier or des_result_dict.get("tier", "client")
    d2 = run_des2(evidence, tier=t)
    out = dict(des_result_dict)
    out["des2"] = d2.to_dict()
    if not d2.ok:
        out["status"] = "block"
        out["weakestGate"] = out.get("weakestGate") or "DES2:" + (d2.hard_blocks[0] if d2.hard_blocks else "amplifier")
    return out


__all__ = [
    "AmplifierVerdict", "DES2Result", "run_des2", "apply_des2",
    "MULT_MECHANISM", "MULT_SOURCE", "MULT_FALSIFICATION", "MULT_ANTI_GENERIC", "MULT_BRIER",
    "SPECIFICITY_FLOOR_CUSTOMER", "SPECIFICITY_FLOOR_INTERNAL",
]
