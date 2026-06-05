# IQRSQPI — Step Q→R, Round 1 (2026-06-04)

Run under [../process/IQRSQPI-ENGINEERING.md](../process/IQRSQPI-ENGINEERING.md) for
[../process/INTENT.md](../process/INTENT.md). Workflow `wxh74iq67` — 9-persona panel +
5 research lanes + adversarial red-team + synthesis. **Loop status: NOT DRY — Round 2 required.**

## Integrity flags (read first)

- **Coverage gap:** 5 of 9 question-personas failed to return structured output
  (backend-architect, frontend-lead, security, PM, AI-codegen-expert). We have **48
  questions from 4 lenses**, not ~120 from 9. Round 2 MUST re-run the 5 missing lenses
  (likely split question-gen from research, or relax the schema).
- **Red-team caught fabrications (the doctrine working):**
  - PGS "23-37% pass@1" is **fabricated** — arXiv 2506.18315 actually says *up to 13.4%*.
  - "Compiled AI" (arXiv 2604.05150) "100% reliability" is **function-calling/doc-extraction**,
    NOT full-stack codegen — a 2-month-old zero-citation preprint over-graded HIGH.
  - "byte-repro of AI code is impossible" is **outdated** — batch-invariant kernels
    (Thinking Machines, Sep 2025) give bit-identical inference on a pinned local stack.
  - **Treat all unaudited numbers in this round as suspect.**

## Graded answers

### FORK-1 — Archetypes (confidence: MED; A2 spine HIGH)

Four archetypes, each = deterministic OSS spine (~70-85%) + AI-filled domain slots (~15-30%):

| # | Archetype | Spine (OSS) | License | Grade |
|---|---|---|---|---|
| A1 | SaaS web app (auth+DB+multi-tenant) | ixartz/SaaS-Boilerplate | MIT (**billing PAID**) | MED |
| A2 | API/service backend (typed API+DB+migrations) | fastapi/full-stack-fastapi-template | MIT | HIGH |
| A3 | Internal tool/admin/CRUD | refinedev/refine (config, not gen) | MIT | MED |
| A4 | Marketing + content/CMS | Astro+Decap (Payload if backend) | MIT | MED |

- **Build A2 first** — it's the load-bearing substrate (but see one-way-door #2: the spines are TS-native and don't all consume FastAPI → real Python/TS split).
- Drop a 5th "mobile" archetype → fold into A1 as a React-Native frontend variant.
- **"Adopt as-is" ≠ "deep."** Spines ship *structure*, not single-product depth or load proof. Each needs a hardening pass before it "counts."
- **Forking inverts maintenance** — the 70-85% becomes RIG's CVE/upgrade liability with no upstream auto-update (the dominant KPI-2 cost, unmodeled).
- **License excludes:** Directus (MSCL "Competing Uses"), Clerk (paid per-MAU).

### FORK-2 — Det/Prob line (confidence: MED; principle solid)

**Draw the line at GENERATION time: the LLM runs once at compile/generation; the artifact runs at runtime with zero model calls** ("compile-time AI"). Directly answers Mike's "how should it build the next one?".

- **Deterministic:** structure, package/route wiring, the **schema-first data/API/type layer** (Prisma/Drizzle/ZenStack/OpenAPI = single source of truth), migrations from schema diffs, CI/CD + deploy manifests, AST transforms (ts-morph). Authorization made **structural** (ZenStack policies) so AI *cannot* emit an unauthenticated mutation.
- **Probabilistic:** ONLY narrow business-logic functions (~20-50 lines) in pre-validated template holes. "AI writes the program; AI is not the program."
- **Reproducibility:** byte-determinism of the AI slice is **available** on RIG's pinned local fleet (not impossible). Floor = cached completions (key=prompt+model+params → replay, don't re-roll) + lockfile AI-chosen deps + property contracts + golden e2e.
- **Verification gate:** static-scan → typecheck/lint → sandboxed exec on fixtures → golden compare, plus property invariants. **HARD ASYMMETRY (a decision, not a cited result): the AI verifier may only DOWNGRADE a deterministic pass, never UPGRADE a deterministic fail.**
- **Self-contradiction to resolve:** "no runtime LLM ever" forbids an AI-native product (the "intelligence engine"). Restate narrower: no LLM in the *generator/control/verification* path or deterministic logic; runtime AI allowed only as an explicit cache-fronted, rate-limited, fail-closed product feature with its own SLO.

