"""deviate/hooks — the Hermes integration surface (Master Build Card §6).

The DES is useless unless Hermes calls it at the right lifecycle moments. These five hooks are thin
functions over `run_des` (+ the DES² overlay + g11 independence) so Hermes — or any harness — can
shell out or import them:

    completion_scorer  every packet completion   → full scorecard on the result artifact
    circuit_breaker    pre-integration           → block if any L3 physics gate fails or RIG-L < tier min
    adversarial_review tier ≥ published           → INDEPENDENT reviewer (never self-review) + score
    cron               weekly                     → recalibration descriptor (honest; no fake mutation)
    kanban_event       skill-promotion candidate  → promote only if RIG-L ≥ 5

Shell entry: `python3 -m app_studio.deviate.hooks <hook> <payload.json>` prints the hook's JSON.
"""
from __future__ import annotations

import json
import sys
from typing import Any, Optional

from ..orchestrator import run_des
from ..core.math import THRESHOLDS
from ..amplifiers import apply_des2

# RIG-L tier minima for the circuit breaker (Master Card §2.6 minSigma, used as the RIG-L floor).
TIER_RIG_L_MIN = {t: float(meta["minSigma"]) for t, meta in THRESHOLDS.items()}
KANBAN_PROMOTE_FLOOR = 5.0


def completion_scorer(features_by_engine: Optional[dict[str, dict[str, float]]] = None, *,
                      text: Optional[str] = None, mission_id: Optional[str] = None,
                      tier: str = "client", mode: str = "doctrine",
                      amplifier_evidence: Optional[dict[str, Any]] = None) -> dict[str, Any]:
    """Run the full pass on a completed packet's artifact; attach the §6.1 scorecard (+DES² overlay).

    Accepts EITHER a `features_by_engine` map OR raw `text` (scored deterministically via
    `score_text`). With text, the extracted features ride along as an audit trail."""
    if text is not None:
        from ..score_text import score_text
        res = score_text(text, mission_id=mission_id, tier=tier, mode=mode)
    else:
        res = run_des(features_by_engine or {}, mission_id=mission_id, tier=tier, mode=mode).to_dict()
    if amplifier_evidence is not None:
        res = apply_des2(res, amplifier_evidence, tier=tier)
    res["hook"] = "completion_scorer"
    return res


def circuit_breaker(features_by_engine: dict[str, dict[str, float]], *, mission_id: Optional[str] = None,
                    tier: str = "client", mode: str = "doctrine") -> dict[str, Any]:
    """Pre-integration breaker. Block if a physics gate short-circuits OR composite RIG-L is below the
    tier minimum. Returns {block, reason, rigL, weakestGate}."""
    res = run_des(features_by_engine, mission_id=mission_id, tier=tier, mode=mode)
    floor = TIER_RIG_L_MIN.get(tier, 3.0)
    block = bool(res.short_circuited) or (res.rig_l < floor)
    if res.short_circuited:
        reason = f"L3 physics short-circuit at {res.weakest_gate}"
    elif res.rig_l < floor:
        reason = f"RIG-L {res.rig_l:.2f} < tier {tier!r} floor {floor:.1f}"
    else:
        reason = f"clear: RIG-L {res.rig_l:.2f} ≥ {floor:.1f}, no physics block"
    return {"hook": "circuit_breaker", "block": block, "reason": reason,
            "rigL": res.rig_l, "weakestGate": res.weakest_gate, "tier": tier}


def adversarial_review(features_by_engine: dict[str, dict[str, float]], *, generator: str, verifier: str,
                       reviewer: Optional[str] = None, tier: str = "published",
                       mode: str = "doctrine") -> dict[str, Any]:
    """For tier ≥ published: the reviewer MUST be independent (never self-review). Combine the g11
    independence gate with a DES pass; block if not independent OR the artifact fails."""
    from ...gates.g11_self_verify import Provenance, check_self_verify
    indep = check_self_verify(Provenance(generator=generator, verifier=verifier,
                                         reviewer=reviewer, tier=tier))
    res = run_des(features_by_engine, tier=tier, mode=mode)
    # The reviewer's job is INDEPENDENCE + that the artifact survives the engines (physics not
    # short-circuited, RIG-L above the tier floor). The Patent Examiner / Doctrine Council verdict
    # is a SEPARATE downstream gate (the detonation gate at seal) — not the reviewer's to grant.
    floor = TIER_RIG_L_MIN.get(tier, 3.0)
    artifact_ok = (not res.short_circuited) and (res.rig_l >= floor)
    block = (not indep.ok) or (not artifact_ok)
    if not indep.ok:
        reason = indep.detail
    elif res.short_circuited:
        reason = f"L3 physics short-circuit at {res.weakest_gate}"
    elif res.rig_l < floor:
        reason = f"RIG-L {res.rig_l:.2f} < tier {tier!r} floor {floor:.1f}"
    else:
        reason = "independent review clear (patent/council gate is downstream)"
    return {"hook": "adversarial_review", "block": block, "independent": indep.ok,
            "reason": reason, "rigL": res.rig_l, "tier": tier}


