# BUILD CARD: RIG OS Memory Architecture
## Obsidian + Claude + Hermes + Local-First Memory Lattice + Governed Harness

**Transformation Arc:**
AI wakes up cold each session → Living memory lattice → AI knows who you are, what you build, what you've decided

---

## The Prime Claim

Every AI session that starts cold is a tax. You re-explain who you are. You re-explain what matters. You re-explain the decision you made three weeks ago. The AI gives you advice that would be good for someone like you, not for you.

The Memory Lattice eliminates that tax permanently.

But memory without governance is worse than no memory. An AI that writes everything to memory produces a noise machine that makes retrieval impossible and corrupts your model of yourself over time. The operating law is therefore:

> **No durable memory written without provenance + scope + gate. Ever.**

The Lattice is not storage. It is a governed pipeline from observation to durable knowledge, with a membrane at every rung that prevents noise from reaching permanent store.

---

## The 5 Memory Types

The Lattice distinguishes five types of memory. Each has different durability, update frequency, and retrieval priority.

| Type | What it stores | Durability | Update frequency | Example |
|------|---------------|------------|------------------|---------|
| **Working** | Session-only context | Session lifetime | Continuous | "We're building the ingestion layer today" |
| **Episodic** | Specific events + outcomes | 90 days → archive | Per event | "On 2026-06-05, Mike approved the full-stack pivot" |
| **Semantic** | Knowledge, patterns, models | Permanent until superseded | On evidence | "Mike's ICP is manufacturing SMBs with 10-100 employees" |
| **Procedural** | How-to skills, workflows | Permanent until revised | On verified improvement | "The correct RIG ingestion sequence is X → Y → Z" |
| **Proof** | ProofPacket-bound facts | Permanent + immutable | Never (append-only) | "Gate G09 passed at commit d2b75f0 on 2026-06-05" |

**Promotion ladder:** Working → Episodic → Semantic → Procedural → Doctrine

Each rung of the ladder requires more evidence than the last. A single observation can become episodic. A pattern across 5+ observations can become semantic. A semantic fact that survives adversarial challenge and 30+ days of use can be promoted to doctrine.

---

## The Local-First Pipeline

```
OBSERVE
  ↓
Receptacle (raw capture — anything goes)
  ↓
Membrane (the gate — nothing passes without review)
  ↓
Workspace (normalized, structured claims)
  ↓
Normalization (source + confidence + date + domain)
  ↓
Chunking (semantic units, not arbitrary splits)
  ↓
Indexing (hybrid: dense + lexical + structured)
  ↓
Proposal (membrane surfaces what's ready for durable write)
  ↓
Gate (human or automated review against promotion criteria)
  ↓
Durable Write (to Obsidian / CLAUDE.md / memory file)
```

**The Membrane is not optional.** The Membrane is the single most important component of the architecture. It is what separates a memory system that compounds from one that accumulates noise.

### Membrane Rules (checkable — a fresh agent evaluates each as true/false)

A claim passes the Membrane to Workspace only when ALL three checks are true:

1. **Source check:** the claim line carries a `source:` field naming a person, file path, command, URL, or session ID. `source: inference` is allowed but must state what it was inferred FROM. **BLOCK** if the field is missing, or if it reads "general knowledge", "obvious", or any unattributed equivalent.
2. **Scope check:** the claim line carries a `scope:` tag that is one of the 12 OS parts, an existing project slug, or `identity`. **BLOCK** if the tag is absent or names a scope that appears nowhere else in the memory tree.
3. **Durability check:** the claim line carries a Durability score (rubric below). **BLOCK** below 4.

A claim passes the Gate to Durable Write only when ALL three checks are true:

1. **Criteria check:** every promotion criterion for the target memory type (each is a yes/no test, see Promotion Criteria) evaluates to yes — and the evidence for each yes is written on the entry, not asserted. **BLOCK** if any criterion lacks written evidence.
2. **Contradiction check:** a search of `MEMORY.md` plus the target memory file for the claim's key terms was actually run, and either (a) it returned zero conflicting entries, or (b) a contradiction review entry (both versions + operator ruling + date) exists in the log. **BLOCK** if no search was run — "I don't remember a conflict" is not a search.
3. **Review check:** the entry carries a review line — `reviewed-by: <operator>, <date>` for semantic/procedural/proof; `gate: auto, <date>` is acceptable for episodic only. **BLOCK** any semantic, procedural, or proof entry whose review line says `auto`.

**Nothing reaches Durable Write by bypassing the Gate.** This is the operating law made operational.

---

## Numeric Rubrics — Scoring the Gates

Every qualitative judgment in this card is scored 1-10 against these anchors. Scores are written on the entry; an unscored entry fails the Membrane by definition.

### Durability (will this still be true and useful?)
- **2** — Session gossip. Won't matter by Friday. ("Higgsfield queue is slow today.")
- **5** — True this quarter. Tied to the current state of one project. ("ch1-hero regen is the active slice.")
- **8** — Identity- or architecture-grade. Would survive a project pivot. ("The loved site is index-webgl.html — hard lock.")
- **Thresholds:** Membrane entry requires ≥ 4. Semantic promotion requires ≥ 6. Doctrine promotion requires ≥ 8. **BLOCK below threshold.**

### Provenance (how traceable is the source?)
- **2** — "I think I remember Mike saying this." No date, no artifact.
- **5** — Named session and date; the claim can be located in a transcript.
- **8** — File path, command output, or git ref attached; a fresh agent can re-verify without asking anyone.
- **Thresholds:** Episodic requires ≥ 5. Semantic/procedural require ≥ 6. Proof requires ≥ 8 (literal command + output). **BLOCK below threshold.**

### Generalization (does the claim hold beyond where it was born?)
- **2** — Held once, in one file, in one session.
- **5** — Held across 2+ distinct contexts inside one project (e.g., hero stills AND reel stills).
- **8** — Held across projects or tools with no recorded exception.
- **Threshold:** Semantic promotion requires ≥ 6. **BLOCK below 6** — the claim stays episodic.

### Reproducibility (could a fresh agent run this procedure cold?)
- **2** — Vibe-level description. "Generate it carefully and check it."
- **5** — Ordered steps with named tools, but parameters or file paths missing.
- **8** — Exact commands, prompts, and paths; a fresh agent has actually executed them successfully.
- **Threshold:** Procedural promotion requires ≥ 7. **BLOCK below 7** — write it as episodic and keep refining.

---

## Claude Memory Architecture

The RIG OS uses a 4-tier Claude memory architecture. Each tier has a specific scope, update cadence, and loading rule.

### Tier 1: Global Identity (`~/.claude/CLAUDE.md`)

**Contains:** Who you are. What you value. How you work. Jake's doctrine. Session protocol. Team architecture.

**Update cadence:** Rarely. Only when fundamental identity facts change.

**Loading rule:** Always loaded. Every session. Non-negotiable.

**What belongs here:**
- Jake's personality and operating rules
- TELOS pointers (the files, not the contents)
- Susan's team roster
- RIG OP hard rules
- Session protocol (boot, execution, close)

**What does NOT belong here:**
- Project-specific context (that goes in Tier 2)
- Tactical notes from sessions (that goes in memory files)
- Anything you'd want to update more than twice a year

### Tier 2: Project Context (`.claude/CLAUDE.md` at repo root)

**Contains:** What this project is. What we're building. Current state. Critical decisions made.

**Update cadence:** Per significant milestone. Every 2-4 weeks on active projects.

**Loading rule:** Auto-loaded when Claude Code opens this repo. Always present.

**What belongs here:**
- Project mission (one sentence)
- Current phase and gate
- Architecture decisions with rationale
- Key file map (where things live)
- Known risks and mitigation
- Next session entry point

