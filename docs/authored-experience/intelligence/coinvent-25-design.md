# 10 More COINVENT Collisions — Design Doc (C16–C25)
## New RIG Procedures via Conceptual Blending — Continuation

**Status:** Design-only. Pick survivors. Then build.
**Method:** Same as the 15-collision doc — COINVENT 4-space model (I1 × I2 → G → T) applied to RIG's existing doctrines × high-value external domains. This is the continuation: collisions 16 through 25.
**Gate before building:** Novelty ≥ 7, Integration ≥ 7. Weak blends were cut (see "Cut for cause" appendix). Survivors here all clear the gate.
**Scoring note:** This batch scores on a 5-axis frame — Integration, Web, Novelty, Unpacking, Cost — with **overall = (Integration × Web × Novelty) / Cost**. Higher unpacking means the procedure decomposes into concrete, buildable machinery rather than a slogan.

Each entry: Input spaces → Generic space (lgg) → Emergent structure → **Signature question** → Proposed procedure → Blend score.

---

## HOW TO READ THIS DOC

- **Emergent** = what is true in the blend that is true in NEITHER source alone. This is the moat.
- **Signature question** = the question only this collision can ask. If you can ask it without the blend, the blend failed.
- **Type** = what kind of output this becomes (procedure / harness / loop / knowledge set)
- **Score** = (Integration × Web × Novelty) / Cost, with Unpacking reported alongside as the buildability axis.

---

## THE 10 COLLISIONS (C16–C25)

---

### C16 — Vehicle Card Arc × Map Projections
**Proposed:** The Projection-Lie Ledger
**Type:** Knowledge set
**Rank:** 1

**I1:** Valley/peak transformation arc (Vehicle Cards) — the card tells one true story of a prospect's journey
**I2:** Cartography / map projections — Mercator, Peters, equal-area vs. conformal; every projection sacrifices a property to preserve another; the projection is declared on the map

**Generic space (lgg):** A structure-preserving map from a high-dimensional source onto a low-dimensional rendering that MUST sacrifice some properties to preserve others, where the choice of what to sacrifice is the author's.

**Emergent:** An arc is a Mercator. It necessarily distorts a CHOSEN axis — time, effort, cost, or risk — and you cannot be true to all of them at once. So the card must DECLARE its projection family and the property it knowingly warps, then FAIL if the preserved axis differs from the buyer's actual decision-axis. Cartography has no buyer stakes; the arc treats itself as "the true story." Neither space contains the forced-confession-of-distortion mechanism — a map that admits its lie AND is graded against whether the lie is the one the reader can afford.

**Signature question:** Which dimension of the prospect's real situation does this arc deliberately distort — time, effort, cost, or risk — and have we declared that distortion the way a map declares its projection?

**New procedure:** Projection-declaration header on every card naming the preserved true-axis; distortion register listing the 2–3 warped axes with magnitudes; buyer-projection match that FAILS the card if preserved-axis ≠ buyer's decision-axis; inset-map rule that forces a callout for any load-bearing distortion a savvy buyer will catch; hash-bind the header + register into the ProofPacket so the declared projection is non-repudiable.

**Blend score:** Integration: 9, Web: 9, Novelty: 9, Unpacking: 9, Cost: 3 → **Overall: 243** — Tier 1. Cleanest blend in the set; the forced confession of distortion exists in neither space and maps directly to a hard ProofPacket gate.

---

### C17 — Context-Health Monitoring × Apoptosis (Senescence)
**Proposed:** Session Apoptosis (the Senescence Gate)
**Type:** Harness
**Rank:** 2

**I1:** Context-Health monitoring — file scatter, repeated reads, edit-rejection rate, the 60% ceiling
**I2:** Apoptosis / programmed cell death — senescence markers, the internal death signal, clean termination into a successor, the tumor as a cell that refuses its death signal

**Generic space (lgg):** A bounded unit that degrades in fidelity as it ages and whose operation past its healthy lifespan harms the organism, so safety requires it to detect its own decline and terminate cleanly into a fresh successor.

