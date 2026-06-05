# Spec §06 — Visual Shell (3 role-lenses over one event stream)

Step **S** of IQRSQPI-ENGINEERING. Governs the form-factor answer (FORK-3) under the
locked decisions log — specifically **D6** (`decisions-log.md` §"Loop-1 reactions"),
which supersedes the earlier "pick one mock" framing. Every line tagged **AUTO**
(settled, buildable as written) / **DRAFT** (right shape, detail needs the next Q⇄R or
a code spike) / **FLAG** (needs Mike's call before it is treated as a decision).

> **Plain-English one-liner:** the shell is a *read-only instrument* that renders a
> recorded build through **three interchangeable role-lenses**. It does not run the
> build, decide anything, or call a model. All three lenses draw the **same** append-only
> typed event log the Python engine emitted — they differ only in posture, density, and
> who they are for. Nothing any lens draws can be truer than that log.

References read for this section: the 3 Loop-1 mocks
(`docs/iqrsqpi/prototypes/loop1/variant-{mission-control,guided-trust,ide-dense}.html`)
— now reframed as the **three lenses**, not three candidate layouts;
`decisions-log.md` (**D6** lens model + D1–D5 + carried-forward V1=spectator+replay);
`01-Q-R-round1.md` FORK-3 + KPI bar; `02-spec/03-archetypes-MODEL.md` (D7 — the engine's
node set is per-archetype); `app_studio/base.py` (Studio/StudioOutput contract),
`app_studio/runtime/run_envelope.yaml`, `app_studio/contracts/gev_loop.yaml` (7-step
loop), `app_studio/contracts/done_contract.example.yaml`, `app_studio/determinism.py`
(`artifact_tree_sha256`), `app_studio/cockpit.yaml`.

---

## 0. What changed from the prior draft (D6 supersedes "pick a winner")

**AUTO** — The previous §06 treated the three mocks as **competing layouts** and asked
Mike to pick one (its FLAG-1). **D6 resolves that the opposite way: the answer is not one
winner — it is all three, as role-lenses over one stream, switchable, with a split/dual-pane
to see two at once.** The mocks are no longer rival skins; each is the rendering of one
**role-lens** onto the identical event log:

| Loop-1 mock | becomes role-lens | for whom | answers the question |
|---|---|---|---|
| `variant-guided-trust` (light editorial) | **GUIDED-TRUST** | customer / executive / engineering-manager | *"Walk me through what's going on — at a decision level I can share."* |
| `variant-mission-control` (dark 2×2, step-graph centerpiece) | **MISSION-CONTROL** | operator / builder | *"I understand the whole entire process."* |
| `variant-ide-dense` (tuned-IDE, editor + provenance rail) | **IDE-DENSE** | developer / verifier | *"Is it coded correctly, using the right things, are there issues?"* |

Everything else carried-forward from the prior draft survives unchanged and is **stronger**
under D6, because the single-event-stream architecture is exactly what makes three lenses
of one truth possible without three sources of truth. The headline FLAG is **retired**:
Mike already made the call — ship all three.

---

## 1. What the shell is, and what it is forbidden to be

**AUTO** — The shell is a **Tauri desktop app** (decisions-log carried-forward: "P7 visual
Tauri shell"; FORK-3: "Tauri desktop … real filesystem/process, local-first — *not* bolt's
WebContainer"). It is the operator's only window onto a run. It exposes **three role-lenses**
over **one** typed event stream; each lens is a **pure projection** of that stream.
Mission-control mock's own header comment states the law all three encode: *"Every pane is a
projection of a real build event stream."*

**AUTO — The Generate/Operate split (the moat) lands here as a hard boundary.** The engine
(Python) *generates*; the shell *spectates*. Across **all three lenses** the shell:

1. **Never narrates.** No lens renders a string the engine invented for the human. Every glyph,
   badge, percentage, and line of code traces to a field on a real event whose payload the engine
   already computed for its own correctness (a `tool exit code`, an `artifact_tree_sha256`, a
   `cache key`, a `slot contract result`). If a lens cannot point at the event field a pixel came
   from, it is a bug. This is the FORK-3 integrity rule: *"every 'tests passed ✓' emitted by the
   real tool exit code; displayed code hash-matched to disk."* The rule is **lens-invariant** —
   guided-trust's calm "Why this way" card and ide-dense's `@@` hunk label are the *same*
   `decision.*` event styled for two audiences; neither adds information the other lacks.
2. **Never calls a model.** Compile-time-AI (D2 / FORK-2) means the LLM ran once, at generation,
   inside the engine. By the time any lens renders, the run is over (live) or frozen (replay).
   The shell has **zero** model dependency, zero network egress of its own. (This is also why a
   screenshot of *any* lens is a valid ProofPacket exhibit — each is a deterministic function of
   the sealed log.)
3. **Never steers (V1).** Carried-forward decision: *"V1 = spectator + deterministic replay (no
   free-form steering)."* The only two write-paths the shell exposes are **STOP** (halt the live
   stream — a control-plane signal to the engine, not an edit) and **REPLAY-scrub** (move the
   render cursor over an already-recorded log; changes nothing). Per-hunk accept/reject controls
   appear **disabled** as a *trust signal* (ide-dense mock renders them `cursor:not-allowed` with
   tooltip "Spectator mode — accept/reject is replay-only"). They are the visible socket where
   Phase-2 steering will plug in, gated on "does the steered run still produce a frozen, replayable
   spec?" **The spectator law applies identically in every lens** — guided-trust must not render an
   *enabled-looking* "Accept hunk" (the mock does; the spec corrects it to disabled in V1).

