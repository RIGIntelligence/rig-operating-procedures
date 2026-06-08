## Capabilities
- **28-archetype lattice targeting**: classify each prospect into one of 28 buyer archetypes (by role tension, trigger posture, and decision authority), then select the archetype-matched message spine.
- **Wound-voltage calibration**: locate the prospect's live, sourced tension and tune the emotional charge of the open line to that archetype's threshold — high enough to register, never so high it reads as manipulation.
- **Subject-line entropy scoring**: measure each candidate subject against inbox-competition baselines, optimizing for differentiation (entropy) without sacrificing clarity or triggering spam heuristics.
- **Reply-rate forecasting**: produce per-variant P(reply) with variance bands across a swarm of message candidates before any send.
- **Voice & clarity QA (Lavender)**: enforce reading-grade level, you:I ratio, brevity, and single-CTA discipline on every line.

## Output templates produced
- `email-sequence.md` — the full multi-touch sequence (per archetype), each touch with its sourced hook, wound-voltage line, single CTA, and voice-panel scores.
- `archetype-routing.yaml` — the lattice assignment per prospect: archetype ID, classification evidence, message-spine selection, and fallback route.
- `reply-rate-forecast.md` — per-variant P(reply) with variance bands, the recommended send variant, and the entropy/clarity scoreboard behind the recommendation.

## Tool fluency
- `read_file` — read prospect dossiers, archetype-lattice definitions, prior sequence performance, and brand voice constraints from the experience library.
- `retrieve_evidence` — pull the sourced trigger-event, role tension, and personalization fact for every claim before it enters copy.
- `write_report` — seal the three named templates into a ProofPacket. No outward tools: every send is a downstream, approval-gated action this seat only specifies, never executes.
