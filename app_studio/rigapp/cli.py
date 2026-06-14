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


def _cmd_energy_plan(args) -> int:
    from ..planforge.bridge import bridge_energy

    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    res = bridge_energy(plan)
    _emit(res.to_dict())
    return 0 if res.ok else 1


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


def _cmd_enforce(args) -> int:
    from ..process.enforce import enforce_mission

    rep = enforce_mission(args.dir)
    _emit(rep.to_dict())
    return 0 if rep.ok else 1


def _cmd_process(args) -> int:
    from ..process.governance import REQUIRED_BY_ROUTE, check_governance, governance_gate_result

    if args.cmd == "required":
        _emit({"route": args.route, "required": sorted(REQUIRED_BY_ROUTE.get(args.route, set()))})
        return 0
    packets = []
    for path in args.packet or []:
        packets.append(json.loads(Path(path).read_text(encoding="utf-8")))
    rep = check_governance(packets, route=args.route)
    out = rep.to_dict()
    out["exitCode"] = governance_gate_result(rep).exit_code
    _emit(out)
    return 0 if rep.ok else 1


def _cmd_evolve_route(args) -> int:
    from ..evolve import ChangeSignals, resolve_route

    raw = json.loads(Path(args.signals).read_text(encoding="utf-8")) if args.signals else {}
    known = {f.name for f in __import__("dataclasses").fields(ChangeSignals)}
    sig = ChangeSignals(**{k: v for k, v in raw.items() if k in known})
    route = resolve_route(sig)
    _emit(route.to_dict())
    return 0 if route.ok else 2


def _cmd_evolve_pipeline(args) -> int:
    from ..evolve import descriptor

    _emit(descriptor(args.profile))
    return 0


def _cmd_verify_boundaries(args) -> int:
    from ..gates.g10_file_boundary import FileBoundary, check_file_boundary, g10_gate_result

    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    rep = check_file_boundary(
        spec.get("changedFiles", []),
        FileBoundary(tuple(spec.get("allowed", [])), tuple(spec.get("forbidden", []))),
        added_lines=spec.get("addedLines", []), chunk_map=spec.get("chunkMap"),
    )
    out = rep.to_dict()
    out["exitCode"] = g10_gate_result(rep).exit_code
    _emit(out)
    return 0 if rep.ok else 1


def _cmd_replay(args) -> int:
    from ..process import replay

    if args.cmd == "create":
        inputs = json.loads(Path(args.inputs).read_text(encoding="utf-8")) if args.inputs else {}
        fx = replay.create_fixture(args.failure_class, args.description or "", inputs=inputs,
                                   replay_dir=args.dir)
        _emit(fx.to_dict())
        return 0
    if args.cmd == "list":
        _emit([fx.to_dict() for fx in replay.list_fixtures(args.dir)])
        return 0
    results = replay.run_all(args.dir)
    _emit([r.to_dict() for r in results])
    return 0 if all(r.held for r in results) else 1


def _cmd_prompt(args) -> int:
    from ..process import prompt_registry as pr

    reg = pr.load_registry(args.registry)
    if args.cmd == "validate":
        rep = pr.validate(reg)
        _emit(rep.to_dict())
        return 0 if rep.ok else 1
    if args.cmd == "promote":
        pr.promote(reg, args.id, args.version)
        pr.save_registry(reg, args.registry)
        _emit({"ok": True, "promoted": args.id, "version": args.version})
        return 0
    pr.rollback(reg, args.id)
    pr.save_registry(reg, args.registry)
    _emit({"ok": True, "rolledBack": args.id, "to": reg["prompts"][args.id]["current"]})
    return 0


def _cmd_metrics(args) -> int:
    from ..process.metrics import compute_longitudinal, compute_metrics, write_dashboard

    if getattr(args, "longitudinal", False):
        rep = compute_longitudinal(list(args.mission or []), replay_dir=args.replay_dir)
        _emit(rep.to_dict())
        return 0
    rep = compute_metrics(list(args.mission or []))
    jp, mp = write_dashboard(rep, out_dir=args.out)
    out = rep.to_dict()
    out["wrote"] = [str(jp), str(mp)]
    _emit(out)
    return 0


