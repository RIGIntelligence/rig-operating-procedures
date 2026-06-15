"""observability.py — RIG OP v2 Component 6 self-learning: telemetry capture + the weekly
+5x improvement cron, LIVE.

Every procedure run writes a trajectory row (record_run). The weekly job (run_weekly) aggregates the
metric pack per procedure over two consecutive weeks, computes the improvement factor on the procedure's
PRIMARY metric, seals an ImprovementProofPacket into rig_ops.improvement_log, and flags any procedure
that missed its +5x target for 2 consecutive weeks for redesign.

This closes the self-learning loop: runs -> telemetry -> weekly metric pack -> ImprovementProofPacket.
The OTel/Langfuse exporter and the OS-level scheduler are the only remaining seams (record_run is the
capture point; run_weekly is the cron body — point any scheduler at it).
"""
from __future__ import annotations

import datetime as _dt
from dataclasses import dataclass
from typing import Optional

from .evolution import METRIC_PACK, seal_improvement, ImprovementProofPacket
from . import lattice as L

# Lower-is-better metrics: improvement = before/after (a drop is good). Others: after/before.
_LOWER_BETTER = {"tokens_per_solve", "p50_latency", "escalation_rate", "deviation_sigma"}


def record_run(conn, *, procedure: str, solved: bool, tokens: int = 0, latency_ms: int = 0,
               eval_passed: Optional[bool] = None, deviation_sigma: Optional[float] = None,
               escalated: bool = False, week: Optional[str] = None) -> str:
    """Capture one run's trajectory (the observability span). `week` defaults to the DB's current_date."""
    cur = conn.cursor()
    if week:
        cur.execute(
            "INSERT INTO rig_ops.run_telemetry (procedure, solved, tokens, latency_ms, eval_passed, "
            "deviation_sigma, escalated, week) VALUES (%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id",
            (procedure, solved, tokens, latency_ms, eval_passed, deviation_sigma, escalated, week))
    else:
        cur.execute(
            "INSERT INTO rig_ops.run_telemetry (procedure, solved, tokens, latency_ms, eval_passed, "
            "deviation_sigma, escalated) VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING id",
            (procedure, solved, tokens, latency_ms, eval_passed, deviation_sigma, escalated))
    rid = cur.fetchone()[0]
    conn.commit(); cur.close()
    return str(rid)


def metric_pack(conn, procedure: str, week: str) -> dict:
    """Aggregate the metric pack for a procedure within a given week (ISO date string)."""
    cur = conn.cursor()
    cur.execute(
        "SELECT count(*), "
        "  avg(CASE WHEN solved THEN 1.0 ELSE 0.0 END), "
        "  avg(tokens), avg(latency_ms), "
        "  avg(CASE WHEN eval_passed THEN 1.0 WHEN eval_passed IS FALSE THEN 0.0 END), "
        "  avg(deviation_sigma), "
        "  avg(CASE WHEN escalated THEN 1.0 ELSE 0.0 END) "
        "FROM rig_ops.run_telemetry WHERE procedure = %s AND week = %s",
        (procedure, week))
    n, solve, toks, lat, evalp, sig, esc = cur.fetchone()
    cur.close()
    return {
        "runs": n or 0,
        "solve_rate": float(solve) if solve is not None else 0.0,
        "tokens_per_solve": float(toks) if toks is not None else 0.0,
        "p50_latency": float(lat) if lat is not None else 0.0,
        "eval_pass_rate": float(evalp) if evalp is not None else 0.0,
        "deviation_sigma": float(sig) if sig is not None else 0.0,
        "escalation_rate": float(esc) if esc is not None else 0.0,
    }


def _factor(metric: str, before: float, after: float) -> tuple[float, float]:
    """Return (before_oriented, after_oriented) so higher=better for seal_improvement, inverting
    lower-is-better metrics."""
    if metric in _LOWER_BETTER:
        # improvement = before/after; express as (after_inv, before_inv) so after/before = before/after
        return (after, before)
    return (before, after)


@dataclass(frozen=True)
class WeeklyResult:
    procedure: str
    primary_metric: str
    packet: ImprovementProofPacket
    flagged_for_redesign: bool


def run_weekly(conn, procedure: str, primary_metric: str, this_week: str, last_week: str,
               target_factor: float = 5.0) -> WeeklyResult:
    """The weekly cron body for one procedure: compute the primary-metric improvement from real
    telemetry across two weeks, seal an ImprovementProofPacket, and flag 2-week misses for redesign."""
    if primary_metric not in METRIC_PACK:
        raise ValueError(f"primary_metric must be one of {METRIC_PACK}")
    prev = metric_pack(conn, procedure, last_week)[primary_metric]
    cur = metric_pack(conn, procedure, this_week)[primary_metric]
    before_o, after_o = _factor(primary_metric, prev, cur)
    packet = L.record_improvement(conn, procedure=procedure, primary_metric=primary_metric,
                                  before=before_o, after=after_o, target_factor=target_factor)
    flagged = L.redesign_flagged(conn, procedure)
    return WeeklyResult(procedure, primary_metric, packet, flagged)


def run_weekly_all(conn, this_week: str, last_week: str) -> list[WeeklyResult]:
    """Run the weekly cron across every procedure that has a v2 spec (uses its declared primary metric)."""
    import json
    from . import registry
    results = []
    spec_dir = registry.REPO / ".rig" / "spec"
    for p in registry.PROCEDURES:
        f = spec_dir / f"{p.name}.json"
        if not f.exists():
            continue
        spec = json.loads(f.read_text())
        metric = spec.get("evolution_loop", {}).get("improvement_contract", {}).get("primary_metric", "solve_rate")
        if metric not in METRIC_PACK:
            metric = "solve_rate"
        # only seal for procedures that actually had runs this week
        if metric_pack(conn, p.name, this_week)["runs"] == 0:
            continue
        results.append(run_weekly(conn, p.name, metric, this_week, last_week))
    return results


def health(conn) -> dict:
    cur = conn.cursor()
    cur.execute("SELECT to_regclass('rig_ops.run_telemetry')")
    ready = cur.fetchone()[0] is not None
    n = 0
    if ready:
        cur.execute("SELECT count(*) FROM rig_ops.run_telemetry")
        n = cur.fetchone()[0]
    cur.close()
    return {"live": ready, "schema_ready": ready, "counts": {"run_telemetry": n}}
