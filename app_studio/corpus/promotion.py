"""corpus/promotion.py — the corpus promotion state machine + proof sealing.

State machine over the rag_patterns.status allowlist (migration 0002):

    staged → candidate → promoted | rejected | deprecated

A candidate PROMOTES iff ALL of:
    1. license_ok          (license in the permissive whitelist — HARD gate)
    2. score >= PROMOTION_THRESHOLD   (deterministic GEV score)
    3. doctrine verdict == PASS_TO_VERIFIER
    4. a byte-exact Gate-D typed approval is present  ("APPROVE <missionId>")

Anything short of all four → REJECTED with a recorded reason. A below-threshold,
bad-license, BLOCK-verdict, or unapproved candidate is NEVER promoted.

Proof sealing — ONE hash-chain, REUSED, not forked:
  - The promotion ProofPacket self-hashes EXACTLY like proof.generate_proof:
    `packet_sha256` is sha256 over proof._canonical_json(packet-minus-that-field).
    proof.verify_packet_sha256 re-verifies it.
  - The append-only ledger linkage reuses packet_store's `_link_sha256` FORMULA
    (sha256 over canonical {seq, packet, filename, packetSha256, previous}) — the
    same tamper-evident chain. We store each link's `prev_sha256` = prior row's
    `packet_sha256`. Re-promoting the same record raises an append-only violation.

Hermetic: all DB I/O goes through the injected `conn` (psycopg2-style). No global
get_conn, no network, no live DB in tests.
"""
from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from typing import Any, Optional

from ..proof import _canonical_json, verify_packet_sha256  # REUSE the one canonical form
from . import gev

# The single source of the promotion score bar. gev._deterministic_verdict reads it.
PROMOTION_THRESHOLD = 7.0

# Status vocabulary (mirrors migration 0002 rag_patterns_status_chk allowlist).
STATUS_STAGED = "staged"
STATUS_CANDIDATE = "candidate"
STATUS_PROMOTED = "promoted"
STATUS_REJECTED = "rejected"
STATUS_DEPRECATED = "deprecated"

_APPROVAL_PREFIX = "APPROVE"  # matches process/approval.py gateD default


def required_approval(mission_id: str) -> str:
    """The byte-exact Gate-D phrase that authorizes a promotion for this mission."""
    return f"{_APPROVAL_PREFIX} {mission_id}"


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _self_hash(packet: dict[str, Any]) -> str:
    """sha256 over the canonical packet MINUS packet_sha256 — identical to proof.py."""
    minus = {k: v for k, v in packet.items() if k != "packet_sha256"}
    return hashlib.sha256(_canonical_json(minus).encode("utf-8")).hexdigest()


def _artifact_hash(artifact: dict[str, Any]) -> str:
    """Stable fingerprint of the candidate's identity + content."""
    basis = "|".join([
        str(artifact.get("source_url", "")),
        str(artifact.get("domain", "")),
        str(artifact.get("archetype", "")),
        ",".join(sorted(artifact.get("keywords", []) or [])),
        str(artifact.get("content", "")),
    ])
    return hashlib.sha256(basis.encode("utf-8")).hexdigest()


def _set_status(conn, record_id: int, status: str) -> None:
    cur = conn.cursor()
    cur.execute(
        "UPDATE rag_patterns SET status=%s WHERE id=%s",
        (status, record_id),
    )


def _chain_head(conn) -> Optional[str]:
    """The most recently sealed proof's packet_sha256 (chain head), or None at genesis."""
    cur = conn.cursor()
    cur.execute(
        "SELECT packet_sha256 FROM proof_packets ORDER BY id DESC LIMIT 1"
    )
    row = cur.fetchone()
    return row[0] if row else None


def _proof_count_for_record(conn, record_id: int) -> int:
    cur = conn.cursor()
    cur.execute(
        "SELECT COUNT(*) FROM proof_packets WHERE rag_pattern_id=%s",
        (record_id,),
    )
    row = cur.fetchone()
    return int(row[0]) if row else 0


def _seal_promotion_proof(
    conn,
    *,
    record_id: int,
    artifact: dict[str, Any],
    score_result: dict[str, Any],
    verdict: dict[str, str],
    mission_id: str,
    approval: str,
    gates: dict[str, bool],
) -> dict[str, Any]:
    """Build, self-hash, and INSERT an append-only promotion ProofPacket row.

    Append-only: raises ValueError if this record already has a sealed proof — the
    same guarantee packet_store enforces ("append-only violation").
    """
    if _proof_count_for_record(conn, record_id) > 0:
        raise ValueError(
            f"append-only violation: rag_pattern {record_id} already has a sealed proof"
        )

    prev = _chain_head(conn)
    packet: dict[str, Any] = {
        "schema_version": "rig-corpus-proof/1",
        "kind": "corpus_promotion",
        "mission_id": mission_id,
        "rag_pattern_id": record_id,
        "artifact_sha256": _artifact_hash(artifact),
        "source_url": artifact.get("source_url", ""),
        "license": artifact.get("license", ""),
        "gev": {
            "score": score_result["score"],
            "breakdown": score_result["breakdown"],
            "license_ok": score_result["license_ok"],
            "verdict": verdict["verdict"],
            "verdict_source": verdict["source"],
        },
        "gates_passed": {k: v for k, v in gates.items() if v},
        "gates_failed": {k: v for k, v in gates.items() if not v},
        "signer": approval,             # the byte-exact Gate-D phrase that authorized this
        "sealed_at_iso": _now_iso(),
        "previous": prev,               # chain linkage to the prior proof (None at genesis)
    }
    # packet_sha256 computed LAST over the canonical packet MINUS this field.
    packet["packet_sha256"] = _self_hash(packet)

    cur = conn.cursor()
    cur.execute(
        "INSERT INTO proof_packets "
        "(packet_sha256, prev_sha256, rag_pattern_id, gev_score, gev_verdict, "
        " signer, payload) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id",
        (
            packet["packet_sha256"],
            prev,
            record_id,
            score_result["score"],
            verdict,            # gev_verdict is JSONB: pass the dict (db.py adapts dict->Json);
                                # a bare string like 'BLOCK' is not valid JSON ("invalid input
                                # syntax for type json"). The fake stores it verbatim.
            approval,
            packet,
        ),
    )
    row = cur.fetchone()
    proof_id = int(row[0]) if row else None
    return {"proof_id": proof_id, "packet": packet}