**DRAFT** — One thing all three mocks get wrong and the spec corrects: they hardcode the demo.
The real shell renders **nothing** until it has attached to an event log. Empty log → empty lens
with a "no run attached" affordance. Every number in the mocks (`94.2%` deterministic, `11/12`
cache hit, `4/7` gates, `412 / 671` scrub) is **illustrative** and must come from an event field
at runtime — none are invented numbers in this spec (per discipline: "do NOT invent numbers").

---

## 2. The typed event stream — the contract under all three lenses

**This is the heart of the section, and the reason D6 is buildable.** The shell is downstream
of one artifact: an **append-only, ordered, content-addressed event log** the engine writes
during a run. Define it once; **each lens is a different `fold` over the same events.** Three
lenses, one stream — so there is no chance a customer sees a "pass" the developer's lens would
call a "fail." They are the same bytes, projected.

### 2.1 Why an event log and not RPC (AUTO)

A log (not a live socket/RPC) is mandatory because of D3 (tiered reproducibility) and the
carried-forward replay requirement: **replay must be byte-for-byte identical to the live run, and
the only way to guarantee that is to make the live render and the replay render the *same pure
function of the same bytes*.** If "live" read state via RPC and "replay" read a file, they would be
two code paths that can diverge — exactly the determinism hole we are paid to not have. So:

- **Live** = tail the log file as the engine appends (the engine is the producer; the shell is one
  consumer). FORK-3: *"A typed event stream driving a multi-pane surface."*
- **Replay** = read the same finalized log from byte 0, drive the render cursor with the scrub bar.
- **Same renderer, same input, same output** — and now also **same input under all three lenses.**
  Switching lens re-folds the same events; it never re-reads, re-requests, or re-computes anything
  from a second source. Live is just "replay that hasn't finished being written." This collapses
  {live, replay} × {3 lenses} into one pure renderer with two parameters: `cursorSeq` and `lens`.
  **(DRAFT: the renderer-purity property test — feed the same log live-tailed vs read-whole, assert
  identical final state *for each lens* — is itself a gate we should add; not yet in the
  DoneContract.)**

### 2.2 Event envelope (AUTO — schema)

Every event is one JSON line (JSONL) — `app_studio/runtime/events.jsonl` under the run dir. The
envelope mirrors the existing `RunEnvelope`/`StudioOutput` style so the engine already half-speaks it:

```jsonc
{
  "v": 1,                       // event-schema version (own it; see §2.6)
  "seq": 412,                   // monotonic per-run counter — the replay coordinate
  "run_id": "a2-0c7f19",        // == run_envelope.run_id
  "ts_mono": 412338,            // monotonic ns since run start — NOT wall-clock (determinism)
  "kind": "node.code.delta",    // dotted event type (closed vocabulary, §2.3)
  "node": "api-routes",         // == run_envelope.current_node (gev_loop step / build node)
  "payload": { /* kind-specific, schema per kind */ },
  "anchor": "sha256:9e2c…41af"  // hash binding payload to on-disk truth where applicable (§2.4)
}
```

- **`seq` is the replay cursor and is lens-shared.** The scrub bar (`ide-dense` shows `412 / 671`,
  `mission-control` shows `09 / 16`, `guided-trust` shows a progress rail) is literally "render the
  fold of events `[0 … seq]` through the active lens." Switching lens at `seq=412` re-folds the same
  prefix; the cursor does not move. This gives LangGraph-Studio-style **time-travel for free**
  (FORK-3: *"graph + per-node I/O/tokens/latency + time-travel"*) and makes time-travel consistent
  across lenses by construction.
- **`ts_mono` is monotonic, never wall-clock.** `determinism.py` already refuses wall-clock in the
  artifact (`canonical_stamp` is content-derived). Elapsed timers are derived from `ts_mono` deltas
  so two runs of the same spec produce logs that differ only in `ts_mono` — and the **replay** render
  (which uses `seq`, not wall-clock) is identical, in every lens.
  **(FLAG-A: is `ts_mono` in the bytes hashed into the ProofPacket, or excluded like `job_id`/timing
  are excluded from `output_hash` in `studio.py`? Spec §determinism must pin this — timing must NOT
  make the replay log hash non-reproducible. Lean: exclude `ts_mono` from the replay-determinism
  hash, keep it for live UX only.)**

