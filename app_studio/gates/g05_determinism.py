"""g05_determinism — Tier-1 byte reproducibility (04 §6 Tier 1, D3 floor).

Content-bound. Rebuilds the SAME spec into a throwaway directory and asserts the
new build's artifact hash equals this artifact's hash — same spec in -> byte-identical
tree out. The empty-tree sentinel is rejected so "nothing built" can never read as
deterministic.

This is a deterministic, offline gate (the rebuild path makes no network call:
run_npm=False). It is a SOLE pass-grantor in the proof sense — its verdict is a
real hash comparison, not an opinion.
"""
from __future__ import annotations

import hashlib
import shutil
import tempfile
from pathlib import Path

from ..determinism import artifact_tree_sha256
from ..proof import GateResult, STATUS_PASS, STATUS_FAIL, STATUS_SKIP, evidence_hash
from ._context import GateContext, _Timer

GATE_ID = "G05.determinism"
GATE_VERSION = "1.0.0"

_EMPTY_TREE_SHA256 = hashlib.sha256().hexdigest()


def _rebuild_hash(ctx: GateContext, out_dir: Path) -> str:
    """Rebuild the SAME spec, in the SAME archetype + owner, offline into out_dir;
    return its artifact hash ('' on failure).

    The replay must reconstruct the *same tier* the original artifact was generated in,
    or the hashes legitimately differ on shape and the gate falsely reports DRIFT. So:
      - the archetype is preserved (an A4_SAAS artifact replays as A4_SAAS — backend +
        frontend client + billing — NOT as a backend-only A1, which would emit a smaller
        tree and never match);
      - the owner flag is preserved (owner=client adds white-label + tenant scoping, so
        a client artifact must replay as client to match, G-OWNER-2);
      - backend mode is forced whenever the original carries a backend (A1, or A4 which
        composes on it).
    This keeps the determinism gate honest for EVERY archetype, not just bare A1.
    """
    from ..studio import AppStudio
    arch = ctx.archetype.upper()
    payload = {
        "spec_text": ctx.spec_text,
        "target_dir": str(out_dir),
        "archetype": ctx.archetype,
        "owner": ctx.owner,
        "run_npm": False,
    }
    # A4/A3 compose on the A1 backend; A1 is a backend; anything that emitted a server/
    # tree must replay with the backend pipeline on so the server subtree is reproduced.
    if arch.startswith("A1") or arch.startswith("A4") or arch.startswith("A3") or ctx.has_backend:
        payload["backend"] = True
    out = AppStudio().run(payload)
    if out.status != "ok" or not out_dir.exists():
        return ""
    return artifact_tree_sha256(out_dir)


def run(ctx: GateContext) -> GateResult:
    bound = ctx.artifact_sha256()
    with _Timer() as t:
        if not ctx.spec_text.strip():
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_SKIP,
                blocking=False, exit_code=0, bound_to=bound, duration_ms=t.ms,
                tool_name="artifact_tree_sha256",
                notes="skip: no spec_text available to replay (cannot prove determinism)",
            )
        tmp = Path(tempfile.mkdtemp())
        try:
            replay = _rebuild_hash(ctx, tmp / "replay")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    if replay in ("", _EMPTY_TREE_SHA256):
        return GateResult(
            gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_FAIL,
            blocking=True, exit_code=1, bound_to=bound, duration_ms=t.ms,
            evidence_sha256=evidence_hash(bound, replay),
            tool_name="artifact_tree_sha256", tool_version="phase0",
            notes="replay built nothing / empty tree — not deterministic",
        )
    match = replay == bound
    return GateResult(
        gate_id=GATE_ID, gate_version=GATE_VERSION,
        status=STATUS_PASS if match else STATUS_FAIL,
        blocking=True, exit_code=0 if match else 1, bound_to=bound, duration_ms=t.ms,
        evidence_sha256=evidence_hash(bound, replay),
        tool_name="artifact_tree_sha256", tool_version="phase0",
        notes=("byte-identical on replay" if match
               else f"DRIFT: built={bound[:12]} replay={replay[:12]}"),
    )


def main(argv: list[str] | None = None) -> int:
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--artifact", required=True)
    p.add_argument("--spec-text", default="")
    a = p.parse_args(argv)
    res = run(GateContext(target_dir=Path(a.artifact), archetype="A1_BACKEND",
                          owner="RIG-internal", spec_text=a.spec_text))
    print(res.to_dict())
    return 0 if res.status == STATUS_PASS else (res.exit_code or 1)


if __name__ == "__main__":
    import sys
    sys.exit(main())
