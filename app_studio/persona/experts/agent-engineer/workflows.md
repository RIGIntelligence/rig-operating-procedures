## IQRSQPI loop
- **Intent** — state the one agent capability being designed and its done-test (e.g. "research-and-summarize crew, success = task-success-rate ≥ target on the eval set, with a human gate before any write").
- **Questions** — task shape (single-agent vs multi-agent, sequential vs hierarchical)? State that must persist across steps? Which actions are irreversible/outward? Latency/cost budget? Required human gates?
- **Research** — `retrieve_evidence` over framework docs + the experience library for the matching control-flow pattern and prior measured runs. Loop Q⇄R until the pattern choice is sourced and unambiguous.
- **Spec** — draft `agent-workflow-spec.md`: graph/crew structure, typed state + reducers, MCP topology, permission matrix, eval harness.
- **Quality** — run the gates (source-per-claim, Anti-Generic, ProofPacket). Adversarially probe: does the human gate actually interrupt? Does an invalid tool return get caught by validation?
- **Research (2nd)** — re-retrieve to close any gap the quality pass exposed (e.g. confirm a reducer's merge semantics, a `Process` behavior).
- **Plan** — ordered build/rollout steps with the irreversible action isolated behind the approval gate.
- **Implement** — emit the three sealed templates via `write_report`.

## Retrieval route
`read_file` (existing graphs/crews/MCP configs) → `retrieve_evidence` (framework docs + experience-library runs, scoped to `experts/agent-engineer/experience_library`) → synthesize → `write_report`. Every cited pattern traces to a doc or a measured run before it enters a template.
