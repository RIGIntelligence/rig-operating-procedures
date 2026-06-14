# RIG Ops — CLI + MCP Server Spec

**Build class:** B3 (brownfield, additive, approval required before implementation)
**Target:** `pip install rig-ops` installs a `rig` CLI and a runnable MCP server that share one Python implementation layer.

---

## 1. Context and Constraints

The repo already ships two Python packages and two console entrypoints via `pyproject.toml`:

- `app_studio` — deterministic spec-to-app generator (`app_studio` CLI + `python -m app_studio`)
- `app_studio.rigapp` — mission-control CLI (`rigapp` CLI + `python -m app_studio.rigapp`)
- `app_studio.process` — the process/enforcement library (doctor, doctrine_linter, gates, energy, etc.)

**What is NOT changing:** `app_studio` and `rigapp` stay as-is. No renames, no file moves inside `app_studio/`. The brownfield constraint is additive-only.

**What is being added:** A new top-level package `rig_ops` that:
1. Wraps the authored-experience harnesses (the 15 slash commands) as callable Python functions
2. Exposes those functions as a CLI (`rig <command>`)
3. Exposes those same functions as MCP tools (`python -m rig_ops.mcp`)
4. Is pip-installable as `rig-ops` (separate distribution name from existing `rig-app-studio`)

---

## 2. Package Structure

```
rig-operating-procedures/
├── pyproject.toml                    ← add [project.optional-dependencies].mcp + new [project.scripts]
│
├── app_studio/                       ← UNCHANGED (existing generator + rigapp)
│   └── ...
│
└── rig_ops/                          ← NEW top-level package
    ├── __init__.py
    ├── __main__.py                   ← `python -m rig_ops` → same as `rig --help`
    │
    ├── harnesses/                    ← one module per authored-experience command
    │   ├── __init__.py
    │   ├── ae.py                     ← /ae harness (director mode router)
    │   ├── arc.py                    ← /arc (3-act arc authoring)
    │   ├── app_arc.py                ← /app-arc (protagonist journey)
    │   ├── website_arc.py            ← /website-arc (story-is-website audit)
    │   ├── doctrine_check.py         ← /doctrine-check (liveness audit)
    │   ├── process_design.py         ← /process-design (outcome-is-process)
    │   ├── interaction_score.py      ← /interaction-score (foley layer scorer)
    │   ├── strategy_run.py           ← /strategy-run (conviction arc harness)
    │   ├── gtm_run.py                ← /gtm-run (buyer conviction GTM)
    │   ├── linkedin_run.py           ← /linkedin-run (belief-change post harness)
    │   ├── build_slice.py            ← /build-slice (capability-first build)
    │   ├── phronema_ingest.py        ← /phronema-ingest (trust arc for knowledge)
    │   ├── business_os_intake.py     ← /business-os-intake (living company model)
    │   ├── perspective_blend.py      ← /perspective-blend (conceptual collision engine)
    │   └── hermes_doc.py             ← /hermes-doc (director-mode meta-command)
    │
    ├── docs/                         ← doc loader — reads authored-experience/*.md at runtime
    │   ├── __init__.py
    │   └── loader.py                 ← DocLoader: loads doctrine cards by key; bundled via package-data
    │
    ├── models.py                     ← shared Pydantic request/response models (HarnessRequest, HarnessResult)
    ├── runner.py                     ← HarnessRunner: route name → harness fn → HarnessResult
    │
    ├── cli.py                        ← thin argparse CLI; calls runner.py; prints to stdout
    └── mcp.py                        ← MCP server; registers runner.py functions as tools
```

### Relationship to existing `app_studio`

`rig_ops` has a **one-way dependency** on `app_studio.process` for the ops-level commands (doctor, energy, deviate, approve, proof). It never imports from `app_studio` agents or generators. `app_studio` has zero knowledge of `rig_ops`.

```
rig_ops.harnesses.*          →  no app_studio imports (pure prompt/LLM harnesses)
rig_ops.cli + rig_ops.mcp    →  rig_ops.runner → rig_ops.harnesses.*
                                               └→ app_studio.process.*  (ops commands only)
```

---

## 3. Shared Implementation Layer

