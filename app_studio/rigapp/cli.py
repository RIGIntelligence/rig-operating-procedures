"""rigapp/cli.py — mission control CLI (Phase 2 MVS).

A SECOND console entrypoint (`rigapp`), separate from the generator's `app_studio` CLI. It is a
thin wrapper over the library — Mission + Guard + PacketStore + the harness — with no logic of
its own, so the enforcement lives in one place.

    rigapp mission new    --dir DIR --id ID --objective TEXT [--owner OWNER]
    rigapp mission status --dir DIR
    rigapp next           --dir DIR
    rigapp packet seal    --dir DIR --file PACKET.json     # guard-checked, append-only
    rigapp packet verify  --dir DIR                        # verify_chain + v1000 harness

Exit codes: 0 ok · 1 verify failed · 2 refused (bad packet / guard denied).
The slash commands (/rig-mission, /ultraplan, /evolve) wrap these verbs.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

from ..contracts.v1 import PACKET_BY_NAME
from ..mission import GuardDenied, Mission


def _emit(obj: object) -> None:
    print(json.dumps(obj, indent=2, default=str))


def _load_packet_from_file(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    name = data.get("packet")
    model = PACKET_BY_NAME.get(name)
    if model is None:
        raise ValueError(f"unknown packet type {name!r} (expected one of {sorted(PACKET_BY_NAME)})")
    return model.model_validate(data)


def _cmd_mission_new(args) -> int:
    Mission.new(args.dir, args.id, args.objective, owner=args.owner)
    _emit({"ok": True, "mission": args.id, "dir": args.dir})
    return 0


def _cmd_mission_status(args) -> int:
    _emit(Mission(args.dir).state())
    return 0


def _cmd_next(args) -> int:
    _emit(Mission(args.dir).state()["nextAction"])
    return 0


def _cmd_packet_seal(args) -> int:
    mission = Mission(args.dir)
    try:
        packet = _load_packet_from_file(Path(args.file))
    except Exception as exc:  # invalid JSON / unknown type / shape rejected
        _emit({"ok": False, "error": f"invalid packet: {exc}"})
        return 2
    try:
        entry = mission.seal_packet(packet)
    except GuardDenied as exc:
        _emit({"ok": False, "denied": str(exc)})
        return 2
    _emit({"ok": True, "sealed": entry["packet"], "seq": entry["seq"], "next": mission.state()["next"]})
    return 0


def _cmd_packet_verify(args) -> int:
    from ..checks.rig_v1000_harness import run_harness

    mission = Mission(args.dir)
    chain = mission.store.verify_chain()
    harness = run_harness(mission.dir)
    ok = chain == [] and harness.status == "PASS"
    _emit({
        "ok": ok,
        "chain": "GREEN" if chain == [] else chain,
        "harness": harness.status,
        "harnessFailures": harness.failures,
    })
    return 0 if ok else 1


def _cmd_doctrine_lint(args) -> int:
    from pathlib import Path

    from ..process.doctrine_linter import lint

    report = lint(
        repo_root=Path(args.repo) if args.repo else None,
        mission_dir=Path(args.dir) if args.dir else None,
    )
    _emit(report.to_dict())
    return 0 if report.ok else 1


def _cmd_approve(args) -> int:
    from ..process.approval import grant_approval

    decision = grant_approval(args.dir, args.phrase)
    _emit(decision.to_dict())
    return 0 if decision.allowed else 2


def _cmd_doctor(args) -> int:
    from ..process.doctor import doctor

    result = doctor(args.repo or ".")
    _emit(result.to_dict())
    return 0 if result.ok else 1


def _cmd_energy_score(args) -> int:
    from ..energy import score_energy

    counts = {}
    for pair in args.count or []:
        if "=" not in pair:
            _emit({"ok": False, "error": f"bad --count {pair!r}; use feature=N"})
            return 2
        k, v = pair.split("=", 1)
        try:
            counts[k.strip()] = int(v)
        except ValueError:
            _emit({"ok": False, "error": f"bad count value in {pair!r}"})
            return 2
    report = score_energy(
        counts, route=args.route, has_rollback=not args.no_rollback,
        k_factor=args.k_factor, p_floor=args.p_floor,
    )
    _emit(report.to_dict())
    return 0 if report.ok else 1


def _cmd_energy_baseline(args) -> int:
    from ..energy import load_baseline

    b = load_baseline()
    _emit({
        "version": b["version"], "n": b["n"], "provenance": b["provenance"],
        "dropped": b.get("dropped_constant_features", []),
        "features": {f: {"max": m["max"], "model": m["model"], "mean": m["mean"]}
                     for f, m in b.get("features", {}).items()},
    })
    return 0


def _cmd_critical_identify(args) -> int:
    import json as _json

    from ..process.critical_spotlight import identify_critical

    spec_path = Path(args.dir) / "SpecPacket.json"
    if not spec_path.exists():
        _emit({"ok": False, "error": "no SpecPacket.json — identify runs after the spec stage"})
        return 2
    spec = _json.loads(spec_path.read_text(encoding="utf-8"))
    result = identify_critical(spec)
    if result.ok and args.write:
        out = Path(args.dir) / "CriticalProcessPacket.json"
        out.write_text(_json.dumps(result.packet, indent=2) + "\n", encoding="utf-8")
    _emit(result.to_dict())
    return 0 if result.ok else 1


def _cmd_deviate_score(args) -> int:
    import json as _json

    from ..deviate import run_des

    features: dict = {}
    if args.features:
        features = _json.loads(Path(args.features).read_text(encoding="utf-8"))
    res = run_des(features, mission_id=args.mission_id, tier=args.tier, mode=args.mode,
                  patent_verdict=args.patent_verdict)
    _emit(res.to_dict())
    return 0 if res.ok else 1


def _cmd_deviate_engines(args) -> int:
    from ..deviate import ALL_ENGINES

    _emit({
        "count": len(ALL_ENGINES),
        "layers": {
            "cognitive": [e.name for e in ALL_ENGINES if e.layer == "cognitive"],
            "nature": [e.name for e in ALL_ENGINES if e.layer == "nature"],
            "physics": [e.name for e in ALL_ENGINES if e.layer == "physics"],
        },
    })
    return 0


def _cmd_run_full(args) -> int:
    """Drive a mission through the full IQRSQPI v3 loop, sealing every gate.

    With ``--serve DIR`` (a built app dir) or ``--app-url URL``, CPS-prove drives a real
    headless browser to that URL and captures a genuine screenshot, so the loop can reach a
    VERIFIED seal. Without a real app, visual proof is honestly UNAVAILABLE → exit 81 (a
    distinct non-pass), never a fake 0.
    """
    from ..process.iqrsqpi import run_loop

    capture_fn = None
    target_base = args.app_url
    server_cm = None
    if target_base is None and args.serve:
        from ..process.playwright_capture import serve_dir

        server_cm = serve_dir(args.serve)
        target_base = server_cm.__enter__()
    if target_base:
        from ..process.playwright_capture import playwright_capture

        capture_fn = playwright_capture

    try:
        report = run_loop(args.dir, capture_fn=capture_fn, target_base=target_base)
    finally:
        if server_cm is not None:
            server_cm.__exit__(None, None, None)

    _emit(report.to_dict())
    # Exit 0 only on a fully verified seal. A loop that enforced every gate but could not capture
    # visual proof exits 81 (distinct), never 0 — honest non-pass, never a fake green.
    if report.sealed_and_verified:
        return 0
    cps_prove = report.gates.get("cps_prove", {})
    if cps_prove.get("status") == "visual_proof_unavailable":
        return 81
    return 1


def _cmd_critical_prove(args) -> int:
    """Run the critical seal gate end-to-end: tests + tighter energy + REAL visual proof.

    Visual proof is a real headless-Chromium screenshot of the running app — either an
    already-running ``--app-url`` or a built dir served by ``--serve`` (e.g. a generated
    app's ``dist/``). With neither, capture is honestly UNAVAILABLE → g12 reports
    VISUAL_PROOF_UNAVAILABLE (exit 81), never a fake green. Tests come from
    ProofPacket.criticalResults (verified-not-counted); a missing result blocks (False).
    Exit: 0 sealed · 1 blocked · 2 bad input · 81 visual proof unavailable.
    """
    import json as _json

    from ..gates.g12_critical_visual import g12_gate_result
    from ..process.critical_spotlight import identify_critical, prove_critical
    from ..process.visual_proof import VisualProofRequest, capture_visual_proof

    mission = Path(args.dir)

    # Critical packet: use a written CriticalProcessPacket if present, else derive from the spec.
    cpp_path = mission / "CriticalProcessPacket.json"
    if cpp_path.exists():
        packet = _json.loads(cpp_path.read_text(encoding="utf-8"))
    else:
        spec_path = mission / "SpecPacket.json"
        if not spec_path.exists():
            _emit({"ok": False, "error": "no CriticalProcessPacket.json or SpecPacket.json in mission dir"})
            return 2
        idres = identify_critical(_json.loads(spec_path.read_text(encoding="utf-8")))
        if not idres.ok:
            _emit({"ok": False, "error": "identify failed", "failures": list(idres.failures)})
            return 1
        packet = idres.packet
    processes = packet.get("processes", [])

    # Tests: ProofPacket.criticalResults (verified-not-counted). Missing id → False (honest block).
    results_by_id: dict[str, bool] = {}
    pp_path = mission / "ProofPacket.json"
    if pp_path.exists():
        for r in _json.loads(pp_path.read_text(encoding="utf-8")).get("criticalResults", []):
            results_by_id[r["id"]] = bool(r.get("passed"))

    # Visual: drive a real browser. Resolve a target URL (already-running, or serve a built dir).
    capture_fn = None
    target_base = args.app_url
    server_cm = None
    if target_base is None and args.serve:
        from ..process.playwright_capture import serve_dir

        server_cm = serve_dir(args.serve)
        target_base = server_cm.__enter__()
    if target_base:
        from ..process.playwright_capture import playwright_capture

        capture_fn = playwright_capture

    visual_by_id = {}
    try:
        for proc in processes:
            pid = proc["id"]
            req = VisualProofRequest(
                process_id=pid,
                target=target_base or "",
                steps=(proc.get("why_critical", ""),),
            )
            visual_by_id[pid] = capture_visual_proof(req, mission, capture_fn)
    finally:
        if server_cm is not None:
            server_cm.__exit__(None, None, None)

    # Energy counts per process (tighter p_floor inside prove_critical). Honest default: {}.
    observed_counts_by_id = {p["id"]: {} for p in processes}

    res = prove_critical(
        packet,
        results_by_id=results_by_id,
        observed_counts_by_id=observed_counts_by_id,
        visual_by_id=visual_by_id,
        mission_dir=mission,
        route=packet.get("route"),
        has_rollback=True,
    )
    gr = g12_gate_result(res.report, bound_to=str(mission))
    out = res.to_dict()
    out["exitCode"] = gr.exit_code
    out["visual"] = {pid: v.to_dict() for pid, v in visual_by_id.items()}
    _emit(out)
    return gr.exit_code


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="rigapp", description="RIG Operating Procedures mission control")
    sub = p.add_subparsers(dest="group", required=True)

    mp = sub.add_parser("mission", help="create / inspect a mission")
    msub = mp.add_subparsers(dest="cmd", required=True)
    n = msub.add_parser("new", help="create a new mission dir")
    n.add_argument("--dir", required=True)
    n.add_argument("--id", required=True)
    n.add_argument("--objective", required=True)
    n.add_argument("--owner", default="RIG")
    n.set_defaults(fn=_cmd_mission_new)
    st = msub.add_parser("status", help="derived mission state")
    st.add_argument("--dir", required=True)
    st.set_defaults(fn=_cmd_mission_status)

    nx = sub.add_parser("next", help="next legal stage + command")
    nx.add_argument("--dir", required=True)
    nx.set_defaults(fn=_cmd_next)

    pk = sub.add_parser("packet", help="seal / verify packets")
    psub = pk.add_subparsers(dest="cmd", required=True)
    sl = psub.add_parser("seal", help="guard-checked, append-only seal of one packet file")
    sl.add_argument("--dir", required=True)
    sl.add_argument("--file", required=True)
    sl.set_defaults(fn=_cmd_packet_seal)
    vf = psub.add_parser("verify", help="verify_chain + v1000 harness")
    vf.add_argument("--dir", required=True)
    vf.set_defaults(fn=_cmd_packet_verify)

    dl = sub.add_parser("doctrine", help="doctrine linter")
    dlsub = dl.add_subparsers(dest="cmd", required=True)
    ln = dlsub.add_parser("lint", help="lint a repo and/or mission against the RIG doctrine")
    ln.add_argument("--repo", default=None, help="repo root to lint (repo rules D1-D4)")
    ln.add_argument("--dir", default=None, help="mission dir to lint (mission rules D5-D8)")
    ln.set_defaults(fn=_cmd_doctrine_lint)

    ap = sub.add_parser("approve", help="grant a Gate-D approval (typed exact phrase, no bypass)")
    ap.add_argument("--dir", required=True)
    ap.add_argument("--phrase", required=True, help='exactly "APPROVE <missionId>"')
    ap.set_defaults(fn=_cmd_approve)

    dr = sub.add_parser("doctor", help="enforcement-OS health check")
    dr.add_argument("--repo", default=None)
    dr.set_defaults(fn=_cmd_doctor)

    en = sub.add_parser("energy", help="Calibration-v2 energy gate")
    ensub = en.add_subparsers(dest="cmd", required=True)
    es = ensub.add_parser("score", help="score observed counts against the frozen baseline")
    es.add_argument("--count", action="append", metavar="feature=N",
                    help="observed count, e.g. --count pages=4 --count integrations=2")
    es.add_argument("--route", default=None, help="EVOLVE route (B1-B4) for boolean hard rules")
    es.add_argument("--no-rollback", action="store_true", help="declare no rollback point")
    es.add_argument("--k-factor", type=float, default=3.0)
    es.add_argument("--p-floor", type=float, default=0.01)
    es.set_defaults(fn=_cmd_energy_score)
    eb = ensub.add_parser("baseline", help="show the frozen versioned baseline")
    eb.set_defaults(fn=_cmd_energy_baseline)

    cr = sub.add_parser("critical", help="Critical Process Spotlight (identify / prove)")
    crsub = cr.add_subparsers(dest="cmd", required=True)
    ci = crsub.add_parser("identify", help="SpecPacket 3-5 critical capabilities -> CriticalProcessPacket")
    ci.add_argument("--dir", required=True)
    ci.add_argument("--write", action="store_true", help="write CriticalProcessPacket.json")
    ci.set_defaults(fn=_cmd_critical_identify)
    cp = crsub.add_parser("prove", help="run the critical seal gate (tests + tighter energy + visual)")
    cp.add_argument("--dir", required=True)
    cp.add_argument("--serve", default=None,
                    help="serve this built dir (must contain index.html) and screenshot it")
    cp.add_argument("--app-url", default=None,
                    help="screenshot this already-running URL instead of serving a dir")
    cp.set_defaults(fn=_cmd_critical_prove)

    rn = sub.add_parser("run", help="run the IQRSQPI v3 control loop")
    rnsub = rn.add_subparsers(dest="cmd", required=True)
    rf = rnsub.add_parser("full", help="drive a mission through I→Q⇄R→S→CPS→Q(energy)→P→I2")
    rf.add_argument("--dir", required=True)
    rf.add_argument("--serve", default=None,
                    help="serve this built app dir (index.html) so CPS-prove screenshots it for real")
    rf.add_argument("--app-url", default=None,
                    help="point CPS-prove at this already-running URL instead of serving a dir")
    rf.set_defaults(fn=_cmd_run_full)

    dv = sub.add_parser("deviate", help="Deviate Engine System (40-engine quality gate)")
    dvsub = dv.add_subparsers(dest="cmd", required=True)
    ds = dvsub.add_parser("score", help="score an artifact's features through the DES")
    ds.add_argument("--features", default=None,
                    help="path to a JSON map {engineName: {feature: 0-100}} (omit → all 0)")
    ds.add_argument("--tier", default="client",
                    choices=["internal_note", "internal_artifact", "client", "published", "doctrine", "civilization"])
    ds.add_argument("--mode", default="doctrine", choices=["quick", "standard", "doctrine"])
    ds.add_argument("--patent-verdict", default="not_required")
    ds.add_argument("--mission-id", default=None)
    ds.set_defaults(fn=_cmd_deviate_score)
    de = dvsub.add_parser("engines", help="list the canonical 40-engine roster by layer")
    de.set_defaults(fn=_cmd_deviate_engines)
    return p


def main(argv: Optional[list[str]] = None) -> int:
    args = _build_parser().parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
