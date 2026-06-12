# /perspective-blend — Conceptual Blending Collision Engine

**Perspective is computation, not inspiration.**
Mechanically generate the signature question only this collision can produce.

---

## INVOKE

```
/perspective-blend $ARGUMENTS
```

Pass two concepts separated by x, e.g.: `grief x retirement` or `supply chains x grief stages`
Or pass a single topic and Claude will find the highest-novelty collision partner.

---

## ORCHESTRATION

### STEP 1 - EXTRACT INPUT SPACES

Map each input as a concept structure (not a definition, a relational map):

**Input Space I1: CONCEPT A**
- Core roles: [who/what are the actors?]
- Core relations: [what happens between them?]
- Dynamics: [how does it change over time?]
- Valence: [emotional/evaluative tone]
- Frame: [what domain does this live in?]

**Input Space I2: CONCEPT B**
- [same structure]

---

### STEP 2 - FIND THE GENERIC SPACE

Anti-unification: what is the most specific shared abstraction?
Not "both involve change" (too general).
The generic space is the least general generalization — the most specific thing both share structurally.

```
GENERIC SPACE (G):
  Shared structure: [what relational pattern exists in both?]
  Example: grief x retirement → G = "a transition that permanently closes a prior identity"
```

---

### STEP 3 - ALIGN STRUCTURES

Structure mapping (Gentner): match relations that are systematically similar — prefer causal structure over surface features.

```
ALIGNMENT TABLE:
  I1 [role/relation]           I2 [role/relation]
  grief: the mourner      ↔    retirement: the retiree
  grief: the deceased     ↔    retirement: the former career
  grief: denial stage     ↔    retirement: the honeymoon phase
  ...
```

Priority: align causal chains, not appearances. Two things that look alike but cause differently = bad alignment.

---

### STEP 4 - BUILD THE BLENDOID

Selective projection — keep what integrates, exclude what creates incoherence:

```
BLEND T:
  From I1: [what imports and survives?]
  From I2: [what imports and survives?]
  Emergent: [what is true in the blend that is true in NEITHER input alone?]
  Excluded: [what was rejected from I1? from I2? why?]
```

The emergent structure is the moat. If nothing new emerges, the blend is dead — it's just two concepts next to each other.

---

### STEP 5 - CONSISTENCY CHECK

Identify internal contradictions in the blend. Apply minimal weakening:
- Change as LITTLE as possible
- Most specific blend that is internally coherent wins

```
CONFLICTS:   [what is internally inconsistent in the blend?]
RESOLUTION:  [minimal change to resolve — what was generalized?]
COST:        [what specificity was lost? is it worth it?]
```

---

### STEP 6 - SCORE THE BLEND

```
INTEGRATION:  [does the blend run as a gestalt? 1-10]
              (10 = you cannot think about A without thinking about B now)
WEB:          [how rich is elaboration? how many implications? 1-10]
UNPACKING:    [can you trace back to source inputs? 1-10]
NOVELTY:      [distance from commodity corpus — has anyone said this? 1-10]
COST:         [how much was generalized away? lower is better 1-10]

OVERALL:      Integration x Web x Novelty / Cost
```

Gate: Novelty less than 5 = WARN (this blend may already be mainstream). Integration less than 6 = REJECT (two things next to each other, not one new thing).

---

### STEP 7 - GENERATE THE SIGNATURE QUESTION

The output. One question no one is asking that only this blend can produce.

```
SIGNATURE QUESTION:
"When [CONCEPT A] meets [CONCEPT B], [DOMAIN/FIELD] reveals:
[the question that reframes everything]"

EXAMPLE:
"When grief meets retirement planning, behavioral finance reveals:
Why do clients sabotage their own retirement portfolios —
not from greed or fear, but from unconscious loyalty to the identity they're being asked to bury?"
```

---

### STEP 8 - IMPLICATIONS

Three downstream moves this question unlocks:
1. [implication for product/content/strategy]
2. [implication for audience reframe]
3. [implication for next blend to run]

---

## WORKED EXAMPLE

Invocation: `/perspective-blend college football recruiting x venture capital deal flow`
Grounded in Jacob (OL/DL recruit) and the Alex Recruiting app.

**STEP 1 — INPUT SPACES**

- I1 RECRUITING — roles: athlete (Jacob), coach (buyer), evaluator; relations: coach scouts → offers → commits; dynamics: multi-year pipeline, offers expire, class fills up; valence: scarce, anxious, hope-heavy; frame: college athletics.
- I2 VC DEAL FLOW — roles: founder, partner (buyer), scout; relations: partner sources → term sheet → closes; dynamics: multi-stage funnel, terms expire, fund allocation fills up; valence: scarce, FOMO-heavy; frame: startup finance.

**STEP 2 — GENERIC SPACE**

G = "a buyer commits a fixed, expiring allocation to a small number of high-variance prospects before their value is proven, under public-signal pressure."

**STEP 3 — ALIGNMENT TABLE** (causal, not surface)