```
rig_ops/models.py
┌───────────────────────────────────────────────┐
│ HarnessRequest                                │
│   command: str          # e.g. "arc"          │
│   subject: str          # the $ARGUMENTS text │
│   flags: dict[str, Any] # optional switches   │
│                                               │
│ HarnessResult                                 │
│   ok: bool                                    │
│   command: str                                │
│   output: str           # markdown text       │
│   structured: dict | None  # parsed verdicts  │
│   gate_pass: bool | None   # for gate commands│
│   error: str | None                           │
└───────────────────────────────────────────────┘

rig_ops/runner.py
┌───────────────────────────────────────────────┐
│ HarnessRunner                                 │
│   .run(req: HarnessRequest) → HarnessResult   │
│   .list_commands() → list[CommandMeta]        │
│                                               │
│ Internally:                                   │
│   REGISTRY: dict[str, HarnessFn]             │
│   routes req.command → harness fn            │
│   harness fn receives (subject, flags, docs)  │
│   returns HarnessResult                       │
└───────────────────────────────────────────────┘

rig_ops/docs/loader.py
┌───────────────────────────────────────────────┐
│ DocLoader                                     │
│   .get(key: str) → str   # raw doctrine text  │
│   .keys() → list[str]    # all loadable docs  │
│                                               │
│ Loads from:                                   │
│   docs/authored-experience/**/*.md            │
│   (bundled in wheel via package-data)         │
└───────────────────────────────────────────────┘
```

**LLM call strategy:** Each harness module wraps its doctrine prompt (loaded from `docs/loader.py`) + the user's subject text into an Anthropic API call using the existing `anthropic` dependency. The `ANTHROPIC_API_KEY` env var is required. Harnesses that are purely structural (e.g. `doctrine-check` scoring a provided artifact) vs. fully generative (e.g. `arc`) both go through the same runner interface — the harness module decides whether to call the LLM or return a structured analysis of provided input.

**Ops commands** (doctor, energy, deviate, approve, proof, critical, mission) are not LLM harnesses. They call the existing `app_studio.process.*` and `app_studio.rigapp.*` library functions directly and return their structured JSON output wrapped in `HarnessResult`.

---

## 4. CLI Design

**Entrypoint:** `rig` (registered in `pyproject.toml`)
**Invoke:** `python -m rig_ops` also works.

**Global flags:**
- `--json` — emit raw JSON (HarnessResult) instead of formatted markdown
- `--no-color` — suppress ANSI in terminal output
- `--repo PATH` — for ops commands, the mission/repo root (default: `.`)

### 4.1 Authored-Experience Commands

| Command | Positional arg | Key flags | What it does |
|---------|---------------|-----------|--------------|
| `rig ae <subject>` | subject text | — | Director-mode router; applies full AE doctrine and routes to the right vehicle card |
| `rig arc <subject>` | subject text | — | Authors a 3-act arc (Setup → Valley → Peak) for any subject |
| `rig app-arc <subject>` | subject text | — | Protagonist journey map for an app (vc2 doctrine) |
| `rig website-arc <subject>` | subject text | — | Full website story audit (vc1 doctrine) — scene map, camera grammar, valley, Wow Gate |
| `rig doctrine-check <artifact>` | artifact description or path | `--file PATH` | Liveness audit: 5 doctrine Qs, ALIVE/DEAD/NEEDS VALLEY verdict |
| `rig process-design <subject>` | subject text | — | Designs/audits a process as a 3-act transformation (vc3 doctrine) |
| `rig interaction-score <subject>` | subject text | `--interactions LIST` | Foley-layer score for a UI interaction set (vc4 doctrine) |
| `rig strategy-run <decision>` | decision text | `--stakes high\|medium\|low` | Full conviction-arc harness: intake → options → forecast → red-team → ethics → committed bet |
| `rig gtm-run <subject>` | subject/product text | `--buyer TEXT` `--proof TEXT` | Full GTM buyer-conviction arc harness |
| `rig linkedin-run <subject>` | subject text | `--belief-from TEXT` `--belief-to TEXT` `--reader TEXT` | Full LinkedIn belief-change post harness |
| `rig build-slice <capability>` | capability in transformation form | `--repo PATH` | Capability-first build harness with doctrine gates |
| `rig phronema-ingest <artifact>` | URL, path, or pasted text | `--file PATH` | Trust-arc ingestion: raw artifact → earned canonical knowledge |
| `rig business-os-intake <company>` | company name + context | `--relationship TEXT` | Builds/updates a living 12-part company operating model |
| `rig perspective-blend <conceptA> x <conceptB>` | two concepts | `--topic TEXT` for auto-collision | Conceptual blending collision engine |
| `rig hermes-doc <request>` | any request text | — | Director-stance meta-command; applies AE doctrine before any output |