**Emergent:** A session gains an INTERNAL DEATH SIGNAL keyed to senescence markers — re-reads as re-deriving the already-known; rising edit-rejection as mutation load — that fires BEFORE the 60% ceiling, while a clean handoff is still possible. A session that refuses its death signal and keeps mutating is named a tumor. The 60% gauge alone is a resource cap with no senescence concept; apoptosis alone has no objective and no context-carrying successor. The blend converts a flat resource ceiling into a fidelity-decline detector with a malignancy alarm.

**Signature question:** Is this session dividing cleanly, or has it gone senescent — re-reading the same files and accumulating mutation load — meaning the protective move is to apoptose now rather than at the 60% wall?

**New procedure:** Define senescence markers distinct from the 60% gauge (same-file-read ≥ 3, consecutive-edit-rejections ≥ 3, off-plan touches); compute a senescence score per turn; fire the death signal at threshold even at 40% context; distinguish apoptosis (commit + 20-line handoff genome + push) from necrosis (crash at 60%); raise the tumor alarm on override + climbing rejection rate; the daughter session boots from the handoff genome as a DO-NOT-REDO contract.

**Blend score:** Integration: 9, Web: 8, Novelty: 9, Unpacking: 8, Cost: 3 → **Overall: 216** — Tier 1. Senescence-markers-before-resource-ceiling and the tumor framing are genuinely emergent. Absorbs the rejected Deliverable-Apoptosis (near-dup).

---

### C18 — EVOLVE Risk Ladder × Ferromagnetic Hysteresis
**Proposed:** Coercive Gate — Hysteresis Thresholds for the EVOLVE Risk Ladder
**Type:** Harness
**Rank:** 3

**I1:** EVOLVE profiles (B1–B4 build-risk tiers) — memoryless re-routing; each commit routes on its own diff
**I2:** Ferromagnetic hysteresis — path-dependence, coercivity (the force needed to flip), remanence (the state that persists after the driving field is removed), asymmetric switching thresholds

**Generic space (lgg):** A system whose output state depends on the ordered history of inputs, with a transition requiring more force to cross one way than to fall back the other (asymmetric switching threshold).

**Emergent:** The governing risk-tier becomes a function of the trajectory climbed (remanence), not the current diff. Tier-demotion is COERCIVE: once a mission crosses into B4 it cannot fall back just because the next commit happens to be additive — it must be actively DRIVEN down by rollback rehearsals and clean soaks. This kills the "small clean commit silently relaxes the gate after a dangerous one" exploit that memoryless re-routing creates. EVOLVE is memoryless by design; hysteresis has no build-risk notion. The blend is a remanent tier neither space carries.

**Signature question:** What is the smallest additive commit that should still be governed at B4 because of where the mission has BEEN, not where this diff alone would route it?

**New procedure:** Add `tier_remanence` to mission state; define a per-tier two-threshold loop (UP escalates on the diff; DOWN to a strictly-lower tier requires N clean soaks + a proven rollback rehearsal + zero open contract-changes); effective gate = max(remanent_tier, per-commit_tier); log a `demagnetization_event` with the rollback evidence on each de-escalation and bind it into the ProofPacket.

**Blend score:** Integration: 9, Web: 8, Novelty: 9, Unpacking: 9, Cost: 3 → **Overall: 216** — Tier 1. Path-dependent remanent tier is true in neither space and patches a real memoryless-routing exploit; concrete state field + logged demagnetization event.

---

### C19 — Gate-D × Zero-Knowledge Commit-Then-Reveal
**Proposed:** Sealed-Verdict Gate
**Type:** Harness
**Rank:** 4

**I1:** Gate-D — typed human approval for irreversible actions; the human decides at reveal-time, seeing the finished work
**I2:** Zero-knowledge proofs / cryptographic commit-then-reveal — LOCK a future judgment before consequential information is visible, then REVEAL to prove the locked judgment was not altered

