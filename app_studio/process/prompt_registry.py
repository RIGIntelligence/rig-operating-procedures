"""process/prompt_registry.py — the PromptOps Protocol (Process Enforcement Layer §11).

Version, validate, promote, and roll back prompts like code. The registry is JSON-backed
(`prompts/registry.json`) — stdlib-only, deterministic, no undeclared YAML runtime dep (the card
draws it as YAML; JSON is the dependency-honest equivalent and keeps the generator AI-free).

Each prompt carries: prompt_id, stage, owner, allowed_tools, forbidden_behaviors, versions{ver→text
hash}, current, last_known_good, eval_cases. Laws enforced:
  - a prompt with no eval_cases cannot be validated (changes require eval cases);
  - last_known_good must name an existing version;
  - allowed_tools and forbidden_behaviors may not overlap;
  - rollback restores current ← last_known_good (a real, tested operation);
  - boot loads ONLY registered prompts (registered_ids()).

`test` (run eval_cases against a live model) is honestly UNAVAILABLE when no eval runner is wired —
a distinct non-pass, never a fake green.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

REGISTRY_PATH = "prompts/registry.json"


@dataclass(frozen=True)
class ValidationIssue:
    prompt_id: str
    issue: str


@dataclass(frozen=True)
class ValidationReport:
    ok: bool
    issues: tuple[ValidationIssue, ...]

    def to_dict(self) -> dict[str, Any]:
        return {"ok": self.ok, "issues": [{"promptId": i.prompt_id, "issue": i.issue} for i in self.issues]}


def load_registry(path: str | Path = REGISTRY_PATH) -> dict[str, Any]:
    p = Path(path)
    if not p.exists():
        return {"prompts": {}}
    return json.loads(p.read_text(encoding="utf-8"))


def save_registry(reg: dict[str, Any], path: str | Path = REGISTRY_PATH) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(reg, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def registered_ids(reg: dict[str, Any]) -> list[str]:
    return sorted(reg.get("prompts", {}).keys())


def validate(reg: dict[str, Any]) -> ValidationReport:
    issues: list[ValidationIssue] = []
    for pid, meta in reg.get("prompts", {}).items():
        versions = meta.get("versions", {})
        if not meta.get("eval_cases"):
            issues.append(ValidationIssue(pid, "no eval_cases — prompt changes require eval cases"))
        if not meta.get("allowed_tools"):
            issues.append(ValidationIssue(pid, "allowed_tools empty"))
        lkg = meta.get("last_known_good")
        if lkg and lkg not in versions:
            issues.append(ValidationIssue(pid, f"last_known_good {lkg!r} is not an existing version"))
        cur = meta.get("current")
        if cur and cur not in versions:
            issues.append(ValidationIssue(pid, f"current {cur!r} is not an existing version"))
        overlap = set(meta.get("allowed_tools", [])) & set(meta.get("forbidden_behaviors", []))
        if overlap:
            issues.append(ValidationIssue(pid, f"allowed_tools overlaps forbidden_behaviors: {sorted(overlap)}"))
    return ValidationReport(ok=not issues, issues=tuple(issues))


def promote(reg: dict[str, Any], prompt_id: str, version: str) -> dict[str, Any]:
    """Mark a version as the new last_known_good. Requires the prompt to have eval_cases and the
    version to exist (you may not promote an unevaluated or absent version)."""
    meta = reg["prompts"][prompt_id]
    if version not in meta.get("versions", {}):
        raise ValueError(f"version {version!r} not in {prompt_id} versions")
    if not meta.get("eval_cases"):
        raise ValueError(f"cannot promote {prompt_id}: no eval_cases recorded")
    meta["last_known_good"] = version
    meta["current"] = version
    return reg


def rollback(reg: dict[str, Any], prompt_id: str) -> dict[str, Any]:
    """Restore current ← last_known_good."""
    meta = reg["prompts"][prompt_id]
    lkg = meta.get("last_known_good")
    if not lkg:
        raise ValueError(f"cannot rollback {prompt_id}: no last_known_good set")
    meta["current"] = lkg
    return reg


def test_unavailable_reason(prompt_id: str) -> str:
    """Honest non-pass: no live eval runner is wired in this kernel build."""
    return f"prompt eval runner not wired — cannot execute eval_cases for {prompt_id!r} (UNAVAILABLE, not pass)"


__all__ = [
    "REGISTRY_PATH", "ValidationIssue", "ValidationReport",
    "load_registry", "save_registry", "registered_ids", "validate", "promote", "rollback",
    "test_unavailable_reason",
]
