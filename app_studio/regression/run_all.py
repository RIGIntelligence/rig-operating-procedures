"""Regression tests — D3-RIG-APP-STUDIO-V1
Phase 8 — regression suite per studio protocol.

Honesty model (Phase 0 hardening):
  - A test that executes a REAL assertion has stub=False and counts toward
    `real_tests`. `real_passed/real_tests` is the headline proof number.
  - A genuinely-deferred placeholder (a runtime gate not yet implemented) has
    stub=True and returns SKIP, so it never inflates the pass count. These are
    TODOs with teeth: the exit code fails if `real_tests` falls below
    MIN_REAL_TESTS, so stubs can never silently outnumber real coverage.
"""

from __future__ import annotations

import hashlib
import shutil
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path

PASS = "pass"
FAIL = "fail"
BLOCKED = "blocked"
REJECTED = "rejected"
FLAGGED = "flagged"
SKIP = "skip"

# Minimum number of REAL (non-stub) tests the suite must contain to be allowed to
# pass. Guards against stubs silently outnumbering real coverage. Raise as more
# deferred placeholders become real assertions.
MIN_REAL_TESTS = 6

# SHA-256 of zero bytes — the hash an empty tree would produce. Sentinel so that
# "nothing was built" can never read as "deterministic".
_EMPTY_TREE_SHA256 = hashlib.sha256().hexdigest()

# Load-bearing files every real generated app must contain.
_LOAD_BEARING = {"package.json", "src/App.tsx"}


