"""lattice.py — RIG OP v2 memory lattice L2 (episodic) + improvement-contract persistence, LIVE.

L2 episodic captures runs/decisions/failures/repairs — ProofPacket-gated on write (no episode without
a ProofPacket reference). improvement_log persists the metric pack week over week, sealing the +5x
contract into the live DB so the dashboard reflects real movement, not a claim.

Doctrine: docs/process/RIG-OP-STANDARD-v2.md (Component 6). Ties to evolution.seal_improvement.
"""
from __future__ import annotations

import json
from .evolution import seal_improvement, ImprovementProofPacket, flag_for_redesign

EPISODE_KINDS = ("run", "decision", "failure", "repair")


class GateError(ValueError):
    """An L2 write was attempted without a ProofPacket — the write-gate refuses it."""


def write_episode(conn, *, procedure: str, kind: str, scope: str, summary: str,
                  proofpacket: str, payload: dict | None = None) -> str:
    """Write an L2 episodic row. Gate: a ProofPacket reference is REQUIRED (no silent L2 write)."""
    if kind not in EPISODE_KINDS:
        raise ValueError(f"kind must be one of {EPISODE_KINDS}")
    if not proofpacket:
        raise GateError("L2 episodic write requires a ProofPacket reference (write-gate)")
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO rig_ops.episodes (procedure, kind, scope, summary, proofpacket, payload) "
        "VALUES (%s,%s,%s,%s,%s,%s) RETURNING id",
        (procedure, kind, scope, summary, proofpacket, json.dumps(payload or {})),
    )
    eid = cur.fetchone()[0]
    conn.commit()
    cur.close()
    return str(eid)


def record_improvement(conn, *, procedure: str, primary_metric: str, before: float,
                       after: float, target_factor: float = 5.0) -> ImprovementProofPacket:
    """Seal a weekly ImprovementProofPacket and persist it to improvement_log (live)."""
    packet = seal_improvement(primary_metric, before, after, target_factor)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO rig_ops.improvement_log "
        "(procedure, primary_metric, before_val, after_val, factor, target_factor, met) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s)",
        (procedure, primary_metric, before, after, packet.factor, target_factor, packet.met),
    )
    conn.commit()
    cur.close()
    return packet


def improvement_history(conn, procedure: str, weeks: int = 8) -> list[ImprovementProofPacket]:
    cur = conn.cursor()
    cur.execute(
        "SELECT primary_metric, before_val, after_val, factor, target_factor, met "
        "FROM rig_ops.improvement_log WHERE procedure = %s ORDER BY week DESC LIMIT %s",
        (procedure, weeks),
    )
    rows = cur.fetchall()
    cur.close()
    # return oldest->newest so flag_for_redesign reads the most recent at the tail
    return [ImprovementProofPacket(m, float(b), float(a), float(f), float(t), bool(met))
            for m, b, a, f, t, met in reversed(rows)]


def redesign_flagged(conn, procedure: str, consecutive: int = 2) -> bool:
    """A procedure that misses its target for `consecutive` weeks is flagged for redesign."""
    return flag_for_redesign(improvement_history(conn, procedure), consecutive)


def health(conn) -> dict:
    cur = conn.cursor()
    cur.execute("SELECT to_regclass('rig_ops.episodes'), to_regclass('rig_ops.improvement_log')")
    ep, il = cur.fetchone()
    counts = {}
    ready = bool(ep and il)
    if ready:
        cur.execute("SELECT count(*) FROM rig_ops.episodes"); counts["episodes"] = cur.fetchone()[0]
        cur.execute("SELECT count(*) FROM rig_ops.improvement_log"); counts["improvement_log"] = cur.fetchone()[0]
    cur.close()
    return {"live": ready, "schema_ready": ready, "counts": counts}
