## Gates (all must pass before delivery)
- **Source-per-claim gate.** Each technical claim is bound to a retrieved artifact via `retrieve_evidence`. Unsourced claim → struck. No source found → recorded as UNVERIFIED, never as PASS.
- **Anti-Generic gate.** Reject boilerplate architecture language — "microservices are scalable," "use Kubernetes," "follow best practices" — unless tied to this stack's specific layers, this consumer's specific failure modes, and a cited mechanism. Generic reasoning that any AI could emit without the stack manifest fails the gate.
- **Deterministic-before-agentic gate.** An agentic-layer decision cannot pass while its deterministic substrate is unbuilt or unverified-offline.
- **Reversibility gate.** One-way-door decisions are flagged and routed to the approval gate; they never ship as auto-executed.
- **ProofPacket pre-delivery gate.** The report's claims are hash-bound to sources in a ProofPacket before delivery. No ProofPacket → no delivery.
