"""gates/g10_file_boundary.py — PLANFORGE file-boundary seal gate (Process Enforcement §6).

A chunk's realized diff may touch ONLY the files the PlanPacket chunk declared, never a forbidden
file, never leak a secret, and every changed file must map to a declared chunk. Any breach BLOCKS
the ProofPacket seal — making PLANFORGE's `files_allowed`/`files_forbidden` boundaries real instead
of advisory.

Pure function over already-collected inputs (the git diff + the chunk boundary), mirroring g12's
shape: the orchestration that runs `git diff` lives in the CLI; this gate just judges. A blocking
`GateResult` composes into `compute_dod` like every other gate.

Checks (Process Enforcement Layer card §6):
  1. only files_allowed changed            (changed ⊆ allowed globs)
  2. files_forbidden untouched             (changed ∩ forbidden globs = ∅)
  3. no secrets committed                  (high-specificity shape scan over added lines)
  4. changed files map to a PlanPacket chunk (when a chunk map is supplied)
"""
from __future__ import annotations

import fnmatch
import re
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any

from ..proof import STATUS_FAIL, STATUS_PASS, GateResult, evidence_hash

GATE_ID = "g10_file_boundary"
GATE_VERSION = "1.0.0"

# High-specificity secret shapes (full-token; deliberately NOT a bare "sk-" — that false-positives
# on "task-"/"risk-"; same lesson the D4 doctrine-lint scan learned). A match on an added line BLOCKS.
_SECRET_SHAPES: tuple[re.Pattern[str], ...] = (
    re.compile(r"AKIA[0-9A-Z]{16}"),                              # AWS access key id
    re.compile(r"\bghp_[A-Za-z0-9]{36}\b"),                       # GitHub PAT
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{22,}\b"),              # GitHub fine-grained PAT
    re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),                       # OpenAI-style secret key
    re.compile(r"\bsk-ant-[A-Za-z0-9\-_]{20,}\b"),               # Anthropic key
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),  # PEM private key
    re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\b"),  # JWT
    re.compile(r"service_role.{0,40}eyJ"),                        # supabase service_role token
)


def scan_for_secrets(added_lines: Iterable[str]) -> list[str]:
    """Return a finding per added line that matches a secret shape (the line is truncated in the
    finding so the secret itself is never echoed in full)."""
    findings: list[str] = []
    for ln in added_lines:
        for shape in _SECRET_SHAPES:
            if shape.search(ln):
                findings.append(f"secret-shape {shape.pattern[:24]!r} in added line")
                break
    return findings


def _matches_any(path: str, globs: Iterable[str]) -> bool:
    return any(fnmatch.fnmatch(path, g) for g in globs)


@dataclass(frozen=True)
class FileBoundary:
    """The boundary a chunk is allowed to operate within. `allowed`/`forbidden` are fnmatch globs."""
    allowed: tuple[str, ...] = ()
    forbidden: tuple[str, ...] = ()

    @classmethod
    def from_chunk(cls, chunk: dict[str, Any]) -> FileBoundary:
        return cls(
            allowed=tuple(chunk.get("filesAllowed", chunk.get("files_allowed", []) or [])),
            forbidden=tuple(chunk.get("filesForbidden", chunk.get("files_forbidden", []) or [])),
        )


@dataclass(frozen=True)
class BoundaryReport:
    status: str
    out_of_bounds: tuple[str, ...] = ()          # changed but not in allowed
    forbidden_touched: tuple[str, ...] = ()      # changed and in forbidden
    secret_findings: tuple[str, ...] = ()
    unmapped: tuple[str, ...] = ()               # changed but maps to no chunk
    detail: str = ""

    @property
    def ok(self) -> bool:
        return self.status == STATUS_PASS

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status, "ok": self.ok,
            "outOfBounds": list(self.out_of_bounds),
            "forbiddenTouched": list(self.forbidden_touched),
            "secretFindings": list(self.secret_findings),
            "unmapped": list(self.unmapped), "detail": self.detail,
        }


def check_file_boundary(
    changed_files: Iterable[str],
    boundary: FileBoundary,
    *,
    added_lines: Iterable[str] = (),
    chunk_map: dict[str, str] | None = None,
) -> BoundaryReport:
    """Judge a realized diff against a chunk boundary.

    - `changed_files`: paths git reports changed in this chunk's commit(s).
    - `boundary`: the allowed/forbidden globs the chunk declared.
    - `added_lines`: the '+' lines of the diff, scanned for secret shapes.
    - `chunk_map`: optional file→chunk_id map; a changed file absent from it is `unmapped`.
    """
    changed = [c for c in changed_files]
    forbidden_touched = tuple(c for c in changed if _matches_any(c, boundary.forbidden))
    # allowed governs only files NOT already flagged forbidden; an empty allowlist means
    # "nothing declared" → every change is out of bounds (fail-closed default-deny).
    out_of_bounds = tuple(
        c for c in changed
        if c not in forbidden_touched and not _matches_any(c, boundary.allowed)
    )
    secret_findings = tuple(scan_for_secrets(added_lines))
    unmapped: tuple[str, ...] = ()
    if chunk_map is not None:
        unmapped = tuple(c for c in changed if c not in chunk_map)

    breaches = bool(forbidden_touched or out_of_bounds or secret_findings or unmapped)
    status = STATUS_FAIL if breaches else STATUS_PASS
    if not breaches:
        detail = f"{len(changed)} changed file(s) within boundary; no secrets; all chunk-mapped"
    else:
        parts: list[str] = []
        if forbidden_touched:
            parts.append(f"forbidden touched: {list(forbidden_touched)}")
        if out_of_bounds:
            parts.append(f"out of bounds: {list(out_of_bounds)}")
        if secret_findings:
            parts.append(f"secrets: {len(secret_findings)}")
        if unmapped:
            parts.append(f"unmapped: {list(unmapped)}")
        detail = "boundary BLOCK — " + "; ".join(parts)
    return BoundaryReport(status, forbidden_touched=forbidden_touched, out_of_bounds=out_of_bounds,
                          secret_findings=secret_findings, unmapped=unmapped, detail=detail)


def g10_gate_result(report: BoundaryReport, *, bound_to: str = "") -> GateResult:
    evidence = evidence_hash(
        GATE_ID, GATE_VERSION, report.status,
        *report.forbidden_touched, *report.out_of_bounds, *report.unmapped,
        *(f"secret#{i}" for i in range(len(report.secret_findings))),
    )
    return GateResult(
        gate_id=GATE_ID, gate_version=GATE_VERSION, status=report.status,
        blocking=True, exit_code=0 if report.ok else 1, bound_to=bound_to,
        evidence_sha256=evidence,
    )


__all__ = [
    "GATE_ID", "GATE_VERSION", "FileBoundary", "BoundaryReport",
    "scan_for_secrets", "check_file_boundary", "g10_gate_result",
]
