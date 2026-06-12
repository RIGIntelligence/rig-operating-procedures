# Full-Stack RIG Operating Procedures — Spec & Plan

**Goal:** RIG operating procedures that emit *running* full-stack code (frontend + backend),
not markdown. `/build-slice`, `/app-arc`, `/website-arc` drive a real generator and produce
shippable apps. Procedures become first-class RIG OPs, runnable from CLI + MCP.

**EVOLVE profile:** B3 (brownfield change to a 632-test production generator) — additive bridge,
characterization tests, no edits to the `app_studio` deterministic core.

---

## THE VERIFIED FINDING (do not rebuild what exists)

`app_studio` is **already a complete, deterministic, full-stack generator** — verified by a real
build, not by reading code:

```
python3 -m app_studio build \
  --spec "A task tracker SaaS with users and tasks..." \
  --out /tmp/rigfs-probe --archetype a4
→ 74 files, 739ms, output_hash 08da6696948d6a11 (deterministic)
```

The tree it produced:

| Tier | Real artifacts generated |
|------|--------------------------|
| Backend (FastAPI) | `server/app/main.py` (app factory), `routers/{user,task,billing}.py`, `models/{user,task}.py`, **Alembic migration** `alembic/versions/0001_init.py`, `server/openapi.json`, `pyproject.toml` |
| Frontend (React/Vite + app-router) | `src/pages/TasksPage.tsx`, `components/TaskCard.tsx`, `frontend/app/(auth)/login`, `(app)/dashboard`, `billing/page.tsx` |
| Binding | `agents/saas/openapi_ts_client_emitter.py` generates a **typed TS client from the OpenAPI spec** — frontend↔backend type-safe |
| Tests | `src/pages/__tests__/Tasks.test.tsx` |

**Composition modes** (`studio.py`, opt-in, frontend-only stays byte-identical):
- **A1_BACKEND** — FastAPI + models + endpoints + migrations + auth (fail-closed)
- **A2_AI_PRODUCT** — runtime AI service layered on A1
- **A3_AUTOMATION** — workflow/scheduler webapp on A1
- **A4_SAAS** — full composition: A1 backend + frontend + billing + owner overlay

**Deploy targets** exist (`agents/targets/`: aws, fly, floor, base). **Stack pinned** (`stack_manifest.py`:
fastapi, node, vite — exact versions). **Backend gates** exist (`g08_migration_shape`, `g_authz`,
`g_backup`).

**Conclusion:** The generator is done. We build the **bridge**, not a second generator.

---

## THE GAP — what's actually missing

1. **Procedure → generator wiring.** The authored-experience harnesses (website-arc, app-arc,
   build-slice, process-design) currently emit *docs*. They need to drive `studio.build()` with the
   right archetype, preserving the AE arc/gates around the generation.
2. **First-class RIG OP surface.** The `rig_ops` CLI + MCP (spec'd in `cli-mcp-spec.md`) must expose
   these as runnable commands so others use them without a terminal-archaeology dig into `app_studio`.
3. **Arc-to-spec translation.** A procedure's authored output (entry state, scenes, capability slice)
   must translate into the `AppSpec` / payload the generator consumes.

---

## BRIDGE ARCHITECTURE

```
  /procedure invocation (AE harness + FULL LOOP)
        │   run the arc: name transformation, entry→exit, design the scenes/slice
        ▼
  rig_ops/fullstack.py  ── translate authored output → AppSpec payload + archetype
        │
        ▼
  app_studio.studio.build(payload)   ← THE EXISTING ENGINE (untouched)
        │   A1 / A2 / A3 / A4 composition, deterministic, hash-stamped
        ▼
  running full-stack tree (FastAPI + React + migrations + TS client + tests)
        │
        ▼
  AE output contract: entry state, exit state, the generated tree, the done-test
                      (does it build? `--verify-build` runs tsc + vite build)
```

### Procedure → archetype map

| Procedure | Generates | Archetype / path |
|-----------|-----------|------------------|
| `/website-arc` | marketing/landing frontend (visitor-journey scenes → pages) | frontend-only |
| `/app-arc` | full SaaS app (protagonist journey → app + data + auth) | A4_SAAS |
| `/build-slice` | one capability slice (model + endpoint + component + test) | A1_BACKEND (targeted) |
| `/process-design` | automation/workflow app (scored process → scheduler webapp) | A3_AUTOMATION |
| `/interaction-score` | frontend interaction layer (foley → component states) | frontend-only (overlay) |
| `/business-os-intake` | seeds the data model (12-part model → BackendSpec entities) | A1_BACKEND (model only) |
| Studio harnesses (strategy/gtm/linkedin), phronema, perspective-blend, hermes-doc, ae, arc, doctrine-check | authoring/analysis — **no codegen** | n/a (stay as harnesses) |

Only the **app-building** procedures bridge to the generator. The studios stay authoring tools — a
strategy decision does not emit a React app, and pretending it does would be the dead version.

---

## PHASES (each lands a real, verified increment)

**Phase 1 — Bridge core + one proven path.** `rig_ops/fullstack.py`: map a procedure + spec → archetype
→ `studio.build()`. Prove `build-slice` and `app-arc` end-to-end (real tree on disk). Characterization
test that asserts the generated tree shape. *Done-test: `rig-ae-app-arc "..."` produces a building app.*

**Phase 2 — Arc-to-spec translators.** Turn each app-building procedure's authored output into a precise
`AppSpec`/`BackendSpec` payload (not just passing the raw spec string). `business-os-intake` → entities.
*Done-test: the authored scenes/slice map to the generated routes/models, asserted in a test.*

**Phase 3 — RIG OP surface.** Expose via the `rig_ops` CLI + MCP (per `cli-mcp-spec.md`). Make the
bridged procedures first-class: `rig build-slice`, `rig app-arc`, MCP tools. *Done-test: an MCP client
calls `rig_app_arc` and gets back a generated tree path + build verification.*

**Phase 4 — Verify-build gate in the loop.** Wire `--verify-build` (tsc --noEmit + vite build, and the
backend's own gates) into each procedure's FULL LOOP exit-test, so "done" means "it builds," not "files
written." *Done-test: a procedure that emits non-building code BLOCKS at the loop's exit gate.*

---

## DOCTRINE COMPLIANCE

- **Ground before generate (R3):** verified the engine exists; not rebuilding it.
- **Consolidate, don't proliferate (Anchor G5):** one generator, extended via a bridge — no second
  generator, no parallel templates.
- **Process before output (Anchor G1):** this spec exists before bridge code.
- **B3 brownfield:** `app_studio` core untouched; the bridge is additive (`rig_ops/fullstack.py`);
  characterization tests pin current generator behavior before and after.
- **Proof, not assertion:** every phase done-test runs a real build and inspects the tree.
