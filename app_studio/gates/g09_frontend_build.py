"""g09_frontend_build — the generated frontend actually compiles AND builds (real tooling).

The dogfood lesson: App Studio shipped a frontend (rig-ide) whose TypeScript did NOT
compile — caught only by 5 hand-fixes, because no blocking gate ran `tsc`/`vite` on
generated frontend output. This gate closes that hole.

It is an EXECUTED gate (like G04 ephemeral-boot / G06 load): it runs real tooling, so it
canNOT live on the offline static path (generation is offline-by-construction, C1). It
lives in the EXTENDED gate set and is invoked as a verification step.

STATUS MAPPING (the honesty contract — MF-5b):
  compiled+built       → PASS (exit 0): `tsc --noEmit` clean AND `vite build` clean
  failed               → FAIL (exit 1): tsc OR vite returned non-zero (real compile error)
  toolchain absent     → TSC_UNAVAILABLE (exit 79, non-zero): node_modules/npx not present,
                         the gate could not RUN — NEVER counted as a pass.
  no frontend          → SKIP (exit 0, non-blocking): not-applicable, no tsconfig.json.

`blocking` is True when a frontend exists: a TSC_UNAVAILABLE on a blocking gate makes the
DoD AND false (the build is NOT done if its frontend cannot be proven to compile) — the
same asymmetry G04 uses for Docker.
"""
from __future__ import annotations

import os
import shutil
import subprocess

from ..proof import (
    GateResult,
    STATUS_PASS,
    STATUS_FAIL,
    STATUS_SKIP,
    STATUS_TSC_UNAVAILABLE,
    evidence_hash,
)
from ._context import GateContext, _Timer

GATE_ID = "G09.frontend-build"
GATE_VERSION = "1.0.0"

# Distinct non-zero exit for the honest toolchain-unavailable skip, so a CI log can tell
# "couldn't run the compile" apart from "ran and failed" — both non-pass, neither greens.
EXIT_TSC_UNAVAILABLE = 79

# Per-command wall-clock cap (seconds). tsc/vite on a small generated app finish well
# under this; the cap stops a hung toolchain from wedging the gate.
_TIMEOUT = 180


def _toolchain_present(ctx: GateContext) -> tuple[bool, str]:
    """Real tsc/vite need installed deps. Present iff node_modules exists AND npx resolves.
    Generation runs offline (run_npm=False) → no node_modules → honest-unavailable."""
    if shutil.which("npx") is None:
        return False, "npx not on PATH"
    if not (ctx.target_dir / "node_modules").exists():
        return False, "node_modules absent (offline generation; run_npm=True or `npm install` to enable)"
    return True, ""


def _run(cmd: list[str], cwd: str) -> tuple[int, str]:
    """Run a toolchain command, return (exit_code, captured output tail). Never raises."""
    try:
        r = subprocess.run(
            cmd, cwd=cwd, capture_output=True, text=True, timeout=_TIMEOUT,
            env={**os.environ, "NODE_ENV": "production", "CI": "1"},
        )
        out = (r.stderr or "") + (r.stdout or "")
        return r.returncode, out[-2000:]
    except subprocess.TimeoutExpired:
        return 124, f"timeout after {_TIMEOUT}s: {' '.join(cmd)}"
    except Exception as exc:  # tool vanished mid-run, perms, etc. — real failure, not a pass
        return 1, f"{' '.join(cmd)} error: {exc}"


def run(ctx: GateContext) -> GateResult:
    bound = ctx.artifact_sha256()
    with _Timer() as t:
        if not ctx.has_frontend:
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_SKIP,
                blocking=False, exit_code=0, bound_to=bound, duration_ms=t.ms,
                tool_name="tsc+vite", notes="not-applicable: no frontend tree (no tsconfig.json)",
            )
        present, why = _toolchain_present(ctx)
        if not present:
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION,
                status=STATUS_TSC_UNAVAILABLE, blocking=True,
                exit_code=EXIT_TSC_UNAVAILABLE, bound_to=bound, duration_ms=t.ms,
                tool_name="tsc+vite", notes=f"HONEST SKIP (not a pass): {why}",
            )
        cwd = str(ctx.target_dir)
        tsc_rc, tsc_out = _run(["npx", "tsc", "--noEmit"], cwd)
        vite_rc, vite_out = _run(["npx", "vite", "build"], cwd)

    ev = evidence_hash(str(tsc_rc), tsc_out, str(vite_rc), vite_out)
    if tsc_rc == 0 and vite_rc == 0:
        return GateResult(
            gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_PASS,
            blocking=True, exit_code=0, bound_to=bound, duration_ms=t.ms,
            evidence_sha256=ev, tool_name="tsc+vite", tool_version="npx",
            notes="frontend compiled (tsc --noEmit) and built (vite build) clean",
        )
    failing = "tsc" if tsc_rc != 0 else "vite"
    detail = (tsc_out if tsc_rc != 0 else vite_out)[-300:]
    return GateResult(
        gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_FAIL,
        blocking=True, exit_code=1, bound_to=bound, duration_ms=t.ms,
        evidence_sha256=ev, tool_name="tsc+vite", tool_version="npx",
        notes=f"FRONTEND BUILD FAILED at {failing} (tsc_rc={tsc_rc} vite_rc={vite_rc}): {detail}",
    )


def main(argv: list[str] | None = None) -> int:
    import argparse
    from pathlib import Path
    p = argparse.ArgumentParser()
    p.add_argument("--artifact", required=True)
    p.add_argument("--archetype", default="A2_AI_PRODUCT")
    p.add_argument("--owner", default="RIG-internal")
    a = p.parse_args(argv)
    res = run(GateContext(target_dir=Path(a.artifact), archetype=a.archetype, owner=a.owner))
    print(res.to_dict())
    return 0 if res.status == STATUS_PASS else (res.exit_code or 1)


if __name__ == "__main__":
    import sys
    sys.exit(main())