def cron(*, recalibrate: bool = True) -> dict[str, Any]:
    """Weekly recalibration. REAL now: rebuilds the DES generic-baseline corpus from the current
    exemplar set and re-freezes it (deterministic — changes only when the exemplars change). Reports
    whether the corpus actually moved (hash before/after). The energy frozen baseline + Brier-weight
    recal still need real mission/outcome history and are reported honestly as pending, never faked."""
    import hashlib
    import json as _json
    from pathlib import Path as _Path

    from ..baseline_corpus import CORPUS_PATH, build_corpus, freeze_corpus

    def _hash(obj) -> str:
        return hashlib.sha256(_json.dumps(obj, sort_keys=True).encode("utf-8")).hexdigest()[:16]

    p = _Path(CORPUS_PATH)
    before = _hash(_json.loads(p.read_text()).get("engines", {})) if p.exists() else None
    out: dict[str, Any] = {"hook": "cron"}
    if recalibrate:
        after_corpus = build_corpus()
        after = _hash(after_corpus)
        if after != before:
            freeze_corpus()
        out["desCorpusRecal"] = {"status": "recalibrated", "changed": after != before,
                                 "before": before, "after": after, "engines": len(after_corpus)}
    out["pending"] = [
        "energy frozen baseline (freeze_baseline over real mission counts — needs mission history)",
        "engine weights via Brier deltas (needs realized-vs-predicted σ traces — see outcome observer)",
    ]
    out["note"] = "DES corpus recal is REAL + deterministic; the two pending items need real history (never faked)"
    return out


def kanban_event(features_by_engine: dict[str, dict[str, float]], *, mission_id: Optional[str] = None,
                 mode: str = "doctrine") -> dict[str, Any]:
    """Skill-promotion candidate: run the 40-engine doctrine pass; promote only if RIG-L ≥ 5."""
    res = run_des(features_by_engine, mission_id=mission_id, tier="doctrine", mode=mode)
    promote = (not res.short_circuited) and (res.rig_l >= KANBAN_PROMOTE_FLOOR)
    return {"hook": "kanban_event", "promote": promote, "rigL": res.rig_l,
            "floor": KANBAN_PROMOTE_FLOOR,
            "reason": (f"RIG-L {res.rig_l:.2f} ≥ {KANBAN_PROMOTE_FLOOR}" if promote
                       else f"RIG-L {res.rig_l:.2f} < {KANBAN_PROMOTE_FLOOR} or physics block")}


_HOOKS = {
    "completion_scorer": completion_scorer, "circuit_breaker": circuit_breaker,
    "adversarial_review": adversarial_review, "cron": cron, "kanban_event": kanban_event,
}


def _main(argv: list[str]) -> int:
    if not argv or argv[0] not in _HOOKS:
        print(f"usage: python3 -m app_studio.deviate.hooks <{'|'.join(_HOOKS)}> [payload.json]",
              file=sys.stderr)
        return 2
    name = argv[0]
    payload = json.loads(open(argv[1], encoding="utf-8").read()) if len(argv) > 1 else {}
    if name == "cron":
        out = cron()
    else:
        features = payload.pop("features", payload.pop("featuresByEngine", {}))
        out = _HOOKS[name](features, **payload)  # remaining payload keys are kwargs
    print(json.dumps(out, indent=2))
    return 0


__all__ = [
    "TIER_RIG_L_MIN", "KANBAN_PROMOTE_FLOOR",
    "completion_scorer", "circuit_breaker", "adversarial_review", "cron", "kanban_event",
]

if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