**Generic space (lgg):** A two-phase binding ritual: LOCK the content of a future judgment before consequential information is visible, then REVEAL to prove the locked judgment was not altered between commit and outcome.

**Emergent:** The approver commits to EXACT acceptance criteria — hashed and sealed — BEFORE the agent reveals its finished work or its plea. Approval is then mechanically checked against the seal, not re-decided after seeing polished work. This kills approval-drift: the human rationalizing a yes once the work looks beautiful. Pure Gate-D decides at reveal-time and is therefore exposed to drift; pure ZK has no human-judgment payload. The blend is a pre-committed human verdict that the reveal cannot bend.

**Signature question:** What would I have to see for this to be a NO — and am I willing to seal that answer before the agent shows me its best version?

**New procedure:** Before arming, the approver writes a Sealed Verdict (3–5 concrete pass/fail conditions), hashed to `.gate/sealed-verdict-<id>.sha256`; the agent works blind to the seal; `rig-ops approve` opens the seal, mechanically diffs the artifact against each condition, and shows ONLY per-condition PASS/FAIL; any desired override forces a NEW seal with a logged reason; the ProofPacket binds artifact-hash + sealed-verdict-hash.

**Blend score:** Integration: 9, Web: 8, Novelty: 8, Unpacking: 9, Cost: 2 → **Overall: 288** — Tier 1, highest raw overall. Pre-commitment-before-reveal is structurally absent from both inputs and attacks a real human failure; lowest cost in the set. Ranked behind the three 9-novelty blends on honest novelty (8), but the build is cheapest and the payoff is direct.

---

### C20 — Archon Multi-Stage Harness × Mycelial Networks
**Proposed:** The Fruiting Condition
**Type:** Loop
**Rank:** 5

**I1:** Archon multi-stage agent harness — stages produce outputs; the default is produce-on-every-call
**I2:** Mycology / mycelial networks — a persistent decentralized substrate routes resources invisibly, then commits a costly ephemeral fruiting body only on a multi-signal quorum; the mushroom is not the organism

**Generic space (lgg):** A persistent decentralized substrate that continuously routes resources WITHOUT visible output, then commits a costly, ephemeral, throwaway reproductive output only when a multi-signal threshold is crossed — the visible output is not the organism.

**Emergent:** The harness treats its deliverable as a MUSHROOM the colony spends itself to produce only on quorum-alignment, and is FORBIDDEN to fruit until N independent conditions co-occur. This inverts the agent default of produce-on-every-call into produce-on-condition, and models the durable asset as the substrate (accumulated state), not the deliverable. Archon's stages always produce; mycology has no quorum-gated agent harness. The blend is a colony that mostly stays invisible and reports "still mycelial."

**Signature question:** Have enough independent nutrient signals co-aligned to justify spending the colony on a fruiting body, or should this turn route resources underground and stay invisible?

**New procedure:** A persistent `mycelium.json` colony state that grows across calls with no default output; a fruiting-quorum gate of N independent conditions (e.g. site-scraped AND thesis-locked AND buyer-signal-fresh AND fidelity-bar-met); nutrient-routing-only turns between fruitings that report "still mycelial"; a spore-shed step that composts the deliverable back into reusable wisdom; an adversarial plant that feeds a partial quorum and proves refusal-to-fruit.

**Blend score:** Integration: 9, Web: 8, Novelty: 9, Unpacking: 8, Cost: 3 → **Overall: 216** — Tier 2. Inverting produce-on-call into quorum-gated fruiting with the substrate as the durable asset is genuinely emergent; web trimmed to 8 since "quorum of conditions" overlaps existing gate patterns.

---

### C21 — EVOLVE Hotfix Loop × Control-Theory Dead Time
**Proposed:** Dead-Time Hotfix — Transport Lag as a First-Class Variable in the Compressed EVOLVE Loop
**Type:** Procedure
**Rank:** 6

