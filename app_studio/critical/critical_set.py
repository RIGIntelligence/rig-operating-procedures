"""critical_set.py — the 3-5 Critical-Must-Work gate.

Two modes:
- declare (results=None): a mission must name 3-5 critical capabilities, each with an id,
  a statement, and a verifyCommand. Too few / too many / underspecified → FAIL.
- seal (results given): every declared capability must have a GREEN result, and no result may
  reference an undeclared capability. Any critical capability not proven GREEN → cannot seal.

Dict-friendly (works directly on packet JSON) so the v1000 harness wires in with zero friction;
dataclasses + critical_set_gate() are provided for programmatic/standalone use. Pure stdlib.
"""
from __future__ import annotations

from dataclasses import dataclass

DEFAULT_MIN = 3
DEFAULT_MAX = 5


@dataclass(frozen=True)
class CriticalCapability:
    id: str
    statement: str
    verify_command: str

    def to_dict(self) -> dict:
        return {"id": self.id, "statement": self.statement, "verifyCommand": self.verify_command}


@dataclass(frozen=True)
class CriticalResult:
    id: str
    passed: bool
    exit_code: int = 0
    evidence_sha256: str = ""

    def to_dict(self) -> dict:
        return {"id": self.id, "passed": self.passed,
                "exitCode": self.exit_code, "evidenceSha256": self.evidence_sha256}


@dataclass(frozen=True)
class GateResult:
    ok: bool
    failures: tuple[str, ...]

    @property
    def detail(self) -> str:
        return "critical set OK" if self.ok else " | ".join(self.failures)


def _verify_command(cap: dict) -> str:
    return cap.get("verifyCommand") or cap.get("verify_command") or ""


def _as_dict(cap) -> dict:
    return cap.to_dict() if hasattr(cap, "to_dict") else cap


def check_declared(capabilities, *, min_n: int = DEFAULT_MIN, max_n: int = DEFAULT_MAX) -> list[str]:
    """Declare-mode checks. Returns failure strings (empty = OK)."""
    caps = [_as_dict(c) for c in capabilities] if isinstance(capabilities, list) else None
    if caps is None or not (min_n <= len(caps) <= max_n):
        n = len(caps) if caps is not None else "none"
        return [f"criticalCapabilities: must declare {min_n}-{max_n} (got {n})"]
    failures: list[str] = []
    seen: set[str] = set()
    for i, c in enumerate(caps, start=1):
        cid = c.get("id")
        if not cid:
            failures.append(f"criticalCapability {i}: missing id")
        elif cid in seen:
            failures.append(f"criticalCapability {i}: duplicate id {cid!r}")
        else:
            seen.add(cid)
        if not c.get("statement"):
            failures.append(f"criticalCapability {i}: missing statement")
        if not _verify_command(c):
            failures.append(f"criticalCapability {i}: missing verifyCommand")
    return failures


def check_sealed(capabilities, results) -> list[str]:
    """Seal-mode checks: every declared capability must be proven GREEN."""
    caps = [_as_dict(c) for c in capabilities] if isinstance(capabilities, list) else []
    declared = {c.get("id") for c in caps if c.get("id")}
    by_id: dict[str, dict] = {}
    for r in (results or []):
        rd = _as_dict(r)
        if rd.get("id"):
            by_id[rd["id"]] = rd
    failures: list[str] = []
    for cid in sorted(declared):
        r = by_id.get(cid)
        if r is None:
            failures.append(f"criticalResults: no result for critical capability {cid!r} — cannot seal")
        elif r.get("passed") is not True:
            failures.append(f"criticalResults: capability {cid!r} not GREEN (passed != true) — cannot seal")
    for rid in sorted(by_id):
        if rid not in declared:
            failures.append(f"criticalResults: result {rid!r} is not a declared critical capability")
    return failures


def critical_set_gate(capabilities, results=None, *, min_n: int = DEFAULT_MIN, max_n: int = DEFAULT_MAX) -> GateResult:
    """Full gate: declare-mode always; seal-mode too when results are provided."""
    failures = check_declared(capabilities, min_n=min_n, max_n=max_n)
    if results is not None:
        failures = failures + check_sealed(capabilities, results)
    return GateResult(ok=not failures, failures=tuple(failures))
