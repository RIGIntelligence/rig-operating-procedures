# EVENT-SCHEMA — the ONE canonical typed-event spine (MF-2 resolution)

**Date:** 2026-06-04 · **Role:** the single source of truth for the typed event stream the
Python engine emits and every consumer (the 3-lens shell, the OTel exporter, the ProofPacket
sealer) reads. Run under [../../process/IQRSQPI-ENGINEERING.md](../../process/IQRSQPI-ENGINEERING.md).

> **This file resolves MASTER-SPEC MF-2 (CRITICAL, blocks P1 freeze + P6/P7).** Before today the
> event stream was defined **three incompatible ways**: `05` §8 (flat snake_case `StudioEvent` in
> `runtime/event_schema.py`), `06` §2 (dotted `node.*` with delta-streaming), and `07` P7 (PascalCase
> classes in `stream/events.py`) — plus a 4th shape (`04`'s `GateResult`). **Per MF-2, the canonical
> vocabulary is `06`'s dotted `node.*` set** (the renderer is the hardest constraint and `06` is the
> most detailed). This file is now the **only** place the schema is defined. **05, 06, 07, and the
> shell reference THIS file; none of them redefines the event vocabulary.**

---

## 0. The one-sentence law

The Python engine emits an **append-only, ordered, content-addressed JSONL event log** during every
run; **every event is one of the closed, dotted-`kind` types defined below**; the log is the *single*
truth from which the 3-lens shell folds its views, the OTel exporter adapts, and the ProofPacket
sealer seals — **no consumer invents an event, and no other spec file defines a competing event type.**

---

## 1. Scope, ownership, and the reference rule (the MF-2 contract)

| Concern | Authority |
|---|---|
| **The event vocabulary** (every `kind`, its fields) | **THIS file** (canonical). |
| **The engine that emits events** | `app_studio/runtime/event_sink.py` + `app_studio/runtime/events.py` (the Pydantic models — single home; supersedes `05`'s `runtime/event_schema.py` and `07`'s `stream/events.py`). |
| **The shell that folds events** | `06-visual-shell.md` — references this file; defines no new `kind`. |
| **The P1 frozen contract** | `05-contracts-schema.md` §8 — **replaces its inline `StudioEvent`/`EventKind` block with a pointer to this file.** |
| **The build plan that wires emission** | `07-build-plan.md` P7 — **replaces `stream/events.py` PascalCase classes with a pointer to this file**; P7 `CREATE` becomes "implement `app_studio/runtime/events.py` per `EVENT-SCHEMA.md`." |
| **The proof record carried in `proof.*` events** | `04-proof-kpi-gates.md` `GateResult` — `proof.check_result` **carries** a `GateResult` verbatim (§4.5); `04` is unchanged, this schema embeds it. |

**The single rule (MF-2):** *there is exactly one event vocabulary, defined here. Any `kind` the engine
emits is in §3. Any consumer that needs a new event type changes THIS file (and the Pydantic models),
never its own private copy.* An unknown `kind` at decode time is a **hard error** surfaced in the
consumer, never silently dropped (silent drop = narration-by-omission, which the moat forbids).

---

## 2. The event envelope (canonical — every event has exactly these fields)

Every event is **one JSON line** appended to `runs/<run_id>/events.jsonl`. The envelope merges all
three prior drafts: `06`'s `seq`/`run_id`/`ts_mono`/`kind`/`node`/`payload`/`anchor` + `05`'s
`source`/`payload_hash`/`proof_ref` (the provenance + integrity fields `06` dropped — MF-2 explicitly
requires recovering them). Pydantic `Event` base, `model_config = ConfigDict(extra="forbid", frozen=True)`.