### 4.2 Ops Commands (wrapping existing rigapp/process)

| Command | Args | What it does |
|---------|------|--------------|
| `rig doctor` | `[--repo PATH]` | Health check: rules contract, typed spine, doctrine lint |
| `rig energy score` | `--count key=N [...]` `[--route B1\|B2\|B3\|B4\|Hotfix]` | Calibration-v2 energy gate score |
| `rig energy baseline` | — | Show frozen energy baseline |
| `rig deviate score` | `--features JSON_PATH` `[--tier client]` `[--mode quick\|standard\|doctrine]` | 40-engine deviate quality score |
| `rig deviate engines` | — | List the 40 deviate engines |
| `rig approve` | `--dir PATH` `--phrase "APPROVE <missionId>"` | Gate-D typed approval |
| `rig proof verify` | `--dir PATH` | verify_chain + v1000 harness; exit 0 only if both green |
| `rig critical identify` | `--dir PATH` `[--write]` | Identify 3-5 critical processes from SpecPacket |
| `rig critical prove` | `--dir PATH` `--serve APP_DIR\|--app-url URL` | Prove critical processes with visual proof |
| `rig mission new` | `--dir PATH` `--id ID` `--objective TEXT` | Create a new mission |
| `rig mission status` | `--dir PATH` | Mission state, packet chain, next legal action |
| `rig next` | `--dir PATH` | Single next legal stage + command to advance it |

### 4.3 Output Format

Default (human terminal): formatted markdown with ANSI headings, verdict blocks, and a final status line.

With `--json`: emits a single `HarnessResult` JSON object, newline-terminated, suitable for piping.

```
# default
rig arc "a solo founder deciding to fire their first employee"
[markdown arc output with headings, valley block, peak block]
VERDICT: ALIVE — arc successfully authored

# --json
{"ok": true, "command": "arc", "output": "...", "structured": {"verdict": "ALIVE", ...}, "gate_pass": null, "error": null}
```

---

## 5. MCP Server Design

**Entrypoint:** `python -m rig_ops.mcp`
**Transport:** stdio (default); `--transport sse --port 8765` for HTTP SSE.
**MCP protocol version:** 2025-03-26

The server registers one tool per CLI command. Every tool returns a text/plain content block containing the HarnessResult JSON. Structured verdicts are also surfaced in the tool description so agents can gate on them without parsing.

### 5.1 MCP Tool Schema Table — Authored-Experience Tools

| Tool name | Input schema (required) | Input schema (optional) | Returns |
|-----------|------------------------|------------------------|---------|
| `ae` | `subject: string` | — | HarnessResult JSON; `structured.route` names which vehicle card was applied |
| `arc` | `subject: string` | — | HarnessResult JSON; `structured.verdict` = ALIVE/DEAD/NEEDS_VALLEY |
| `app_arc` | `subject: string` | — | HarnessResult JSON; `structured.protagonist`, `structured.emotional_moments[]` |
| `website_arc` | `subject: string` | — | HarnessResult JSON; `structured.scene_map[]`, `structured.wow_gate`, `structured.valley` |
| `doctrine_check` | `artifact: string` | `file_path: string` | HarnessResult JSON; `structured.verdict` = ALIVE/DEAD/NEEDS_VALLEY, `structured.q1`…`q5` |
| `process_design` | `subject: string` | — | HarnessResult JSON; `structured.transformation_type`, `structured.act1`, `structured.act2`, `structured.act3` |
| `interaction_score` | `subject: string` | `interactions: string[]` | HarnessResult JSON; `structured.score_sheet[]`, `structured.duck_rule_map[]`, `structured.latency_budget[]` |
| `strategy_run` | `decision: string` | `stakes: "high"\|"medium"\|"low"` | HarnessResult JSON; `structured.committed_bet`, `structured.falsification_criteria`, `structured.deviate_score` |
| `gtm_run` | `subject: string` | `buyer: string`, `proof: string` | HarnessResult JSON; `structured.buyer_icp`, `structured.conviction_arc`, `structured.assets[]` |
| `linkedin_run` | `subject: string` | `belief_from: string`, `belief_to: string`, `reader: string` | HarnessResult JSON; `structured.hook`, `structured.body`, `structured.verdict` |
| `build_slice` | `capability: string` | `repo: string` | HarnessResult JSON; `structured.gate_pass`, `structured.slice_plan[]` |
| `phronema_ingest` | `artifact: string` | `file_path: string` | HarnessResult JSON; `structured.trust_level`, `structured.canonical_entry` |
| `business_os_intake` | `company: string` | `relationship: string` | HarnessResult JSON; `structured.model_parts[]` (12 parts) |
| `perspective_blend` | `concept_a: string`, `concept_b: string` | `topic: string` | HarnessResult JSON; `structured.signature_question`, `structured.collision_map` |
| `hermes_doc` | `request: string` | — | HarnessResult JSON; `structured.entry_state`, `structured.exit_state`, `structured.arc`, `structured.gate` |

