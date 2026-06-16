"""operate — the DORMANT ops-bundle composition (P5, the generate/operate split).

The operate lane is archetype-agnostic: ANY backend-bearing app (A1/A2/A3/A4) gains the
SAME dormant ops bundle. Generation emits ops artifacts DETERMINISTICALLY + OFFLINE; those
artifacts ship DORMANT and arm nothing. ARMING is a SEPARATE, Gate-D-gated step (the only
outward path), lives in ``app_studio/operate/arm.py``, and flips ``ops.manifest.json`` —
it never re-renders these bytes.

``compose(spec, target_dir)`` runs the emitters ON TOP of an already-emitted app:

    dockerfile_emitter.emit(ctx, dir)   → Dockerfile (multi-arch, @sha256-pinned base)
    compose_emitter.emit(ctx, dir)       → compose.yaml (stateful svcs under armed profile)
    iac_emitter.emit(ctx, dir)           → iac/main.tf + plan.sh + apply.sh (plan/apply split)
    ci_emitter.emit(ctx, dir)            → .github/workflows/{ci,deploy}.yml (deploy DORMANT)
    monitoring_emitter.emit(ctx, dir)    → monitoring/{otel-collector.yaml,health.json}
    backup_emitter.emit(ctx, dir)        → backup/{backup.sh,restore.sh,BACKUP_RPO_RTO.md}
    + OPERATE.md (the bundle's arming guide)
    + ops.manifest.json (records every artifact arm_state=DORMANT)

Every tier is DETERMINISTIC + OFFLINE + secret-free. No AI client is imported anywhere in
this package (Zone Z0 control + Z1 template emitters only — the no-AI lint scans it clean).

Lane: D3-RIG-APP-STUDIO-V1 (P5 — dormant operate lane).
"""
from __future__ import annotations

from pathlib import Path

from . import (
    backup_emitter,
    ci_emitter,
    compose_emitter,
    dockerfile_emitter,
    iac_emitter,
    monitoring_emitter,
    ops_manifest,
)
from ._ctx import build_ctx
from ._render import get_env, render, write_file

_OPERATE_README = "OPERATE.md"


def compose(spec, target_dir: Path) -> list[str]:
    """Emit the DORMANT ops bundle into an already-generated app at ``target_dir``.

    Returns the sorted list of relative paths written (the ops bundle + OPERATE.md +
    ops.manifest.json). Deterministic: same spec → byte-identical bundle. Offline: zero
    outward calls. Every artifact is recorded DORMANT in ops.manifest.json.
    """
    target_dir = Path(target_dir)
    ctx = build_ctx(spec)

    # Run each emitter; collect (rel_path, kind) records for the manifest.
    records: list[tuple[str, str]] = []
    records.extend(dockerfile_emitter.emit(ctx, target_dir))
    records.extend(compose_emitter.emit(ctx, target_dir))
    records.extend(iac_emitter.emit(ctx, target_dir))
    records.extend(ci_emitter.emit(ctx, target_dir))
    records.extend(monitoring_emitter.emit(ctx, target_dir))
    # Backup/restore runbook + RPO/RTO doc — the data-durability mechanism (04 §9). DORMANT,
    # inward, secret-free. The G13.backup gate asserts these are present.
    records.extend(backup_emitter.emit(ctx, target_dir))

    files: list[str] = [rel for rel, _ in records]

    # OPERATE.md — the human-facing arming guide. Recorded but inward (readme kind).
    env = get_env()
    write_file(target_dir / _OPERATE_README, render(env, "OPERATE.md.j2", ctx.readme_ctx()))
    records.append((_OPERATE_README, "readme"))
    files.append(_OPERATE_README)

    # ops.manifest.json — the single source of truth for arm state (all DORMANT at gen).
    manifest = ops_manifest.build_manifest(ctx.app_slug, records)
    manifest_rel = ops_manifest.write_manifest(manifest, target_dir)
    files.append(manifest_rel)

    return sorted(set(files))


__all__ = ["compose"]