```jsonc
{
  "v": 1,                       // event-schema version (RIG owns it; OTel is an export adapter, §6)
  "seq": 412,                   // monotonic, gap-free per-run counter — THE replay coordinate (shared across all lenses)
  "run_id": "a2-0c7f19",        // == run_envelope.run_id
  "ts_mono": 412338,            // monotonic ns since run start — NEVER wall-clock (determinism)
  "kind": "node.code.delta",    // dotted event type — closed vocabulary, §3
  "node": "api-routes",         // the build node this event belongs to (== run_envelope.current_node); §5 maps node↔card
  "card_id": "a2-endpoint-create_user", // OPTIONAL — the BuildCard that produced this node (null for run-level); §5
  "zone": "Z1",                 // Z0 | Z1 | Z2 | Z3 — the det/prob zone (02 §1) the byte came from; REQUIRED on emitting events
  "source": "deterministic_template", // provenance: "deterministic_template" | "ai_authored" | "vetted_oss" | "engine" — THE MOAT FIELD (05 §8); never faked at the UI
  "payload": { /* kind-specific, typed per §3 */ },
  "payload_hash": "sha256:…",   // sha256 of canonical(payload) — display is hash-bound to the event, not narrated (05 §8)
  "anchor": "sha256:9e2c…41af", // OPTIONAL — hash binding payload to ON-DISK truth where applicable (§4 anchor law)
  "proof_ref": "G05.ephemeral-boot" // OPTIONAL — for proof.* events: the GateResult id this binds to (05 §8)
}
```

### 2.1 Field laws (each is a test)

- **`seq` is the replay cursor and is lens-shared.** Scrub = "fold events `[0…seq]` through the active
  lens." Switching lens at a fixed `seq` is a pure re-fold (06 §3.0); the cursor does not move.
  *(test: `test_seq_monotonic_gapless`)*
- **`ts_mono` is monotonic, never wall-clock** (mirrors `determinism.py` refusing wall-clock).
  **FLAG-A resolution (carried from 06 §2.2, lean = EXCLUDE):** `ts_mono` is **excluded** from the
  replay-determinism hash (like `output_hash` excludes timing in `studio.py`); it is live-UX only. The
  replay-identity hash (§7) is computed over each event **minus `ts_mono`**. *(test: `test_replay_hash_excludes_ts_mono`)*
- **`zone` + `source` are the provenance moat, in the schema, not the UI** (recovers the `05` §8 field
  `06` dropped — the MF-2 "source/provenance field" item). Every emitting event names which zone and
  which named source the byte came from; the shell only *renders* these, never computes them.
  *(test: `test_every_emit_event_has_zone_and_source`)*
- **`payload_hash` is mandatory on every event; `anchor` is mandatory on every `kind` that shows
  on-disk bytes** (`node.code.anchor`, `proof.*`). A shell that shows code it cannot anchor renders a
  red integrity alarm, not the code (06 §2.4). *(test: `test_code_events_anchor_to_disk`)*
- **`kind` is a closed enum** (§3). Unknown `kind` ⇒ hard decode error. *(test: `test_unknown_kind_is_hard_error`)*

---

## 3. The canonical event vocabulary (closed set — five families)

**Closed.** The engine emits *only* these `kind`s; the shell exhaustively switch-matches them; the OTel
exporter and sealer read the same set. Each `kind` has a fixed `payload` schema (Pydantic model in
`app_studio/runtime/events.py`, exported as JSON Schema the Tauri side validates against). This is the
RIG-owned adaptation of the AG-UI lifecycle *pattern* (16 events) — **a RIG-owned typed schema, not a
dependency on AG-UI's wire format** (D5).