**I1:** EVOLVE Hotfix profile — the compressed production-incident loop; ship a correction, observe, ship the next
**I2:** Cybernetics / control theory — dead time (transport lag between acting and observing), the over-action and oscillation it causes, the Smith predictor (subtract the predicted effect of the in-flight action from the live signal)

**Generic space (lgg):** A correction taken against a disturbance where the delay between acting and observing the effect is large relative to action cadence, causing the controller to over-act, stack unseen corrections, and oscillate the system worse than the original disturbance.

**Emergent:** `incident_worsening_risk` is named precisely as DEAD-TIME-INDUCED OSCILLATION — shipping fix N before fix N−1 has propagated through deploy + cache + aggregation lag, stacking corrections invisibly. The fix is a lag-lockout plus a Smith-predictor upgrade of predict-before-execute that subtracts the in-flight fix's predicted effect from the live signal. The Hotfix card has no lag model; control theory has no ProofPackets or rollback ceilings. The blend is a compressed incident loop that refuses to act faster than its own observability.

**Signature question:** What is this system's dead time — the lag from deploy to a trustworthy signal — and are we about to ship correction N+1 while N is still in flight and unobserved, oscillating the outage instead of damping it?

**New procedure:** A mandatory dead-time field in the incident ProofPacket (cache TTL + aggregation window + propagation delay); a lag-lockout forbidding a second correction until one dead-time has elapsed OR the Smith-predictor (a JEPA world model) returns a confidence-logged prediction; react to (signal − in-flight-prediction); a tail retro that computes realized-vs-predicted dead time and tunes the drift weights.

**Blend score:** Integration: 9, Web: 8, Novelty: 8, Unpacking: 9, Cost: 3 → **Overall: 192** — Tier 2. Smith-predictor upgrade of predict-before-execute is a concrete, novel mechanism for the highest-stakes loop; novelty held at 8 (dead-time-as-variable is a fairly direct control-theory import) but very high unpacking.

---

### C22 — Cross-Harness Protocol × Incident Command System
**Proposed:** Command-Transfer Handoff
**Type:** Loop
**Rank:** 7

**I1:** Cross-Harness Protocol — Claude / Hermes / Codex / Aider pass context between harnesses; the silo failure is that context is invisible across them
**I2:** Incident command system / firefighting — operational authority is a single transferable object, passed only by explicit witnessed briefing; the receiver performs an independent size-up and verbally assumes command before acting; no commander exceeds a fixed span

**Generic space (lgg):** Operational authority over a live hazardous situation is a single transferable object passed only via explicit witnessed briefing; the receiver must perform an independent size-up and verbally assume command before acting; no commander may exceed a fixed span.

**Emergent:** What is handed between harnesses is not the context dump but COMMAND — a single ownership token. The receiver cannot touch the tree until it does an independent size-up and explicitly assumes command in a witnessed log, with a deliberate ownerless FREEZE-GAP in between so work is never silently dual-owned or orphaned. This kills the cross-harness silo failure. Pure Cross-Harness passes context but never a single ownership token; pure ICS has no LLM goal re-derivation. The freeze-gap — a designed ownerless interval — is in neither space.

**Signature question:** Who holds command RIGHT NOW — and did the current harness do its own size-up, or is it building on the last harness's assumptions it never re-verified?

**New procedure:** A single command token `.harness/command.json` `{commander, missionId, assumed_at, hazards}`; on handoff the outgoing harness writes a size-up brief and sets `commander=NONE` (the freeze-gap begins); the incoming harness MUST independently size up (re-read the goal card, diff the tree against the brief, restate the North Star) before writing `commander=self`; a span ceiling splits authority past 5 open sub-tasks; any mutation while `NONE` or by a non-commander hard-fails `rig-ops doctor`.

**Blend score:** Integration: 9, Web: 9, Novelty: 8, Unpacking: 9, Cost: 3 → **Overall: 216** — Tier 2. The freeze-gap is the emergent piece neither space has, and it directly targets the documented 88% cross-harness silo; very high web/integration, novelty honestly 8.