**What does NOT belong here:**
- Session-specific notes (too granular)
- Data that changes daily (that's noise in a file that should be stable)
- Full documentation (that goes in Tier 3)

### Tier 3: Domain Rules (`.claude/rules/`)

**Contains:** Domain-specific guidance that applies across sessions within this project.

**Update cadence:** When patterns stabilize — not on every session.

**Loading rule:** Loaded on-demand by file path trigger. Auto-loaded if CLAUDE.md references them.

**What belongs here:**
- Build methodology (RIG OP rules)
- Code style and patterns for this project
- Context health thresholds
- Quality gate definitions

**What does NOT belong here:**
- Information that changes per-session
- Decisions (those go in Tier 2 or memory files)

### Tier 4: Memory Files (`.claude/projects/<project>/memory/` or `~/.claude/projects/<project>/memory/`)

**Contains:** Durable facts learned through interaction — things that emerged from work, not from static docs.

**Update cadence:** After every session where something durable was learned.

**Loading rule:** Read explicitly at session start (see jake-memory-ops.md protocol).

**What belongs here:**
- Operator preferences learned through use ("Mike hates Twilio")
- Decisions made in this project with rationale
- Patterns discovered ("the correct order for X is Y")
- Personal context relevant to recommendations ("Jacob plays OL/DL")

---

## Memory File Taxonomy

Memory files are organized by what kind of fact they contain — not by when the fact was learned.

```
memory/
├── MEMORY.md               — master index (read first, always)
├── identity/
│   ├── operator-profile.md — who Mike is, how he works
│   ├── preferences.md      — tool/process/style preferences
│   └── pet-peeves.md       — what to never do
├── people/
│   ├── family.md           — Jacob, etc. (personal context)
│   └── collaborators.md    — key people Mike works with
├── decisions/
│   ├── <project>-decisions.md — decisions made in each project
│   └── architecture/       — architectural decisions across projects
├── patterns/
│   ├── effective-approaches.md — things that worked well
│   └── failure-patterns.md     — things that didn't and why
└── knowledge/
    ├── domain-models.md    — Mike's mental models in various domains
    └── open-questions.md   — questions Mike is actively investigating
```

---

## Promotion Criteria by Memory Type

Each criterion is a yes/no test. The evidence for each yes is written on the entry itself. An entry with an unevidenced yes fails the Gate's criteria check.

### Episodic (single observation qualifies)
- [ ] The entry states a specific event AND its outcome in one sentence (an entry with an event but no outcome fails)
- [ ] Provenance score ≥ 5 is written on the entry
- [ ] A `date:` field is present with an exact date (not "recently")
- [ ] Durability score ≥ 4 is written on the entry

### Semantic (pattern across ≥5 observations)
- [ ] The entry carries an `occurrences:` list with ≥ 5 dated sightings
- [ ] Generalization score ≥ 6 is written on the entry, with the contexts named
- [ ] Durability score ≥ 6 is written on the entry
- [ ] A `contradiction-search:` line is present recording the exact search run and its result

### Procedural (verified improvement)
- [ ] A `runs:` line lists ≥ 2 dated successful executions
- [ ] Reproducibility score ≥ 7 is written on the entry (exact commands/paths present)
- [ ] A `breaks-when:` line names at least one concrete condition that makes the procedure fail
- [ ] The result of each run was validated against an observable (not "it seemed to work")

### Proof (ProofPacket-bound)
- [ ] The entry contains the literal command that was run, verbatim
- [ ] The entry contains the command's output (or an excerpt with the verdict line)
- [ ] The entry contains a content hash binding the artifact the command checked
- [ ] The entry has never been edited after write — superseding facts get a NEW entry; `git log` on the memory file shows no modification of old proof lines

---

## Worked Example — rig-design-studio Project Memory

One complete session-close run of the pipeline, 2026-06-08, against the project memory for `~/rig-design-studio`. All five memory types populated from real project facts. Session memory cost: 14 minutes. 8 claims captured, 5 durable writes, 3 rejected at the Membrane.

### Working (held in session, discarded at close)

> "Today's slice: regenerate the ch1-hero still via Soul V2 using the soul_prompt from `build/f1/regen/meet-mike.json`. The red hero variant already shipped — do not touch `build/index-red.html`."

Discarded at close. The regen result fed the episodic entry below; the rest evaporates with the session.

### Episodic (written to `decisions/rig-design-studio-decisions.md`, gate: auto)

```
- date: 2026-06-08 | scope: rig-design-studio | source: session 2026-06-08, higgsfield job hf-83321
  Event: regenerated ch1-hero still via text2image_soul_v2 with "short crop hair" pinned in prompt.
  Outcome: output passed eye-verification against build/f1/refs/identity/ on the first run;
  approved still slotted into build/f1/regen/review/.
  Durability 5 · Provenance 8 · gate: auto, 2026-06-08
```

### Semantic — the locked-site decision (written to `decisions/rig-design-studio-decisions.md`, reviewed)

```
- scope: rig-design-studio | source: Mike, session 2026-06-05 (visual lock decision)
  Claim: the loved site is build/index-webgl.html — HARD LOCK. Never rebuild from scratch;
  enhance a copy only. Approved shipping variant = build/index-red.html (original + red hero
  tint), git tag site-red-v1.
  occurrences: 2026-06-05 (lock declared), 2026-06-05 (site-red-v1 tagged), 2026-06-06
  (enhancement routed to a copy, lock held), 2026-06-07 (proof gate run on the pristine
  original), 2026-06-08 (regen output slotted to review/, not build/)
  Durability 8 · Provenance 8 · Generalization 7 (held across copy, proof, and regen flows)
  contradiction-search: grep -ri "index-webgl\|rebuild" memory/ → no conflicting entry
  reviewed-by: Mike, 2026-06-05
```

### Procedural — the Higgsfield identity pipeline (written to `patterns/effective-approaches.md`, reviewed)

```
- scope: rig-design-studio | source: runs of 2026-06-04 and 2026-06-06
  Procedure: identity-faithful hero still → animation.
  1. Pull the chapter's soul_prompt from build/f1/regen/meet-mike.json (python3 json one-liner).
  2. Generate still: higgsfield text2image_soul_v2 --soul-id d13… with "short crop hair"
     pinned in the prompt text.
  3. EYE-VERIFY the output against the canonical face refs at build/f1/refs/identity/
     before anything downstream. Not-Mike → reject and regenerate.
  4. Animate the approved still with Seedance 2.0 (image-to-video).
  5. Slot output into build/f1/regen/review/ — never directly into build/.
  breaks-when: --soul-id omitted (random face); hair pin omitted (~25% identity drift);
  step 3 skipped (the v2 incident below shipped a stranger into review).
  runs: 2026-06-04 ✓, 2026-06-06 ✓ · Reproducibility 8 · reviewed-by: Mike, 2026-06-08
```

### Proof (appended to the proof log, immutable)

```
- date: 2026-06-07 | scope: rig-design-studio | type: proof
  command: northstar verify -- bash -c 'grep -q "agents in production" build/index-webgl.html
           && ! grep -q "governed agents" build/index-webgl.html && echo PASS'
  output: PASS
  context: hero proof-mini copy gate on the LOCKED original
  hash: sha256(build/index-webgl.html) = 9f41c2…b8e7
```

### One Promotion-Ladder Walk: the Eye-Verify Lesson

How "this image looks off" became canonical memory, rung by rung:

1. **Working (2026-06-03, in-session note):** "hero-soul-mike-v2.webp looks slightly off — jawline and hair." Session-only; would have evaporated if it hadn't escalated.
2. **Episodic (2026-06-03, gate: auto):** "hero-soul-mike-v2.webp failed identity check against `build/f1/refs/identity/` — the generated face was NOT Mike. It was already in the review folder and one approval away from shipping." Durability 6, Provenance 8 (file + ref comparison on disk).
3. **Semantic (2026-06-08, reviewed-by: Mike):** after 5 dated occurrences (drift on 06-02, the v2 incident on 06-03, three pinned passes on 06-04/06/08), promoted: "Soul generations of Mike drift identity ~1 run in 4 without the hair pin; every generated human is eye-verified before it leaves regen/." Generalization 7 — held across hero, meet-mike, and reel stills.
4. **Procedural (2026-06-08, reviewed-by: Mike):** the lesson became step 3 of the pipeline procedure above, with its own `breaks-when:` line. Reproducibility 8, two verified runs.
5. **Doctrine (pending, earliest 2026-07-08):** candidate line for the project's Tier 2 CLAUDE.md — "eye-verify every generated human." Eligible only after 30 days of use without a counter-incident. Not promoted yet; promoting on day five would skip the survival requirement, which is the whole point of the rung.

### What the Membrane Rejected This Session

- "Higgsfield queue is slow on Fridays" — Durability 2, source: single anecdote. Rejected.
- "Mike seemed tired of the red tint" — source: inference from tone, no statement to infer from. Failed source check.
- "Seedance is better than Kling" — Generalization 2 (one comparison, one clip). Stays in working memory; may earn an occurrences list later.

---

## Retrieval Fallback Hierarchy

When the AI needs to retrieve from the Lattice, it follows this priority order:

```
1. Hybrid (dense vector + BM25 lexical, reciprocal rank fusion)
   → covers semantic similarity AND exact keyword match
   → best for most queries

2. Dense vector only (semantic similarity)
   → use when the query is conceptually close but uses different words

3. Lexical (BM25 exact term match)
   → use when exact terminology matters (names, commands, specs)

4. Structured lookup (direct key → value from structured memory files)
   → use for specific known fields (what is Mike's email? what is current MRR?)

5. Full scan (last resort, expensive)
   → only when all above fail
   → surface miss to operator for memory update
```

A retrieval miss is a memory update trigger, not just a gap. If the system can't find something it should know, the post-session update must address why.

---

## Privacy Tiers

Every memory entry is tagged with a privacy tier. The tier determines who can read it and where it can be referenced.

| Tier | Definition | Can reference in |
|------|-----------|-----------------|
| **Public** | Can be mentioned anywhere | Any output, any context |
| **Internal** | Team-visible, not public | Internal tools, team sessions |
| **Private** | Owner-only | Single-user sessions only |
| **Restricted** | Encrypted at rest | Only after explicit operator decryption approval |

Personal information (Jacob's recruiting, Mike's personal finances, health) defaults to Private. Business-critical competitive intelligence defaults to Restricted.

No private or restricted memory is ever included in outputs that could be shared with third parties.

---

## Memory Hygiene

Memory that doesn't decay is as dangerous as memory that doesn't compound. A Lattice with 10,000 entries, half of which are stale, is worse than a Lattice with 1,000 current entries.

**Staleness rules:**

| Memory type | Staleness threshold | Action |
|-------------|--------------------|---------| 
| Working | End of session | Discard (or promote if durable) |
| Episodic | 90 days without reference | Archive (move to cold storage) |
| Semantic | 1 year without confirmation | Flag for review |
| Procedural | 6 months without use | Flag for review |
| Proof | Never stale | Immutable — but superseded Proofs are labeled superseded |

**Contradiction protocol:**

When new information contradicts existing durable memory:
1. Flag the contradiction (do not silently resolve)
2. Surface both versions to the operator
3. Operator decides: update (new is right), retain (old is right), or fork (both are right in different contexts)
4. Log the resolution with rationale
5. Archive the superseded version (never delete — provenance matters)

---

## How This Gets Faked

The five ways this procedure gets performed without being practiced, each with its observable tell:

1. **Transcript dumping.** Session summaries pasted verbatim into memory files and called "memory updates." The Membrane never ran. **Tell:** entries longer than ~5 lines, narrative voice ("we then discussed…"), no `source:`/`scope:` fields, no scores.
2. **Promotion by vibes.** A single observation written straight to Semantic because it *felt* important in the moment. **Tell:** a semantic entry whose `occurrences:` list has fewer than 5 dated sightings — or no list at all.
3. **The phantom Membrane.** Claims appended directly to durable files mid-session; the entry says `reviewed-by` but no review happened. **Tell:** `git log -p` on the memory file shows durable writes timestamped inside the work session rather than at session close, and the review date equals the write timestamp to the minute on every entry.
4. **Hygiene theater.** Staleness flags get created (the protocol "ran") but nothing is ever archived or resolved. **Tell:** "flagged for review" entries older than 30 days still sitting in the file; archive directory empty after months of use.
5. **Proof laundering.** "Verified" facts written to the proof log without the command or output. **Tell:** a proof entry missing any of the three required fields — literal command, output, hash. One missing field means it is an assertion wearing a proof costume.

---

## Record After Every Run (Telemetry)

Append one line to `memory/telemetry.md` in the project memory directory at every session close. Six fields:

| Field | What to log |
|-------|-------------|
| `claims_captured` | Count of claims that entered the Receptacle this session |
| `claims_promoted` | Count passing the Gate, broken out by type (e.g., `1E/1S/1P/1Pr`) |
| `claims_rejected` | Count rejected at Membrane or Gate + the top rejection reason |
| `contradictions` | Contradictions found this session + how each was resolved |
| `retrieval_misses` | Things the AI should have known but couldn't retrieve (each one becomes an update task) |
| `minutes_spent` | Wall-clock cost of the update protocol |

Review the log monthly. Rising `retrieval_misses` means the taxonomy or indexing is wrong. Rising `minutes_spent` with flat `claims_promoted` means the Membrane thresholds need raising. Zero `claims_rejected` for three sessions running means the Membrane has silently stopped working — nobody captures only promotable claims.

---

## Edge Rules

**When NOT to run the full Lattice:**
- Throwaway projects expected to live fewer than 3 sessions — the inflection point never arrives; the maintenance tax is pure loss.
- Pure execution sessions where nothing durable was learned (a typo fix, a config bump). Forcing an entry manufactures noise.
- Research scratch work whose conclusions land in a report anyway — the report is the durable artifact; don't duplicate it into memory.

**The degenerate case:** the Lattice becomes a journal. Everything goes in, nothing comes back out. Retrieval degrades, the operator stops trusting it, updates stop, and the system dies holding 10,000 entries. If `claims_rejected` is at zero and `retrieval_misses` is climbing, you are in the degenerate case — freeze writes and run a hygiene pass before adding anything.

**Minimum viable version (low-stakes projects, 3 lines of process):**
1. At session close, write at most 3 entries directly into `MEMORY.md`, each ONE line with `source:`, `scope:`, and a type tag.
2. Semantic or procedural entries still require ≥ 2 prior dated sightings noted inline — single sightings are tagged episodic.
3. Skip the proposal/gate ceremony; keep the contradiction grep (it costs ten seconds).

The minimum viable version exists so the full version doesn't get skipped wholesale. It preserves the two non-negotiables — provenance and the no-single-sighting-semantics rule — and drops everything else.

---

## The Compound Interest Thesis

A Lattice with no entries compounds linearly — each session gives you back roughly what you put in. A Lattice with 6 months of governed entries compounds exponentially — the AI's ability to give you context-appropriate recommendations grows faster than your investment in maintaining the system.

The inflection point is typically session 20-30. Before that, maintaining the Lattice costs more than it returns. After that, you can't imagine operating without it.

The two taxes you are paying before the inflection point:
1. Time to run the update protocol (~15 minutes per session)
2. Discipline to say "this claim doesn't qualify for durable memory" when it doesn't

The two dividends you receive after the inflection point:
1. Sessions that start with full context — no re-explanation
2. Recommendations that are specific to your actual company, history, and preferences

There is no shortcut to the inflection point. The only path is running the update protocol consistently, refusing to bypass the Membrane, and trusting that the compound interest will show up.

It always does.

---

## Operating Law

The memory that compounds = AI that knows you better each session.

The memory without governance = noise that makes retrieval impossible and corrupts your model of yourself.

Build the Lattice. Run the protocol. Guard the Membrane like it is the most important thing in the system — because it is.