| Family | `kind` (canonical) | `payload` (typed) | Emitting zone / source | Foregrounded lens |
|---|---|---|---|---|
| **`run.*`** | `run.start` | `{archetype, owner, spec_hash, stack_manifest_sha}` | engine / Z0 | all (status strip) |
| | `run.gate_change` | `{gate_id, status}` | engine / Z0 | all |
| | `run.cost` | `{tokens, usd?}` | engine / Z0 | status strip |
| | `run.status` | `{status, current_node, current_gate}` | engine / Z0 | status strip |
| | `run.stop` | `{requested_by:"shell", reason}` | engine / Z0 | all (STOP) |
| | `run.sealed` | `{packet_sha256}` (== ProofPacket §7) | engine / Z0 | all (seal) |
| **`node.*`** | `node.enter` | `{node, kind:"det\|ai\|oss", after:[node_ids]}` | engine / Z0 | **Mission-Control** (graph) |
| | `node.exit` | `{node, status, duration_mono}` | engine / Z0 | Mission-Control |
| | `node.kind` | `{node, kind:"det\|ai\|oss"}` | engine / Z0 | graph badge |
| **`node.code.*`** | `node.code.open` | `{path, lang}` | Z1 emit | **IDE-Dense** (Monaco) |
| | `node.code.delta` | `{path, hunk, op:"add\|del\|ctx", line}` | Z1 emit (whole-file source) / Z2 (slot body) | IDE-Dense |
| | `node.code.anchor` | `{path, sha256}` (= disk hash on file close, §4) | engine / Z0 | all code panes |
| **`decision.*`** | `decision.emit` | `{decision_id, kind:"det\|ai\|oss", source, rationale, lines:[…]}` | Z1 (det) / Z2 (ai) / vetted_oss | **Guided-Trust** (THE MOAT) |
| | `decision.checklist` | `{decision_id, name, score:"8/11", items:[{id,status}]}` | Z0 (real checks) | Guided-Trust |
| | `decision.cache` | `{decision_id, cache_key, replayed:bool, property_fuzz:"120/120"}` | Z2 (cached completion) | provenance rail |
| **`proof.*`** | `proof.check_start` | `{gate_id}` | Z0 (real tool) | all (ProofPacket gate) |
| | `proof.check_result` | **a full `GateResult`** (§4.5) | Z0 (real tool exit code) | all |
| | `proof.packet_seal` | `{packet_sha256}` (hard-AND seal, §7) | Z0 | all |

**Leverage of one vocabulary (D6):** because the set is shared, **adding a shell lens is a pure-frontend
fold — zero new engine events**; and 05/07/06 cannot drift because none of them owns a private copy.

### 3.1 Reconciliation of the three prior `kind` sets (audit trail)

| Prior name | Source | Canonical `kind` | Note |
|---|---|---|---|
| `card_start` | 05 `EventKind` | `node.enter` | node is the unit; card carried in `card_id` (§5) |
| `code_emitted` | 05 | `node.code.open` + `node.code.delta` | split: open declares the file, delta streams bytes (MF-2 "delta-vs-whole-file" §3.2 resolution) |
| `diff` | 05 | `node.code.delta` `{op:"add\|del"}` | red/green is an `op` on the delta, not a separate kind |
| `gate_result` | 05 | `proof.check_result` | carries the `04` `GateResult` verbatim (§4.5) |
| `decision` | 05 | `decision.emit` (+`.checklist`/`.cache`) | the moat, split into the three 06 sub-kinds |
| `card_done` | 05 | `node.exit` | |
| `run_done` | 05 | `run.sealed` | seal is the terminal event |
| `RunStarted` | 07 | `run.start` | |
| `GateStarted` | 07 | `proof.check_start` | |
| `GatePassed/Failed` | 07 | `proof.check_result` `{status}` | one kind, status in payload |
| `FileEmitted(path,sha256)` | 07 | `node.code.anchor` | the disk-hash anchor (§4) |
| `DecisionMade(kind,source,rationale)` | 07 | `decision.emit` | |
| `ProofPacketEmitted` | 07 | `proof.packet_seal` / `run.sealed` | |

### 3.2 The three MF-2 open conflicts — RESOLVED here