### 2.3 Event vocabulary (DRAFT — closed set, ~5 families)

The vocabulary is **closed** (an enum the shell exhaustively switch-matches; an unknown `kind` is a
hard error surfaced in the shell, never silently dropped — that would be narration-by-omission).
Five families map to the five things the operator must see; **each lens chooses which families it
foregrounds, but every lens consumes the same closed set:**

| Family | Kinds (representative) | Foregrounded by lens | Sourced from |
|---|---|---|---|
| `run.*` | `run.start`, `run.gate_change`, `run.cost`, `run.status`, `run.stop`, `run.sealed` | all (status strip / progress rail) | `run_envelope` fields (`status`, `current_gate`, `cost`, `agent_owner`) |
| `node.*` | `node.enter`, `node.exit`, `node.kind` (det/ai/oss) | **Mission-Control** (step graph) | `gev_loop` step boundaries + build-node boundaries; `run_envelope.current_node` |
| `node.code.*` | `node.code.open`, `node.code.delta`, `node.code.anchor` | **IDE-Dense** (streaming code) | the deterministic emit + `artifact_tree_sha256` of the file on close |
| `decision.*` | `decision.emit` (det/ai/oss + source + why), `decision.checklist`, `decision.cache` | **Guided-Trust** (the moat) | template id / OSS pin / AI cache key — see §4 |
| `proof.*` | `proof.check_start`, `proof.check_result` (exit code), `proof.packet_seal` (hash) | all (ProofPacket gate) | real tool exit codes; KPI-bar gates |

**AUTO** — Each `kind` has a fixed payload schema (Pydantic models, shipped with the engine, exported
as JSON Schema the Tauri side validates against). The shell is generated **from** that schema (the
det/prob boundary applies to the tool itself: the event-decoder is deterministic, generated from the
contract, not hand-vibed). This is D5 in action — copy the AG-UI *pattern* (16 lifecycle events;
FORK-3 cites "AG-UI lifecycle events (16, not 17)") into a **RIG-owned** typed schema, not a
dependency on AG-UI's wire format. **Because the vocabulary is shared, adding a lens is a pure-frontend
fold function — zero new engine events.** That is the whole leverage of D6: three views, one producer.

### 2.4 The anchor field — how "displayed code == disk" is *proven*, not claimed (AUTO)

FORK-3's integrity rule and all three mocks promise "disk hash matches stream · sha256:…". We make
it real, and it holds in whichever lens shows code (primarily IDE-Dense; Guided-Trust shows a smaller
code column; Mission-Control shows a streaming-code pane):

- On `node.code.open`, the code surface shows the file path and an **empty** body.
- `node.code.delta` events carry the hunk; the renderer appends them to its in-memory buffer.
- On file close, the engine emits `node.code.anchor { path, sha256 }` where `sha256` is the hash of
  the file **as written to disk** (same primitive family as `determinism.py`). The renderer hashes
  its own accumulated buffer for that path and **must** match the anchor. Match → render the green
  "disk-verified" badge (ide-dense `editor-foot .hash`; guided-trust `code-foot`); **mismatch →
  render a red integrity alarm, not the code, in every lens.** A shell that shows code it cannot
  anchor is lying, which is the one thing this product exists to never do.

### 2.5 Backpressure / volume (DRAFT)

A real A2 run streams thousands of `node.code.delta` events. The log is the source of truth, but the
**live tail** coalesces: the renderer batches deltas at one animation frame (~16ms) and only ever
holds the current file's buffer + a windowed scrollback in memory; older events live on disk and are
re-read on scrub. Lens-switching does not re-read disk — it re-folds the events already in the window.
**(DRAFT: confirm the coalescing window and scrollback cap against a real end-to-end A2 run — this is
exactly the "single end-to-end A2 run" the synthesis recommendation says retires the most risk. The
cap is a number we must measure, not invent.)**

### 2.6 We own the event schema; OTel is an export adapter (AUTO)

KPI bar: *"baked-in OTel observability (own a versioned event schema, OTel as export adapter)."* The
event log IS that versioned schema (`"v": 1`). An OTel exporter is a **second consumer** of the same
log (engine → log → [shell (3 lenses) | OTel exporter | ProofPacket sealer]). All three lenses, the
observability story, and the proof story read **one** truth.

---

## 3. The three role-lenses (each a fold over the event stream)

**AUTO — A lens is `(events, cursorSeq) → view`.** All lenses consume the same five projections
defined in §3.x below — `graph`, `code`, `provenance`, `proof`, `status`. **A lens is a *composition
and emphasis* of those projections, not a new data source.** Switching lens changes layout, density,
palette, and which projection is the protagonist; it never changes what is true.

