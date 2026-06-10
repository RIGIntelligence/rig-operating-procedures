# COINVENT Theory — Conceptual Blending for Mechanized Insight

**Perspective is computation, not inspiration.**
COINVENT is the mathematical framework for collision-based insight generation. This is not brainstorming — it is structured inference over concept spaces.

---

## PRIME DIRECTIVE

The highest-value insight is the one that exists in NEITHER source concept alone but emerges inevitably from their collision. COINVENT provides the formal machinery to find it, score it, and reproduce it. Random juxtaposition is not blending — structure mapping is blending.

---

## THE 4-SPACE MODEL

Every conceptual blend operates across four spaces simultaneously.

### Space 1: Input Space I1
The first concept, mapped as a relational structure:
- **Roles:** the actors/entities in this concept
- **Relations:** how roles relate to each other (causal, temporal, compositional)
- **Frames:** what domain does this concept live in?
- **Dynamics:** how does the concept change over time?

### Space 2: Input Space I2
The second concept, mapped with the same relational structure.
**Critical:** Both I1 and I2 must be mapped at the RELATIONAL level, not the surface/attributional level. Two things that share surface attributes but not relations do not blend — they merely coexist.

### Space 3: Generic Space G
The least-general generalization (lgg) — the most specific shared abstract structure between I1 and I2.
- NOT: "both involve change" (too general)
- YES: "a transition that permanently forecloses a prior identity" (specific)

**The lgg algorithm:**
Given two concept structures, the generic space G is the maximal common structure that can be found by anti-unification: the most specific thing you can say that is true of the relational structure of both I1 and I2.

Formally:
```
lgg(I1, I2) = G such that:
  ∃ substitution σ1: G → I1
  ∃ substitution σ2: G → I2
  ∀ G' more specific than G: no such σ1, σ2 exist
```

### Space 4: Blend T (the Blendoid)
Selective projection from I1, I2, and G into a new mental space that is NOT simply the union of I1 and I2.

**Selective projection rules:**
- Import only what integrates coherently
- Exclude what creates unresolvable contradiction
- Emergent structure in T must not be derivable from either I1 or I2 alone

The blend T "runs as a gestalt" — once the blend is established, you can reason within it, drawing implications the source inputs couldn't support.

---

## STRUCTURE MAPPING (Gentner)

Structure mapping is how we identify alignment between I1 and I2 before building the blend.

**The systematicity principle:** Prefer relational matches over attribute matches. Two things that have the same CAUSAL STRUCTURE are better alignment candidates than two things that look alike.

**Alignment table format:**
```
I1 [role/relation]          I2 [role/relation]
────────────────────────────────────────────────
grief: mourner         ↔    retirement: retiree
grief: deceased        ↔    retirement: former career
grief: denial stage    ↔    retirement: honeymoon phase
grief: bargaining      ↔    retirement: "encore career" planning
grief: acceptance      ↔    retirement: new identity formation
```

**What to prefer:** Align relations that are CAUSALLY STRUCTURED in both inputs. "A causes B causes C" pattern in I1 aligns with "X causes Y causes Z" pattern in I2 — even if A-C look nothing like X-Z.

**What to reject:** Surface similarity without relational alignment. "Both are sad" is not alignment — it's a shared attribute with no structural implication.

---

## CONSISTENCY WEAKENING

When the blend T has internal contradictions, apply minimal weakening to the conflicting structure — generalize ONLY the conflicting elements, preserving maximum specificity everywhere else.

**Conflict identification:**
```
CONFLICT: [claim C1 from I1] ↔ [claim C2 from I2] are inconsistent in T
CONFLICT TYPE:
  - Direct contradiction (C1 and NOT-C1)
  - Scope mismatch (C1 applies in I1's domain but not I2's)
  - Temporal clash (C1 is cyclical; C2 is linear)
```

**Minimal weakening:**
Given conflict set {C1, C2}, find the weakest generalization G' of the conflicting elements such that G' is consistent. Replace C1 and C2 in T with G'.

**Cost accounting:** Every weakening reduces specificity. Track the specificity cost. If the blend requires too many weakenings, the input spaces may not blend productively — try a different lgg.

---