1. **Delta-vs-whole-file streaming.** **Resolved: delta streaming is canonical.** `node.code.open`
   declares an empty file; `node.code.delta` events carry hunks the renderer appends; `node.code.anchor`
   closes with the disk hash (§4). The *log* is whole-file-recoverable (replay the deltas → the file);
   the *wire* is incremental (06 §2.3, §2.5 backpressure). Whole-file emission (05's `code_emitted`) is a
   degenerate single-delta case, not a second mechanism.
2. **The `source`/provenance field 06 dropped.** **Resolved: `zone` + `source` are mandatory envelope
   fields** (§2), recovering 05 §8's "can't be faked at the UI layer" guarantee. `decision.emit` *also*
   carries `source` in its payload (the named template path / OSS pin / AI cache key) — the envelope
   `source` is the coarse badge, the payload `source` is the cited origin (06 §3.D). Both required.
3. **Card↔node identity** (05 keys by `card_id`, 06 keys by `node`). **Resolved in §5.**

---

## 4. The anchor law — "displayed code == disk" is proven, not claimed

(Canonical statement of 06 §2.4; 05's `payload_hash` + 04's `bound_to` are the same primitive family as
`determinism.artifact_tree_sha256`.)

- `node.code.open {path}` → the code surface shows the path + an empty body.
- `node.code.delta {path,hunk}` → renderer appends to its in-memory buffer for that path.
- On file close, the engine emits `node.code.anchor {path, sha256}` where `sha256` = hash of the file
  **as written to disk**. The renderer hashes its own accumulated buffer and **must** match.
  **Match → green "disk-verified" badge; mismatch → red integrity alarm, not the code, in every lens.**

### 4.5 `proof.check_result` carries a `GateResult` (binding to 04)

`proof.check_result.payload` **is** a `04` `GateResult` (no reshaping):

```jsonc
{
  "gate_id": "G05.ephemeral-boot",
  "status":  "pass",                 // pass | fail | skip | error — pass requires real exit_code==0
  "exit_code": 0,                    // real exit code of the real tool (04 §3 law 1)
  "bound_to": "sha256:…",            // MANDATORY composite content hash the gate ran against (04 §3 law 2; MF-5)
  "tool": {"name":"podman","version":"4.9.4","digest":"sha256:…"}, // tool provenance (04 §3 law 3)
  "stdout_sha": "sha256:…", "stderr_sha": "sha256:…"
}
```

- The shell **does not compute pass/fail** — it renders `status`. "done" is the hard AND: the seal row
  greens only on `proof.packet_seal`, emitted only when **every** prior `proof.check_result.status ==
  pass`. A `skip`/`error` on any blocking gate is a hard fail rendered red (MF-5b).
- **The verifier asymmetry (02 §8 / 04) is carried in the data:** an AI verdict can only ride a
  `decision.checklist` as a **downgrade**; there is no event `kind` and no field by which an AI verdict
  can flip a `proof.check_result.status` from `fail` to `pass`. *(test: `test_no_event_upgrades_a_det_fail`)*

---

## 5. Node ↔ Card identity (the third MF-2 conflict, resolved)

`06` keys the stream by **`node`** (the gev_loop/build-step boundary, `run_envelope.current_node`);
`05` keys by **`card_id`** (the `BuildCard` unit, `05` §7). **Resolution: `node` is the canonical
stream coordinate; `card_id` is a non-null annotation on every node-scoped event.**

- **`node`** = the build-graph coordinate the shell graph projection lays out (06 §3.A). REQUIRED on all
  `node.*` / `node.code.*` / `decision.*` events; null only on `run.*` (run-level) events.
- **`card_id`** = the `BuildCard` (`05.BuildCard.card_id`, e.g. `a2-endpoint-create_user`) that produced
  the node. A node is produced by exactly one card; a card may produce a sequence of nodes
  (`scaffold → model → endpoint → migration`, matching `BuildCard.slice_kind`). The mapping is
  **`card_id → [node, …]`**, declared by the engine, not inferred by the shell.
- **The mapping is content-addressed:** `node` is derived as `f"{card_id}:{slice_kind}"` so the
  node↔card relation is reconstructable from any event with no side table. *(test: `test_node_id_derives_from_card`)*
- The shell's cross-projection link (click a code hunk → focus its decision card) uses **`decision_id`**;
  the graph↔code↔provenance join uses **`node`**; the build-ledger view uses **`card_id`**. One log,
  three join keys, no second source.

---

## 6. We own the schema; OTel is an export adapter

The event log IS the versioned schema (`"v": 1`). An **OTel exporter is a second consumer** of the same
log, never the source (`07` ISC-7: "OTel as export adapter, not the source schema"). Topology:

```
engine → events.jsonl → ┬→ shell (3 lenses: Guided-Trust | Mission-Control | IDE-Dense)
                        ├→ OTel exporter (spans from node.*; events from the rest)
                        └→ ProofPacket sealer (§7)
```

All three consumers read **one** truth. Schema evolution bumps `v` and is additive (a consumer ignores
fields it doesn't know **only inside a known `kind`**; a new `kind` is a coordinated change to this file).

---

## 7. Replay-identity and the ProofPacket seal

- **Replay (06 §2.1):** `live` = tail `events.jsonl`; `replay` = read the same finalized log from byte 0.
  **Same renderer, same input, same output** — and identical under every lens (lens = a pure parameter).
- **Replay-identity hash** = `sha256` over the canonical JSON of the **ordered event list with `ts_mono`
  excluded** (FLAG-A, §2.1). Two runs of the same `AppSpec`+`StackManifest` produce logs that differ only
  in `ts_mono`, so the replay-identity hash is **identical** — that is how "deterministic replay" (05 §8)
  is proven. *(test: `test_021_replay_deterministic` — 07 P7; folds into this hash.)*
- **The ProofPacket sealer** hashes the finalized log into `run.sealed.payload.packet_sha256` /
  `proof.packet_seal`. **This hash is BOTH the replay-identity AND the Guided-Trust export identity**
  (06 §3.0). The Guided-Trust export `{events.jsonl, lens:"guided-trust", run_id}` is deterministic
  because it is a fold over the sealed log. **Evidence in `proof.*` payloads is secret-scrubbed before
  hashing/rendering** (MF-9 / security C4) — the export is customer-facing.

---

## 8. Required tests (the schema's own gates — add to the DoneContract)

| Test | Asserts |
|---|---|
| `test_seq_monotonic_gapless` | `seq` is gap-free and monotonic per run. |
| `test_unknown_kind_is_hard_error` | a `kind` outside §3 fails decode loudly. |
| `test_every_emit_event_has_zone_and_source` | the moat fields are present on every emitting event. |
| `test_code_events_anchor_to_disk` | `node.code.anchor.sha256` == on-disk hash; mismatch ⇒ alarm. |
| `test_node_id_derives_from_card` | `node` reconstructs from `card_id`+`slice_kind` (§5). |
| `test_replay_hash_excludes_ts_mono` | replay-identity hash invariant to `ts_mono` (FLAG-A). |
| `test_021_replay_deterministic` (07 P7) | two replays of one log are byte-identical. |
| `test_no_event_upgrades_a_det_fail` | no event/field flips a det FAIL to PASS (02 §8 asymmetry). |
| `test_proof_result_carries_gateresult` | `proof.check_result.payload` validates as a `04` `GateResult`. |
| `lens-purity` / `split-cursor` (06 §6) | switching lens / dual-pane re-folds the same bytes, no re-read. |

---

## 9. The one-paragraph spine

The Python engine emits **one** append-only typed JSONL event log per run; this file defines its **single
canonical vocabulary** — five dotted families (`run.* · node.* · node.code.* · decision.* · proof.*`) over
one envelope that carries the replay coordinate (`seq`), the determinism-safe clock (`ts_mono`, excluded
from the replay hash), the provenance moat (`zone` + `source`), the integrity binding (`payload_hash` +
`anchor`), and the proof binding (`proof_ref`/`GateResult`). **05 §8, 06 §2, and 07 P7 stop defining
events and reference THIS file** (MF-2); `04`'s `GateResult` is embedded verbatim in `proof.check_result`.
Delta-streaming is canonical, the dropped `source`/provenance field is recovered as a mandatory envelope
field, and node↔card identity is fixed (`node` is the stream coordinate, `card_id` annotates it, derived
content-addressably). The shell's three lenses, the OTel exporter, and the ProofPacket sealer are all
**folds over this one stream** — so a customer can never see a "pass" the engineer's lens would call a
"fail," and no spec file can drift to a competing event definition. **One vocabulary, one producer, many
consumers — deterministic by construction.**

---

*EVENT-SCHEMA · MF-2 closure · 2026-06-04. Canonical typed-event spine. Supersedes the inline event
definitions in 05 §8 and 07 P7; owned-and-detailed by 06; embeds 04's GateResult. RIG owns the schema;
OTel is an export adapter. No numbers invented.*