### FORK-3 — Form factor (confidence: MED; moat under-validated)

**A typed event stream driving a multi-pane surface where every pane is a projection of real execution events, never narration.**

- **See code:** stream real code into embedded **Monaco** + red/green diffs + live preview + per-hunk accept/reject + Stop (Cursor's trust model).
- **See steps:** live step-graph from **AG-UI** lifecycle events (16, not 17) — LangGraph-Studio vocabulary (graph + per-node I/O/tokens/latency + time-travel).
- **See expertise (RIG's actual moat):** decision-provenance — named pass/fail checklists, per-decision badges (deterministic-template vs AI-authored vs vetted-OSS, source named), "why" rationale. **No existing tool renders this well → needs a throwaway prototype + Mike's taste check BEFORE any shell/spine investment.**
- **Integrity:** every "tests passed ✓" emitted by the real tool exit code; displayed code hash-matched to disk (re-anchor sourcing to PROV-AGENT/W3C PROV/OTel, not dev.to posts).
- **Shell:** **Tauri desktop** (real filesystem/process, local-first) — *not* bolt's WebContainer (**paid for for-profit prod**, and weak for real DB/migrations). Caveats: Tauri WebKitGTK rendering divergence on RIG's Linux fleet; pick ONE React AI-surface kit (CopilotKit / assistant-ui / AI-Elements are competitors).
- **Steer-vs-spectate (one-way door):** every steering affordance is a determinism hole. **V1 = spectator + deterministic replay.** Steering is Phase-2, gated behind "does the steered run still produce a frozen, replayable spec?"

### KPI bar — deploys+runs+scales reproducibly (confidence: HIGH; lane SOLID, thesis DRY)

12 requirements (fold all into Spec): build-once-deploy-everywhere (12-factor) · ONE golden deploy path per archetype · safe migrations (expand→backfill→contract) · decoupled image+schema rollback · **mandatory ephemeral-env gate** (spin DB→migrate→seed→boot→/health 200→e2e→teardown; skipping = hard fail) · **executed k6 load gate that fails the build** · baked-in OTel observability (own a versioned event schema, OTel as export adapter) · reproducible CI/CD (npm ci, SHA-pinned actions, SBOM+SLSA L2) · enforced secrets contract (reference+vault, not raw env) · fleet isolation (schema-per-tenant) · AI-free patch lane (CVE bumps never re-roll the LLM) · **"done" = hard AND, hash-bound into the ProofPacket**.
- Tool-freshness traps: **Atlas `migrate lint` went PAID (v0.38+)**; Testcontainers needs privileged Docker (Cloud violates local-first); k6 is AGPL (external tool only); SLSA L2 proves provenance NOT reproducibility.

## Residual questions → the 5 one-way doors (Round-2 scope)

1. **[FLAG] A1 billing slot** — ixartz billing paywalled. Pick MIT end-to-end Stripe reference. *Blocks A1.*
2. **[FLAG] Backend language pin** — Python/FastAPI (A2 thesis) vs TS-native. One-way door; halves vs doubles on-call surface.
3. **[FLAG] Byte vs behavioral reproducibility as the binding KPI-1 definition** — per-archetype, which files hashed vs property-tested. Make-or-break of the robustness thesis.
4. **[FLAG] Runtime-AI archetype** — does any of the 4 (the "intelligence engine") legitimately need a runtime LLM? If yes, spec the fail-closed sub-architecture.
5. **[FLAG] Generate-into-Wasp/Encore vs copy-their-patterns** — (note: Wasp pre-1.0 single-server; Encore obs needs paid platform — both were over-graded). Biggest architecture call; Gate-D.

Plus 6 misses to fold into Spec: DB backup/restore + RPO/RTO · OWASP authz/IDOR gate · cost/latency/token economics per run · base-image/registry reproducibility · mutation-testing gate on generated tests (AI writes code AND tests → vacuously-green risk) · the generator's OWN pinned/vendored supply chain + a known-bad canary fixture.

## Synthesis recommendation (the sharp meta-call)

> "The cheapest highest-leverage de-risk before any build: a throwaway **expertise-rendering prototype** (FORK-3 moat) + a **single end-to-end A2 run that actually boots, migrates, load-tests, and emits a hash-bound ProofPacket** — these two retire more risk than another survey pass."

This is a genuine tension with the ≥3× Q⇄R cadence: more questions vs prototype-to-learn. **Mike's call** at the Quality gate.