---

### C23 — Universal Skeleton × Horological Escapements
**Proposed:** The Escapement Gate
**Type:** Harness
**Rank:** 8

**I1:** Universal Skeleton — PRIMITIVE → ARC → GRAMMAR → CONTRACT → CREW → GATES; gates as PASS/FAIL checkpoints
**I2:** Horology / escapements — a stored-energy mainspring metered by a locking-and-releasing mechanism that admits exactly one quantum of advance per verified cycle, where the release itself re-cocks the lock for the next cycle

**Generic space (lgg):** A continuous reservoir of stored potential that must not release all at once, metered by a locking-and-releasing mechanism that admits exactly one quantum of advance per verified cycle, where the release itself re-cocks the lock for the next cycle.

**Emergent:** A gate stops being a PASS/FAIL checkpoint and becomes a REGULATOR. It converts the agent's unbounded eagerness-to-proceed (the mainspring force) into exactly ONE permitted advance per beat, AND passing physically re-cocks the next gate's lock. The moat: the agent's own drive is the energy the gate harvests and rations, and passing winds the lock tighter rather than unlocking the next room. A checklist has no metered release; a clock has no build semantics. The blend is a gate that runs on the agent's impatience.

**Signature question:** What is the single discrete advance this beat is permitted to release, and does passing it physically re-cock the lock so the next beat cannot fire early?

