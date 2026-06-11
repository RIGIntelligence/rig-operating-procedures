# BUILD CARD: The Perspective Engine
## Conceptual Blending Machine — Ingest → Collide → Pattern → Predict

**Transformation Arc:**
Random content consumer → Mechanized perspective generator → Signature question only you can ask

---

## The Prime Claim

Most people read things and become more informed. A small number build systems that collide what they read and become capable of generating perspectives no one has asked yet. The difference is not intelligence — it is architecture. This build card is that architecture.

The Perspective Engine is not a summarizer. It is not a PKM. It is a collision machine that takes ideas from domains that have never been introduced, blows them together under mathematical constraint, and surfaces the question that only emerges from that specific explosion. That question — if good — is the signature of a mind that no one can replicate, because no one else has exactly your inputs.

The moat is not your content diet. The moat is the Pattern layer + novelty/integration math. That is where the 10,000x value lives.

---

## The Loop

```
INGEST → COLLIDE → PATTERN → PREDICT
  ↑                                ↓
  └──────── FEEDBACK + CALIBRATE ──┘
```

Every pass through the loop either generates a candidate perspective or sharpens the machine's ability to score one. Over time, the machine learns what your signature themes are and routes new collisions toward territory only you can occupy.

---

## System Architecture

### Layer 1: Ingestion Pipeline

**Sources:**
- Podcasts (with timestamped concept extraction)
- Books (chapter-level concept maps, not summaries)
- Articles (claim graph: thesis → support → implication)
- Conversations (what was the actual claim under the small talk?)
- Observations (patterns noticed in the physical world)

**Normalization:**
Every source gets normalized to a **concept map** before it enters the collision engine. A concept map is not a summary — it is a structured representation of:
- Core entities (nouns with properties)
- Relations between entities (typed edges)
- Causal claims (if X then Y)
- Open questions the source raises but does not resolve

**Pipeline:**
```
Raw source
  → extract claims (LLM pass)
  → build concept map (structured graph)
  → tag domain (required: must be specific, not "business" — say "organizational design in high-growth SaaS")
  → score source quality (citable? primary or derivative?)
  → write to ingestion store
```

**Rule:** Two concept maps from the same domain are never collided. Cross-domain mandate is non-negotiable — it is the only thing that prevents the machine from producing thinkpieces.

---

### Layer 2: Collision Engine

This is the computational core. Three sub-modules fire in sequence.

#### 2a. Anti-Unification (Generic Space)

Anti-unification finds the **least general generalization** (lgg) of two concept maps — the most specific abstraction that both inputs share.

This is not "what do these two things have in common?" (too loose). It is: "what is the most specific structure that appears in both inputs, with all distinguishing details stripped?"

**Example:**
- Input 1: "Grief" (a permanent transition; prior identity dissolves; no going back; requires renegotiation of self)
- Input 2: "Retirement" (a permanent transition; prior professional identity dissolves; no going back; requires renegotiation of self)
- Generic space (lgg): "A transition that permanently closes a prior identity and requires the construction of a new one"

The generic space is what makes the blend rigorous. Without it, you get a metaphor. With it, you get a structure that can generate implications.

#### 2b. Structure Mapping (Alignment)

Structure mapping (Gentner, 1983) aligns the relational structure of the two inputs, not their surface features. The key constraint: **maximize systematicity** — prefer aligned causal/relational structures over surface property matches.

**Systematicity principle:** A match that aligns "X causes Y causes Z" across both inputs is worth more than a match that aligns superficial attributes (both are round, both involve water, etc.).

The alignment produces:
- **Candidate inferences:** "If this relational structure holds in I₁, does its aligned counterpart hold in I₂?"
- **Structural violations:** places where the inputs diverge in ways that create interesting tension

**Rule:** Structural violations are not failures. They are the most productive regions of the blend. Mark them explicitly.

#### 2c. Selective Projection (Blendoid)

The blendoid is not the union of I₁ and I₂. It inherits only what **integrates** — what contributes to a coherent gestalt that can run its own inferences.

**Projection criteria:**
1. Does this element from I₁ have a partner in the aligned structure?
2. Does it generate novel implications when placed in the blend?
3. Does it create or resolve a structural tension?

Elements that fail all three criteria are not projected. The blend must be able to **run** — to generate inferences its inputs could not generate alone.

