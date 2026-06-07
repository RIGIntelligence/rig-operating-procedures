"""process/rules.py — the ONE loader for the v1000 rules contract.

`contracts/rig_v1000_rules.json` is the single source of truth for stage order, the route set,
grill-loop policy, and Gate-D outward actions. The harness reads it; the guard reads it; the
CLI reads it — all through here, so there is exactly one packetOrder in the system (no fork).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional


def default_rules_path() -> Path:
    # app_studio/process/rules.py -> parents[1] == app_studio
    return Path(__file__).resolve().parents[1] / "contracts" / "rig_v1000_rules.json"


def load_rules(path: Optional[Path] = None) -> dict[str, Any]:
    return json.loads((path or default_rules_path()).read_text(encoding="utf-8"))


def packet_order(rules: Optional[dict[str, Any]] = None) -> list[str]:
    return list((rules if rules is not None else load_rules()).get("packetOrder", []))


def outward_actions(rules: Optional[dict[str, Any]] = None) -> list[str]:
    r = rules if rules is not None else load_rules()
    return list(r.get("gateD", {}).get("outwardActions", []))


__all__ = ["default_rules_path", "load_rules", "packet_order", "outward_actions"]
