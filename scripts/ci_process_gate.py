#!/usr/bin/env python3
"""scripts/ci_process_gate.py — CI / Workflow Gate (Process Enforcement Layer §9).

Make Git/CI enforce the RIG packet chain: a mission may not merge unless its chain is complete,
hash-valid, harness-PASS, and (when provenance is recorded) not self-verified. Run in CI per mission:

    python3 scripts/ci_process_gate.py --mission missions/m1

Exit 0 = all hard checks pass. Exit 1 = a hard check failed. Checks that need data not present in the
mission dir (git diff for file→chunk mapping; provenance.json for self-verify) report a DISTINCT
SKIP — never a fake pass. A SKIP does not fail CI by itself, but it is printed so the gap is visible.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# allow running from repo root without install
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app_studio.mission.mission import Mission                       # noqa: E402
from app_studio.checks.rig_v1000_harness import run_harness          # noqa: E402

PASS, FAIL, SKIP = "PASS", "FAIL", "SKIP"


def _check(name: str, status: str, detail: str) -> dict:
    return {"check": name, "status": status, "detail": detail}


def run_gate(mission_dir: str | Path) -> tuple[int, list[dict]]:
    md = Path(mission_dir)
    results: list[dict] = []

    if not (md / "mission.json").exists():
        results.append(_check("mission_exists", FAIL, "mission.json missing"))
        return 1, results
    results.append(_check("mission_exists", PASS, "mission.json present"))

    m = Mission(md)
    st = m.state()
    sealed = set(st["sealedStages"])

    for token, label in (("DoneContract.md", "done_contract_exists"),
                         ("PlanPacket.json", "plan_packet_exists"),
                         ("ProofPacket.json", "proof_packet_sealed")):
        present = token in sealed
        results.append(_check(label, PASS if present else FAIL,
                              f"{token} {'sealed' if present else 'MISSING'}"))

    # plan-before-code ordering
    order = st["sealedStages"]
    if "PlanPacket.json" in order and "ProofPacket.json" in order:
        ok = order.index("PlanPacket.json") < order.index("ProofPacket.json")
        results.append(_check("plan_before_proof", PASS if ok else FAIL,
                              "PlanPacket precedes ProofPacket" if ok else "proof sealed before plan"))

    # hash chain valid
    chain_ok = st["chainOk"]
    results.append(_check("hash_chain_valid", PASS if chain_ok else FAIL,
                          "chain verifies" if chain_ok else f"chain failures: {st['chainFailures']}"))

    # harness (grill >=3, critical all green, packet order)
    harness = run_harness(md)
    results.append(_check("v1000_harness", PASS if harness.status == "PASS" else FAIL,
                          f"harness {harness.status}; failures={harness.failures}"))

    # self-verify (only if provenance recorded — else honest SKIP)
    prov_path = md / "provenance.json"
    if prov_path.exists():
        from app_studio.gates.g11_self_verify import Provenance, check_self_verify
        p = json.loads(prov_path.read_text(encoding="utf-8"))
        r = check_self_verify(Provenance(generator=p.get("generator", ""), verifier=p.get("verifier", ""),
                                         reviewer=p.get("reviewer"), tier=p.get("tier", "client")))
        results.append(_check("no_self_verify", PASS if r.ok else FAIL, r.detail))
    else:
        results.append(_check("no_self_verify", SKIP, "no provenance.json — cannot check Generator≠Verifier"))

    # file→chunk mapping needs a git diff scope; honest SKIP in the generic gate
    results.append(_check("file_chunk_mapping", SKIP,
                          "needs git diff scope (run g10_file_boundary in the chunk pipeline)"))

    exit_code = 1 if any(r["status"] == FAIL for r in results) else 0
    return exit_code, results


def main() -> int:
    ap = argparse.ArgumentParser(description="RIG CI process gate")
    ap.add_argument("--mission", required=True, help="mission directory")
    ap.add_argument("--json", action="store_true", help="emit JSON")
    args = ap.parse_args()
    code, results = run_gate(args.mission)
    if args.json:
        print(json.dumps({"ok": code == 0, "results": results}, indent=2))
    else:
        for r in results:
            print(f"[{r['status']:4}] {r['check']}: {r['detail']}")
        print(f"\nCI process gate: {'PASS' if code == 0 else 'FAIL'}")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