| I1 recruiting | I2 VC deal flow |
|---|---|
| coach (allocator of scholarships) ↔ | partner (allocator of fund) |
| Jacob (the prospect) ↔ | founder (the prospect) |
| scholarship offer ↔ | term sheet |
| commitment / signing day ↔ | closed round |
| highlight reel + camp PR ↔ | pitch deck + warm intros |
| star rating / ranking service ↔ | tier-1 lead investor signal |
| offer expires when class fills ↔ | term sheet expires when round fills |

**STEP 4 — BLENDOID**

- From I1: the scholarship is *non-transferable* — it follows the player, not the school's balance sheet.
- From I2: the deal is *syndicated* — one lead's yes manufactures other yeses.
- Emergent (true in neither alone): **the offer itself is the asset being priced.** A 3-star with five Power-5 offers is recruited *because* he has offers — momentum, not tape, sets the clip. That recursive "the signal is the thing" loop is exactly VC's signaling round, but in recruiting nobody calls it a cap table.
- Excluded: VC's equity/dilution math (no analog — scholarships don't dilute); recruiting's physical-injury risk (no clean VC mirror).

**STEP 5 — CONSISTENCY CHECK**

- CONFLICTS: VC prospects can take multiple checks; a recruit signs exactly one.
- RESOLUTION: generalize "close" to "the moment optionality collapses to one bet" — true for signing day and a closed lead-driven round.
- COST: lost the multi-investor syndicate detail. Worth it — the single-commit moment is the load-bearing parallel.

**STEP 6 — SCORE**

INTEGRATION 8 · WEB 8 · UNPACKING 9 · NOVELTY 7 · COST 3
OVERALL = (8 × 8 × 7) / 3 = **149.3**

**STEP 7 — SIGNATURE QUESTION**

> "When college football recruiting meets venture capital deal flow, recruiting strategy reveals: what if an athlete's offer list is a cap table — and the job isn't to chase more offers, but to manufacture the one lead-investor offer that makes every other coach's 'yes' inevitable?"

**STEP 8 — IMPLICATIONS**

1. Product (Alex Recruiting): model Jacob's offers as a deal funnel — track each coach's stage (sourced → engaged → offer → committed), not just a flat list.
2. Audience reframe: stop pitching parents "get more exposure"; pitch "engineer your first credible offer, then run the signaling round."
3. Next blend: `recruiting x options pricing` — an unexercised offer is a call option with a signing-day expiry.

---

## GATE (each is true/false against the run above)

- Generic space found — observable: STEP 2 names one shared relational pattern, not "both involve change". Expected: present and specific (passes — "fixed expiring allocation…"). BLOCK if absent.
- Alignment is causal — observable: STEP 3 table has ≥5 rows pairing roles/relations, not appearances. Expected: ≥5 rows (passes — 7). BLOCK if <5 or rows are surface-only.
- Emergent structure exists — observable: STEP 4 "Emergent" line states something true in NEITHER input alone. Expected: non-empty and unique to the blend (passes — "the offer is the asset"). BLOCK if it restates an input.
- Novelty ≥ 5 — observable: STEP 6 NOVELTY integer. Expected: ≥5 (passes — 7); 5–6 = WARN; <5 = WARN (likely mainstream).
- Integration ≥ 6 — observable: STEP 6 INTEGRATION integer. Expected: ≥6 (passes — 8). BLOCK if <6.
- Signature question is ONE sentence — observable: STEP 7 ends in one "?", names both concepts + the field. Expected: single sentence (passes). BLOCK if absent or multi-sentence.
- OVERALL arithmetic is shown — observable: STEP 6 shows (Integration × Web × Novelty / Cost) computed. Expected: numbers match (passes — 149.3). BLOCK if score asserted without the formula.

---

## How This Gets Faked

- **Comparison cosplay.** Agent lists similarities ("both are competitive, both are about talent") and skips STEP 4 emergent. Tell: STEP 4 "Emergent" line is empty, vague, or just re-says an input — nothing is true *only* in the blend.
- **Score inflation.** Agent writes NOVELTY 9 / INTEGRATION 10 to clear the gate without earning it. Tell: OVERALL is asserted but the (I×W×N/Cost) arithmetic isn't shown, or the numbers don't multiply to the stated total.
- **Surface alignment.** Alignment table pairs things that look alike but cause differently (e.g., "stadium ↔ office"). Tell: rows are nouns/props, not roles-in-a-causal-chain; remove a row and no implication changes.
- **Question dodge.** STEP 7 returns a statement or a two-part question to hide that no single reframe emerged. Tell: zero or multiple "?" in the signature question, or it omits one of the two input concepts.

---

## OUTPUT CONTRACT

A valid run MUST return, in order: (1) the two named input spaces; (2) one generic-space sentence; (3) an alignment table with ≥5 causal rows; (4) a blendoid with a non-empty Emergent line; (5) the five scores plus the computed OVERALL with arithmetic shown; (6) exactly one signature question naming both concepts and the field; (7) three implications. End every run with a GATE verdict line: `GATE: PASS` only if all seven gate checks are true, else `GATE: BLOCK — <which check failed>` or `GATE: WARN — <novelty>`. No prose after the verdict.

---

## DEAD VERSION

> "Grief and retirement both involve transition. Here are the similarities."

That's a comparison. A blend creates something that is true in neither input space alone. If you can find the insight in either input space by itself — you didn't blend. You described.
