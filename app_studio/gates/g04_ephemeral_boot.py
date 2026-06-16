"""g04_ephemeral_boot — the ephemeral-env boot gate as a GateResult (04 §3, ISC-5).

Wraps ephemeral_env.boot_and_probe() into the gate contract. The boot is bound to a
boot-scope id (not the static artifact hash) because it verifies the RUNNING app, not
just the bytes — but it still records the artifact hash it booted FROM.

STATUS MAPPING (the honesty contract — MF-5b):
  booted               → PASS (exit 0): health 200 + CREATE/READ round-trip ok
  failed               → FAIL (exit 1): a real boot/migrate/health/crud step failed
  docker_unavailable   → DOCKER_UNAVAILABLE (exit 77, non-zero): honest skip, the
                         gate could not RUN — this is NEVER counted as a pass.

`blocking` is True: the boot gate is the mandatory one. A DOCKER_UNAVAILABLE on a
blocking gate makes the DoD AND false (the build is NOT done if it cannot be proven
to boot) — exactly the asymmetry the doctrine requires.
"""
from __future__ import annotations

from ..proof import (
    STATUS_DOCKER_UNAVAILABLE,
    STATUS_FAIL,
    STATUS_PASS,
    STATUS_SKIP,
    GateResult,
    evidence_hash,
)
from ._context import GateContext, _Timer
from .ephemeral_env import boot_and_probe

GATE_ID = "G04.ephemeral-boot"
GATE_VERSION = "1.0.0"

# Distinct non-zero exit code for the honest Docker-unavailable skip, so a CI log can
# tell "couldn't run" apart from "ran and failed" — both are non-pass, neither greens.
EXIT_DOCKER_UNAVAILABLE = 77


def run(ctx: GateContext) -> GateResult:
    artifact = ctx.artifact_sha256()
    with _Timer() as t:
        if not ctx.has_backend:
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_SKIP,
                blocking=False, exit_code=0, bound_to=artifact, duration_ms=t.ms,
                tool_name="docker", notes="not-applicable: no backend server tree to boot",
            )
        outcome = boot_and_probe(ctx.server_dir, archetype=ctx.archetype)

    boot_bound = f"boot:{outcome.boot_id}:{artifact}"
    ev = evidence_hash(outcome.status, outcome.step, outcome.detail, *outcome.steps_log)

    if outcome.docker_unavailable:
        return GateResult(
            gate_id=GATE_ID, gate_version=GATE_VERSION,
            status=STATUS_DOCKER_UNAVAILABLE, blocking=True,
            exit_code=EXIT_DOCKER_UNAVAILABLE, bound_to=boot_bound, duration_ms=t.ms,
            evidence_sha256=ev, tool_name="docker", tool_version="ephemeral-harness-1.0",
            notes=f"HONEST SKIP (not a pass): {outcome.detail}",
        )
    if outcome.booted:
        return GateResult(
            gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_PASS,
            blocking=True, exit_code=0, bound_to=boot_bound, duration_ms=t.ms,
            evidence_sha256=ev, tool_name="docker", tool_version="ephemeral-harness-1.0",
            notes=f"BOOTED: health={outcome.health_status} crud_ok={outcome.crud_ok}",
        )
    return GateResult(
        gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_FAIL,
        blocking=True, exit_code=1, bound_to=boot_bound, duration_ms=t.ms,
        evidence_sha256=ev, tool_name="docker", tool_version="ephemeral-harness-1.0",
        notes=f"FAILED at step={outcome.step}: {outcome.detail[:300]}",
    )


def main(argv: list[str] | None = None) -> int:
    import argparse
    from pathlib import Path
    p = argparse.ArgumentParser()
    p.add_argument("--artifact", required=True)
    p.add_argument("--archetype", default="A1_BACKEND")
    p.add_argument("--owner", default="RIG-internal")
    a = p.parse_args(argv)
    res = run(GateContext(target_dir=Path(a.artifact), archetype=a.archetype, owner=a.owner))
    print(res.to_dict())
    # PASS → 0; FAIL → 1; DOCKER_UNAVAILABLE → 77 (all non-pass are non-zero).
    return 0 if res.status == STATUS_PASS else (res.exit_code or 1)


if __name__ == "__main__":
    import sys
    sys.exit(main())
