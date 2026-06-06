"""RIG App Studio v1000 process enforcement harness.

Validates the packet chain required before a mission can claim it followed the
RIG App Studio process. This is intentionally local, deterministic, and stdlib
only: it checks files on disk and returns a hard PASS/FAIL JSON result.

Run:
    python3 -m app_studio.checks.rig_v1000_harness examples/rig-v1000-mission
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..critical.critical_set import check_declared, check_sealed

HEX_64 = re.compile(r"^[0-9a-f]{64}$")


@dataclass
class HarnessResult:
    mission_dir: str
    status: str
    checked: list[str] = field(default_factory=list)
    failures: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return self.status == "PASS"

    def to_dict(self) -> dict[str, Any]:
        return {
            "mission_dir": self.mission_dir,
            "status": self.status,
            "checked": self.checked,
            "failures": self.failures,
            "warnings": self.warnings,
        }


def _repo_app_studio_dir() -> Path:
    return Path(__file__).resolve().parents[1]


def _default_rules_path() -> Path:
    return _repo_app_studio_dir() / "contracts" / "rig_v1000_rules.json"


def _load_json(path: Path, failures: list[str]) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        failures.append(f"{path.name}: invalid JSON at line {exc.lineno}: {exc.msg}")
    except OSError as exc:
        failures.append(f"{path.name}: unreadable: {exc}")
    return {}


def _canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _is_hash(value: Any) -> bool:
    return isinstance(value, str) and bool(HEX_64.match(value))


def _proof_hash(proof: dict[str, Any]) -> str:
    clone = copy.deepcopy(proof)
    clone.setdefault("hashChain", {})["current"] = ""
    return _sha256_text(_canonical_json(clone))


def _required(value: dict[str, Any], fields: list[str], packet_name: str, failures: list[str]) -> None:
    for field_name in fields:
        if field_name not in value or value[field_name] in ("", None, [], {}):
            failures.append(f"{packet_name}: missing required field {field_name}")


def _validate_question_ledger(packet: dict[str, Any], rules: dict[str, Any], failures: list[str]) -> None:
    min_cycles = int(rules.get("grillLoop", {}).get("minCycles", 3))
    cycles = packet.get("grillLoops", [])
    if not isinstance(cycles, list) or len(cycles) < min_cycles:
        failures.append(f"QuestionLedgerPacket.json: requires at least {min_cycles} grill-loop cycles")
        return
    for index, cycle in enumerate(cycles, start=1):
        if not cycle.get("questions"):
            failures.append(f"QuestionLedgerPacket.json: cycle {index} has no questions")
        if not cycle.get("answers"):
            failures.append(f"QuestionLedgerPacket.json: cycle {index} has no answers")
    for index, question in enumerate(packet.get("openQuestions", []), start=1):
        disposition = str(question.get("disposition", "")).lower()
        if disposition != "escalated" and not question.get("escalatedTo"):
            failures.append(
                "QuestionLedgerPacket.json: open question "
                f"{index} is neither answered nor escalated"
            )


def _validate_research(packet: dict[str, Any], failures: list[str]) -> None:
    claims = packet.get("claims", [])
    if not isinstance(claims, list) or not claims:
        failures.append("ResearchPacket.json: claims must be a non-empty list")
        return
    for index, claim in enumerate(claims, start=1):
        if not claim.get("claim"):
            failures.append(f"ResearchPacket.json: claim {index} missing claim text")
        if not claim.get("source"):
            failures.append(f"ResearchPacket.json: claim {index} missing source")
        confidence = claim.get("confidence")
        if not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
            failures.append(f"ResearchPacket.json: claim {index} confidence must be 0..1")


def _validate_spec(packet: dict[str, Any], failures: list[str]) -> None:
    criteria = packet.get("acceptanceCriteria", [])
    if not isinstance(criteria, list) or not criteria:
        failures.append("SpecPacket.json: acceptanceCriteria must be a non-empty list")
    boundary = packet.get("deterministicBoundary", {})
    if not isinstance(boundary, dict) or not boundary.get("deterministic"):
        failures.append("SpecPacket.json: deterministicBoundary.deterministic is required")


def _validate_ux(packet: dict[str, Any], rules: dict[str, Any], failures: list[str]) -> None:
    screens = packet.get("screens", [])
    if not isinstance(screens, list) or not screens:
        failures.append("UXWorkflowPacket.json: screens must be a non-empty list")
        return

    required = rules.get("uxWorkflow", {}).get("screenRequires", ["id", "stateTransition"])
    screen_ids: set[str] = set()
    for index, screen in enumerate(screens, start=1):
        for field_name in required:
            if not screen.get(field_name):
                failures.append(
                    f"UXWorkflowPacket.json: screen {index} missing {field_name}"
                )
        if screen.get("id"):
            screen_ids.add(str(screen["id"]))

    referenced: set[str] = set()
    workflows = packet.get("workflows", [])
    if not isinstance(workflows, list) or not workflows:
        failures.append("UXWorkflowPacket.json: workflows must be a non-empty list")
        return
    for workflow in workflows:
        for transition in workflow.get("transitions", []):
            for key in ("from", "to"):
                value = transition.get(key)
                if value:
                    referenced.add(str(value))

    if rules.get("uxWorkflow", {}).get("noOrphanScreens", True) and referenced:
        orphaned = sorted(screen_ids - referenced)
        if orphaned:
            failures.append(
                "UXWorkflowPacket.json: orphan screens not referenced by transitions: "
                + ", ".join(orphaned)
            )


def _validate_plan(packet: dict[str, Any], rules: dict[str, Any], failures: list[str]) -> None:
    route = packet.get("route")
    if route not in rules.get("routes", []):
        failures.append(f"PlanPacket.json: route must be one of {rules.get('routes', [])}")
    chunks = packet.get("chunks", [])
    if not isinstance(chunks, list) or not chunks:
        failures.append("PlanPacket.json: chunks must be a non-empty list")
        return
    required = rules.get("plan", {}).get("chunkRequires", [])
    for index, chunk in enumerate(chunks, start=1):
        for field_name in required:
            if not chunk.get(field_name):
                failures.append(f"PlanPacket.json: chunk {index} missing {field_name}")
        if rules.get("plan", {}).get("requiresIndependentlyVerifiable", True):
            if chunk.get("independentlyVerifiable") is not True:
                failures.append(
                    f"PlanPacket.json: chunk {index} must be independentlyVerifiable=true"
                )


def _validate_test_plan(packet: dict[str, Any], failures: list[str]) -> None:
    checks = packet.get("checks", [])
    if not isinstance(checks, list) or not checks:
        failures.append("TestPlanPacket.json: checks must be a non-empty list")
        return
    for index, check in enumerate(checks, start=1):
        if not check.get("command"):
            failures.append(f"TestPlanPacket.json: check {index} missing command")
        if not check.get("expected"):
            failures.append(f"TestPlanPacket.json: check {index} missing expected")


def _validate_evolve(packet: dict[str, Any], rules: dict[str, Any], failures: list[str]) -> None:
    route = packet.get("route")
    if route not in rules.get("routes", []):
        failures.append(f"EvolveRoutePacket.json: route must be one of {rules.get('routes', [])}")


def _validate_proof(packet: dict[str, Any], failures: list[str]) -> None:
    outputs = packet.get("commandOutputs", [])
    if not isinstance(outputs, list) or not outputs:
        failures.append("ProofPacket.json: commandOutputs must be a non-empty list")
    else:
        for index, output in enumerate(outputs, start=1):
            if not output.get("command"):
                failures.append(f"ProofPacket.json: commandOutputs[{index}] missing command")
            if not isinstance(output.get("exitCode"), int):
                failures.append(f"ProofPacket.json: commandOutputs[{index}] exitCode must be int")
            if not _is_hash(output.get("stdoutSha256")):
                failures.append(
                    f"ProofPacket.json: commandOutputs[{index}] stdoutSha256 must be sha256"
                )

    artifact_hashes = packet.get("artifactHashes", [])
    if not artifact_hashes:
        failures.append("ProofPacket.json: artifactHashes must be non-empty")
    elif isinstance(artifact_hashes, list):
        for index, item in enumerate(artifact_hashes, start=1):
            if not item.get("path"):
                failures.append(f"ProofPacket.json: artifactHashes[{index}] missing path")
            if not _is_hash(item.get("sha256")):
                failures.append(f"ProofPacket.json: artifactHashes[{index}] sha256 must be sha256")
    elif isinstance(artifact_hashes, dict):
        for path, value in artifact_hashes.items():
            if not path or not _is_hash(value):
                failures.append(f"ProofPacket.json: artifact hash for {path!r} must be sha256")
    else:
        failures.append("ProofPacket.json: artifactHashes must be list or object")

    chain = packet.get("hashChain", {})
    current = chain.get("current") if isinstance(chain, dict) else None
    if not _is_hash(current):
        failures.append("ProofPacket.json: hashChain.current must be sha256")
    elif current != _proof_hash(packet):
        failures.append("ProofPacket.json: hashChain.current does not verify")


def _validate_done_contract(path: Path, failures: list[str]) -> None:
    text = path.read_text(encoding="utf-8")
    lower = text.lower()
    if "hard and" not in lower and "hard-and" not in lower:
        failures.append("DoneContract.md: must state done is a hard AND")
    if "proofpacket" not in lower:
        failures.append("DoneContract.md: must bind done to ProofPacket")


def _validate_critical_set(
    spec: dict[str, Any],
    proof: dict[str, Any] | None,
    rules: dict[str, Any],
    failures: list[str],
) -> None:
    """3-5 Critical-Must-Work capabilities: declared in SpecPacket, proven GREEN in ProofPacket.
    No seal unless count is in range AND every critical capability is verified GREEN."""
    cfg = rules.get("criticalSet", {})
    min_n = int(cfg.get("min", 3))
    max_n = int(cfg.get("max", 5))
    caps = spec.get("criticalCapabilities", [])
    for msg in check_declared(caps, min_n=min_n, max_n=max_n):
        failures.append(f"SpecPacket.json: {msg}")
    if proof is not None and cfg.get("sealRequiresAllGreen", True):
        for msg in check_sealed(caps, proof.get("criticalResults", [])):
            failures.append(f"ProofPacket.json: {msg}")


def _planned_outward_actions(packets: dict[str, dict[str, Any]]) -> list[str]:
    actions: list[str] = []
    for packet_name in ("SpecPacket.json", "PlanPacket.json", "EvolveRoutePacket.json"):
        packet = packets.get(packet_name, {})
        for field_name in ("plannedOutwardActions", "outwardActions"):
            value = packet.get(field_name, [])
            if isinstance(value, list):
                actions.extend(str(item).lower() for item in value)
            elif value:
                actions.append(str(value).lower())
    return actions


def _validate_gate_d(
    mission_dir: Path,
    packets: dict[str, dict[str, Any]],
    rules: dict[str, Any],
    failures: list[str],
    checked: list[str],
) -> None:
    outward_terms = [str(term).lower() for term in rules.get("gateD", {}).get("outwardActions", [])]
    planned = _planned_outward_actions(packets)
    outward = [
        action for action in planned
        if any(term in action for term in outward_terms)
    ]
    if not outward:
        checked.append("Gate-D: no outward actions planned")
        return

    approval_name = rules.get("gateD", {}).get("approvalFile", "GateDApproval.json")
    approval_path = mission_dir / approval_name
    if not approval_path.exists():
        failures.append(
            "Gate-D: outward actions planned without approval file: "
            + ", ".join(sorted(outward))
        )
        return

    approval = _load_json(approval_path, failures)
    mission_id = packets.get("IntentPacket.json", {}).get("missionId", "")
    expected = f"{rules.get('gateD', {}).get('approvalPrefix', 'APPROVE')} {mission_id}"
    if approval.get("approval") != expected:
        failures.append(f"Gate-D: approval must equal {expected!r}")
    checked.append("Gate-D: approval file checked")


def _scan_for_secret_literals(mission_dir: Path, rules: dict[str, Any], failures: list[str]) -> None:
    patterns = [str(pattern) for pattern in rules.get("secretPatterns", [])]
    for path in sorted(mission_dir.rglob("*")):
        if not path.is_file() or path.name == "GateDApproval.json":
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for pattern in patterns:
            if pattern and pattern in text:
                failures.append(f"{path.relative_to(mission_dir)}: secret-like literal {pattern!r}")


def run_harness(mission_dir: str | Path, rules_path: str | Path | None = None) -> HarnessResult:
    mission_path = Path(mission_dir)
    rules_file = Path(rules_path) if rules_path else _default_rules_path()
    failures: list[str] = []
    warnings: list[str] = []
    checked: list[str] = []

    rules = _load_json(rules_file, failures)
    if not mission_path.exists():
        failures.append(f"mission dir does not exist: {mission_path}")
        return HarnessResult(str(mission_path), "FAIL", checked, failures, warnings)

    packets: dict[str, dict[str, Any]] = {}
    for packet_name in rules.get("packetOrder", []):
        path = mission_path / packet_name
        if not path.exists():
            failures.append(f"{packet_name}: missing")
            continue
        if path.stat().st_size == 0:
            failures.append(f"{packet_name}: empty")
            continue
        checked.append(packet_name)
        if packet_name.endswith(".json"):
            packet = _load_json(path, failures)
            packets[packet_name] = packet
            _required(
                packet,
                rules.get("requiredFields", {}).get(packet_name, []),
                packet_name,
                failures,
            )

    if "QuestionLedgerPacket.json" in packets:
        _validate_question_ledger(packets["QuestionLedgerPacket.json"], rules, failures)
    if "ResearchPacket.json" in packets:
        _validate_research(packets["ResearchPacket.json"], failures)
    if "SpecPacket.json" in packets:
        _validate_spec(packets["SpecPacket.json"], failures)
    if "UXWorkflowPacket.json" in packets:
        _validate_ux(packets["UXWorkflowPacket.json"], rules, failures)
    if "PlanPacket.json" in packets:
        _validate_plan(packets["PlanPacket.json"], rules, failures)
    if "TestPlanPacket.json" in packets:
        _validate_test_plan(packets["TestPlanPacket.json"], failures)
    if "EvolveRoutePacket.json" in packets:
        _validate_evolve(packets["EvolveRoutePacket.json"], rules, failures)
    if "ProofPacket.json" in packets:
        _validate_proof(packets["ProofPacket.json"], failures)
    if "SpecPacket.json" in packets:
        _validate_critical_set(
            packets.get("SpecPacket.json", {}),
            packets.get("ProofPacket.json"),
            rules, failures,
        )

    done_path = mission_path / "DoneContract.md"
    if done_path.exists() and done_path.stat().st_size > 0:
        _validate_done_contract(done_path, failures)

    plan_route = packets.get("PlanPacket.json", {}).get("route")
    evolve_route = packets.get("EvolveRoutePacket.json", {}).get("route")
    if plan_route and evolve_route and plan_route != evolve_route:
        failures.append(
            f"route mismatch: PlanPacket route {plan_route!r} != EvolveRoutePacket route {evolve_route!r}"
        )

    _validate_gate_d(mission_path, packets, rules, failures, checked)
    _scan_for_secret_literals(mission_path, rules, failures)

    status = "PASS" if not failures else "FAIL"
    return HarnessResult(str(mission_path), status, checked, failures, warnings)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="RIG App Studio v1000 process harness")
    parser.add_argument("mission_dir", help="Directory containing mission packet files")
    parser.add_argument("--rules", default=None, help="Override rules JSON path")
    args = parser.parse_args(argv)

    result = run_harness(args.mission_dir, args.rules)
    print(json.dumps(result.to_dict(), indent=2, sort_keys=True))
    return 0 if result.passed else 1


if __name__ == "__main__":
    sys.exit(main())