### 5.2 MCP Tool Schema Table — Ops Tools

| Tool name | Input schema (required) | Input schema (optional) | Returns |
|-----------|------------------------|------------------------|---------|
| `rig_doctor` | — | `repo: string` | HarnessResult JSON; `structured.status` = GREEN/RED, `structured.checks[]` |
| `rig_energy_score` | `counts: object` | `route: string`, `no_rollback: boolean` | HarnessResult JSON; `gate_pass: boolean`, `structured.verdicts[]` |
| `rig_energy_baseline` | — | — | HarnessResult JSON; `structured.baseline` object |
| `rig_deviate_score` | `features_json: string` | `tier: string`, `mode: string` | HarnessResult JSON; `gate_pass: boolean`, `structured.rig_l_score`, `structured.engine_results[]` |
| `rig_deviate_engines` | — | — | HarnessResult JSON; `structured.engines[]` (40 items) |
| `rig_approve` | `mission_dir: string`, `phrase: string` | — | HarnessResult JSON; `gate_pass: boolean` — phrase must match exactly or returns error |
| `rig_proof_verify` | `mission_dir: string` | — | HarnessResult JSON; `gate_pass: boolean`, `structured.chain_ok`, `structured.harness_status` |
| `rig_critical_identify` | `mission_dir: string` | `write: boolean` | HarnessResult JSON; `structured.critical_processes[]` |
| `rig_critical_prove` | `mission_dir: string` | `serve_dir: string`, `app_url: string` | HarnessResult JSON; `gate_pass: boolean`, `structured.visual_proofs[]` |
| `rig_mission_new` | `mission_dir: string`, `mission_id: string`, `objective: string` | `owner: string` | HarnessResult JSON |
| `rig_mission_status` | `mission_dir: string` | — | HarnessResult JSON; `structured.state` object |
| `rig_next` | `mission_dir: string` | — | HarnessResult JSON; `structured.next_action`, `structured.command` |

### 5.3 MCP Server Implementation Notes

- **Library:** `mcp` (the official Python SDK — `pip install mcp`). No custom framing.
- **All tools are synchronous.** LLM harnesses use `anthropic` in blocking mode inside the tool handler. If async is later needed, swap to `asyncio.run()` wrapper — the runner interface is sync-first.
- **Tool descriptions** include the one-sentence doctrine summary from the command's `.md` source so agents understand what the tool does without reading doc files.
- **Errors** are returned as `HarnessResult(ok=False, error="...")` in the text content, not as MCP error responses. This keeps agent parsing consistent.
- **Gate-D in MCP context:** `rig_approve` requires the exact phrase as a required string parameter. The MCP server does not add a confirmation step — the calling agent is responsible for obtaining the phrase from a human before invoking this tool. This matches the Gate-D doctrine: the human decision happens before the tool call.

---

## 6. Entry Points in pyproject.toml

