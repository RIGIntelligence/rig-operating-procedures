"""base.py — the cloud-target adapter contract (P6, the cloud target adapter system).

Zone Z0 (control). Defines the **provider-agnostic** seam every cloud target plugs into:

  - ``TargetContext``  — the frozen, byte-stable inputs a target renders from. It carries
    only the portable container contract (image, port, replicas, stateful, secret NAMES) —
    NO provider token, NO secret value. Derived once, deterministically, from the parsed
    AppSpec.
  - ``TargetEmission`` — the frozen result a target returns: the relative paths it wrote
    and a per-target ``arm_kind`` so the dormant ops model can track outward surfaces.
  - ``TargetAdapter`` — the ``Protocol`` a new target implements. The escape hatch: AWS/GCP
    are added LATER by implementing this Protocol (``is_golden_path=False``) and registering
    the module — with ZERO edits to the floor or the core.

The hard rule (C8/C10/A4 · D5): a PROVIDER-AGNOSTIC floor is always emitted; exactly ONE
adapter is the golden path (``is_golden_path=True``); every other adapter is an additive
escape-hatch module. The cloud target is chosen PER-CARD (an AppSpec field), never a studio
global. Everything stays DORMANT — the outward apply is gated behind ``app_studio arm``.

This module is Z0: stdlib + typing only. It imports no AI client and no provider SDK.

Lane: D3-RIG-APP-STUDIO-V1 (P6 — cloud target adapter system).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol, runtime_checkable


@dataclass(frozen=True)
class TargetContext:
    """The frozen, provider-agnostic render inputs a cloud target consumes.

    Byte-stable (no wall-clock, no run id, no secret value). Two builds of one AppSpec
    produce an identical ``TargetContext`` → an identical target delta. ``secret_refs`` are
    NAMES the running app reads by reference; the floor and every adapter write names, never
    values (12-factor, secrets-by-reference).
    """

    app_name: str
    app_slug: str
    app_port: int
    image_ref: str                       # @sha256-digest-pinned (no floating tag)
    replicas: int = 1
    stateful: bool = False               # True → the floor/adapter declares a volume
    secret_refs: tuple[str, ...] = ()    # env-var NAMES only — never values
    primary_region: str = "iad"          # adapter hint; floor ignores it (vendor-neutral)

    def floor_ctx(self) -> dict:
        """Render context for the portable floor templates (NO provider field)."""
        return {
            "app_name": self.app_name,
            "app_slug": self.app_slug,
            "app_port": self.app_port,
            "image_ref": self.image_ref,
            "replicas": self.replicas,
            "stateful": self.stateful,
            "secret_refs": list(self.secret_refs),
        }

    def adapter_ctx(self) -> dict:
        """Render context for a concrete target's delta templates (may use region)."""
        ctx = self.floor_ctx()
        ctx["primary_region"] = self.primary_region
        return ctx


@dataclass(frozen=True)
class TargetEmission:
    """The frozen result of a target's ``emit`` — the relative paths it wrote.

    ``arm_kind`` is the dormant-ops arm target the adapter's outward surface maps to
    (``"deploy"`` for a real cloud release). The floor emits with ``arm_kind=""`` (it is the
    portable, target-neutral substrate; arming is per concrete adapter).
    """

    target: str                          # adapter name, e.g. "fly" / "aws" / "_floor"
    files: tuple[str, ...] = ()          # sorted relative paths written
    arm_kind: str = ""                   # "deploy" for an outward adapter; "" for the floor
    is_golden_path: bool = False


@runtime_checkable
class TargetAdapter(Protocol):
    """The Protocol a cloud target implements. The escape hatch (A4).

    A new target (AWS, GCP, Railway, …) is added by writing a module that satisfies this
    Protocol, marking ``is_golden_path = False``, and registering it — with NO edit to the
    floor or the core. Exactly one registered adapter sets ``is_golden_path = True`` (the
    registry asserts this at module load).

    An adapter emits a DELTA on top of the already-emitted portable floor — declarative,
    apply-able config with the plan/apply boundary preserved (a read-only plan/preview and a
    fail-closed apply gated behind ``app_studio arm``). It writes NO secret value.
    """

    #: stable adapter name (the per-card ``cloud_target`` value)
    name: str
    #: exactly one registered adapter is the golden path
    is_golden_path: bool

    def emit(self, ctx: TargetContext, target_dir: Path) -> TargetEmission:
        """Emit this target's delta into ``target_dir``. Deterministic + offline."""
        ...


# The relative root every concrete target adapter emits its delta under. Kept here (not in
# an adapter) so the layout is part of the shared contract, not a per-adapter choice.
TARGETS_ROOT = "infra/targets"
FLOOR_ROOT = "infra/floor"


def target_dir_for(name: str) -> str:
    """The relative dir a named target adapter emits into: ``infra/targets/<name>``."""
    return f"{TARGETS_ROOT}/{name}"


__all__ = [
    "TargetContext",
    "TargetEmission",
    "TargetAdapter",
    "TARGETS_ROOT",
    "FLOOR_ROOT",
    "target_dir_for",
]
