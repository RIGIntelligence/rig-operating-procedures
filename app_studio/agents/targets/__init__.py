"""targets — the cloud target adapter system (P6, the cloud target adapter / cloud fork).

The PROVIDER-AGNOSTIC floor is ALWAYS emitted; ONE golden-path adapter (Fly) emits its
delta; the cloud target is chosen PER-CARD (``AppSpec.cloud_target``, default ``fly``). New
targets (AWS/GCP/…) are added by implementing the ``TargetAdapter`` Protocol with
``is_golden_path=False`` and registering — with ZERO edits to the floor or the core.

``compose(spec, target_dir, cloud_target=None)`` runs ON TOP of an already-emitted app +
its dormant operate bundle:

    floor.emit(ctx, dir, spec)                  → infra/floor/{container.yaml,PLAN.md,ARM.md,iac/*}
    resolve(cloud_target).emit(ctx, dir)        → infra/targets/<target>/* (the delta)

Then it records the adapter's outward ``deploy`` surface DORMANT in ops.manifest.json (if a
bundle is present) so the cloud delta is tracked by the same arm model — arming is still the
ONLY outward concept, and even it makes no model call. Everything is DETERMINISTIC + OFFLINE
+ secret-free. No AI client is imported anywhere in this package (Zone Z0).

Lane: D3-RIG-APP-STUDIO-V1 (P6 — cloud target adapter system).
"""
from __future__ import annotations

from pathlib import Path

from . import floor as _floor
from . import registry as _registry
from ._ctx import build_target_context
from .base import TargetContext, TargetEmission
from .registry import resolve, DEFAULT_TARGET, registered_targets, RegistryError


def _resolve_cloud_target(spec, cloud_target: str | None) -> str:
    """The per-card cloud target: explicit arg wins, else the spec's own field, else default.

    PER-CARD selection (never a studio global): the value comes from the card/payload or the
    AppSpec, defaulting to the golden path.
    """
    if cloud_target:
        return str(cloud_target).strip().lower()
    spec_target = getattr(spec, "cloud_target", None)
    if spec_target:
        return str(spec_target).strip().lower()
    return DEFAULT_TARGET


def _record_dormant_deploy(target_dir: Path, emission: TargetEmission) -> None:
    """Track the adapter's outward surface DORMANT in ops.manifest.json (if present).

    Pure state transition on the manifest record set — the cloud delta files are added as
    ``arm_kind`` artifacts (DORMANT). If no operate bundle exists (frontend-only would never
    reach here), this is a no-op. Arming remains the only outward concept (arm.py).
    """
    if not emission.arm_kind:
        return
    from ..operate import ops_manifest as _ops

    try:
        manifest = _ops.load_manifest(target_dir)
    except FileNotFoundError:
        return  # no bundle to annotate; the floor/delta still ship dormant on disk

    existing = {(rec["path"]) for rec in manifest.get("artifacts", [])}
    records = [
        (rec["path"], rec["kind"]) for rec in manifest.get("artifacts", [])
    ]
    for rel in emission.files:
        if rel in existing:
            continue
        # map the adapter delta to the dormant "deploy" arm target (kind → deploy_workflow)
        records.append((rel, "deploy_workflow"))
    rebuilt = _ops.build_manifest(manifest.get("app", ""), records)
    _ops.write_manifest(rebuilt, target_dir)


def compose(spec, target_dir: Path, cloud_target: str | None = None) -> list[str]:
    """Emit the cloud floor + the per-card target delta into ``target_dir``.

    Returns the sorted relative paths written. Deterministic: same spec + same cloud_target
    → byte-identical floor + delta. Offline: zero outward calls. The floor is
    provider-agnostic; the delta is the chosen target's apply-able, plan/apply-separated
    config, all DORMANT.
    """
    target_dir = Path(target_dir)
    ctx: TargetContext = build_target_context(spec)

    files: list[str] = []

    # 1. The provider-agnostic floor — ALWAYS emitted.
    floor_emission = _floor.emit(ctx, target_dir, spec)
    files.extend(floor_emission.files)

    # 2. The per-card target delta — resolve(cloud_target).emit() (fail-closed on unknown).
    target_name = _resolve_cloud_target(spec, cloud_target)
    adapter = resolve(target_name)
    delta = adapter.emit(ctx, target_dir)
    files.extend(delta.files)

    # 3. Track the delta's outward surface DORMANT in the ops manifest (if a bundle exists).
    _record_dormant_deploy(target_dir, delta)

    return sorted(set(files))


__all__ = [
    "compose",
    "resolve",
    "build_target_context",
    "registered_targets",
    "RegistryError",
    "DEFAULT_TARGET",
]