**Integration test:** If you can tell the blend story without referencing I₁ and I₂, the blend is running. If you always need to say "it's like X but also Y," the blend has not yet integrated.

---

### Layer 3: Pattern Layer

The Pattern layer is where individual collisions accumulate into signature perspective territory.

#### Novelty Scoring

For each blendoid, compute:
- **Commodity distance:** how many existing documents (blogs, papers, tweets) contain this blend? High count = low novelty.
- **Cross-domain distance:** how semantically distant are the source domains in the training corpus? Greater distance = higher raw novelty potential.
- **Elaboration depth:** how many implications can be generated from this blend that haven't been published? Count unresolved candidate inferences.

```
Novelty = (commodity_distance × cross_domain_distance × elaboration_depth) / decay_factor
```

The decay factor increases for topics you have blended many times before — the machine penalizes your own ruts.

#### Recurring Pattern Detection

Over many collisions, the Pattern layer tracks:
- **Signature themes:** abstractions that appear in your blends disproportionately (e.g., "high-stakes irreversibility" keeps showing up across domains)
- **Productive collision pairs:** domain combinations that consistently produce high-novelty, high-integration blends for you
- **Dead zones:** domain pairs that produce only generic space (the lgg is too obvious; the blend doesn't run)

**Output:** A signature theme map — the 5-7 abstractions that constitute your actual perspective territory. These are what you are uniquely positioned to address.

---

### Layer 4: Predict Layer

The Predict layer drafts the question only this specific blend can ask.

**The Signature Question Format:**
> "When [concept A from domain X] meets [concept B from domain Y], [domain Z] reveals: [question no one is asking]"

The question is the deliverable. Not an answer, not a post, not a prediction — a question that only this collision could have surfaced, that the reader's existing mental model is not equipped to answer, and that you are specifically positioned to spend the next 6 months answering.

**Prediction quality gates** — each is a true/false check on a pasted observable. A verdict with no pasted evidence is a FAIL, not a pass-by-default:

1. **Blend-dependence.** Delete every term that came from either source domain and reread the question. PASS = the stripped sentence no longer parses or no longer means anything. Paste the stripped sentence next to the verdict.
2. **Answerable in principle.** Name, in one sentence, the evidence type that would answer it (a dataset, an experiment, a case series, an archival count). PASS = that sentence exists and names an observable. FAIL = "further reflection," "deeper analysis," or any non-observable.
3. **Dual-domain necessity.** Restate the question using only I₁'s vocabulary, then only I₂'s. PASS = both restatements lose the question's point. Paste both attempts.
4. **Corpus novelty.** Run one search pairing the blend's two key mechanisms; paste the query and the result count. PASS = zero directly-on-point published treatments AND a Novelty rubric score ≥ 5 with all three sub-scores written down (see Numeric Rubrics).

---

### Layer 5: Feedback Loop + Calibration

Every question that gets published, shared, or used in a conversation generates feedback signal:

- **Resonance:** did it provoke the reaction "I never thought about it that way"?
- **Adoption:** did others start using the frame?
- **Elaboration:** did it generate downstream questions and answers?

High-resonance questions recalibrate the novelty/integration scoring. The machine learns what "your" good looks like.

---

## Numeric Rubrics

Every qualitative judgment in this card scores 1-10 against these anchors. Score honestly — the anchors exist so a fresh agent reaches the same number you would.

### Integration — does the blend run as one gestalt? **BLOCK below 6.**
- **2** = Two concepts sharing a paragraph. Every sentence about the blend starts "it's like A but also B." No inference exists that uses both structures at once.
- **5** = The blend produces 1-2 inferences that need both structures, but you still reach for the inputs to explain it to anyone.
- **8** = The blend runs unaided: you can state its rules without naming either input, and it generates inferences neither input licenses on its own ("an offer list reads as a cap table of conviction" needs no footnote to either domain).
- **10** = You can no longer think about A without B. The blend replaced the inputs.

### Novelty — distance from the commodity corpus. **WARN below 5, BLOCK below 3.**
- **2** = The pairing is a published listicle. "Recruiting is like fundraising" exists as a take; if your blend stops there, it scores here.
- **5** = The pairing exists loosely in the corpus but this specific mechanism alignment does not; a search for the mechanism pair returns zero on-point results (paste the query).
- **8** = Neither the pairing nor the mechanism appears anywhere; source domains are ≥2 disciplines apart; ≥5 unpublished implications enumerable on the spot.

### Elaboration web — how many implications can the blend generate? **WARN below 5.**
- **2** = One implication, and it is the signature question restated.
- **5** = 3-5 distinct implications spanning at least two output types (product, content, strategy).
- **8** = ≥8 implications, at least one of which redirects a live project's plan this week.

### Resonance — feedback layer, scored ≥30 days post-publish. Recalibration input only; no block.
- **2** = Polite acknowledgment. Nobody repeats the frame.
- **5** = ≥3 unprompted "I never thought about it that way" reactions; the frame quoted back at least once.
- **8** = Others apply the frame to new cases without you in the room; downstream questions arrive that you did not seed.

---

## Build Phases

Each gate is a true/false check a fresh agent can run without interpretation. The count or artifact must be produced and pasted — a claimed gate with no pasted output is not passed.

| Phase | Output | Gate (checkable) |
|-------|--------|------|
| **Phase 1: Ingestion Pipeline** | Concept map store, source normalizer, domain tagger | Store lists ≥10 concept-map files; their `domain` tags are pairwise-distinct strings; every map contains ≥3 entities, ≥3 typed relations, ≥1 causal claim, ≥1 open question. Run the count, paste it. |
| **Phase 2: Collision Engine** | Anti-unifier (lgg), structure mapper, selective projector | 5 blendoid records exist; each contains (a) a one-sentence generic space with a verb linking two roles, (b) an alignment table with ≥4 causal rows, (c) ≥1 structural violation explicitly marked. |
| **Phase 3: Pattern Layer** | Novelty scorer, pattern detector, signature theme extractor | Theme map file lists ≥5 themes; every theme cites ≥3 blend IDs in which it appeared. A theme with <3 citations does not count toward the 5. |
| **Phase 4: Prediction + Draft** | Signature question generator, quality gate runner | 10 candidate questions logged; ≥3 have all four quality-gate verdicts recorded WITH their pasted evidence (stripped sentence, evidence-type sentence, both restatement attempts, search query + result count). |
| **Phase 5: Feedback Loop** | Resonance tracker, calibration module | Telemetry log contains ≥10 rows with resonance scores; a committed diff to the scoring weights exists and its commit message references ≥3 of those rows. |

---

## The 5 Amplifiers

### 1. Multi-Model Consensus
Run collisions through multiple LLMs independently. Intersection = high-confidence blend structure. Divergence = interesting tension to explore manually.

### 2. Category-Theoretic Rigor
Model concept maps as categories (objects + morphisms). Generic space = limit of the diagram. Blend = colimit. This gives you the math to check whether a proposed generic space is actually the lgg or just a convenient simplification.

### 3. Image Schemas
Ground abstract blends in embodied image schemas (containment, path, force, balance, etc.). If the blend cannot be expressed through at least one image schema, it probably does not integrate — it is two ideas next to each other, not one new gestalt.

### 4. Literature-Based Discovery
Run Swanson-style LBD: find concept A ↔ common C ↔ concept B chains in the literature that have never been cited together. These are pre-validated collision pairs with high structural potential.

### 5. Cross-Domain Mandate (Non-Negotiable)
Never blend two concepts from the same domain. "Marketing and sales" is not a collision — it is a meeting. "Grief and organizational design" is a collision. "Thermodynamics and negotiation strategy" is a collision. The cross-domain mandate is what separates insight generation from synthesis.

---

## Worked Example: One Full Run — College Football Recruiting × Venture Capital Deal Flow

A complete pass through all five layers, run against live context: Jacob's recruiting cycle and the Alex Recruiting app. Pattern-match your own runs from this. The same run, condensed, lives in `/perspective-blend` — the two must stay in sync.

### Layer 1 — Ingestion

**Source 1 (observation + conversation):** Jacob's active recruiting cycle — junior-year Hudl film up, camp circuit booked, zero offers in hand, coach outreach running through Alex Recruiting.
- Domain tag: `Division-I football talent acquisition (OL/DL recruiting)`
- Entities: recruit (OL/DL, junior film, 0 offers), HS coach, college position coach, recruiting coordinator, offer, camp/combine, Hudl film, National Signing Day, transfer portal
- Typed relations: HS coach *vouches-to* position coach; camp performance *triggers* film review; offer at tier N *triggers* evaluation at tier N+1
- Causal claims: (1) a first offer causes attention to cascade upward in tier; (2) no offer by senior September causes deprioritization regardless of film grade
- Open question the source raises: why do two similar-graded linemen end with wildly different offer counts?
- Source quality: primary — it is our own data

**Source 2 (book):** Scott Kupor, *Secrets of Sand Hill Road*, sourcing and term-sheet chapters.
- Domain tag: `early-stage venture capital deal sourcing`
- Entities: founder, GP, associate, warm intro, term sheet, lead investor, round close, markup, demo day
- Typed relations: associate *screens-for* partner; lead term sheet *triggers* follower term sheets; a pass at a known firm *propagates-to* peer firms
- Causal claims: (1) a credible lead reprices the company instantly; (2) absence of a lead produces indefinite "keep us posted" — not rejection, suspension
- Open question: why do investors herd when their stated edge is contrarian judgment?
- Source quality: primary practitioner account, citable

Cross-domain check: amateur athletics vs startup finance — ≥2 disciplines apart. Collision is legal.

### Layer 2a — Generic Space (lgg)

> "A conviction market in which evaluators holding scarce, irreversible slots price an unproven asset primarily off other evaluators' commitments — so the first credible commitment, not the asset's underlying signal, is the real price event."

Swap test: substitute "restaurant criticism × cloud infrastructure pricing" — the sentence goes false (cloud pricing is neither slot-scarce nor commitment-cascading). The lgg is specific enough to hold.

### Layer 2b — Alignment Table

| I₁: recruiting | I₂: VC deal flow | Aligned causal chain |
|---|---|---|
| recruit | founder | produces proxy signal → seeks one irreversible commitment |
| scholarship offer | term sheet | scarce slot committed to unproven asset |
| first P5 offer | lead investor's commit | first credible commitment → cascade of followers |
| Hudl film + measurables | deck + traction metrics | proxy signal, consumed in under 5 minutes |
| camp circuit | demo day | compressed live-evaluation window |
| HS coach's call | warm intro | trust transfer from a known node |
| coach's silent pass | "keep us posted" | non-rejection that still propagates to peers |
| transfer portal | secondary / bridge market | post-close repricing channel |

Structural violations (marked, not discarded — these are the productive regions):
1. **Syndication vs exclusivity.** A round closes with many checks; a recruit signs with exactly one school. Recruiting is winner-take-all per asset.
2. **Upside capture.** The founder keeps equity; the pre-NIL recruit ceded all upside. NIL is the two structures converging in real time.
3. **Repricing cadence.** VC reprices every round; recruiting had one pricing event (Signing Day) until the portal made it continuous.

### Layer 2c — Blendoid

- **From I₁ survives:** the offer cascade, the senior-September clock, the camp window
- **From I₂ survives:** lead-investor mechanics, syndicated diligence, the pass cascade
- **Excluded from I₁:** NCAA compliance minutiae, dream-school sentiment — no aligned partner, zero inference yield
- **Excluded from I₂:** equity percentages, pro-rata, board seats — the recruit cannot sell ownership; fails projection criteria 1 and 2
- **Emergent (true in neither input alone):** *the offer cascade is syndicated diligence.* Coaches do not independently evaluate a zero-offer recruit any more than follower VCs re-run a lead's diligence; both price off the first credible commitment. So the binding constraint on a zero-offer lineman is not film quality — it is the absence of a lead. Strategy inverts: do not market breadth-first to fifty programs; engineer the single most-probable first offer at the highest tier that will actually commit, then let cascade mechanics run.

Integration test: the blend runs without its inputs — "an offer list is a cap table of conviction" needs no footnote to either domain.

Consistency check: the additive-round vs exclusive-signature conflict resolves by minimal weakening — "close" generalizes to *exclusive allocation following syndicated diligence*. Cost: pro-rata/follow-on implications are lost. Acceptable — the cascade mechanism, the productive structure, survives intact.

### Layer 3 — Pattern Layer Entry

- Novelty sub-scores: commodity distance **6** (the loose take "recruiting is like fundraising" exists in blog form; the syndicated-diligence mechanism and lead-engineering strategy do not — search `recruiting offers "syndicated diligence"`: 0 on-point results), cross-domain distance **7**, elaboration depth **8** (nine unpublished implications enumerated under Layer 5). Decay factor 1.0 — first run on this pair.
- Signature theme candidate logged: **"first-commitment pricing in conviction markets."** Watch future blends for recurrence.
- Productive pair logged: `talent markets × capital markets`.

### Layer 4 — Scores and the Signature Question

Integration **8** · Web **8** · Unpacking **9** · Novelty **6** · Cost **3** → Overall = 8 × 8 × 6 / 3 = **128**. All gates clear (evidence pasted per the quality-gate protocol: stripped-sentence test fails to parse; evidence type = "offer-sequence data across a recruit cohort — offer counts before/after first offer, by program tier"; single-vocabulary restatements both lose the point; search query above, 0 results).

> "When venture capital deal flow meets college football recruiting, market design reveals: if offer cascades are syndicated diligence rather than independent evaluation, what is the cheapest credible lead offer a zero-offer offensive lineman can engineer — and does targeting the one most-probable first program beat marketing to fifty?"

### Layer 5 — Feedback Hook

Implications shipped into a live system (resonance scored against these in ≥30 days):
1. **Product:** Alex Recruiting gets a lead-offer targeting view — programs ranked by probability-of-first-offer, not prestige.
2. **Strategy:** coach outreach re-sequenced — anchor-tier programs first; dream schools only after a lead exists.
3. **Next blends queued:** `transfer portal × secondary markets`; `NIL × revenue-based financing`.

---

## 100 Collision Question Starters (Manual Use Pre-Build)

Use these before the machine is built. Pick any two from different domains and complete the sentence.

**Format:** "What would [domain A]'s [concept] reveal about [domain B]'s [open question]?"

1. What would thermodynamics reveal about organizational decay?
2. What would grief counseling reveal about product sunset decisions?
3. What would epidemiology reveal about idea propagation in executive teams?
4. What would materials science (fatigue failure) reveal about founder burnout?
5. What would jazz improvisation reveal about real-time strategy pivots?
6. What would immunology reveal about organizational resistance to change?
7. What would tidal mechanics reveal about attention cycles in knowledge work?
8. What would evolutionary biology (niche construction) reveal about market positioning?
9. What would trauma psychology reveal about post-acquisition integration?
10. What would topology reveal about feature creep in software products?
11. What would fermentation reveal about team incubation periods?
12. What would game theory's trembling hand equilibrium reveal about investor signaling?
13. What would ornithology (murmuration) reveal about decentralized team coordination?
14. What would pharmacokinetics reveal about information half-life in organizations?
15. What would ecology (keystone species) reveal about critical dependency in codebases?
16. What would linguistics (semantic drift) reveal about brand dilution over time?
17. What would geology (stratigraphic unconformity) reveal about tech debt archaeology?
18. What would sleep science reveal about creative block cycles?
19. What would ballet mechanics reveal about the hidden cost of apparent effortlessness?
20. What would nuclear criticality reveal about team density thresholds?
21. What would forensic accounting reveal about product roadmap archaeology?
22. What would cartography (projection distortion) reveal about metric selection bias?
23. What would entomology (superorganism) reveal about distributed decision making?
24. What would paleoanthropology reveal about modern onboarding failures?
25. What would behavioral ecology (costly signaling) reveal about conference presentations?
26. What would mycology (mycelial networks) reveal about informal power structures?
27. What would maritime navigation (dead reckoning) reveal about OKR discipline?
28. What would structural geology (fault lines) reveal about partnership risk?
29. What would optometry reveal about organizational blind spots?
30. What would prosthetics engineering reveal about augmented intelligence integration?
31. What would epidemiology's R₀ reveal about viral organizational culture?
32. What would forensic pathology reveal about post-mortem startup analyses?
33. What would music theory (voice leading) reveal about narrative persuasion?
34. What would hydrology (watershed dynamics) reveal about organizational knowledge flow?
35. What would crystallography reveal about the moment organizational structures become rigid?
36. What would immunology (autoimmune disease) reveal about organizations that attack themselves?
37. What would thermodynamics (entropy) reveal about documentation decay?
38. What would entomology (mimicry) reveal about competitive positioning theater?
39. What would surgery (anastomosis) reveal about team merger mechanics?
40. What would toxicology (dose-response) reveal about feedback frequency?
41. What would aviation (crew resource management) reveal about high-stakes team communication?
42. What would geology (soil horizon) reveal about organizational memory stratification?
43. What would epidemiology (herd immunity) reveal about minimum viable adoption?
44. What would materials science (work hardening) reveal about adversity-tested teams?
45. What would linguistics (code-switching) reveal about investor pitch adaptation?
46. What would ecology (succession) reveal about platform evolution?
47. What would psychology (transference) reveal about mentor-mentee dynamics in tech?
48. What would fluid dynamics (turbulence) reveal about organizational scaling inflection points?
49. What would evolutionary biology (genetic drift) reveal about small founding teams?
50. What would neuroscience (myelination) reveal about habit formation in product onboarding?
51. What would architecture (load-bearing walls) reveal about non-negotiable company values?
52. What would chemistry (activation energy) reveal about behavior change product design?
53. What would ecology (invasive species) reveal about category-defining products?
54. What would astronomy (Lagrange points) reveal about partnership equilibrium positions?
55. What would developmental psychology (object permanence) reveal about brand trust formation?
56. What would astrophysics (dark matter) reveal about hidden organizational influence?
57. What would medicine (triage) reveal about prioritization under resource scarcity?
58. What would hydrology (groundwater recharge) reveal about knowledge commons sustainability?
59. What would behavioral economics (loss aversion) reveal about feature removal decisions?
60. What would evolutionary biology (arms race) reveal about feature velocity between competitors?
61. What would soil science reveal about organizational culture depth vs surface appearance?
62. What would chemistry (alloy) reveal about the specific ratio that makes a founding team?
63. What would oceanography (thermohaline circulation) reveal about global knowledge distribution?
64. What would ecology (niche partitioning) reveal about co-opetition dynamics?
65. What would linguistics (grammaticalization) reveal about how startup jargon becomes doctrine?
66. What would metallurgy (annealing) reveal about the necessity of organizational stress-release?
67. What would ecology (mutualism vs parasitism) reveal about platform-developer relationships?
68. What would physiology (proprioception) reveal about organizational self-awareness?
69. What would game theory (repeated games) reveal about trust repair after betrayal?
70. What would structural engineering (resonance frequency) reveal about organizational collapse triggers?
71. What would pharmacology (tolerance) reveal about incentive inflation?
72. What would astronomy (parallax) reveal about the value of multiple strategic perspectives?
73. What would ecology (r/K selection) reveal about growth strategy choice?
74. What would chemistry (supersaturation) reveal about the moment before a market crystallizes?
75. What would neuroscience (pruning) reveal about productive organizational simplification?
76. What would geology (unconformity) reveal about organizational history gaps?
77. What would evolutionary biology (punctuated equilibrium) reveal about company transformation?
78. What would linguistics (semantic satiation) reveal about overused strategy frameworks?
79. What would thermodynamics (heat death) reveal about the end state of bureaucratic organizations?
80. What would ecology (edge effect) reveal about the most productive organizational boundaries?
81. What would chemistry (catalyst) reveal about what role advisors actually play?
82. What would physiology (homeostasis) reveal about the illusion of organizational stability?
83. What would astronomy (stellar evolution) reveal about the lifecycle of dominant platforms?
84. What would ecology (island biogeography) reveal about remote team knowledge isolation?
85. What would genetics (epigenetics) reveal about how organizational trauma transmits to new hires?
86. What would chemistry (phase transition) reveal about the moment a team becomes a culture?
87. What would ecology (trophic cascade) reveal about the removal of a key organizational role?
88. What would materials science (stress concentration) reveal about where organizations break?
89. What would game theory (coordination games) reveal about standard-setting dynamics?
90. What would geology (dating by stratigraphy) reveal about how to read a company's past from its present artifacts?
91. What would hydrology (dam failure modes) reveal about how accumulated pressure releases in organizations?
92. What would evolutionary biology (sexual selection) reveal about conference talk selection bias?
93. What would chemistry (chirality) reveal about why two similar organizations produce opposite cultures?
94. What would ecology (resource partitioning) reveal about how analogous roles should differ?
95. What would physiology (referred pain) reveal about where organizations feel problems vs where they originate?
96. What would linguistics (false cognates) reveal about cross-cultural organizational misalignment?
97. What would physics (resonance) reveal about why certain messages amplify unexpectedly?
98. What would ecology (habitat fragmentation) reveal about organizational silos?
99. What would chemistry (Le Chatelier's principle) reveal about how systems resist strategic change?
100. What would developmental biology (induction) reveal about how environments shape the teams they contain?

---

## The Signature Question: Final Form

> "When [concept A] meets [concept B], [domain C] reveals: [question no one is asking]"

**Examples of passing signature questions:**

- "When grief counseling meets post-acquisition integration, organizational psychology reveals: why do acqui-hired teams perform worse the more 'successful' the cultural integration program?"
- "When thermodynamic entropy meets documentation practices, information theory reveals: what is the minimum rate of documentation maintenance required to prevent knowledge decay from exceeding knowledge creation?"
- "When murmuration dynamics meet distributed team coordination, emergence science reveals: what is the minimum viable density of weak ties required before self-organization outperforms managed coordination?"

Each of these is a 6-month research project. Each of them is a moat. Each of them came from a collision no one else ran.

That is the machine.

---

## How This Gets Faked

Five ways this procedure becomes motions without substance. Each has an observable tell — check for the tell before accepting any run.

1. **The same-domain smuggle.** Two sub-fields of one discipline relabeled as a collision ("brand marketing × performance marketing"). *Tell:* the generic space is the parent discipline's name in a trench coat — "both are marketing functions that allocate budget."
2. **Metaphor theater.** The alignment table matches nouns, not causal chains — "both have stars: 5-star recruits, star founders." *Tell:* no row can be read as "X causes Y ↔ X′ causes Y′." Surface rhyme, zero systematicity.
3. **lgg inflation.** The generic space is so abstract it fits any pair — "both involve competition under uncertainty." *Tell:* run the swap test; if two random domains also satisfy the sentence, it was never the least general generalization.
4. **Emergence by assertion.** The "emergent" row restates a fact already present in one input. *Tell:* the claim can be stated entirely in one input's vocabulary. "Recruits should build relationships with coaches" needed no blend.
5. **The retrofit.** The question was written first; the blend was reverse-engineered as decoration. *Tell:* delete the alignment table and the question survives unchanged — its nouns never touch the aligned structure.

---

## Record After Every Run

Append one row per collision to `docs/authored-experience/telemetry/perspective-runs.md` (create on first run). This log is the calibration data for Layer 5 — skip it and the machine never learns what your good looks like.

| Field | Content |
|---|---|
| `blend_id` | date + domain-pair slug (e.g., `2026-06-10-recruiting-x-vc`) |
| `generic_space` | the one-sentence lgg, verbatim |
| `scores` | integration / web / unpacking / novelty / cost / overall |
| `signature_question` | verbatim |
| `disposition` | published / parked / killed — and which gate killed it |
| `resonance` | 1-10 per rubric, scored ≥30 days post-publish; blank until then |

When a signature theme appears in its **third** blend, promote it to project memory. That is the moment perspective territory becomes real instead of anecdotal.

---

## Edge Rules

**Do not run the full machine when:**
- You need an answer on a deadline. This machine produces questions worth six months, not deliverables due Friday.
- You know one input domain only at headline depth. A hollow concept map produces a fake blend with real-looking scores.
- The two domains share a parent discipline. That is a comparison — run it as one and save the hour.
- The goal is persuading a known audience. That is GIVE↔THINK territory, not collision territory.

**Degenerate case:** colliding two domains you know only through other people's blends. You will reproduce the commodity corpus with extra steps and score it novel because *you* had not seen it.

**Minimum viable version** — for low-stakes use, so the full machine does not get skipped wholesale:
1. Pick two domains ≥2 disciplines apart.
2. Write the most specific structure both share — one sentence, must contain a verb linking two roles.
3. Three alignment rows, causal chains only.
4. One sentence true in neither input alone. Cannot produce it? Stop — dead blend, no cost.
5. One question that dies if either domain's terms are removed.

---

## Operating Law

The Perspective Engine does not produce content. It produces the question you are uniquely positioned to spend the next decade answering. The question is the business. The question is the moat. Build the machine, run the collisions, find your question.

Everything else is downstream.
