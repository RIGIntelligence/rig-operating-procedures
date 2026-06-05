"""runner.py — the DoD gate runner (P3 proof backbone orchestrator).

Runs the content-bound gates against a generated artifact, computes the hard-AND DoD
(via proof.compute_dod), and emits the ProofPacket to target_dir/.rig/proofpacket.json.

Two run modes:
  - run_static_gates(ctx)  → the offline content-bound gates only (G01,G02,G03,G05,
    G06,G07). Used on the generation path: no Docker, no network, deterministic.
  - run_all_gates(ctx, include_boot=True) → adds the G04 ephemeral-boot gate (Docker).
    The boot gate is invoked EXPLICITLY (verification step), never on the offline path.

HARD LAWS:
  - The DoD is a hard AND over BLOCKING gates (proof.compute_dod). SKIP/DOCKER_UNAVAILABLE
    on a blocking gate ⇒ done=false. SKIP is never counted as PASS (MF-5).
  - The deterministic gates are the sole pass-grantors; the runner only RECORDS and
    REDUCES — it never upgrades a verdict (MF-6).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from ..determinism import artifact_tree_sha256
from ..proof import GateResult, generate_proof, store_proof
from ._context import GateContext

# Static, offline, content-bound gates (deterministic; run on/after generation).
from . import (
    g01_typecheck,
    g02_lint,
    g03_no_secrets,
    g05_determinism,
    g06_exact_pins,
    g07_schema_valid,
    g08_migration_shape,
)
from . import g04_ephemeral_boot

# Fixed gate order in the ProofPacket (04 §5 "in fixed order"). G08.migration-shape
# sits with the structure/reproducibility checks: it proves the expand-only
# (expand→backfill→contract) safe-migration discipline (04 §2 G03 / ISC-3) — a shape
# property a byte-hash alone cannot catch.
_STATIC_GATES = [
    g01_typecheck,
    g02_lint,
    g03_no_secrets,
    g05_determinism,
    g06_exact_pins,
    g07_schema_valid,
    g08_migration_shape,
]


def run_static_gates(ctx: GateContext) -> list[GateResult]:
    """Run the offline content-bound gates in fixed order. No Docker, no network."""
    return [mod.run(ctx) for mod in _STATIC_GATES]


def run_all_gates(ctx: GateContext, include_boot: bool = True) -> list[GateResult]:
    """Run the static gates plus (optionally) the ephemeral-boot gate.

    Order places G04 after G03 to mirror the spec's G01..G07 numbering in the packet.
    """
    results: list[GateResult] = [
        g01_typecheck.run(ctx),
        g02_lint.run(ctx),
        g03_no_secrets.run(ctx),
    ]
    if include_boot:
        results.append(g04_ephemeral_boot.run(ctx))
    results.extend([
        g05_determinism.run(ctx),
        g06_exact_pins.run(ctx),
        g07_schema_valid.run(ctx),
        g08_migration_shape.run(ctx),
    ])
    return results


def _tier1_block(ctx: GateContext, gates: list[GateResult]) -> dict:
    """Build the reproducibility.tier1_byte block from the determinism gate result.

    The tier-1 match is the G05 determinism verdict: it already rebuilt the same spec
    and compared the byte hash. We surface it as the tier-1 block so the DoD AND can
    require it (04 §5.1) without a second rebuild.
    """
    artifact = artifact_tree_sha256(ctx.target_dir)
    det = next((g for g in gates if g.gate_id == "G05.determinism"), None)
    match = bool(det and det.passed)
    return {
        "expected_sha256": artifact,
        "replay_sha256": artifact if match else "",
        "match": match,
        "covered_globs": ["src/**", "server/app/**", "server/openapi.json"],
    }


def run_and_emit(
    ctx: GateContext,
    include_boot: bool = True,
    runtime_ai: bool = False,
) -> dict:
    """Run gates, compute the DoD, write the ProofPacket; return the packet dict."""
    gates = run_all_gates(ctx, include_boot=include_boot)
    tier1 = _tier1_block(ctx, gates)
    packet = generate_proof(
        target_dir=ctx.target_dir,
        archetype=ctx.archetype,
        owner=ctx.owner,
        gates=gates,
        run_id=ctx.run_id,
        spec_hash=ctx.spec_hash,
        runtime_ai=runtime_ai,
        tier1_byte=tier1,
    )
    store_proof(packet, ctx.target_dir)
    return packet


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="RIG App Studio — DoD gate runner")
    p.add_argument("--artifact", required=True, help="generated app target_dir")
    p.add_argument("--archetype", default="A1_BACKEND")
    p.add_argument("--owner", default="RIG-internal")
    p.add_argument("--spec-text", default="", help="spec text (enables the determinism replay gate)")
    p.add_argument("--spec-hash", default="")
    p.add_argument("--run-id", default="")
    p.add_argument("--no-boot", action="store_true", help="skip the Docker ephemeral-boot gate")
    a = p.parse_args(argv)

    ctx = GateContext(
        target_dir=Path(a.artifact),
        archetype=a.archetype,
        owner=a.owner,
        spec_text=a.spec_text,
        spec_hash=a.spec_hash,
        run_id=a.run_id,
    )
    packet = run_and_emit(ctx, include_boot=not a.no_boot)
    import json
    print(json.dumps(packet, indent=2, sort_keys=True))
    # exit 0 iff dod.done == true (the hard AND, as an exit code, 04 §14).
    return 0 if packet["dod"]["done"] else 1


if __name__ == "__main__":
    sys.exit(main())
