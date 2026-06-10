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

## GATE

- Generic space found: YES/NO (BLOCK if not — inputs don't blend, they sit next to each other)
- Emergent structure exists: YES/NO (BLOCK if not — dead blend)
- Novelty score 5 or above: YES/WARN
- Integration score 6 or above: YES/BLOCK if not
- Signature question stated in one sentence: YES/NO (BLOCK if not)

---

## DEAD VERSION

> "Grief and retirement both involve transition. Here are the similarities."

That's a comparison. A blend creates something that is true in neither input space alone. If you can find the insight in either input space by itself — you didn't blend. You described.