## OPTIMALITY SCORING

A blend is scored on 5 dimensions (Fauconnier & Turner optimality principles):

### 1. Integration (1-10)
Does the blend run as a single gestalt? Can you reason within T without constantly going back to I1 or I2?
- 10: The blend has fully absorbed the source material — it runs independently
- 1: Still feels like two separate concepts that haven't merged

### 2. Web (1-10)
How rich is the elaboration? How many implications can you draw from T?
- 10: T generates a dense network of implications and novel inferences
- 1: T generates 1-2 implications and then stops

### 3. Unpacking (1-10)
Can a reader reconstruct I1 and I2 from T? Is the blend transparent to its sources?
- 10: The blend is transparent — sources are recoverable
- 1: The blend has obscured its sources (bad — loses credibility)

### 4. Novelty (1-10)
Distance from the commodity corpus — has this exact blend been made before?
- 10: No one has made this specific collision; the emergent structure is genuinely new
- 1: This is a well-known metaphor (e.g., "argument is war") — not novel

### 5. Cost (1-10, LOWER IS BETTER)
How much specificity was generalized away in the weakening steps?
- 1: Almost nothing was generalized — the blend is highly specific
- 10: Heavy generalization required — the blend is thin and vague

**Overall blend score:**
```
SCORE = (Integration × Web × Novelty) / Cost
```

**Gate thresholds:**
- Novelty < 5: WARN (may be a well-known metaphor; verify)
- Integration < 6: REJECT (inputs didn't blend; they coexist)
- Cost > 7: WARN (too much was generalized away; the blend may be too thin)

---

## THE EMERGENT STRUCTURE TEST

The most important test for a valid blend: **Is there something true in T that is true in NEITHER I1 nor I2?**

If yes — you have a blend. If no — you have a comparison.

**Comparison (dead):**
> "Grief and retirement both involve loss and transition."

This is true of I1 (grief) and true of I2 (retirement). Nothing new was created.

**Blend (alive):**
> "Retirement grief — the phenomenon where retirees sabotage their portfolios not from irrationality but from unconscious loyalty to the identity they're being asked to bury."

"Unconscious loyalty to a buried identity manifesting as financial self-sabotage" is NOT in grief theory (which doesn't address financial behavior) and NOT in retirement planning (which doesn't use grief models). It emerges from the blend.

---

## THE SIGNATURE QUESTION

The final output of a COINVENT operation is the **signature question** — the question that only this blend can ask.

Format:
```
"When [I1] meets [I2], [DOMAIN] reveals:
[the question that exists in neither source alone]"
```

The signature question is the most compressed form of the emergent structure. If you can ask the question without having run the blend, the blend failed.

**Quality test:** Show the question to someone without showing the blend. Does the question produce immediate "huh, that's interesting" recognition? Does it seem like it should have an answer but no one has looked for it? If yes — the blend worked.

---

## ANTI-UNIFICATION ALGORITHM (formal)

Given two terms t1 and t2, the lgg anti-unification:

```
lgg(x, x) = x                          (same symbol → same symbol)
lgg(t1, t2) = fresh variable v          (different terms → new variable)
lgg(f(t1,...,tn), f(s1,...,sn)) = f(lgg(t1,s1),...,lgg(tn,sn))
                                        (same functor → recurse)
lgg(f(...), g(...)) = fresh variable v  (different functors → new variable)
```

In practice: apply anti-unification to the relational structures of I1 and I2, where "terms" are roles and relations, and "functors" are the causal/compositional operators connecting them.

The output is G — the most specific shared structure.

---

## PRACTICAL APPLICATION

### When to run COINVENT
- Generating content strategy with genuine novelty (not "thought leadership" recycling)
- Finding the signature question for a research brief
- Creating product positioning that has genuine differentiation
- Building the Perspective Engine's COLLIDE stage

### When NOT to run COINVENT
- When you need comparison (just use a table)
- When one concept is not well-structured enough to map relationally
- When the blend would produce something ethically problematic to reason within

### Input preparation
Before running the 4-space model, map each input concept explicitly as a relational structure (not a definition). A concept described only in terms of its attributes will not blend — attributes don't align structurally. Roles and relations do.