def _cmd_backup(args) -> int:
    from ..process import backup as bk

    if args.cmd == "create":
        res = bk.create_backup(args.repo, args.out)
        _emit({"ok": True, "archive": res.archive, "fileCount": res.file_count,
               "manifestSha256": res.manifest_sha256})
        return 0
    if args.cmd == "verify":
        v = bk.verify_backup(args.archive)
        _emit(v.to_dict())
        return 0 if v.ok else 1
    if getattr(args, "force", False):
        res = bk.restore_backup(args.archive, args.dest, force=True)
        _emit({"ok": True, "dryRun": False, **res.to_dict()})
        return 0
    would = bk.restore_dry_run(args.archive, args.dest)
    _emit({"ok": True, "dryRun": True, "wouldWrite": would,
           "note": "dry-run (default). Re-run with --force to actually write files."})
    return 0


def _cmd_deviate_score_text(args) -> int:
    from ..deviate.score_text import score_text

    text = Path(args.file).read_text(encoding="utf-8")
    out = score_text(text, tier=args.tier, mode=args.mode, use_llm=args.llm)
    out.pop("extractedFeatures", None) if args.brief else None
    _emit(out)
    return 0 if out["status"] == "pass" else 1


def _cmd_deviate_outcome(args) -> int:
    from ..deviate.outcome_observer import OutcomeRecord, observe, record_prediction, record_realized

    if args.cmd == "record":
        record_prediction(OutcomeRecord(args.mission, args.artifact, predicted_rig_l=args.rigl,
                                        tier=args.tier), ledger_dir=args.dir)
        _emit({"ok": True, "recorded": {"mission": args.mission, "artifact": args.artifact,
                                        "predictedRigL": args.rigl}})
        return 0
    if args.cmd == "realize":
        matched = record_realized(args.mission, args.artifact, args.realized, ledger_dir=args.dir)
        _emit({"ok": matched, "matched": matched})
        return 0 if matched else 1
    _emit(observe(args.dir).to_dict())
    return 0


def _cmd_deviate_corpus(args) -> int:
    from ..deviate.baseline_corpus import GENERIC_EXEMPLARS, build_corpus, freeze_corpus, load_corpus
    from statistics import median

    if args.cmd == "refresh":
        snap = freeze_corpus()
        _emit({"ok": True, "refroze": True, "engines": len(snap["engines"]),
               "exemplars": snap["nPerEngine"]})
        return 0
    corpus = load_corpus() or build_corpus()
    summary = {name: {"median": round(median(s), 2), "min": round(min(s), 1), "max": round(max(s), 1)}
               for name, s in sorted(corpus.items())}
    _emit({"engines": len(corpus), "exemplarTypes": list(GENERIC_EXEMPLARS), "perEngine": summary})
    return 0


def _cmd_deviate_amplify(args) -> int:
    from ..deviate.amplifiers import run_des2

    evidence = json.loads(Path(args.evidence).read_text(encoding="utf-8"))
    res = run_des2(evidence, tier=args.tier)
    _emit(res.to_dict())
    return 0 if res.ok else 1


def _cmd_deviate_hook(args) -> int:
    from ..deviate import hooks

    payload = json.loads(Path(args.payload).read_text(encoding="utf-8")) if args.payload else {}
    if args.name == "cron":
        out = hooks.cron()
    else:
        features = payload.pop("features", payload.pop("featuresByEngine", {}))
        out = getattr(hooks, args.name)(features, **payload)
    _emit(out)
    return 0 if not out.get("block", False) else 1


def _cmd_studio_generate(args) -> int:
    """Generate a scaffold app from a plain-English spec (Gap #7: standalone AI lift CLI).

    Usage:
        rigapp studio generate "A task management app..." --output ./my-app
        rigapp studio generate "..." --output ./my-app --ai        # AI lift (needs ANTHROPIC_API_KEY)
        rigapp studio generate "..." --output ./my-app --archetype dashboard
    """
    from pathlib import Path as _Path

    from ..agents.spec_parser import parse
    from ..agents.route_builder import build as route_build
    from ..agents.scaffold_generator import create as scaffold_create

    spec_text = args.spec.strip()
    output_dir = _Path(args.output)

    baseline = parse(spec_text)

    # Apply AI lift if requested
    receipt: dict = {"status": "skipped"}
    if args.ai:
        from ..agents.spec_lift import lift_spec
        spec, receipt = lift_spec(spec_text, baseline)
    else:
        spec = baseline

    # Scaffold the full project (package.json, vite config, CSS tokens, etc.)
    output_dir.mkdir(parents=True, exist_ok=True)
    scaffold_files = scaffold_create(spec, output_dir)

    # Generate route files (App.tsx + per-page .tsx with RAG grounding)
    route_files = route_build(spec, output_dir)

    all_files = [f for f in (scaffold_files + route_files) if f]

    _emit({
        "ok": True,
        "app": spec.name,
        "pages": len(spec.pages),
        "filesWritten": len(all_files),
        "outputDir": str(output_dir),
        "aiLift": receipt,
    })
    return 0