### 3.0 The lens switcher and the split/dual-pane (D6 core — AUTO)

D6 mandates two interaction affordances over and above the prior single-layout draft:

- **Flip-switch** — a lens selector in the title rail: `GUIDED-TRUST | MISSION-CONTROL | IDE-DENSE`.
  Selecting one re-folds the current `seq` through that lens. State (`cursorSeq`, live/replay,
  scroll-into-decision focus) is preserved across the switch because it is a parameter of the pure
  renderer, not of any lens. **(AUTO: switching lens is a no-op against the engine — pure frontend.)**
- **Split / dual-pane** — view **two lenses at once** over the same `seq`, side by side (e.g.
  Guided-Trust left for a stakeholder on the call + IDE-Dense right for the engineer verifying).
  Both panes share one cursor and one log; scrubbing one scrubs both. This is the literal D6 line:
  *"flip-switch between them AND a split/dual-pane to see two POVs at once as the build runs."*
  **(DRAFT: cap the split at 2 lenses in V1; 3-up is a tiling question, not a V1 requirement. The
  shared-cursor wiring is the testable invariant — both panes must agree on every `seq`.)**

**AUTO — Guided-Trust is the shareable export.** D6: *"Guided-Trust is the customer-facing export."*
A run can be exported as a **sealed, replayable Guided-Trust artifact** (the log + the Guided-Trust
fold), the trust layer RIG hands a customer/exec. Because it is a fold over the sealed log, the export
is deterministic and re-openable in the full shell later (the customer's "what was decided & why,"
not a slideshow). **(DRAFT: export format = `{events.jsonl, lens:"guided-trust", run_id}`; the
viewer is the same renderer in read-only single-lens mode. Confirm packaging against the ProofPacket
sealer so the export hash matches the run's replay-identity.)**

### 3.1 GUIDED-TRUST lens — decision-level, shareable (customer / exec / eng-manager)

**AUTO** — *"Walk them through so they see what's going on."* Light editorial surface
(`variant-guided-trust`: warm paper + deep ink, generous spacing, three columns). The **moat
(decision provenance) is the protagonist**; streaming code and the proof gate are supporting columns.
This is the lens that goes to people who must **trust** the build without diving into the code.

- **Protagonist projection:** `provenance` (§3.D) — one card per `decision.emit`, headed by a
  human-readable **question** ("How are `/users` routes authorized?"), the origin badge, the named
  source, the **"Why this way"** rationale (guided-trust `dec-why`), and the named checklist + score.
- **Supporting projections:** a calm `code` column (current hunk + "this hunk: deterministic template"
  badge) and a `proof` column (the gate + a **live preview** of the running app from the ephemeral
  env). A **progress rail** (run.* projection) replaces the dense scrub.
- **Posture:** decision-level detail only — no `@@` hunks, no exit-code noise; the lens deliberately
  *omits* density so a non-developer reads it without fear. **Omission is not narration** as long as
  every shown element still traces to an event field (it does).
- **Output:** the export artifact (§3.0). A **ledger footer** summarizes det/ai/oss decision counts
  and the seal state — the at-a-glance trust summary for the share.

### 3.2 MISSION-CONTROL lens — whole-process comprehension (operator / builder)

**AUTO** — *"I understand the whole entire process."* Dark instrument panel
(`variant-mission-control`: layered graphite, telemetry palette, **2×2 grid**) with the **step-graph
as centerpiece**. This is the lens for the person running the build who needs the *entire pipeline*
legible at once.

- **Protagonist projection:** `graph` (§3.A) — the full build DAG in lanes (mission-control groups
  `SPEC / DATA LAYER / SURFACE / PROOF GATE`), every node showing its `det/ai/oss` kind badge,
  `done | active | pending` state, and per-node duration from `ts_mono` deltas. A floating readout
  rides the active node.
- **Supporting projections (the other 3 quadrants):** streaming `code`, the `provenance` moat, and
  the `proof` gate — compact, telemetry-styled, so the operator sees code *and* decisions *and* gates
  *and* the whole graph simultaneously. This is the comprehension lens: breadth over depth.
- **Posture:** the only lens that shows the **full graph + all four projections at once**; the dense
  scrub (`09 / 16` step counter) is its native time-travel control.

### 3.3 IDE-DENSE lens — code-dive / verification (developer / verifier)

**AUTO** — *"Is it coded correctly, using the right things, are there issues?"* Tuned-IDE surface
(`variant-ide-dense`: cool near-black, **left rail (graph) + center (Monaco editor) + right rail
(provenance) + status bar (ProofPacket)**). This is the densest, most developer-native lens — the one
you switch to when a customer's question becomes an engineer's audit.

- **Protagonist projection:** `code` (§3.B) — embedded **Monaco**, red/green diffs, per-hunk
  provenance pills (`structural authz`, `narrow business logic`), a live caret on the line being
  written, and the **disk-anchor badge** (§2.4) in the editor footer.
- **Supporting projections:** a compact step `graph` in the left rail, the `provenance` **inspector**
  in the right rail (with the standing **verifier-asymmetry** note: *"the AI verifier may only
  DOWNGRADE a deterministic pass, never UPGRADE a deterministic fail"*), and the `proof` gate in the
  status bar (real exit codes, seal state).
- **Posture + the spectator law made visible:** per-hunk **accept/reject buttons render but are
  disabled** (`cursor:not-allowed`, tooltip "Spectator mode — accept/reject is replay-only"). They are
  the Phase-2 steering socket, shown here precisely because this is the lens a developer would *want*
  to steer from — so this is where the V1 boundary must be most legible.

---

The five **projections** the three lenses compose. Each is a pure fold; the lens decides its size,
skin, and prominence. (These are the §3.1–3.4 panes from the prior draft, now named as shared
projections so a lens can include or foreground any subset.)

### 3.A Projection `graph` — Build Step Graph (AG-UI lifecycle)

**AUTO** — One node per build step, in `done | active | pending` state, fed purely by
`node.enter` / `node.exit` / `node.kind`. Active node spins; done nodes get ✓ + duration; pending
nodes dim. Each node carries its **kind badge** — `det` (cyan), `ai` (violet), `oss` (blue) — from
`node.kind`. Centerpiece in Mission-Control; left-rail in IDE-Dense; progress-rail abstraction in
Guided-Trust.

- **AUTO** — The step set is **per-archetype and comes from the engine** (D7 — different archetypes
  have different node sets), not hardcoded. A2's nodes (`spec-parse → schema/models → migrations →
  api-routes → tests → deploy-manifest → ephemeral-boot → load+ProofPacket`) are the engine's actual
  GEV/build sequence; the projection draws whatever `node.*` events arrive. New archetype → new node
  events → graph just works, in all three lenses.
- **DRAFT** — Edge layout: mission-control hand-places SVG edges; a real variable-length graph needs a
  deterministic layered-DAG auto-layout from declared dependencies. **(DRAFT: the engine must emit node
  edges (`node.enter` carrying `after: [node_ids]`) so the shell lays out deterministically; add
  `payload.after` to `node.enter`.)**

### 3.B Projection `code` — Streaming Code (Monaco + diff + anchor)

**AUTO** — Embedded **Monaco** (FORK-3: *"stream real code into embedded Monaco + red/green diffs"*),
read-only. File tabs from `node.code.open`; hunks from `node.code.delta` with add/del gutters; live
caret; disk-anchor badge (§2.4). Protagonist in IDE-Dense; a calm single-hunk column in Guided-Trust;
a quadrant in Mission-Control.

- **AUTO** — **Per-hunk accept/reject render but are disabled** in V1 in *every* lens (ide-dense
  renders this correctly; guided-trust's enabled-looking "Accept hunk" is the Phase-2 future and is
  **disabled** in V1 to honor the spectator decision). STOP (title rail) is the only enabled
  run-control.
- **AUTO** — Each hunk shows its **provenance tag inline** (ide-dense `pill`: "structural authz" /
  "narrow business logic"; guided-trust `badge`: "this hunk: deterministic template"). The tag is the
  `decision.*` event for those lines; clicking a hunk focuses the matching card in the `provenance`
  projection (cross-projection link via shared `decision_id`) — and that focus is **preserved across a
  lens switch**.
- **FLAG-B** — Monaco is heavyweight; **dynamically import** it (web perf rule). Confirm Monaco renders
  acceptably under Tauri's WebKitGTK on the Linux fleet — FORK-3's explicit caveat. *(Code spike on a
  fleet Linux box before committing Monaco; fallback = a lighter custom virtualized code view. Needs a
  spike, not a guess.)*

### 3.C Projection `proof` — ProofPacket Gate (the hard-AND)

**AUTO** — The KPI-bar gate set as a checklist, one row per `proof.check_*`:
`typecheck` · `lint` · `migrate (expand→backfill→contract)` · `ephemeral boot /health 200` ·
`e2e + mutation` · `k6 load p95` · `seal (hash-bind)`. Each row shows `pass | running | queued` and
its **real exit code** from `proof.check_result.exit_code`. **"done" is a hard AND** (KPI bar): the
seal row only goes green on `proof.packet_seal`, which the engine emits only when **every** prior
check passed; the shell does not compute pass/fail, it renders the engine's verdict. A skipped gate is
a **hard fail** rendered red. Shown as: status bar (IDE-Dense), proof column + live preview
(Guided-Trust), proof quadrant (Mission-Control).

- **DRAFT** — Live **preview** sub-pane (guided-trust column 3): renders the running app's response
  from the **same ephemeral env the boot gate validated** ("not a mock"), emitted as a `proof.*`
  payload, displayed read-only. **(DRAFT: captured+replayed response, not a live iframe — a live
  iframe breaks determinism on replay. Confirm against the real A2 boot gate.)**

### 3.D Projection `provenance` — Decision Provenance (THE MOAT)

**AUTO** — RIG's actual differentiator (FORK-3: *"See expertise (RIG's actual moat):
decision-provenance … No existing tool renders this well"*). One card per `decision.emit`, all fields
from the event (never narrated). **This projection is the protagonist of Guided-Trust, the right-rail
inspector of IDE-Dense, and a quadrant of Mission-Control — the same cards, three densities.**

- **Origin badge** — `deterministic template` (cyan) / `AI-authored · cached` (violet) / `vetted OSS`
  (blue). From `decision.emit.kind`.
- **Named source** — template path + pin (`rig/templates/fastapi/router.py.j2 · pinned 4.2.1`), OR
  OSS source + license + commit (`full-stack-fastapi-template · MIT · pinned a1b9f3c`), OR AI cache
  key + model (`key 9f2c… · qwen2.5-coder local · replay (not re-rolled)`). From `decision.emit.source`.
  This is W3C PROV / PROV-O lineage (FORK-3: *"re-anchor sourcing to PROV-AGENT/W3C PROV/OTel"*).
- **"Why this way" rationale** — the reason the decision is *structurally safe* (e.g. "authz emitted
  structurally so the AI slot physically cannot write an unauthenticated mutation"). **AUTO with a
  caveat:** the one place a human-written sentence appears. It is **not narration** because it is a
  **fixed property of the template/decision-type, authored once when the template was vetted**, shipped
  in the engine, emitted verbatim — it describes the *mechanism*, never the live run. Guided-trust's
  `dec-why` copy is the gold standard, adopted verbatim per decision-type and reused (smaller) in the
  other lenses. **(FLAG-C: confirm template-attached rationale strings count as "provenance," not
  "narration." The line: rationale tied to a vetted template id = provenance; a sentence the model
  wrote about this run = banned. Lean: allowed.)**
- **Named checklist + score** — e.g. `auth-hardening 8/11`, a pass/skip bar (all three mocks render it).
  From `decision.checklist`; each item is a real check the engine ran. Pending items show "pending ·
  step 5".
- **Cache provenance** — for AI decisions, `decision.cache` shows `key … → replayed, not re-rolled` +
  the property-fuzz result (`120/120`): D3 tiered-reproducibility made visible (AI slice = cached-
  completion byte-stable + property-tested).
- **Verifier asymmetry** — rendered as a standing rule (ide-dense `.asym`): *"the AI verifier may only
  DOWNGRADE a deterministic pass, never UPGRADE a deterministic fail."* When a `decision.checklist`
  carries a downgrade, the projection shows it explicitly.

### 3.E Projection `status` — run telemetry strip (run.* fold)

**AUTO** — Renders `run.*` (state / current step / det% / cache hit-rate / cost / elapsed) per the
field set `cockpit.yaml` already declares. Appears as a status strip (Mission-Control / IDE-Dense
status bar) or an abstracted progress rail (Guided-Trust). The lens switcher and the SPECTATOR/REPLAY
toggle live adjacent to it in the title rail.

---

## 4. How the Python engine emits events (the producer side — one producer, three lenses)

**AUTO** — The engine already has the right shape, and **D6 adds zero producer work** — three lenses
consume the *same* events. `Studio.run()` (`base.py`) wraps `execute()`; the agents
(`scaffold_generator`, `route_builder`, `component_emitter`, …) are the natural `node.*` boundaries;
`gev_loop.yaml` already defines a 7-step ordered sequence with gates; `run_envelope.yaml` already
tracks `current_node`, `current_gate`, `agent_owner`, `cost`, `status`; `cockpit.yaml` already
declares "if the operator cannot see it, the operator cannot trust it" with the exact field set the
status projection needs. The event log is the *serialization of these state transitions the engine is
already making.*

**DRAFT — minimal producer surface to add (the only new engine code the shell requires, for all three
lenses):**

1. **An `EventSink`** (`app_studio/runtime/event_sink.py`): one method, `emit(event: Event) -> None`,
   appends a validated JSONL line + flushes. Pydantic `Event` models per `kind` (closed vocabulary,
   §2.3), exporting JSON Schema. Stateless; the file is the state.
2. **Instrument the existing pipeline, don't rewrite it.** Wrap each agent call so entering an agent
   emits `node.enter`, returning emits `node.exit` + the file anchors. Deterministic templates know
   their own id + rationale → emit `decision.emit`. The AI-slot filler already computes
   `key = sha256(prompt+model+params)` (D3 / FORK-2 cached completions) → emits `decision.cache`. The
   proof gates already shell out to real tools → emit `proof.check_result` with the real `returncode`.
   **Nothing here invents data; it serializes data the engine computes for correctness anyway** — which
   is why no lens can narrate: there is nothing in the stream a human wrote about the run.
3. **`run_id` threads through** as `run_envelope.yaml` mandates. The log file is
   `runs/<run_id>/events.jsonl`. The ProofPacket sealer hashes the finalized log → that hash is the
   replay-identity *and* the Guided-Trust export identity (FLAG-A governs whether `ts_mono` is in/out).
4. **STOP path (AUTO):** the shell's STOP (from any lens) sends a control signal (Tauri command →
   engine IPC) that sets `run_envelope.status`; the engine emits `run.stop`. The engine is the actor;
   the shell only requests. Halting is not steering.

**AUTO** — Because the engine writes the log regardless of whether a shell is attached, the shell is
**optional to the build but mandatory to trust**: a headless CI run produces the same log; the three
lenses are just the human-facing replay of it. This is the generate/operate split — the engine
generates and logs; any operator surface (three lenses now, web export later) operates on the log.

---

## 5. Spectator + deterministic replay (V1 scope, explicit — lens-invariant)

**AUTO — In V1 the shell can do exactly three things and no more, identically in every lens:**

| Affordance | What it is | Why it is safe |
|---|---|---|
| **Spectate** (default) | live-tail `events.jsonl`, render the growing fold through the active lens | read-only; cannot change the run |
| **Replay** | scrub `seq` over a finalized log; step/play/pause | pure re-fold of recorded bytes; deterministic by construction (§2.1) |
| **STOP** | control signal to halt the live engine | halts; does not edit. The engine is the actor. |

Plus the two D6 **view** affordances, which are *not* run-controls (they touch only the renderer,
never the run): **flip-switch lens** and **split/dual-pane** (§3.0).

**Explicitly OUT of V1 (carried-forward decision, do not build):** free-form steering, editing a hunk,
re-prompting a slot, branching the run, accepting/rejecting hunks for real. The accept/reject buttons
exist **disabled** as the Phase-2 socket, gated behind *"does the steered run still produce a frozen,
replayable spec?"* — a future Q⇄R, not this spec. **No lens is exempt** (guided-trust's enabled-looking
Accept is corrected to disabled).

**AUTO** — Replay determinism is the binding correctness property of the whole shell. It now has **two**
clauses: (a) render-from-live-tail and render-from-whole-file reach an identical final state for the
same log; (b) **switching lens at a fixed `seq` is pure** — it re-folds, never re-reads. Both get tests
(§6). If either diverges, the shell — not the engine — has a determinism bug.

---

## 6. Buildable surface — concrete file plan

**DRAFT** — Tauri app in a new top-level dir; engine producer code extends `app_studio/runtime/`. The
three lenses are three fold functions over one decoder + one event model — **not three apps.**

```
app_studio/runtime/
  event_sink.py            # NEW — emit(Event)->JSONL; the producer (serves all 3 lenses)
  events.py                # NEW — Pydantic Event models per kind (closed vocab §2.3) + JSON Schema export
  run_envelope.yaml        # EXISTS — already the field source for run.* events

shell/                     # NEW — Tauri desktop app (the consumer)
  src-tauri/
    tauri.conf.json        # local-first; no network capability beyond localhost log tail
    src/main.rs            # window + read-only file-tail command + STOP IPC command
  src/                     # web frontend (TS) — per ECC web rules (tokens, semantic HTML)
    log/
      reader.ts            # tail (live) | read-whole (replay) — ONE decoder, two sources (§2.1)
      decode.ts            # validate each JSONL line vs JSON Schema; unknown kind = hard error
      fold.ts              # pure (events, cursorSeq) -> ProjectionState (the testable heart)
    projections/           # the 5 shared folds (§3.A–3.E) — lens-agnostic
      graph.ts  code.ts  proof.ts  provenance.ts  status.ts
    lenses/                # D6 — each lens composes/emphasizes the projections
      GuidedTrust.tsx      # §3.1 — moat protagonist, light editorial, shareable export
      MissionControl.tsx   # §3.2 — full step-graph centerpiece, dark 2×2, whole-process
      IdeDense.tsx         # §3.3 — Monaco center, provenance rail, status-bar gate
    shell/
      LensSwitch.tsx       # §3.0 — flip-switch GUIDED-TRUST | MISSION-CONTROL | IDE-DENSE
      SplitView.tsx        # §3.0 — two lenses, one shared cursor + log
      TitleRail.tsx        # run chip, SPECTATOR/REPLAY toggle, scrub (seq), STOP, lens switch
    panes/                 # Monaco wrapper, diff gutters, card components reused across lenses
      MonacoCode.tsx  DecisionCard.tsx  GateRow.tsx  StepNode.tsx
    export/
      guidedTrustExport.ts # §3.0 — package {events.jsonl, lens, run_id} as the shareable artifact
    tokens/                # design tokens per lens skin (NOT hardcoded palette; ECC web rules)
      tokens.guided.css  tokens.mission.css  tokens.ide.css  tokens.shared.css
  tests/
    fold.spec.ts                 # pure-fold unit tests, per projection (AAA)
    replay-determinism.spec.ts   # live-tail vs whole-file -> identical final state (binding test)
    lens-purity.spec.ts          # NEW (D6) — switch lens at fixed seq -> pure re-fold, no re-read
    split-cursor.spec.ts         # NEW (D6) — dual-pane: both lenses agree on every seq
    anchor-mismatch.spec.ts      # tampered buffer -> integrity alarm, not code (every lens)
```

**AUTO** — The frontend obeys the ECC web rules already in scope: design tokens per-lens (not
hardcoded palette), semantic HTML, compositor-only animation (the mocks' spinners/pulses are
`transform`/`opacity` only — they already comply), Monaco dynamically imported (perf budget),
reduced-motion honored for the pulse/caret animations. **One renderer, three skins, two view modes —
no duplicated logic across lenses.**

---

## 7. Tag ledger (every uncertain line accounted for)

| Tag | Item | Resolution path |
|---|---|---|
| **(retired)** | ~~FLAG-1: pick one mock layout~~ | **Resolved by D6** — ship all three as role-lenses + flip-switch + split. No longer a Mike call. |
| **FLAG-A** | Is `ts_mono` inside the replay-determinism hash? | Spec §determinism + Mike; lean = exclude from hash (like `output_hash` excludes timing in `studio.py`), keep for live UX. |
| **FLAG-B** | Monaco renders correctly under Tauri WebKitGTK on Linux fleet? | Code spike on a fleet Linux box before committing Monaco; fallback = custom virtualized code view. |
| **FLAG-C** | Do template-attached "why" rationale strings count as provenance vs banned narration? | Mike; lean = provenance (property of vetted deterministic template, not of the run). |
| **DRAFT** | Renderer-purity + **lens-purity** + **split-cursor** property tests as DoneContract gates | Add the three to DoneContract `required_tests`. |
| **DRAFT** | `node.enter.after` edge field for deterministic DAG layout | Add to event envelope; needs the real A2 node DAG. |
| **DRAFT** | Coalescing window + scrollback cap | **Measure** against the one end-to-end A2 run (synthesis rec); do not invent. |
| **DRAFT** | Live-preview event payload (captured response vs iframe) | Lean = captured+replayed; confirm against real A2 boot gate. |
| **DRAFT** | Guided-Trust export packaging = run replay-identity | Confirm `{events.jsonl, lens, run_id}` hash matches the ProofPacket sealer's replay-hash. |
| **DRAFT** | Split-view cap (2 lenses in V1; 3-up later) | V1 = 2-up; 3-up is a tiling question, defer. |
| **DRAFT** | EventSink + pipeline instrumentation surface | Build alongside the A2 backend tier (it is the producer of these events). |

---

## 8. One-paragraph summary for the gate

The visual shell is a **Tauri desktop read-only instrument** that renders a build as a fold over an
**append-only typed event log** the Python engine writes — and exposes that one stream through **three
role-lenses** (D6): **GUIDED-TRUST** (decision-level, shareable, for customer/exec/eng-manager — the
moat is the hero, and it is the exportable trust artifact), **MISSION-CONTROL** (the full pipeline
step-graph, whole-process comprehension), and **IDE-DENSE** (Monaco code-dive + provenance rail +
ProofPacket status bar, for verification). The operator can **flip-switch** between lenses and
**split-pane** to watch two at once over one shared cursor — switching a lens is a pure re-fold, never
a second data source, so a customer can never see a "pass" the engineer's lens would call a "fail."
Five shared projections (step-graph, streaming Monaco code with disk-anchored diffs, the
decision-provenance MOAT, the hard-AND ProofPacket gate, and the run-telemetry strip) compose into the
three lenses; each is a pure projection of real execution events, never narration, never a model call.
**Live = tail the log; replay = scrub the same log; lens-switch = re-fold the same bytes — deterministic
by construction.** V1 is spectator + deterministic replay only — STOP, scrub, lens-switch, and split are
the sole controls; per-hunk accept/reject ships **disabled** in every lens as the visible Phase-2
steering socket. The engine already makes every state transition the log needs (`gev_loop`,
`run_envelope`, `cockpit.yaml`, `determinism.py`); the only new engine code is an `EventSink` that
serializes those transitions — and **D6 adds zero producer work**, because three lenses consume one
stream. The prior draft's headline "pick a winner" FLAG is **retired**: Mike already decided — all
three, switchable, dual-viewable.
