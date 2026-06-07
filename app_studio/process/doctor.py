"""process/doctor.py — `rigapp doctor` health check (Phase 3).

Fast self-check that the enforcement OS is wired: rules contract loads, the typed spine imports,
and the repo passes its own doctrine lint. Honest: a failing sub-check makes doctor RED.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .doctrine_linter import lint
from .rules import load_rules, packet_order


@dataclass
class DoctorResult:
    ok: bool
    checks: list[dict[str, Any]]

    def to_dict(self) -> dict[str, Any]:
        return {"ok": self.ok, "checks": self.checks}


def doctor(repo_root: str | Path) -> DoctorResult:
    repo = Path(repo_root)
    checks: list[dict[str, Any]] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"check": name, "ok": ok, "detail": detail})

    try:
        rules = load_rules()
        add("rules-load", True, f"{len(packet_order(rules))} stages in packetOrder")
    except Exception as exc:
        add("rules-load", False, repr(exc))

    try:
        from ..contracts.packet_store import PacketStore  # noqa: F401
        from ..contracts.v1 import PACKET_BY_FILENAME
        from ..mission import Mission  # noqa: F401

        add("spine-import", True, f"{len(PACKET_BY_FILENAME)} packet models importable")
    except Exception as exc:
        add("spine-import", False, repr(exc))

    try:
        report = lint(repo_root=repo)
        bad = [f.rule_id for f in report.failures()]
        add("doctrine-lint", report.ok, "; ".join(bad) if bad else "repo rules green/skip")
    except Exception as exc:
        add("doctrine-lint", False, repr(exc))

    return DoctorResult(all(c["ok"] for c in checks), checks)


__all__ = ["DoctorResult", "doctor"]
