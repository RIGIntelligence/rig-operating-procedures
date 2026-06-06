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
# Deferred-gap closure gates. All content-bound + exit-code-bound; SKIP is a DISTINCT
# status, never a PASS (MF-5). g_authz/g_backup run fully offline (static, AST/text); g_load
# honest-skips K6_UNAVAILABLE when k6 is absent (boots + runs k6 when present); g_mutation
# runs the in-process mutation engine and honest-skips MUTMUT_UNAVAILABLE when an artifact
# ships no AI-authored test slots.
from . import g_authz, g_backup, g_load, g_mutation
# G09 frontend-build: executed gate (real tsc --noEmit + vite build) — honest
# TSC_UNAVAILABLE skip when node_modules/npx absent, like g_load's K6_UNAVAILABLE.
from . import g09_frontend_build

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

# Deferred-gap closure gates, in fixed packet order AFTER the structure/reproducibility
# gates: structure → authz → durability → load → mutation. These are kept on a SEPARATE
# "extended" path (run_extended_gates / run_full_gates) rather than spliced into the
# baseline _STATIC_GATES, so the pre-existing DoD contract is byte-for-byte unchanged for
# every caller that runs the baseline set. They still flow through the SAME compute_dod
# AND with the SAME honesty law: a blocking gate that honest-skips (K6_UNAVAILABLE) makes
# the EXTENDED DoD not-done — exactly the asymmetry the doctrine requires.
_EXTENDED_GATES = [
    g_authz,       # G14 — OWASP authz/IDOR (static, blocking)
    g_backup,      # G13 — DB backup/RPO-RTO presence (static, blocking)
    g_load,        # G06 — executed k6 load (honest K6_UNAVAILABLE skip when absent, blocking)
    g09_frontend_build,  # G09 — executed tsc --noEmit + vite build (honest TSC_UNAVAILABLE skip, blocking)
    g_mutation,    # G17 — mutation testing on generated tests (non-blocking)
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


def run_extended_gates(ctx: GateContext) -> list[GateResult]:
    """Run ONLY the deferred-gap closure gates (G14 authz, G13 backup, G06 load, G17
    mutation), in fixed order. Content-bound; SKIP is a DISTINCT status, never a PASS.

    Offline by construction except G06.load (which boots + runs k6 only when k6 is
    present; otherwise it honest-skips K6_UNAVAILABLE). G17.mutation runs the in-process
    mutation engine and honest-skips MUTMUT_UNAVAILABLE when the artifact ships no
    AI-authored test slots. Neither honest skip is ever counted as a pass.
    """
    return [mod.run(ctx) for mod in _EXTENDED_GATES]


def run_full_gates(ctx: GateContext, include_boot: bool = False) -> list[GateResult]:
    """The complete gate set: the baseline static gates + (optionally) the ephemeral-boot
    gate + the deferred-gap closure gates, in fixed packet order. This is the full DoD
    surface; ``compute_dod`` over it honors SKIP != PASS for every blocking gate."""
    base = run_all_gates(ctx, include_boot=include_boot) if include_boot \
        else run_static_gates(ctx)
    return base + run_extended_gates(ctx)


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
    extended: bool = False,
) -> dict:
    """Run gates, compute the DoD, write the ProofPacket; return the packet dict.

    ``extended=False`` (default) runs the BASELINE static (+boot) gate set — the
    pre-existing DoD contract, unchanged for every current caller. ``extended=True`` also
    appends the deferred-gap closure gates (G14 authz, G13 backup, G06 load, G17 mutation)
    so the FULL DoD surface flows into the emitted ProofPacket; the SAME compute_dod AND
    applies, with the SAME honesty law (a blocking honest-skip ⇒ not-done).
    """
    gates = run_all_gates(ctx, include_boot=include_boot)
    if extended:
        gates = gates + run_extended_gates(ctx)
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
    p.add_argument("--extended", action="store_true",
                   help="also run the deferred-gap gates (G14 authz, G13 backup, G06 load, G17 mutation)")
    a = p.parse_args(argv)

    ctx = GateContext(
        target_dir=Path(a.artifact),
        archetype=a.archetype,
        owner=a.owner,
        spec_text=a.spec_text,
        spec_hash=a.spec_hash,
        run_id=a.run_id,
    )
    packet = run_and_emit(ctx, include_boot=not a.no_boot, extended=a.extended)
    import json
    print(json.dumps(packet, indent=2, sort_keys=True))
    # exit 0 iff dod.done == true (the hard AND, as an exit code, 04 §14).
    return 0 if packet["dod"]["done"] else 1


if __name__ == "__main__":
    sys.exit(main())
