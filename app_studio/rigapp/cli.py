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


def _cmd_critical_prove(args) -> int:
    # Prove runs the seal gate (tests + tighter energy + visual). Visual capture needs the
    # Interceptor adapter + a running app; absent that, g12 honestly reports
    # VISUAL_PROOF_UNAVAILABLE (a distinct non-pass), never a fake green. The CLI prove verb
    # is the inspection entry; full automated capture is wired by the EVOLVE runner (Phase 6).
    _emit({
        "ok": False,
        "note": "rigapp critical prove requires a visual-proof adapter (Interceptor) + running app; "
                "run via the EVOLVE seal path. Use the library prove_critical() with a capture_fn "
                "to drive it programmatically.",
    })
    return 2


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
    cp.set_defaults(fn=_cmd_critical_prove)
    return p


def main(argv: Optional[list[str]] = None) -> int:
    args = _build_parser().parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