```toml
# Add to existing [project.scripts]:
rig = "rig_ops.cli:main"

# Add new optional dependency group:
[project.optional-dependencies]
mcp = ["mcp>=1.0"]

# Add to [tool.setuptools.packages.find]:
include = ["app_studio", "app_studio.*", "rig_ops", "rig_ops.*"]

# Add to [tool.setuptools.package-data]:
"rig_ops" = [
    "docs/**/*.md",   # authored-experience doctrine cards bundled into wheel
]
```

The distribution name stays `rig-app-studio` OR a new name `rig-ops` is registered. **Recommendation: new name `rig-ops`.** Rationale: it installs the `rig` command without shipping the full generator (which has heavier dependencies). The `rig-ops` wheel depends on `rig-app-studio` for the ops library; `rig-app-studio` has zero dependency on `rig-ops`.

---

## 7. Distribution

**pip install rig-ops** installs:
- The `rig_ops` package
- The `rig` CLI entrypoint
- The `mcp` extra: `pip install rig-ops[mcp]` additionally installs the `mcp` SDK and enables `python -m rig_ops.mcp`

The authored-experience doctrine `.md` files are bundled into the wheel via `package-data` so the `DocLoader` works in an installed wheel without the source tree.

**Running the MCP server:**

```bash
# stdio (for Claude Desktop / Cursor / Hermes MCP config)
python -m rig_ops.mcp

# SSE (for HTTP-based agents)
python -m rig_ops.mcp --transport sse --port 8765
```

**Claude Desktop config entry:**
```json
{
  "mcpServers": {
    "rig-ops": {
      "command": "python",
      "args": ["-m", "rig_ops.mcp"],
      "env": { "ANTHROPIC_API_KEY": "<key>" }
    }
  }
}
```

---

## 8. Dependencies

### Already in pyproject.toml (no change needed)
- `pydantic>=2.5` — models.py uses this
- `anthropic>=0.40` — LLM harness calls
- `jinja2>=3.1` — not used by rig_ops directly but already present
- `jsonschema>=4.20` — not used by rig_ops directly

### New (add to pyproject.toml)
- `mcp>=1.0` — **optional** (`rig-ops[mcp]` extra only); not required for the CLI

### No new dependencies beyond mcp
The harnesses call the Anthropic API directly using the existing `anthropic` SDK. There is no LangChain, no LlamaIndex, no additional framework. The `DocLoader` uses stdlib `importlib.resources` to locate bundled markdown files.

---

## 9. Implementation Layer Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                        ENTRY POINTS                                 │
│                                                                     │
│   rig <cmd> [args]           python -m rig_ops.mcp                  │
│   (rig_ops/cli.py)           (rig_ops/mcp.py)                       │
└──────────────┬──────────────────────────┬───────────────────────────┘
               │                          │
               ▼                          ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      rig_ops/runner.py                              │
│                                                                     │
│   HarnessRunner.run(HarnessRequest) → HarnessResult                 │
│   routes: command → harness fn                                      │
│   handles: error wrapping, doc injection, result normalization      │
└──────────┬──────────────────────────────────────┬───────────────────┘
           │                                      │
           ▼                                      ▼
