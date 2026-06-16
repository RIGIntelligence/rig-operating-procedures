"""ops_manifest.py — the ops.manifest.json writer + the canonical arm-state record (P5).

Zone Z0. The ops manifest is the SINGLE SOURCE OF TRUTH for the operate bundle's arm
state. Every emitted operate artifact is recorded here with ``arm_state="DORMANT"``. The
`arm`/`disarm` verbs (app_studio/operate/arm.py) flip individual targets DORMANT⇄ARMED in
THIS file — they never edit the emitted Dockerfile/compose/CI bytes, so arming is a state
transition, not a regeneration.

The GENERATED manifest is byte-stable: no wall-clock, no run id baked in. (The `arm` verb
later writes a separate, non-determinism-tracked sidecar with the approval id — see arm.py.)

Schema (frozen):
  {
    "schema_version": "1.0.0",
    "app": "<slug>",
    "lane": "D3-RIG-APP-STUDIO-V1",
    "bundle_state": "DORMANT",          # ARMED iff ANY target is ARMED
    "artifacts": [ {"path","kind","arm_state"} , ... ],   # sorted by path
    "targets": { "deploy":"DORMANT", "compose":"DORMANT", "iac":"DORMANT" }
  }

Lane: D3-RIG-APP-STUDIO-V1 (P5).
"""
from __future__ import annotations

import json
from collections.abc import Iterable
from pathlib import Path

OPS_MANIFEST_REL = "ops.manifest.json"
OPS_MANIFEST_SCHEMA_VERSION = "1.0.0"

ARM_DORMANT = "DORMANT"
ARM_ARMED = "ARMED"

# The named operate TARGETS a human can arm. Each maps to one or more emitted artifacts.
# These are the outward-capable surfaces; ci.yml (inward test/build) is NOT a target.
ARM_TARGETS: tuple[str, ...] = ("deploy", "compose", "iac")

# Which emitted-artifact kinds belong to which arm target.
_KIND_TO_TARGET: dict[str, str] = {
    "deploy_workflow": "deploy",
    "compose": "compose",
    "iac": "iac",
    "iac_plan": "iac",
    "iac_apply": "iac",
    # Inward-only / informational artifacts have no outward target; they stay DORMANT-noted
    # for completeness but arming them is a no-op (they take no outward action regardless).
    "dockerfile": "deploy",
    "ci": None,            # test/build CI is inward-only — not an armable target
    "monitoring": None,
    "readme": None,
    "backup": None,        # backup/restore scripts are inward (offline data durability)
    "backup_doc": None,    # the RPO/RTO runbook is informational
}


def target_for_kind(kind: str) -> str | None:
    return _KIND_TO_TARGET.get(kind, None)


def build_manifest(app_slug: str, artifacts: Iterable[tuple[str, str]]) -> dict:
    """Build the DORMANT ops manifest from the emitted (rel_path, kind) records.

    Pure + deterministic: same artifacts → byte-identical manifest. Every artifact starts
    DORMANT; every target starts DORMANT; the bundle is DORMANT.
    """
    records = sorted(
        ({"path": path, "kind": kind, "arm_state": ARM_DORMANT} for path, kind in artifacts),
        key=lambda r: r["path"],
    )
    targets = {t: ARM_DORMANT for t in ARM_TARGETS}
    return {
        "schema_version": OPS_MANIFEST_SCHEMA_VERSION,
        "app": app_slug,
        "lane": "D3-RIG-APP-STUDIO-V1",
        "bundle_state": ARM_DORMANT,
        "artifacts": records,
        "targets": targets,
    }


def write_manifest(manifest: dict, target_dir: Path) -> str:
    """Write ops.manifest.json (canonical: sorted keys) into target_dir. Returns rel path.

    Canonical sort_keys form so the generated manifest is byte-stable across runs.
    """
    out = Path(target_dir) / OPS_MANIFEST_REL
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return OPS_MANIFEST_REL


def load_manifest(target_dir: Path) -> dict:
    """Read the ops manifest. Raises FileNotFoundError if absent (honest 'no bundle')."""
    path = Path(target_dir) / OPS_MANIFEST_REL
    return json.loads(path.read_text(encoding="utf-8"))


def recompute_bundle_state(manifest: dict) -> str:
    """ARMED iff ANY target is ARMED, else DORMANT. Pure derivation."""
    targets = manifest.get("targets", {})
    return ARM_ARMED if any(v == ARM_ARMED for v in targets.values()) else ARM_DORMANT


__all__ = [
    "OPS_MANIFEST_REL",
    "OPS_MANIFEST_SCHEMA_VERSION",
    "ARM_DORMANT",
    "ARM_ARMED",
    "ARM_TARGETS",
    "target_for_kind",
    "build_manifest",
    "write_manifest",
    "load_manifest",
    "recompute_bundle_state",
]