**New procedure:** A `tick.json` per mission recording one permitted advance per beat with its energy draw and re-cock condition; a pawl-lock rule (a PASS must write the next gate's lock-condition, e.g. hash-binding a now-forbidden assumption); a beat-rate governor that halts on more than one impulse per beat ("galloping"); a mainspring audit that logs queued eagerness as stored force; an adversarial double-tick plant that proves the pawl rejects two passes on one verification.

**Blend score:** Integration: 9, Web: 8, Novelty: 9, Unpacking: 8, Cost: 3 → **Overall: 216** — Tier 2. Eagerness-as-harvested-mainspring and pass-re-cocks-the-next-lock are true in neither space; novel regulator framing, though "one advance per beat" partly restates phase discipline (web held at 8).

---

### C24 — Calibration-v2 Energy Gates × Information Theory
**Proposed:** Channel-Capacity Gate — Calibration-v2 as a Noisy-Channel Coder
**Type:** Knowledge set
**Rank:** 9

**I1:** Calibration-v2 energy gates — Poisson-tail, frozen baseline, no fake sigma; names invalidity but has no confidence upper bound
**I2:** Information theory — Shannon channel capacity, SNR, error-correcting codes; reliability above the raw channel is bought by redundancy, never by re-labeling noise as signal

**Generic space (lgg):** A decision read off a noisy measurement, where reliability is bounded by the channel's capacity (a function of SNR), and reliability above the raw channel can only be bought by redundancy/coding — never by re-labeling noise as signal.

**Emergent:** Each gate input becomes a noisy channel with a finite, COMPUTABLE bits-of-evidence capacity. You cannot extract a more confident BLOCK/PASS than its SNR permits — you can only buy reliability with independent redundant inputs, never with a tighter threshold. This re-derives the existing boolean→hard-rule demotion as a theorem (booleans saturate at ~1 bit) and flags gates "operating above capacity" as theater. Calibration-v2 names the invalidity but has no confidence ceiling; Shannon has no build-gate semantics. The blend is a bits-budget that turns an existing rule into a derived result.

**Signature question:** How many bits of evidence does this gate's input channel actually carry, and is the BLOCK we're claiming demanding more reliability than its SNR can deliver?

**New procedure:** Estimate per-input evidence-capacity in bits from SNR over the frozen baseline (counts via Poisson dispersion; booleans ~1 bit); compute a per-stage capacity budget and flag any stage claiming confidence above it as theater; re-derive boolean→hard-rule as a capacity theorem; for an under-capacity B4 block, prescribe K independent low-correlation redundant inputs rather than tightening the cutoff.

**Blend score:** Integration: 8, Web: 9, Novelty: 9, Unpacking: 8, Cost: 4 → **Overall: 162** — Tier 3. Theorem-backed bits-budget that turns the existing boolean demotion into a derived result; rigorous and high-novelty, but cost held at 4 (requires real SNR estimation per input), which is the only thing keeping it out of Tier 1–2.

---

### C25 — TELOS / Personal OS × Distillation (the Distiller's Cut)
**Proposed:** The Heart Cut
**Type:** Knowledge set
**Rank:** 10

**I1:** TELOS / Personal OS — mission, wisdom, lessons-learned; the promotion of takeaways into WISDOM.md
**I2:** Fermentation / distillation — the distiller's cut between heads / hearts / tails; output fractionated by volatility; the toxic fast-evaporating heads are discarded, the clean hearts are kept, the heavy tails are recycled

**Generic space (lgg):** Raw accumulated experiential material is run through a separation that fractionates output by VOLATILITY into a toxic fast-evaporating heads fraction to discard, a clean hearts fraction to keep, and a heavy tails fraction to recycle — where all the value lives in the cut-points.

**Emergent:** Life-lessons gain a VOLATILITY axis. The most VIVID, reactive, high-emotion takeaways — the ones that "felt brilliant at 2am" — are the toxic HEADS: they read as insight but poison the OS, and they must be discarded precisely because they distill off first. Calm, load-bearing principles are the hearts. Stale gripes are the tails, recycled into the next batch. A journal alone has no volatility sort; a still alone has no wisdom payload. The discard-the-most-vivid law — vivid lessons as methanol — exists in neither space.

**Signature question:** Of what this session distilled off, which takeaways are the toxic heads (vivid, reactive, evaporate-first — discard), which are the hearts, and where exactly is the cut?

**New procedure:** A `mash.md` that dumps raw session experience (explicitly NOT yet wisdom); a volatility-sort that ranks each takeaway by emotional-heat and quarantines the most vivid as HEADS; a Gate-D-style human who marks the heads→hearts and hearts→tails cut-points, promoting only hearts into WISDOM.md via the Telos skill; tails recycle into the next mash; an adversarial plant that tries to promote a HEADS takeaway and proves the sort blocks it.

**Blend score:** Integration: 8, Web: 8, Novelty: 9, Unpacking: 9, Cost: 3 → **Overall: 192** — Tier 3. The counterintuitive discard-the-vivid law is the rare blend that inverts the default; integration/web held at 8 since the curation loop is narrower in reach than the gate/loop blends above it.

---

## SUMMARY TABLE

| # | Rank | Collision | Proposed Procedure | Type | I | W | N | U | Cost | Overall | Tier |
|---|------|-----------|-------------------|------|---|---|---|---|------|---------|------|
| **C16** | 1 | Vehicle Card Arc × Map Projections | **The Projection-Lie Ledger** | Knowledge set | 9 | 9 | 9 | 9 | 3 | **243** | **Tier 1** |
| C17 | 2 | Context-Health × Apoptosis | Session Apoptosis (Senescence Gate) | Harness | 9 | 8 | 9 | 8 | 3 | 216 | Tier 1 |
| C18 | 3 | EVOLVE Ladder × Ferromagnetic Hysteresis | Coercive Gate | Harness | 9 | 8 | 9 | 9 | 3 | 216 | Tier 1 |
| **C19** | 4 | Gate-D × Zero-Knowledge Commit-Reveal | **Sealed-Verdict Gate** | Harness | 9 | 8 | 8 | 9 | 2 | **288** | **Tier 1** |
| C20 | 5 | Archon × Mycelial Networks | The Fruiting Condition | Loop | 9 | 8 | 9 | 8 | 3 | 216 | Tier 2 |
| C21 | 6 | EVOLVE Hotfix × Control-Theory Dead Time | Dead-Time Hotfix | Procedure | 9 | 8 | 8 | 9 | 3 | 192 | Tier 2 |
| C22 | 7 | Cross-Harness × Incident Command | Command-Transfer Handoff | Loop | 9 | 9 | 8 | 9 | 3 | 216 | Tier 2 |
| C23 | 8 | Universal Skeleton × Escapements | The Escapement Gate | Harness | 9 | 8 | 9 | 8 | 3 | 216 | Tier 2 |
| C24 | 9 | Calibration-v2 × Information Theory | Channel-Capacity Gate | Knowledge set | 8 | 9 | 9 | 8 | 4 | 162 | Tier 3 |
| C25 | 10 | TELOS × Distillation | The Heart Cut | Knowledge set | 8 | 8 | 9 | 9 | 3 | 192 | Tier 3 |

---

## TIER 1 — BUILD THESE FIRST (highest emergent structure + buildability)

**C19 — Sealed-Verdict Gate** (Overall: 288, Cost: 2)
Highest raw overall and the cheapest build. Pre-commit the acceptance criteria, work blind, mechanically diff at reveal. Directly hardens Gate-D against approval-drift — the human failure where polished work earns a yes it shouldn't. Lowest-friction win in the batch; build it first.

**C16 — The Projection-Lie Ledger** (Overall: 243)
Cleanest blend in the set. Forces every Vehicle Card to declare the axis it distorts and fail when that axis isn't the buyer's decision-axis. Maps straight onto a hard ProofPacket gate. Highest honest novelty + integration.

**C17 — Session Apoptosis** (Overall: 216)
Upgrades the flat 60% ceiling into a senescence detector with a tumor alarm. Fires before the wall, while a clean handoff is still cheap. Direct personal-OS and cross-harness value; absorbs the rejected Deliverable-Apoptosis.

**C18 — Coercive Gate** (Overall: 216)
Patches a real memoryless-routing exploit: a small clean commit can't silently relax the gate after a dangerous one. Concrete state field (`tier_remanence`) + a logged demagnetization event. Build it alongside the EVOLVE ladder work.

---

## TIER 2 — BUILD AFTER TIER 1

**C22 — Command-Transfer Handoff** (216) · **C20 — The Fruiting Condition** (216) · **C23 — The Escapement Gate** (216) · **C21 — Dead-Time Hotfix** (192)

All strong, all emergent. C22 targets the documented 88% cross-harness silo and should lead this tier — the freeze-gap is the highest-leverage fix here. C20 and C23 are the two "invert the default" harnesses (produce-on-condition; gate-as-regulator). C21 is the most specialized — reserve it for the incident loop.

---

## TIER 3 — RIGOROUS BUT NARROWER / COSTLIER

**C24 — Channel-Capacity Gate** (162, Cost: 4) · **C25 — The Heart Cut** (192)

C24 is the most theoretically rigorous blend — it derives an existing rule as a theorem — but real SNR estimation per input is the cost that holds it down; build it when Calibration-v2 needs a confidence ceiling, not before. C25 is the narrowest in reach (personal-OS curation) but carries the rare inverted law (discard the vivid); cheap and self-contained, good to slot in opportunistically.

---

## RECOMMENDED BUILD ORDER

```
Week 1: C19 (Sealed-Verdict Gate)   + C16 (Projection-Lie Ledger)
Week 2: C17 (Session Apoptosis)     + C18 (Coercive Gate)
Week 3: C22 (Command-Transfer)      + C23 (Escapement Gate)
Week 4: C20 (Fruiting Condition)    + C21 (Dead-Time Hotfix)
Week 5: C25 (The Heart Cut)         + C24 (Channel-Capacity Gate)
```

Sequencing logic: the four cheapest, highest-leverage gates ship first (Weeks 1–2 are all hard ProofPacket/Gate-D upgrades). The cross-harness and regulator harnesses follow (Weeks 3–4). The two knowledge-sets that need either real SNR work (C24) or a human-in-the-loop curation cadence (C25) land last, where their cost is easiest to absorb.

Each built procedure becomes: doc in `docs/authored-experience/` + command in `.claude/commands/` + MCP tool, with at least one adversarial plant-failure test per gate (the procedures above each name theirs).

---

## CUT FOR CAUSE — the runner-up set and why each was rejected

These cleared the single-space test but lost on duplication, honest novelty re-score, or capacity at the 10/11 boundary. Logged so nobody re-proposes them blind.

| Rejected | Reason cut |
|----------|-----------|
| **Deliverable Apoptosis (Side-Quest Death Clock)** | Near-duplicate of Session Apoptosis — same apoptosis/tumor structure on a different unit (deliverable vs. session). Session Apoptosis is stronger (senescence markers are more mechanistically specific) and the deliverable-death-clock overlaps scope-inversion territory already governed by the North-Star and Anchor doctrines. **Merged into C17.** |
| **Declared-Mode Gate** | Honest novelty drops below 7. "A Gate-D approval arms a declared MODE with a permitted envelope; escalation needs re-declaration" is largely statable from Gate-D alone with an envelope label; the ICS offensive/defensive framing adds dressing, not mechanism. Conceptually close to C19 and C18, both of which handle blast-radius escalation more emergently. |
| **The Detent Release** | Closest to a comparison, not a blend. "An agent run is an oscillator that degrades with every supervisory touch, so intervene rarely on a fixed cadence" is statable from the Archon space alone as an oversight-cost argument; the detent's alternate-beat mechanism is decorative, not load-bearing. Honest novelty 6, lowest self-rated overall. |
| **Setpoint Deviate (Anti-Generic Engine as a PID Controller)** | Survives the single-space and overlap tests (integral-windup pushing a dimension into a NEW cliché is genuinely emergent) but loses the cut at exactly 10. Shares the control-theory domain and dead-time concept with the stronger C21, and its setpoint-band + windup + dead-time-lockout machinery is high-cost (4) for the marginal gain. Honest overall ~144 — below the Tier-3 survivors. Cut as the 11th-best. |
| **The Room-Mode Audit (Pages as Resonant Rooms)** | Genuine blend (structural dead-spots / RT60 reverberation of a claim down scroll-depth is true in neither space) but competes with Foley Cancellation in the same acoustics domain and loses the overall cut at honest re-score (~171). Strong; cut for capacity, not for a structural flaw. |
| **The Foley Cancellation Map** | Real blend (a confirmation cue's intelligibility is a masking calculation against the page's motion/cognitive noise floor) but the narrowest reach of the acoustics trio; honest score (~171) falls just outside the top 10. Rejected on ranking only. |
| **The Effort-Notation Score (Laban for the Protagonist Journey)** | Strong and genuinely emergent (a flow's felt arc as a notated movement-quality phrase, with a detectable "weight spike" before users complain). Clears novelty, but honest re-score (~173) ranks it 13th — just below the acoustics pair. Cut for capacity; no structural defect. |
| **Dead-Reckoning Drift Fix** | Survives single-space and domain tests but overlaps the already-saturated anti-drift cluster (North-Star, Anchor, North-Star-Lock all govern "one locked goal + scheduled re-grounding"). The novel piece — an error-cone that widens with confidence and forces a noon-sight fix when heading feels surest — is real but incremental over the existing check-in cadence. Honest novelty 7, overall ~168 — below the 10 selected. |
| **Fuel-Load Burn Schedule** | Genuine blend (untested surface as accumulating fuel load with a fuel-age limit; adversarial verification as a scheduled controlled burn producing a hash-bound burn certificate — "absence of a recent fire is itself the risk signal"). Not a banned domain. But it neighbors C14 (cascade resilience) and the ProofPacket non-vacuity it builds on, and adds the most operational machinery (fuel map + per-tier age limits + burn certificates) for the marginal gain. Edged out at the 10/11 boundary; strongest runner-up. |
```