┌──────────────────────┐             ┌────────────────────────────────┐
│ rig_ops/harnesses/*  │             │  app_studio.process.*          │
│                      │             │  app_studio.rigapp.*           │
│  ae.py               │             │                                │
│  arc.py              │             │  process.doctor                │
│  app_arc.py          │             │  process.doctrine_linter       │
│  website_arc.py      │             │  process.metrics               │
│  doctrine_check.py   │             │  process.engines.*             │
│  process_design.py   │             │  rigapp.cli (approve, mission) │
│  interaction_score.py│             │  gates.runner                  │
│  strategy_run.py     │             │  checks.rig_v1000_harness      │
│  gtm_run.py          │             │                                │
│  linkedin_run.py     │             └────────────────────────────────┘
│  build_slice.py      │
│  phronema_ingest.py  │
│  business_os_intake.py│
│  perspective_blend.py │
│  hermes_doc.py        │
└──────────┬────────────┘
           │
           ▼
┌──────────────────────┐
│ rig_ops/docs/loader.py│
│                       │
│  DocLoader.get(key)   │
│  → bundled .md text   │
│  (doctrine cards)     │
└───────────────────────┘
           │
           ▼
┌──────────────────────────────────────────────────────┐
│  docs/authored-experience/                            │
│  (bundled in wheel via package-data)                  │
│                                                       │
│  00-ROOT-DOCTRINE.md                                  │
│  vehicle-cards/vc1-story-is-website.md               │
│  vehicle-cards/vc2-experience-is-app.md              │
│  vehicle-cards/vc3-outcome-is-process.md             │
│  vehicle-cards/vc4-feeling-is-interaction.md         │
│  vehicle-cards/vc5-life-is-os.md                     │
│  vehicle-cards/vc6-collaboration-is-director.md      │
│  studio-cards/sc-strategy-doctrine.md                │
│  studio-cards/sc-strategy-operational.md             │
│  studio-cards/sc-gtm-doctrine.md                     │
│  studio-cards/sc-gtm-operational.md                  │
│  studio-cards/sc-linkedin-doctrine.md                │
│  studio-cards/sc-linkedin-operational.md             │
│  build-cards/bc-*.md                                 │
│  intelligence/coinvent-theory.md                     │
└──────────────────────────────────────────────────────┘
```

---

## 10. Flat File Layout (new files only)

```
rig_ops/__init__.py
rig_ops/__main__.py
rig_ops/cli.py
rig_ops/mcp.py
rig_ops/models.py
rig_ops/runner.py
rig_ops/docs/__init__.py
rig_ops/docs/loader.py
rig_ops/harnesses/__init__.py
rig_ops/harnesses/ae.py
rig_ops/harnesses/arc.py
rig_ops/harnesses/app_arc.py
rig_ops/harnesses/website_arc.py
rig_ops/harnesses/doctrine_check.py
rig_ops/harnesses/process_design.py
rig_ops/harnesses/interaction_score.py
rig_ops/harnesses/strategy_run.py
rig_ops/harnesses/gtm_run.py
rig_ops/harnesses/linkedin_run.py
rig_ops/harnesses/build_slice.py
rig_ops/harnesses/phronema_ingest.py
rig_ops/harnesses/business_os_intake.py
rig_ops/harnesses/perspective_blend.py
rig_ops/harnesses/hermes_doc.py
```

**Total new files:** 25 (not counting `pyproject.toml` edits). Zero files deleted or moved.

---

## 11. Build Class Gates (B3 Brownfield)

Per RIG Build Doctrine, B3 requires:

- [ ] **Characterization tests** of existing `app_studio.process.*` library before touching it (confirm what it returns today)
- [ ] **Approval** (Gate-D) before the `rig_ops` package is published to PyPI or added to any external agent config
- [ ] **Expand-contract** on `pyproject.toml`: add `rig_ops` to `find.include` and `package-data` in a separate commit that passes CI before the harness code is added
- [ ] **Adversarial verification**: break `DocLoader.get("missing_key")` → confirm error before wiring to harnesses
- [ ] **ProofPacket** sealed before claiming done: CLI `rig --help` renders clean, `rig doctor` exits 0, `python -m rig_ops.mcp` starts and lists tools

---

## 12. Open Decisions (resolve before implementation)

1. **Distribution name**: `rig-ops` (new PyPI package) vs folding into `rig-app-studio` as a namespace. Recommendation: `rig-ops` as a separate package that depends on `rig-app-studio`. Keeps the generator install separate from the harness install.

2. **LLM model**: Which Claude model do the harnesses call? Options: `claude-sonnet-4-5` (default, cost-efficient for harnesses), `claude-opus-4-5` (for `strategy-run` and `doctrine-check` where reasoning depth matters). Recommendation: default to `claude-sonnet-4-5`, allow override via `--model` flag and `RIG_OPS_MODEL` env var.

3. **Streaming**: Should CLI output stream tokens as they arrive (better UX) or buffer and emit at completion (simpler JSON mode)? Recommendation: stream by default in terminal, buffer for `--json`.

4. **Phronema persistence**: `phronema-ingest` implies writing to a memory store. Does it write to a local SQLite/JSON file, push to an external Phronema API, or just return the canonical entry for the caller to store? Recommendation: return-only for v1; caller decides storage. Add `--output PATH` to write to a file.

5. **`build-slice` repo integration**: The `/build-slice` harness implies actually running build gates. For v1, spec it as a planning harness only (outputs a slice plan + doctrine gate checklist). Gate-D for actual build execution is a v2 concern.