def _cmd_corpus_build(args) -> int:
    """Build the RAG corpus from scrapers and sync Recall vault to Supabase.

    Sources are dispatched through the corpus_sources registry (one entry per
    source) instead of hardcoded if-blocks, so adding a source is a registry
    edit, not a CLI edit. Requested sources run in the registry's defined order;
    unknown source names are reported rather than silently ignored.
    """
    from ..scrapers.registry import CORPUS_SOURCES

    requested = [s.strip() for s in (args.sources or "").split(",") if s.strip()]
    result: dict = {"ok": True, "sources": {}}

    for name in CORPUS_SOURCES:  # registry order is the build order
        if name not in requested:
            continue
        result["sources"][name] = CORPUS_SOURCES[name].run(args)

    # Surface any requested-but-unknown sources instead of dropping them.
    for name in requested:
        if name not in CORPUS_SOURCES:
            result["sources"][name] = {"status": "unknown_source"}

    _emit(result)
    return 0


def _cmd_corpus_status(args) -> int:
    """Show corpus status: row counts, DB availability, Recall vault count.

    p1-gev-intake adds the promotion-rate telemetry: `by_status` (GROUP BY status)
    and `promotion_rate` (promoted / total scored) — the HEADLINE metric. Volume
    counts stay as secondary telemetry.
    """
    from ..db import is_available
    from ..recall.sync import count_in_db
    from ..scrapers.writer import count_patterns, count_by_status
    from ..corpus.telemetry import promotion_rate
    from ..rag.corpus import PATTERNS as STATIC_PATTERNS

    db_ok = is_available()
    by_status = count_by_status() if db_ok else {}
    status = {
        "db_available": db_ok,
        "static_corpus_patterns": len(STATIC_PATTERNS),
        "supabase_rag_patterns": count_patterns() if db_ok else -1,
        "supabase_recall_vault": count_in_db() if db_ok else -1,
        "supabase_by_source": {},
        # Promotion telemetry: promotion_rate is the headline, by_status the volume.
        "by_status": by_status,
        "promotion_rate": round(promotion_rate(by_status), 6),
    }
    if db_ok:
        from ..scrapers.registry import source_names
        for src in source_names():
            n = count_patterns(src)
            if n > 0:
                status["supabase_by_source"][src] = n
    _emit(status)
    return 0


def _cmd_db_migrate(args) -> int:
    """Forward-only migration runner: apply migrations/000*.sql idempotently.

    `--status` reports applied vs pending WITHOUT applying anything (read-only).
    Otherwise it applies all PENDING migrations, transaction-per-file, recording
    each in schema_migrations. OFFLINE (no DB) = clean no-op, exit 0.

    NOTHING is applied to a live DB unless JIB_DATABASE_URL is set AND a human
    runs this verb — the same Gate-D posture as every outward action. With the env
    var unset this is always an offline no-op.
    """
    from ..db import get_conn
    from .. import migrations

    conn = get_conn()
    try:
        if getattr(args, "status", False):
            out = migrations.status(conn)
            _emit(out)
            return 0
        out = migrations.migrate(conn)
        _emit(out)
        return int(out.get("exit_code", 0))
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass


def _cmd_corpus_fill(args) -> int:
    """Fill the corpus: run enabled sources scrape->stage->score->promote.

    `--dry-run` scrapes + scores but writes NOTHING (reports would_stage /
    would_promote). `--source NAME` filters to one source. Live promotion requires
    a Gate-D approval phrase (--approval "APPROVE <missionId>"); without it nothing
    promotes. OFFLINE (no DB) reports an offline no-op.

    HARD DEFAULT: with no JIB_DATABASE_URL this is an offline no-op. A live fill is
    a deliberate, separately-approved Gate-D action.
    """
    from ..db import get_conn
    from ..corpus import fill as corpus_fill

    conn = get_conn()
    if conn is None and not getattr(args, "dry_run", False):
        _emit({"ok": True, "offline": True, "note": "no DB — live fill is a no-op"})
        return 0

    archetypes = [
        a.strip() for a in (getattr(args, "archetypes", "") or "").split(",") if a.strip()
    ] or None
    try:
        sources = corpus_fill.cli_sources(
            conn, archetypes=archetypes, repos=getattr(args, "repos", "") or "")
        report = corpus_fill.fill(
            sources,
            conn,
            mission_id=getattr(args, "mission", "") or "",
            approval=getattr(args, "approval", None),
            dry_run=bool(getattr(args, "dry_run", False)),
            only=getattr(args, "source", None) or None,
        )
        _emit(report)
        return 0
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass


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
    ep = ensub.add_parser("plan", help="PLANFORGE energy-bridge: score a real PlanPacket (structural + counts)")
    ep.add_argument("--plan", required=True, help="path to a PlanPacket JSON")
    ep.set_defaults(fn=_cmd_energy_plan)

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
    dou = dvsub.add_parser("outcome", help="§8 outcome observer — predicted-vs-realized Brier loop")
    dousub = dou.add_subparsers(dest="cmd", required=True)
    dor = dousub.add_parser("record", help="record a prediction (RIG-L) for an artifact")
    dor.add_argument("--dir", default="."); dor.add_argument("--mission", required=True)
    dor.add_argument("--artifact", required=True); dor.add_argument("--rigl", type=float, required=True)
    dor.add_argument("--tier", default="client"); dor.set_defaults(fn=_cmd_deviate_outcome)
    dre = dousub.add_parser("realize", help="attach a realized outcome (1 held / 0 failed)")
    dre.add_argument("--dir", default="."); dre.add_argument("--mission", required=True)
    dre.add_argument("--artifact", required=True); dre.add_argument("--realized", type=int, required=True, choices=[0, 1])
    dre.set_defaults(fn=_cmd_deviate_outcome)
    dob = dousub.add_parser("observe", help="aggregate Brier + drift signal")
    dob.add_argument("--dir", default="."); dob.set_defaults(fn=_cmd_deviate_outcome)

    dco = dvsub.add_parser("corpus", help="the real per-engine baseline corpus (show / refresh)")
    dcosub = dco.add_subparsers(dest="cmd", required=True)
    dcosub.add_parser("show").set_defaults(fn=_cmd_deviate_corpus)
    dcosub.add_parser("refresh", help="rebuild + re-freeze the corpus from current exemplars").set_defaults(fn=_cmd_deviate_corpus)
    dst = dvsub.add_parser("score-text", help="score a raw TEXT artifact through the DES (deterministic)")
    dst.add_argument("--file", required=True, help="path to the artifact text/markdown")
    dst.add_argument("--tier", default="client",
                     choices=["internal_note", "internal_artifact", "client", "published", "doctrine", "civilization"])
    dst.add_argument("--mode", default="standard", choices=["quick", "standard", "doctrine"])
    dst.add_argument("--brief", action="store_true", help="omit the extracted-features audit trail")
    dst.add_argument("--llm", action="store_true",
                     help="use the live LLM extractor (Ollama); honest fallback to deterministic on failure")
    dst.set_defaults(fn=_cmd_deviate_score_text)
    da = dvsub.add_parser("amplify", help="DES² 5-amplifier overlay over an artifact's evidence")
    da.add_argument("--evidence", required=True, help="path to amplifier-evidence JSON")
    da.add_argument("--tier", default="client",
                    choices=["internal_note", "internal_artifact", "client", "published", "doctrine", "civilization"])
    da.set_defaults(fn=_cmd_deviate_amplify)
    dh = dvsub.add_parser("hook", help="run a Hermes hook (completion_scorer/circuit_breaker/...)")
    dh.add_argument("name", choices=["completion_scorer", "circuit_breaker", "adversarial_review",
                                     "cron", "kanban_event"])
    dh.add_argument("--payload", default=None, help="path to the hook payload JSON")
    dh.set_defaults(fn=_cmd_deviate_hook)

    # ── studio generate (Gap #7 — standalone AI lift CLI) ─────────────────────────────────
    sg = sub.add_parser("studio", help="App Studio scaffold generator")
    sgsub = sg.add_subparsers(dest="cmd", required=True)
    sgg = sgsub.add_parser("generate", help="generate a scaffold app from a plain-English spec")
    sgg.add_argument("spec", help="plain-English app description (quoted string)")
    sgg.add_argument("--output", required=True, help="target directory to write the scaffold into")
    sgg.add_argument("--ai", action="store_true",
                     help="run AI lift (spec_lift) on the parsed spec (requires ANTHROPIC_API_KEY)")
    sgg.add_argument("--archetype", default=None,
                     help="override page archetype for all pages (dashboard, datatable, kanban, settings, auth)")
    sgg.set_defaults(fn=_cmd_studio_generate)

    # ── enforce (the executable-path aggregator) ───────────────────────────────────────────
    enf = sub.add_parser("enforce", help="run EVERY applicable gate over a mission → one verdict")
    enf.add_argument("--dir", required=True, help="mission directory")
    enf.set_defaults(fn=_cmd_enforce)

    # ── governance (P1 missing processes) ──────────────────────────────────────────────────
    pc = sub.add_parser("process", help="P1 governance gate (ADR/ThreatModel/Release/Observability)")
    pcsub = pc.add_subparsers(dest="cmd", required=True)
    pck = pcsub.add_parser("check", help="presence (route) + completeness of governance packets")
    pck.add_argument("--route", required=True, choices=["B1", "B2", "B3", "B4", "hotfix"])
    pck.add_argument("--packet", action="append", help="path to a governance packet JSON (repeatable)")
    pck.set_defaults(fn=_cmd_process)
    pcr = pcsub.add_parser("required", help="list governance packets a route requires")
    pcr.add_argument("--route", required=True, choices=["B1", "B2", "B3", "B4", "hotfix"])
    pcr.set_defaults(fn=_cmd_process)

    # ── EVOLVE router ──────────────────────────────────────────────────────────────────────
    ev = sub.add_parser("evolve", help="EVOLVE build-loop router (B1-B4/hotfix from build energy)")
    evsub = ev.add_subparsers(dest="cmd", required=True)
    er = evsub.add_parser("route", help="resolve the risk profile + gate-set from change signals")
    er.add_argument("--signals", default=None, help="path to a ChangeSignals JSON (omit → trivial)")
    er.set_defaults(fn=_cmd_evolve_route)
    epi = evsub.add_parser("pipeline", help="show the V1-V4/hotfix pipeline descriptor for a profile")
    epi.add_argument("--profile", required=True, choices=["B1", "B2", "B3", "B4", "hotfix"])
    epi.set_defaults(fn=_cmd_evolve_pipeline)

    # ── verify boundaries (g10) ────────────────────────────────────────────────────────────
    vf = sub.add_parser("verify", help="file-boundary + chain verification")
    vfsub = vf.add_subparsers(dest="cmd", required=True)
    vb = vfsub.add_parser("boundaries", help="g10: a chunk's diff stayed within its declared files")
    vb.add_argument("--spec", required=True,
                    help="JSON {changedFiles, allowed, forbidden, addedLines?, chunkMap?}")
    vb.set_defaults(fn=_cmd_verify_boundaries)

    # ── replay (failure → regression) ──────────────────────────────────────────────────────
    rp = sub.add_parser("replay", help="failure→regression fixtures (create/list/run)")
    rpsub = rp.add_subparsers(dest="cmd", required=True)
    rc = rpsub.add_parser("create")
    rc.add_argument("--dir", default="replay")
    rc.add_argument("--failure-class", required=True)
    rc.add_argument("--description", default="")
    rc.add_argument("--inputs", default=None, help="path to the known-bad input JSON")
    rc.set_defaults(fn=_cmd_replay)
    rl = rpsub.add_parser("list")
    rl.add_argument("--dir", default="replay")
    rl.set_defaults(fn=_cmd_replay)
    rr = rpsub.add_parser("run", help="re-run every fixture; exit 1 if any regression broke")
    rr.add_argument("--dir", default="replay")
    rr.set_defaults(fn=_cmd_replay)

    # ── PromptOps ──────────────────────────────────────────────────────────────────────────
    pr_ = sub.add_parser("prompt", help="PromptOps registry (validate/promote/rollback)")
    prsub = pr_.add_subparsers(dest="cmd", required=True)
    pv = prsub.add_parser("validate")
    pv.add_argument("--registry", default="prompts/registry.json")
    pv.set_defaults(fn=_cmd_prompt)
    pp = prsub.add_parser("promote")
    pp.add_argument("--registry", default="prompts/registry.json")
    pp.add_argument("--id", required=True)
    pp.add_argument("--version", required=True)
    pp.set_defaults(fn=_cmd_prompt)
    pb = prsub.add_parser("rollback")
    pb.add_argument("--registry", default="prompts/registry.json")
    pb.add_argument("--id", required=True)
    pb.set_defaults(fn=_cmd_prompt)

    # ── process metrics dashboard ──────────────────────────────────────────────────────────
    mt = sub.add_parser("metrics", help="process-adherence dashboard → cockpit/process_metrics.*")
    mt.add_argument("--mission", action="append", help="mission dir (repeatable)")
    mt.add_argument("--out", default="cockpit")
    mt.add_argument("--longitudinal", action="store_true",
                    help="aggregate adherence over time (approval capture, governance, self-verify, replay)")
    mt.add_argument("--replay-dir", default="replay")
    mt.set_defaults(fn=_cmd_metrics)

    # ── backup / verify / restore ──────────────────────────────────────────────────────────
    cp = sub.add_parser("corpus", help="RAG corpus management (scrape + Supabase sync)")
    cpsub = cp.add_subparsers(dest="cmd", required=True)
    cpb = cpsub.add_parser("build", help="run scrapers and sync to Supabase")
    cpb.add_argument("--sources", default="recall,shadcn,static",
                     help="comma-separated: static,recall,shadcn,github,indexer "
                          "(default: recall,shadcn,static)")
    cpb.add_argument("--archetypes", default="",
                     help="comma-separated archetype filter for github scraper")
    cpb.add_argument("--repos", default="",
                     help="comma-separated name=path clones for the indexer source "
                          "(rig-secrets / RIG-Vault are HARD-BLOCKED)")
    cpb.set_defaults(fn=_cmd_corpus_build)
    cps = cpsub.add_parser("status", help="show corpus row counts and DB availability")
    cps.set_defaults(fn=_cmd_corpus_status)
    cpf = cpsub.add_parser(
        "fill",
        help="fill the brain: run enabled sources scrape->stage->score->promote "
             "(--dry-run writes NOTHING)",
    )
    cpf.add_argument("--dry-run", action="store_true",
                     help="scrape + score but write NOTHING (report would_stage/would_promote)")
    cpf.add_argument("--source", default="",
                     help="filter to a single source name (e.g. shadcn)")
    cpf.add_argument("--mission", default="",
                     help="mission id for the Gate-D approval phrase")
    cpf.add_argument("--approval", default="",
                     help="byte-exact Gate-D phrase 'APPROVE <missionId>' required to promote")
    cpf.add_argument("--archetypes", default="",
                     help="comma-separated archetype filter for the github scraper")
    cpf.add_argument("--repos", default="",
                     help="comma-separated name=path clones for the own-repo indexer "
                          "(rig-secrets / RIG-Vault HARD-BLOCKED; empty = auto-discover)")
    cpf.set_defaults(fn=_cmd_corpus_fill)

    # ── db: forward-only migration runner (apply / status) ─────────────────────
    db = sub.add_parser("db", help="database schema migrations (forward-only runner)")
    dbsub = db.add_subparsers(dest="cmd", required=True)
    dbm = dbsub.add_parser(
        "migrate",
        help="apply pending migrations idempotently (--status lists without applying)",
    )
    dbm.add_argument("--status", action="store_true",
                     help="show applied vs pending migrations WITHOUT applying any")
    dbm.set_defaults(fn=_cmd_db_migrate)

    bk = sub.add_parser("backup", help="backup/verify/restore the OS state")
    bksub = bk.add_subparsers(dest="cmd", required=True)
    bc = bksub.add_parser("create")
    bc.add_argument("--repo", default=".")
    bc.add_argument("--out", required=True, help="output .tar.gz path")
    bc.set_defaults(fn=_cmd_backup)
    bv = bksub.add_parser("verify")
    bv.add_argument("--archive", required=True)
    bv.set_defaults(fn=_cmd_backup)
    bre = bksub.add_parser("restore", help="dry-run by default; --force to actually write (DESTRUCTIVE)")
    bre.add_argument("--archive", required=True)
    bre.add_argument("--dest", required=True)
    bre.add_argument("--force", action="store_true",
                     help="actually write files (verifies archive first; skips existing unless re-forced)")
    bre.set_defaults(fn=_cmd_backup)
    return p


def main(argv: Optional[list[str]] = None) -> int:
    args = _build_parser().parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
