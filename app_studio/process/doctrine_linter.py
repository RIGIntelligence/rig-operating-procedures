"""process/doctrine_linter.py — the RIG doctrine linter (Phase 3 enforcement core).

8 named rules that check a repo and/or a mission obeys the RIG way. The linter ORCHESTRATES
existing validators (harness, scan-zone, guard, packet store, card freeze) into one named,
per-rule report — it does NOT re-implement them (DRY; one source of truth per check).

Honesty law (proof.py §): a rule that cannot apply returns SKIP, never a fake PASS. `ok` is
true iff NO rule FAILed (SKIP is acceptable). Every rule is wrapped fail-closed: an exception
becomes FAIL, never a silent pass.

Rules:
  Repo (need repo_root):
    D1 cards-frozen        — artifacts/source-cards match HASHES.json (tamper -> FAIL)
    D2 contract-types      — rules.json packetOrder JSON packets == contracts/v1 PACKET_BY_FILENAME
    D3 no-ai-in-det-zone   — scan-zone over app_studio finds no AI import (reuse checks/)
    D4 no-secrets          — no rules.json secretPattern leaks in scanned app_studio source
  Mission (need mission_dir):
    D5 chain-order-legal   — sealed stages are a valid prefix of packetOrder (Guard)
    D6 chain-hash-verify   — PacketStore.verify_chain() is GREEN (tamper -> FAIL)
    D7 harness-green       — v1000 harness PASSes the mission
    D8 gate-d-dormant      — no planned outward action without a valid Gate-D approval

The linter is the FIRST dogfood: `rigapp doctrine lint --repo .` lints this repo green.
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

from .guard import Guard
from .rules import load_rules, packet_order

PASS, FAIL, SKIP = "PASS", "FAIL", "SKIP"

# app_studio source files that legitimately contain secret-PATTERN strings (the patterns
# themselves, not real secrets) — excluded from the D4 leak scan to avoid false positives.
_D4_EXCLUDE_SUBSTR = (
    "__pycache__",
    "/checks/",                       # scan-zone + harness carry the patterns
    "/process/doctrine_linter.py",
    "/process/rules.py",
    "/gates/g03_no_secrets.py",
    "rig_v1000_rules.json",           # the pattern REGISTRY itself (data, not a leak)
)


@dataclass(frozen=True)
class RuleResult:
    rule_id: str
    name: str
    status: str
    detail: str

    def to_dict(self) -> dict[str, Any]:
        return {"rule": self.rule_id, "name": self.name, "status": self.status, "detail": self.detail}


@dataclass
class LintReport:
    results: list[RuleResult]

    @property
    def ok(self) -> bool:
        return all(r.status != FAIL for r in self.results)

    def failures(self) -> list[RuleResult]:
        return [r for r in self.results if r.status == FAIL]

    def to_dict(self) -> dict[str, Any]:
        return {"ok": self.ok, "rules": [r.to_dict() for r in self.results]}


def _guarded(rule_id: str, name: str, fn) -> RuleResult:
    """Run a rule body fail-closed: it returns (status, detail); any exception -> FAIL."""
    try:
        status, detail = fn()
        return RuleResult(rule_id, name, status, detail)
    except Exception as exc:  # fail-closed — a crashing check is a RED check, never a pass
        return RuleResult(rule_id, name, FAIL, f"check raised: {exc!r}")


# ── repo rules ────────────────────────────────────────────────────────────────────────────
def _extract_card_hashes(hashes: Any) -> dict[str, str]:
    """Pull {relpath_or_name: sha256} out of HASHES.json regardless of list/dict shape."""
    out: dict[str, str] = {}

    def walk(node: Any, key: Optional[str] = None) -> None:
        if isinstance(node, dict):
            if "sha256" in node and isinstance(node["sha256"], str):
                name = node.get("file") or node.get("name") or node.get("path") or key
                if name:
                    out[str(name)] = node["sha256"]
            for k, v in node.items():
                walk(v, k)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(hashes)
    return out


def _rule_cards_frozen(repo: Path):
    cards_dir = repo / "artifacts" / "source-cards"
    hpath = cards_dir / "HASHES.json"
    if not hpath.exists():
        return SKIP, "no artifacts/source-cards/HASHES.json (not a freeze repo)"
    recorded = _extract_card_hashes(json.loads(hpath.read_text(encoding="utf-8")))
    if not recorded:
        return FAIL, "HASHES.json has no recoverable card hashes"
    bad = []
    for name, sha in recorded.items():
        fp = cards_dir / Path(name).name
        if not fp.exists():
            bad.append(f"{name}: missing")
        elif hashlib.sha256(fp.read_bytes()).hexdigest() != sha:
            bad.append(f"{name}: sha mismatch")
    if bad:
        return FAIL, "; ".join(bad)
    return PASS, f"{len(recorded)} cards frozen + intact"


def _rule_contract_types(repo: Path):
    from ..contracts.v1 import PACKET_BY_FILENAME

    order_json = {t for t in packet_order() if t.endswith(".json")}
    typed = set(PACKET_BY_FILENAME.keys())
    if order_json != typed:
        return FAIL, f"packetOrder JSON packets {order_json} != typed {typed}"
    return PASS, f"{len(typed)} packet contracts agree with typed models"


def _rule_no_ai_zone(repo: Path):
    from ..checks.check_no_ai_in_deterministic_zone import run as scan_run

    pkg = repo / "app_studio"
    if not pkg.exists():
        return SKIP, "no app_studio package to scan"
    with contextlib.redirect_stdout(io.StringIO()):
        rc = scan_run(pkg)
    return (PASS, "no AI import in deterministic zone") if rc == 0 else (FAIL, "AI import found in det zone")


# High-specificity credential SHAPES (prefix + real key body / full PEM header). Bare rules.json
# prefixes ("sk-", "AKIA") are deliberately NOT scanned as substrings — they false-match natural
# tokens ("task-", "risk-") and the scanner's own pattern strings + fixtures. These shapes only
# fire on a genuinely key-shaped literal.
_D4_SECRET_SHAPES = (
    re.compile(r"AKIA[0-9A-Z]{16}"),                       # AWS access key id
    re.compile(r"ghp_[A-Za-z0-9]{36}"),                    # GitHub PAT
    re.compile(r"xoxb-[0-9A-Za-z-]{20,}"),                 # Slack bot token
    re.compile(r"sk-[A-Za-z0-9]{20,}"),                    # OpenAI-style key (20+ body, not "sk-task")
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),     # PEM private key
    re.compile(r"\bsupabase_service_role\b"),              # supabase service-role marker
)


def _rule_no_secrets(repo: Path):
    pkg = repo / "app_studio"
    if not pkg.exists():
        return SKIP, "no app_studio package to scan"
    hits: list[str] = []
    for fp in pkg.rglob("*"):
        if not fp.is_file() or fp.suffix not in {".py", ".json", ".yaml", ".yml"}:
            continue
        sp = str(fp)
        if any(x in sp for x in _D4_EXCLUDE_SUBSTR):
            continue
        text = fp.read_text(encoding="utf-8", errors="ignore")
        for rx in _D4_SECRET_SHAPES:
            if rx.search(text):
                hits.append(f"{fp.relative_to(repo)}: {rx.pattern[:24]}")
    if hits:
        return FAIL, "; ".join(sorted(set(hits))[:5])
    return PASS, "no credential-shaped literals in app_studio source"


# ── mission rules ─────────────────────────────────────────────────────────────────────────
def _sealed_stages(mission: Path) -> list[str]:
    from ..contracts.packet_store import PacketStore

    chained = set(PacketStore(mission).packet_names())
    out = []
    for token in packet_order():
        if token.endswith(".json"):
            if token[: -len(".json")] in chained:
                out.append(token)
        elif (mission / token).exists():
            out.append(token)
    return out


def _rule_chain_order(mission: Path):
    order = packet_order()
    sealed = _sealed_stages(mission)
    # sealed must be exactly a contiguous prefix of order (no gap, no reorder)
    if sealed != order[: len(sealed)]:
        return FAIL, f"sealed stages are not a legal prefix: {sealed}"
    return PASS, f"{len(sealed)}/{len(order)} stages in legal order"


def _rule_chain_verify(mission: Path):
    from ..contracts.packet_store import PacketStore

    if not (mission / ".rig" / "packet_chain.json").exists():
        return SKIP, "no packet chain to verify"
    failures = PacketStore(mission).verify_chain()
    if failures:
        return FAIL, "; ".join(failures[:5])
    return PASS, "hash chain verifies"


def _rule_harness_green(mission: Path):
    from ..checks.rig_v1000_harness import run_harness

    result = run_harness(mission)
    if result.status != "PASS":
        return FAIL, "; ".join(result.failures[:5]) or "harness FAIL"
    return PASS, "v1000 harness PASS"


def _rule_gate_d_dormant(mission: Path):
    from .approval import verify_approval

    decision = verify_approval(mission)
    return (PASS, decision.reason) if decision.allowed else (FAIL, decision.reason)


_REPO_RULES = [
    ("D1", "cards-frozen", _rule_cards_frozen),
    ("D2", "contract-types", _rule_contract_types),
    ("D3", "no-ai-in-det-zone", _rule_no_ai_zone),
    ("D4", "no-secrets", _rule_no_secrets),
]
_MISSION_RULES = [
    ("D5", "chain-order-legal", _rule_chain_order),
    ("D6", "chain-hash-verify", _rule_chain_verify),
    ("D7", "harness-green", _rule_harness_green),
    ("D8", "gate-d-dormant", _rule_gate_d_dormant),
]


def lint(repo_root: Optional[Path] = None, mission_dir: Optional[Path] = None) -> LintReport:
    results: list[RuleResult] = []
    for rid, name, fn in _REPO_RULES:
        if repo_root is None:
            results.append(RuleResult(rid, name, SKIP, "no repo_root"))
        else:
            results.append(_guarded(rid, name, lambda fn=fn: fn(Path(repo_root))))
    for rid, name, fn in _MISSION_RULES:
        if mission_dir is None:
            results.append(RuleResult(rid, name, SKIP, "no mission_dir"))
        else:
            results.append(_guarded(rid, name, lambda fn=fn: fn(Path(mission_dir))))
    return LintReport(results)


__all__ = ["RuleResult", "LintReport", "lint", "PASS", "FAIL", "SKIP"]
