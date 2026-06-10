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

### Membrane Rules

A claim passes the Membrane to Workspace when:
1. It has a named source (person, document, observation, inference — all allowed, all must be labeled)
2. It is scoped to a specific domain (one of the 12 OS parts, or a named project, or a personal attribute)
3. It clears at least one of the durability tests: is it likely true in 30 days? in 90 days? in a year?

A claim passes the Gate to Durable Write when:
1. It meets the promotion criteria for its target memory type
2. It does not contradict existing durable memory without triggering a contradiction review
3. It has been reviewed (by the operator for semantic/procedural/proof; automated gate allowed for episodic)

**Nothing reaches Durable Write by bypassing the Gate.** This is the operating law made operational.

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

### Episodic (single observation qualifies)
- A specific event occurred with a specific outcome
- Source is identifiable
- Date is known
- Likely to be relevant in the next 90 days

### Semantic (pattern across ≥5 observations)
- The claim has been observed/confirmed across multiple interactions
- The claim holds across contexts (not just one project or session)
- The claim generalizes (applies to future similar situations)
- Contradicting evidence has been considered and found insufficient to block promotion

### Procedural (verified improvement)
- A workflow was tried, produced results, and results were validated
- The workflow is described at sufficient specificity to reproduce
- The workflow has been run successfully at least twice
- An adversarial challenge was applied (what would break this?)

### Proof (ProofPacket-bound)
- A gate was run with a specific command
- The command output was captured and hash-bound
- The output is verified (not just claimed)
- The fact is immutable (if circumstances change, a new Proof entry is created — the old one is not modified)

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
| **Restricted** | Encrypted at rest | Only after explicit unlock |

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