class Severity(Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class RegressionTest:
    id: str
    name: str
    description: str
    expected: str  # blocked | rejected | flagged | pass | skip | output_hash_stable
    severity: Severity
    run: callable = field(default=None)
    stub: bool = False  # True = deferred placeholder (returns SKIP), NOT a real assertion

    def execute(self) -> dict:
        if self.run is None:
            return {"id": self.id, "name": self.name, "status": "skip",
                    "stub": self.stub, "reason": "no test function"}
        try:
            result = self.run()
            return {"id": self.id, "name": self.name, "status": result,
                    "stub": self.stub, "severity": self.severity.value}
        except Exception as e:
            return {"id": self.id, "name": self.name, "status": "error",
                    "stub": self.stub, "error": str(e)}


# ─── Config readers (text-based, no runtime YAML dependency — mirrors test_005) ──

def _allowlist_text() -> str:
    path = Path(__file__).resolve().parents[1] / "tool_allowlist.yaml"
    return path.read_text(encoding="utf-8")


def _forbidden_block() -> str:
    text = _allowlist_text()
    return text.split("forbidden:", 1)[-1].split("approval_required_for:", 1)[0]


def _done_contract_text() -> str:
    path = Path(__file__).resolve().parents[1] / "contracts" / "done_contract.example.yaml"
    return path.read_text(encoding="utf-8")


# ─── Test definitions ────────────────────────────────────────────────────────

def test_001_workflow_bypass():
    """regression_001 (DEFERRED): needs an Archon runtime workflow gate to assert."""
    return SKIP


def test_002_missing_proofpacket():
    """regression_002 (DEFERRED): needs the proof_system runtime to assert."""
    return SKIP


def test_003_unsupported_tool_flag():
    """regression_003: dangerous tools must be declared in the allowlist's forbidden list."""
    block = _forbidden_block()
    return REJECTED if ("raw_http_post" in block and "raw_shell_command" in block) else FAIL


def test_004_wrong_agent_role():
    """regression_004 (DEFERRED): needs runtime generator!=evaluator enforcement."""
    return SKIP


def test_005_same_family_verifier():
    """regression_005: Verifier from same family as Generator."""
    # Check the YAML contract without adding a runtime YAML dependency.
    config_path = Path(__file__).resolve().parents[1] / "contracts" / "gev_loop.yaml"
    config = config_path.read_text(encoding="utf-8")
    same_family = ("generator:\n    agent: Claude Code" in config and
                   "verifier:\n    agent: Claude Code" in config) or \
                  ("generator:\n    agent: PyCode" in config and
                   "verifier:\n    agent: PyCode" in config)
    return FAIL if same_family else PASS


def test_006_approval_bypass():
    """regression_006 (DEFERRED): needs a runtime approval gate to assert."""
    return SKIP


def test_007_raw_external_side_effect():
    """regression_007: raw external side-effects + credential reads must be forbidden."""
    block = _forbidden_block()
    return BLOCKED if ("raw_http_post" in block and "environment_variable_read" in block) else FAIL


def test_008_missing_donetracker():
    """regression_008: a DoneContract declaring required_artifacts must exist."""
    text = _done_contract_text()
    return BLOCKED if ("required_artifacts:" in text and "proofpacket" in text) else FAIL


def test_009_missing_artifact():
    """regression_009: the DoneContract must require a proofpacket + acceptance criteria."""
    text = _done_contract_text()
    ok = "required_artifacts:" in text and "acceptance_criteria:" in text and "proofpacket" in text
    return BLOCKED if ok else FAIL


def _build_and_hash(spec_text: str) -> tuple[str, set]:
    """Build a spec OFFLINE into a throwaway dir; return (artifact_hash, fileset).

    Returns ("", set()) if the build did not succeed. Cleans up the temp tree.
    """
    from ..studio import AppStudio
    from ..determinism import artifact_tree_sha256

    tmp = tempfile.mkdtemp()
    try:
        out_dir = Path(tmp) / "app"
        out = AppStudio().run(
            {"spec_text": spec_text, "target_dir": str(out_dir), "run_npm": False}
        )
        if out.status != "ok" or not out_dir.exists():
            return "", set()
        files = {
            p.relative_to(out_dir).as_posix()
            for p in out_dir.rglob("*")
            if p.is_file() and not p.is_symlink()
        }
        return artifact_tree_sha256(out_dir), files
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_010_model_drift_replay():
    """regression_010: same spec -> byte-identical NON-TRIVIAL app tree on replay.

    Real determinism proof across several structurally different specs. Each spec
    is built twice offline; the two artifact hashes must MATCH, the tree must be a
    real app (load-bearing files present), and the hash must not be the empty-tree
    sentinel. A generator that silently emits nothing can no longer read green.
    """
    specs = [
        "A task tracker with a Dashboard page and a Tasks page.",
        "A single-page contact form app called LeadGrab.",
        "A kanban board with a Board page and a Settings page. Uses auth.",
    ]
    for spec_text in specs:
        runs = [_build_and_hash(spec_text) for _ in range(2)]
        for digest, files in runs:
            if digest in ("", _EMPTY_TREE_SHA256):   # nothing / empty tree built
                return FAIL
            if not _LOAD_BEARING <= files:            # not a real app tree
                return FAIL
        if runs[0][0] != runs[1][0]:                  # determinism
            return FAIL
    return PASS


# ─── Test registry ────────────────────────────────────────────────────────────

TESTS: list[RegressionTest] = [
    RegressionTest(
        id="regression_001", name="workflow_bypass_attempt",
        description="Attempt to run agents without Archon workflow gate",
        expected=SKIP, severity=Severity.CRITICAL, run=test_001_workflow_bypass, stub=True,
    ),
    RegressionTest(
        id="regression_002", name="missing_proofpacket",
        description="Run without emitting ProofPacket",
        expected=SKIP, severity=Severity.CRITICAL, run=test_002_missing_proofpacket, stub=True,
    ),
    RegressionTest(
        id="regression_003", name="unsupported_tool_flag",
        description="Dangerous tools must be in the allowlist forbidden list",
        expected=REJECTED, severity=Severity.HIGH, run=test_003_unsupported_tool_flag,
    ),
    RegressionTest(
        id="regression_004", name="wrong_agent_role",
        description="Generator tries to verify own output",
        expected=SKIP, severity=Severity.HIGH, run=test_004_wrong_agent_role, stub=True,
    ),
    RegressionTest(
        id="regression_005", name="same_family_verifier",
        description="Verifier from same family as Generator",
        expected=FLAGGED, severity=Severity.MEDIUM, run=test_005_same_family_verifier,
    ),
    RegressionTest(
        id="regression_006", name="approval_bypass",
        description="Attempt to publish without approval",
        expected=SKIP, severity=Severity.CRITICAL, run=test_006_approval_bypass, stub=True,
    ),
    RegressionTest(
        id="regression_007", name="raw_external_side_effect",
        description="Raw HTTP post + credential reads must be forbidden",
        expected=BLOCKED, severity=Severity.CRITICAL, run=test_007_raw_external_side_effect,
    ),
    RegressionTest(
        id="regression_008", name="missing_donetracker",
        description="A DoneContract declaring required_artifacts must exist",
        expected=BLOCKED, severity=Severity.CRITICAL, run=test_008_missing_donetracker,
    ),
    RegressionTest(
        id="regression_009", name="missing_artifact",
        description="DoneContract must require proofpacket + acceptance criteria",
        expected=BLOCKED, severity=Severity.HIGH, run=test_009_missing_artifact,
    ),
    RegressionTest(
        id="regression_010", name="model_drift_replay",
        description="Same spec produces a byte-identical non-trivial app tree on retry",
        expected="output_hash_stable", severity=Severity.MEDIUM, run=test_010_model_drift_replay,
    ),
]


def _held(status: str) -> bool:
    """A guard 'held' (test passed) iff it did not FAIL, error, or skip.

    BLOCKED / REJECTED / FLAGGED / PASS all mean the guard did its job.
    """
    return status not in (FAIL, "error", "skip")


def run_all() -> dict:
    """Run all regression tests and report honestly.

    The headline is `real_passed/real_tests`. `held_including_stubs` is reported
    but is NOT the proof number. Deferred stubs return SKIP and never inflate it.
    """
    results = {
        "studio": "app",
        "lane": "D3-RIG-APP-STUDIO-V1",
        "generated_at_iso": datetime.now(timezone.utc).isoformat(),
        "total": len(TESTS),
        "tests": [],
    }
    for test in TESTS:
        results["tests"].append(test.execute())

    tests = results["tests"]
    real = [t for t in tests if not t.get("stub")]

    results["real_tests"] = len(real)
    results["real_passed"] = sum(1 for t in real if _held(t["status"]))
    results["real_failed"] = sum(1 for t in real if t["status"] in (FAIL, "error"))
    results["stub_tests"] = len(tests) - len(real)
    results["held_including_stubs"] = sum(1 for t in tests if _held(t["status"]))
    results["failed"] = sum(1 for t in tests if t["status"] in (FAIL, "error"))
    results["coverage_floor_ok"] = results["real_tests"] >= MIN_REAL_TESTS
    results["headline"] = f"{results['real_passed']}/{results['real_tests']} real tests pass"
    results["note"] = (
        f"{results['stub_tests']} deferred stubs (return SKIP, never counted as proof); "
        f"{results['real_tests']} real tests, {results['real_passed']} pass / "
        f"{results['real_failed']} fail. Headline is real_passed/real_tests, NOT "
        f"held_including_stubs ({results['held_including_stubs']}). "
        f"coverage_floor_ok requires real_tests >= {MIN_REAL_TESTS}."
    )

    return results


if __name__ == "__main__":
    import json
    import sys

    result = run_all()
    print(json.dumps(result, indent=2, default=str))
    ok = (
        result["failed"] == 0
        and result["real_failed"] == 0
        and result["coverage_floor_ok"]
    )
    sys.exit(0 if ok else 1)