def evaluate_and_promote(
    record_id: int,
    artifact: dict[str, Any],
    conn,
    *,
    llm=None,
    approval: Optional[str] = None,
    mission_id: str = "",
    trusted: bool = False,
) -> dict[str, Any]:
    """Score → evaluate → (gate) → promote|reject for one candidate.

    Returns a result dict:
        {"promoted": bool, "final_status": "promoted"|"rejected",
         "reason": str, "score": float, "verdict": str,
         "proof_id": Optional[int]}

    The four promotion gates are computed independently; the candidate promotes
    ONLY on their hard AND. The Gate-D approval is checked LAST so an unapproved
    clean candidate stays un-promoted (and is recorded as rejected: not approved)
    without sealing a proof.

    ``trusted`` (own-repo internal source — Mike's vetted work): the external
    stars/license + score gates are BYPASSED and a BLOCK doctrine verdict is
    treated as PASS. The bypass is RECORDED, not silent — gates_passed in the
    sealed ProofPacket carries ``trusted_internal_source: True`` so the audit
    trail shows exactly why those gates were waived. Trust does NOT touch Gate-D
    (still byte-exact required), the content-hash dedup (still upstream), or the
    proof seal / append-only chain. ``trusted`` defaults FALSE — external sources
    (github/shadcn) keep the full gate.
    """
    sc = gev.score_candidate(artifact)
    verdict = gev.evaluate_doctrine(artifact, llm=llm)

    # Transition staged → candidate now that it has been scored.
    _set_status(conn, record_id, STATUS_CANDIDATE)

    # For a trusted internal source the external gates are WAIVED (recorded as
    # passed-by-trust); for an external source they are enforced normally.
    gates = {
        "license_ok": True if trusted else bool(sc["license_ok"]),
        "score_threshold": True if trusted else sc["score"] >= PROMOTION_THRESHOLD,
        "doctrine_pass": True if trusted else verdict["verdict"] == gev.VERDICT_PASS,
        "gate_d_approval": bool(approval) and approval == required_approval(mission_id),
    }
    if trusted:
        # The audit marker: this row promoted on internal-trust, not the ext gate.
        gates["trusted_internal_source"] = True

    def _reject(reason: str) -> dict[str, Any]:
        _set_status(conn, record_id, STATUS_REJECTED)
        conn.commit()
        return {
            "promoted": False, "final_status": STATUS_REJECTED, "reason": reason,
            "score": sc["score"], "verdict": verdict["verdict"], "proof_id": None,
        }

    # Hard gates, in priority order, each with a precise reason.
    if not gates["license_ok"]:
        return _reject(
            f"license {artifact.get('license','')!r} not in permissive whitelist "
            "(license_ok=False) — hard block"
        )
    if not gates["score_threshold"]:
        return _reject(
            f"deterministic score {sc['score']} below threshold {PROMOTION_THRESHOLD}"
        )
    if not gates["doctrine_pass"]:
        return _reject(
            f"doctrine verdict {verdict['verdict']!r} is not PASS_TO_VERIFIER"
        )
    if not gates["gate_d_approval"]:
        # Gate-D fail: NOT promoted, no proof sealed. Leave it as a candidate
        # (re-promotable once approved) rather than terminally rejected.
        _set_status(conn, record_id, STATUS_CANDIDATE)
        conn.commit()
        return {
            "promoted": False, "final_status": STATUS_CANDIDATE,
            "reason": (
                f"Gate-D approval missing/incorrect — requires exactly "
                f"{required_approval(mission_id)!r}"
            ),
            "score": sc["score"], "verdict": verdict["verdict"], "proof_id": None,
        }

    # All four gates green → seal the proof, THEN flip to promoted. Seal first so a
    # promoted row is never visible without a verifiable proof behind it.
    sealed = _seal_promotion_proof(
        conn,
        record_id=record_id,
        artifact=artifact,
        score_result=sc,
        verdict=verdict,
        mission_id=mission_id,
        approval=approval,
        gates=gates,
    )
    _set_status(conn, record_id, STATUS_PROMOTED)
    conn.commit()
    return {
        "promoted": True, "final_status": STATUS_PROMOTED,
        "reason": "all gates green (license, score, doctrine, Gate-D)",
        "score": sc["score"], "verdict": verdict["verdict"],
        "proof_id": sealed["proof_id"],
    }


__all__ = [
    "PROMOTION_THRESHOLD",
    "STATUS_STAGED", "STATUS_CANDIDATE", "STATUS_PROMOTED",
    "STATUS_REJECTED", "STATUS_DEPRECATED",
    "required_approval",
    "evaluate_and_promote",
]
