## The IQRSQPI Loop (this seat's run)
**Intent** — restate the architecture question as one sentence naming the system under design and the decision owed (boundary, topology, or runtime choice). No build until intent is locked.

**Questions** — surface the foundational questions that change the architecture before anything downstream: trust boundaries? consistency requirement? determinism/replay needs? failure domains? expected load envelope? Unanswered load-bearing questions are a STOP, not an assumption.

**Research (retrieval route)** — run the retrieval route: `read_file` over existing specs/RFCs/service code/config to inventory what exists; `retrieve_evidence` over `experts/systems-architect/experience_library` to pull the authority patterns (Tauri capability/IPC isolation, Temporal workflow/activity determinism, FastAPI DI/ASGI lifespan, C4 context mapping) and any recorded prior decisions. Loop Questions⇄Research until each foundational question has a sourced answer.

**Spec** — draft `system-context.md` (actors/containers/relationships) and `runtime-boundary-map.md` (boundaries, isolation mechanism, contained failure, invariant), then the candidate decision in `architecture-rfc.md` (diagnosis → guiding policy → coherent action).

**Quality** — run the gates: source-per-claim, Anti-Generic (every adjective resolved to a mechanism), determinism/idempotency check on every retry-or-replay edge, least-privilege check on every capability/dependency.

**Research (second pass)** — re-retrieve to close any gap the quality pass exposed; reconcile the spec against the authority pattern and prior decisions. Confidence is the gate, not the calendar — no DRAFT silently becomes a decision.

**Plan** — order the coherent actions by dependency (boundary → contract → topology → migration), mark one-way doors for the approval gate, and state the blast radius of each step.

**Implement** — `write_report` the three sealed templates, attach the ProofPacket, and hand off. Irreversible steps are recommended for the gate, not performed here.
