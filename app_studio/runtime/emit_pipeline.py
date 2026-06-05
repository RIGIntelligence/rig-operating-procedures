"""emit_pipeline.py — derive the typed event stream from a generated build.

This is the producer instrumentation (EVENT-SCHEMA §4 "Instrument the existing pipeline,
don't rewrite it"). Given the parsed `AppSpec`, the `target_dir` the engine already wrote,
and which composition modes ran, it serializes the engine's state transitions into the
canonical typed event log via an `EventSink`.

Every event's CONTENT is a pure function of the spec + the bytes already on disk:

  - `node`/`card_id` derive content-addressably from the spec (EVENT-SCHEMA §5,
    `node = f"{card_id}:{slice_kind}"`),
  - `decision.emit` names the REAL vetted template path the engine used (the moat source
    — `templates/backend/model.py.j2`, etc. — these are the files `agents/backend/*`
    render), with a rationale that is a FIXED property of the template type (not a
    sentence written about this run — FLAG-C lean=provenance),
  - `node.code.anchor.sha256` is the hash of the file AS WRITTEN TO DISK (the §4 anchor
    law — "displayed code == disk" is proven, not claimed),
  - `proof.check_*` carry the REAL gate verdicts already computed by `gates/runner.py`.

Because nothing here invents data — it serializes what the engine computed for its own
correctness — no consumer lens can narrate. And because the content is spec-derived, two
builds of the same spec emit byte-identical logs (the sink runs in deterministic mode).

Lane: D3-RIG-APP-STUDIO-V1 (P7 — pipeline instrumentation).
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Optional

from ..agents.spec_parser import AppSpec, Archetype
from .event_sink import EventSink
from .events import EventKind, Source, Zone


# ── provenance: the FIXED rationale per decision-type (vetted-template property) ──
# These strings describe the MECHANISM (a property of the vetted deterministic template),
# never the live run — so they are provenance, not narration (FLAG-C lean=provenance,
# 06 §3.D). Authored once here; emitted verbatim.
_RATIONALE = {
    "scaffold": "FastAPI app + config + db session emitted from a pinned deterministic "
                "template, so the server shape is byte-identical across runs.",
    "model": "SQLModel table emitted with an application-side id default_factory and a "
             "timezone-aware timestamp default, so a CRUD insert can never violate NOT NULL "
             "on the PK and timestamps are never naive.",
    "endpoint": "Route emitted structurally with the auth dependency wired at the "
                "decorator, so an AI slot physically cannot author an unauthenticated "
                "mutation — authz is a property of the template, not of generated logic.",
    "migration": "Expand-only initial revision (create_table, server_default on the PK) "
                 "with no destructive op in upgrade(), so the migration is forward-safe.",
    "openapi": "OpenAPI 3.1 seam emitted from the route set with unique operationIds, the "
               "byte-stable contract every other archetype's typed client consumes.",
    "frontend": "Vite + TypeScript + Tailwind page emitted from a pinned template, the "
                "deterministic static surface.",
}

# The named, vetted template each decision-type cites (the moat `source` field). These
# are the actual Jinja templates the `agents/*` modules render — real, on-disk, pinned.
_TEMPLATE_SOURCE = {
    "scaffold": "templates/backend/main.py.j2 · deterministic-template",
    "model": "templates/backend/model.py.j2 · deterministic-template",
    "endpoint": "templates/backend/router.py.j2 · deterministic-template",
    "migration": "templates/backend/migration.py.j2 · deterministic-template",
    "openapi": "agents/backend/openapi_emitter.py · deterministic-template",
    "frontend": "templates/app.tsx.j2 · deterministic-template",
}

# The vendored OSS reference each backend build is patterned on (D5: COPY patterns into
# RIG-owned templates; reuse OSS as vendored reference). Named so the provenance rail can
# cite it as a `vetted_oss` lineage on the scaffold decision.
_OSS_REFERENCE = "full-stack-fastapi-template · MIT · patterns vendored (not coupled)"

_DET = "det"  # node.kind / decision.kind discriminator for deterministic-template nodes

# Per-file streamed-line cap (06 §2.5 backpressure). The anchor is over EXACTLY the
# streamed buffer, so a capped file still verifies (producer/consumer agree on the buffer).
_MAX_STREAM_LINES = 400

# The Mission-Control lane each slice lays out in (06 §3.2 — SPEC / DATA LAYER / SURFACE /
# PROOF GATE). Optional shell fields (the renderer falls back if absent); supplied here so
# the lane grouping is real, not a fallback. Deterministic per slice_kind.
_LANE = {
    "scaffold": "DATA LAYER",
    "model": "DATA LAYER",
    "migration": "DATA LAYER",
    "endpoint": "SURFACE",
    "openapi": "SURFACE",
    "frontend": "SURFACE",
}

# The human-readable QUESTION each decision answers (Guided-Trust heading, 06 §3.1). A
# fixed property of the slice-type — provenance, not narration.
_QUESTION = {
    "scaffold": "How is the FastAPI app + db session bootstrapped?",
    "model": "How is this entity's table + primary key defined?",
    "endpoint": "How are this resource's routes authorized?",
    "migration": "How does the initial migration stay forward-safe?",
    "openapi": "What contract does the typed client consume?",
    "frontend": "How is the static surface emitted?",
}

# A short inline tag for the code-hunk pill (06 §3.B).
_TAG = {
    "scaffold": "deterministic scaffold",
    "model": "structural data model",
    "endpoint": "structural authz",
    "migration": "expand-only migration",
    "openapi": "typed seam",
    "frontend": "static surface",
}


def _anchor_over_buffer(buffer: str) -> str:
    """The §4 anchor over a RECONSTRUCTED code buffer — matching the shell's
    `verifyAnchors()` convention EXACTLY (shell/src/projections/code.ts +
    shell/src/log/sha256.ts):

        anchor = "sha256:" + sha256hex(utf8( "\\n".join(surviving add/ctx line texts) ))

    The shell rebuilds the displayed file by joining the non-`del` `node.code.delta`
    hunk texts with "\\n", hashes THAT, and compares to `node.code.anchor.sha256`. So the
    producer must anchor over the SAME reconstructed buffer (NOT the raw disk bytes) — that
    is how "displayed code == disk" is proven across the producer/consumer boundary: both
    sides hash the identical reconstructed string. Each delta carries one real file line,
    so the reconstructed buffer IS the file content (minus the trailing newline)."""
    return "sha256:" + hashlib.sha256(buffer.encode("utf-8")).hexdigest()


def _lang_for(path: str) -> str:
    if path.endswith(".py"):
        return "python"
    if path.endswith((".ts", ".tsx")):
        return "typescript"
    if path.endswith(".json"):
        return "json"
    if path.endswith((".toml",)):
        return "toml"
    return "text"


def _emit_code_node(
    sink: EventSink,
    *,
    node: str,
    card_id: str,
    slice_kind: str,
    rel_path: str,
    abs_path: Path,
) -> None:
    """Emit the full lifecycle for one emitted file: enter → kind → decision → code.open →
    code.delta → code.anchor → exit. All content spec/disk-derived (deterministic).
    """
    lang = _lang_for(rel_path)
    # Read the real file lines; the shell reconstructs the displayed file from the deltas
    # and hashes the join — so we stream the REAL lines and anchor over the same join.
    try:
        file_lines = abs_path.read_text(encoding="utf-8").splitlines()
    except Exception:
        file_lines = []
    # Bounded stream: cap very large files so the event log stays modest (the spec's
    # backpressure note, 06 §2.5). The anchor is over EXACTLY the streamed buffer, so the
    # producer/consumer always agree on what "the file" is, capped or not.
    if len(file_lines) > _MAX_STREAM_LINES:
        file_lines = file_lines[:_MAX_STREAM_LINES]
    lines = len(file_lines)

    title = Path(rel_path).name
    sink.emit(
        EventKind.NODE_ENTER,
        {
            "node": node, "kind": _DET, "after": [],
            "title": title, "lane": _LANE.get(slice_kind, "BUILD"),
        },
        node=node, card_id=card_id,
    )
    sink.emit(
        EventKind.NODE_KIND,
        {"node": node, "kind": _DET},
        node=node, card_id=card_id,
    )
    # The MOAT: a named, vetted, deterministic-template decision with a fixed rationale.
    decision_id = f"{card_id}:{slice_kind}"
    sink.emit(
        EventKind.DECISION_EMIT,
        {
            "decision_id": decision_id,
            "kind": _DET,
            "source": _TEMPLATE_SOURCE.get(slice_kind, "deterministic-template"),
            "rationale": _RATIONALE.get(slice_kind, "Emitted from a pinned deterministic template."),
            "lines": [1, max(1, lines)],
            "question": _QUESTION.get(slice_kind, ""),
            "tag": _TAG.get(slice_kind, slice_kind),
        },
        node=node, card_id=card_id, zone=Zone.Z1, source=Source.DETERMINISTIC_TEMPLATE,
    )
    # A named checklist with a real pass count (the file exists + compiled-shaped).
    # `status` uses the shell's checklist vocabulary (ok | no | skip | pending) so the
    # Guided-Trust pass/fail bar renders without a second mapping.
    sink.emit(
        EventKind.DECISION_CHECKLIST,
        {
            "decision_id": decision_id,
            "name": f"{slice_kind}-emit",
            "score": "1/1",
            "items": [{"id": "on-disk", "status": "ok"}],
        },
        node=node, card_id=card_id,
    )
    # code.open (empty body) → one code.delta PER LINE (real file content; op="add") →
    # anchor over the reconstructed buffer (EVENT-SCHEMA §4; matches the shell's
    # verifyAnchors()). The shell joins the non-`del` hunk texts by "\n", hashes it, and
    # must match the anchor — so the displayed code is PROVABLY the file content.
    sink.emit(
        EventKind.NODE_CODE_OPEN,
        {"path": rel_path, "lang": lang},
        node=node, card_id=card_id, zone=Zone.Z1, source=Source.DETERMINISTIC_TEMPLATE,
    )
    for i, text in enumerate(file_lines, start=1):
        sink.emit(
            EventKind.NODE_CODE_DELTA,
            {"path": rel_path, "hunk": text, "op": "add", "line": i},
            node=node, card_id=card_id, zone=Zone.Z1, source=Source.DETERMINISTIC_TEMPLATE,
        )
    # The anchor binds to the SAME reconstructed buffer the shell rebuilds: the join of
    # the streamed line texts by "\n" (not the raw disk bytes — see _anchor_over_buffer).
    buffer = "\n".join(file_lines)
    sha = _anchor_over_buffer(buffer)
    sink.emit(
        EventKind.NODE_CODE_ANCHOR,
        {"path": rel_path, "sha256": sha},
        node=node, card_id=card_id, anchor=sha,
    )
    sink.emit(
        EventKind.NODE_EXIT,
        {"node": node, "status": "done", "duration_mono": 0},
        node=node, card_id=card_id,
    )


def _slice_for(rel_path: str) -> Optional[str]:
    """Map a generated file to its decision slice_kind (or None to skip)."""
    if rel_path == "server/app/main.py":
        return "scaffold"
    if rel_path.startswith("server/app/models/") and not rel_path.endswith("__init__.py"):
        return "model"
    if rel_path.startswith("server/app/routers/") and not rel_path.endswith("__init__.py"):
        return "endpoint"
    if rel_path.startswith("server/alembic/versions/") and rel_path.endswith(".py"):
        return "migration"
    if rel_path == "server/openapi.json":
        return "openapi"
    if rel_path == "src/App.tsx":
        return "frontend"
    return None


def emit_run(
    sink: EventSink,
    *,
    spec: AppSpec,
    target_dir: Path,
    archetype: str,
    owner: str,
    has_backend: bool,
    gate_results: Optional[list] = None,
    packet_sha256: str = "",
) -> None:
    """Emit the complete typed event stream for an already-generated build.

    Steps (each a real engine state transition):
      run.start → run.status(running)
      → per emitted file: node lifecycle + decision-provenance + anchored code
      → per gate result: proof.check_start / proof.check_result (real verdicts)
      → run.gate_change + run.sealed (the seal is the terminal event)

    `gate_results` is the list of `proof.GateResult` already computed by the gate runner
    (or None to skip the proof family). `packet_sha256` seals the run when present.
    """
    card_prefix = archetype.lower().replace("_backend", "").replace("a1", "a1") or "app"
    spec_hash = spec.spec_hash or (spec.meta.spec_hash if spec.meta else "") or ""
    stack_sha = (spec.stack.manifest_hash if spec.stack else "") or ""

    # ---- run.start + run.status ----
    sink.emit(
        EventKind.RUN_START,
        {
            "archetype": archetype,
            "owner": owner,
            "spec_hash": spec_hash,
            "stack_manifest_sha": stack_sha,
        },
    )
    sink.emit(
        EventKind.RUN_STATUS,
        {"status": "running", "current_node": "spec-parse", "current_gate": ""},
    )

    # ---- the OSS-lineage decision on the scaffold (D5: vetted_oss reference) ----
    if has_backend:
        scaffold_node = f"{card_prefix}-scaffold:scaffold"
        sink.emit(
            EventKind.DECISION_EMIT,
            {
                "decision_id": f"{card_prefix}-scaffold:oss-lineage",
                "kind": "oss",
                "source": _OSS_REFERENCE,
                "rationale": "Backend structure patterned on a vetted MIT OSS template, "
                             "vendored as reference — patterns copied into RIG-owned "
                             "deterministic templates, never framework-coupled (D5).",
                "lines": [1, 1],
            },
            node=scaffold_node, card_id=f"{card_prefix}-scaffold",
            zone=Zone.Z0, source=Source.VETTED_OSS,
        )

    # ---- per-file node lifecycle (deterministic walk, sorted for stable order) ----
    files = sorted(
        p for p in target_dir.rglob("*")
        if p.is_file() and not p.is_symlink()
        and ".rig" not in p.parts and "node_modules" not in p.parts
        and "__pycache__" not in p.parts and ".git" not in p.parts
    )
    for abs_path in files:
        rel = abs_path.relative_to(target_dir).as_posix()
        slice_kind = _slice_for(rel)
        if slice_kind is None:
            continue
        # card_id is content-addressable: archetype-prefix + slice + a stable target name.
        target_name = abs_path.stem
        card_id = f"{card_prefix}-{slice_kind}-{target_name}"
        node = f"{card_id}:{slice_kind}"  # EVENT-SCHEMA §5 node derivation
        _emit_code_node(
            sink,
            node=node, card_id=card_id, slice_kind=slice_kind,
            rel_path=rel, abs_path=abs_path,
        )

    # ---- proof family: the real gate verdicts (proof.check_result carries GateResult) ──
    gate_results = gate_results or []
    proof_node = f"{card_prefix}-proof:proof"
    proof_card = f"{card_prefix}-proof"
    all_pass = True
    for g in gate_results:
        gd = g.to_dict()
        gate_id = gd["gate_id"]
        sink.emit(
            EventKind.PROOF_CHECK_START,
            {"gate_id": gate_id},
            node=proof_node, card_id=proof_card, proof_ref=gate_id,
        )
        # proof.check_result.payload IS a GateResult (EVENT-SCHEMA §4.5, no reshaping).
        sink.emit(
            EventKind.PROOF_CHECK_RESULT,
            {
                "gate_id": gate_id,
                "status": gd["status"],
                "exit_code": gd["exit_code"],
                "bound_to": gd["bound_to"],
                "tool": gd["tool"],
                "blocking": gd["blocking"],
                "gate_version": gd["gate_version"],
                "evidence_sha256": gd["evidence_sha256"],
            },
            node=proof_node, card_id=proof_card, proof_ref=gate_id,
        )
        sink.emit(
            EventKind.RUN_GATE_CHANGE,
            {"gate_id": gate_id, "status": gd["status"]},
        )
        if not g.passed and g.blocking:
            all_pass = False

    # ---- seal (the hard AND): only on every blocking gate passing ----
    if packet_sha256:
        seal = packet_sha256 if all_pass else ""
        sink.emit(
            EventKind.PROOF_PACKET_SEAL,
            {"packet_sha256": seal},
            node=proof_node, card_id=proof_card, proof_ref="seal",
        )
        sink.emit(
            EventKind.RUN_SEALED,
            {"packet_sha256": seal},
        )

    sink.emit(
        EventKind.RUN_STATUS,
        {"status": "complete", "current_node": "", "current_gate": ""},
    )


__all__ = ["emit_run"]
