"""corpus/telemetry.py — promotion-rate telemetry over the rag_patterns lifecycle.

Volume (raw counts) is telemetry; promotion_rate is the HEADLINE metric. This
module computes both from a `GROUP BY status` over rag_patterns. It takes an
injected connection so it is hermetically testable (no global get_conn).

promotion_rate = promoted / (every row that has been scored), where "scored" =
the union of the lifecycle states a candidate can land in after intake:
    staged + candidate + promoted + rejected + deprecated.
"""
from __future__ import annotations

from typing import Any

# The lifecycle states that count toward "scored" for the rate denominator.
_SCORED_STATES = ("staged", "candidate", "promoted", "rejected", "deprecated")


def status_breakdown(conn) -> dict[str, int]:
    """Return {status: count} from a GROUP BY status over rag_patterns.

    Returns {} when the query is unavailable (no crash — degrade-safe).
    """
    if conn is None:
        return {}
    try:
        cur = conn.cursor()
        cur.execute("SELECT status, COUNT(*) FROM rag_patterns GROUP BY status")
        rows = cur.fetchall()
    except Exception:
        return {}
    out: dict[str, int] = {}
    for r in rows or []:
        status = r[0]
        count = int(r[1]) if len(r) > 1 and r[1] is not None else 0
        if status:
            out[str(status)] = count
    return out


def promotion_rate(breakdown: dict[str, int]) -> float:
    """promoted / total scored. 0.0 when nothing has been scored (no divide-by-zero)."""
    total = sum(breakdown.get(s, 0) for s in _SCORED_STATES)
    if total <= 0:
        return 0.0
    return breakdown.get("promoted", 0) / total


def telemetry(conn) -> dict[str, Any]:
    """Full corpus promotion telemetry: by_status counts + the headline rate."""
    breakdown = status_breakdown(conn)
    return {
        "by_status": breakdown,
        "total_scored": sum(breakdown.get(s, 0) for s in _SCORED_STATES),
        "promotion_rate": round(promotion_rate(breakdown), 6),
    }


__all__ = ["status_breakdown", "promotion_rate", "telemetry"]
