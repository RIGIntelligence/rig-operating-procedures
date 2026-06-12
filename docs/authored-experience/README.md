# Authored Experience Doctrine
## Master Index

**We refuse to ship dead things.**
Every artifact we produce has an entry state, a valley, a peak, and an exit state. The felt transformation IS the product. The artifact is only the vehicle.

---

## THE PRIME DIRECTIVE

> "The [ESSENCE] IS the [VEHICLE]."
>
> The Conviction IS the Decision.
> The Buyer's Belief IS the GTM Campaign.
> The Shipped Capability IS the Build.
> The Belief Shift IS the LinkedIn Post.
> The Felt Transformation IS the Product.

This doctrine reframes every output: we are not producing artifacts — we are producing transformations. Artifacts that produce no transformation are dead. Dead things do not ship.

---

## CATEGORY OVERVIEW

### Vehicle Cards — The 6 Output Types
How to author transformation through specific output types.

| Card | Doctrine | Key Command |
|------|----------|-------------|
| [VC1 — Website](vehicle-cards/vc1-story-is-website.md) | The Story IS the Website; every page is a scene | `/website-arc` |
| [VC2 — App](vehicle-cards/vc2-experience-is-app.md) | The Experience IS the App; user is the protagonist | `/app-arc` |
| [VC3 — Process](vehicle-cards/vc3-outcome-is-process.md) | The Outcome IS the Process; scored journey | `/process-design` |
| [VC4 — Interaction](vehicle-cards/vc4-feeling-is-interaction.md) | The Feeling IS the Interaction; foley layer | `/interaction-score` |
| [VC5 — Personal OS](vehicle-cards/vc5-life-is-os.md) | The Life IS the OS; authored arc | (see card) |
| [VC6 — Collaboration](vehicle-cards/vc6-collaboration-is-director.md) | The Session IS the Film; Director stance | `/hermes-doc` |

**Quick rule:** Name the vehicle first. Then name the transformation. Then build.

---

### Studio Cards — The 3 Production Studios
Doctrine + operational harness for each studio type.

| Studio | Doctrine | Operational Harness |
|--------|----------|---------------------|
| [Strategy Studio](studio-cards/sc-strategy-doctrine.md) | Conviction-to-Commitment Arc | [sc-strategy-operational.md](studio-cards/sc-strategy-operational.md) → `/strategy-run` |
| [GTM Studio](studio-cards/sc-gtm-doctrine.md) | Buyer's Conviction Arc | [sc-gtm-operational.md](studio-cards/sc-gtm-operational.md) → `/gtm-run` |
| [LinkedIn Studio](studio-cards/sc-linkedin-doctrine.md) | Belief-Shift Arc | [sc-linkedin-operational.md](studio-cards/sc-linkedin-operational.md) → `/linkedin-run` |

**Quick rule:** Every studio output has an entry belief and an exit belief. If you can't name both, you're not ready to produce.

---

### Build Cards — The 6 Build Systems
Doctrine for how specific systems are built and governed.

| Card | System | Key Command |
|------|--------|-------------|
| [BC-HED](build-cards/bc-hed-brain.md) | HED Brain — 11-agent decision mesh | (see card) |
| [BC-Phronema](build-cards/bc-phronema.md) | Phronema — trust arc for knowledge | `/phronema-ingest` |
| [BC-Perspective Engine](build-cards/bc-perspective-engine.md) | Perspective Engine — mechanized insight | `/perspective-blend` |
| [BC-Business OS](build-cards/bc-business-os.md) | Business OS — 12-part living model | `/business-os-intake` |
| [BC-RIG OS Memory](build-cards/bc-rig-os-memory.md) | RIG OS Memory — 5-tier memory system | (see card) |
| [BC-Hermes App Build](build-cards/bc-hermes-app-build.md) | Hermes App Build — 9-beat build arc | `/build-slice` |

**Quick rule:** Every build starts with a transformation spec (entry state, exit state, done-test). Code that doesn't serve the transformation gets cut.

---

### Intelligence — Theory Layer
Mathematical and theoretical foundations + the collision design docs.

| Doc | What It Is |
|-----|-----------|
| [COINVENT Theory](intelligence/coinvent-theory.md) | Formal conceptual blending math: 4-space model, lgg anti-unification, structure mapping, optimality scoring |
| [COINVENT 15 Design](intelligence/coinvent-15-design.md) | C1–C15: 15 collisions (RIG primitive × external domain) → new procedures, scored and ranked |
| [COINVENT 25 Design](intelligence/coinvent-25-design.md) | C16–C25: 10 more collisions, adversarially selected from 20 candidates (novelty ≥ 7 gate) |

---

## EXECUTABILITY BAR (v2)

Every doctrine card and command in this set carries six elements so a fresh agent can run it cold:

1. **Worked example** — one complete, fully-filled run against real context (IdeaWake, Alex Recruiting, Oracle Health, TransformFit, RIG). No placeholders.
2. **Numeric rubrics** — qualitative gates become 1–10 scales with anchors at 2/5/8 and a numeric BLOCK threshold.
3. **How This Gets Faked** — the specific ways the procedure gets faked, each with its observable tell.
4. **Telemetry** ("Record After Every Run") — named fields logged to memory so each run is calibrated, not cold.
5. **Edge rules** — when NOT to use it, the degenerate case, and a minimum-viable variant.
6. **Checkable gates** — every BLOCK/WARN rewritten so it evaluates true/false without interpretation.

---

## CROSS-HARNESS INSTALL

All 15 command-backed procedures are installed as **skill + harness + full loop** in three systems
(see [INSTALL-MANIFEST.md](INSTALL-MANIFEST.md)), namespaced `rig-ae-*`, additive, reversible:

| System | Location | Form |
|--------|----------|------|
| Hermes | `~/.hermes/skills/rig-ae-<name>/SKILL.md` | canonical skill (harness body + FULL LOOP) |
| Claude | `~/.claude/skills/rig-ae-<name>.md` | symlink → Hermes skill; plus `.claude/commands/<name>.md` |
| Codex | `~/.codex/commands/rig-ae-<name>.md` | flat command + discovery pointer |

Each skill's **FULL LOOP** is a state machine — `INIT → staged gates → exit-test → (revise ↺ | done)` —
with a 3-cycle iteration cap and human escalation. Install: `python3 tools/install_cross_harness.py`.
Uninstall: `python3 tools/uninstall_cross_harness.py` (removes only the `rig-ae-` namespace).

---

## UNIVERSAL SKELETON

Every output type — website, app, post, process, decision, build — follows the same spine:

```
PRIMITIVE   → what is the irreducible transformation?
ARC         → what is the 3-act structure? where is the valley?
GRAMMAR     → what are the rules of this output type?
CONTRACT    → what does "done" mean?
CREW        → who builds what?
GATES       → what must pass before output ships?
```

The Universal Skeleton means you can author transformation in any medium. The medium changes. The spine doesn't.

---

## QUICK START

### "I need to author a decision."
1. Read [SC-Strategy Doctrine](studio-cards/sc-strategy-doctrine.md) — understand the arc
2. Run `/strategy-run --decision "what we're deciding"` — full harness

### "I need to write a LinkedIn post."
1. Read [SC-LinkedIn Doctrine](studio-cards/sc-linkedin-doctrine.md) — understand belief-shift arc
2. Run `/linkedin-run` — full harness

### "I need to build a GTM campaign."
1. Read [SC-GTM Doctrine](studio-cards/sc-gtm-doctrine.md) — understand buyer arc
2. Run `/gtm-run` — full harness

### "I need to build an app feature."
1. Spec the transformation (entry state, exit state, done-test)
2. Run `/build-slice "user can now do X"` — full harness

### "I need a non-obvious insight."
1. Name two concepts to collide
2. Run `/perspective-blend ConceptA x ConceptB`
3. Read [COINVENT Theory](intelligence/coinvent-theory.md) for the math behind it

### "I need to check if an output is alive."
1. Run `/doctrine-check` on any artifact
2. Gate: ALIVE (valley present, transformation delivered) | DEAD (flat line) | NEEDS VALLEY (arc present but low point missing)

### "I don't know what kind of output I'm producing."
1. Run `/ae [describe what you want]` — master dispatcher routes to correct doctrine

---

## THE 3 ALIVENESS TESTS

For any artifact:

**Test 1: The Flat-Line Test**
Does the output have a valley — a deliberate low point before the peak?
If the output is uniformly positive/pleasant/easy from start to finish: DEAD.

**Test 2: The Needle Test**
Does the reader/user end in a different state than they started?
If entry state = exit state: DEAD.

**Test 3: The Removal Test**
If you removed any section, would it be felt?
If no section is load-bearing: DEAD.

---

## THE DEAD VERSION LIBRARY

Reference these when you need to recognize dead output quickly:

| Vehicle | Dead Version |
|---------|-------------|
| Website | Features, benefits, CTA. Every section is "positive about product." No friction, no visitor journey. |
| App | Feature list. User installs, looks around, leaves. No arc. No protagonist. No stakes. |
| LinkedIn Post | "7 things I learned about X." Correct. Obvious to everyone who cares. Zero shifted beliefs. |
| Strategy | "Here are 3 options. We recommend Option 2." No forecast, no red-team. Assertion dressed as analysis. |
| GTM Campaign | "The fastest/most-advanced solution for X." Talks to the category. No buyer's arc. Impressions, not conversion. |
| Build | Feature ticket executed. Code shipped. User's capability: unchanged. |

If your output resembles any row in this table — stop. Apply the relevant doctrine before shipping.

---

## COMMAND REFERENCE

All commands live in `.claude/commands/`:

| Command | What It Does |
|---------|-------------|
| `/ae` | Master dispatcher — routes any request to correct doctrine |
| `/doctrine-check` | Scores any artifact ALIVE/DEAD/NEEDS VALLEY |
| `/arc` | Authors a 3-act structure with explicit valley |
| `/website-arc` | Website emotional journey audit + rewrite |
| `/app-arc` | App protagonist journey design + scoring |
| `/process-design` | Process as scored journey |
| `/interaction-score` | Foley layer mapping + DUCK rule |
| `/strategy-run` | Full Strategy Studio — conviction-to-commitment |
| `/gtm-run` | Full GTM Studio — buyer conviction arc |
| `/linkedin-run` | Full LinkedIn Studio — belief-shift post |
| `/build-slice` | Capability-first build with doctrine gates |
| `/phronema-ingest` | Trust arc for knowledge ingestion |
| `/business-os-intake` | 12-part living company model |
| `/perspective-blend` | COINVENT blending engine |
| `/hermes-doc` | Director-mode meta-command |

---

## FILES IN THIS DIRECTORY

```
docs/authored-experience/
├── README.md                           ← this file
├── 00-ROOT-DOCTRINE.md                 ← Prime Directive + Universal Skeleton
├── vehicle-cards/
│   ├── vc1-story-is-website.md
│   ├── vc2-experience-is-app.md
│   ├── vc3-outcome-is-process.md
│   ├── vc4-feeling-is-interaction.md
│   ├── vc5-life-is-os.md
│   └── vc6-collaboration-is-director.md
├── studio-cards/
│   ├── sc-strategy-doctrine.md
│   ├── sc-strategy-operational.md
│   ├── sc-gtm-doctrine.md
│   ├── sc-gtm-operational.md
│   ├── sc-linkedin-doctrine.md
│   └── sc-linkedin-operational.md
├── build-cards/
│   ├── bc-hed-brain.md
│   ├── bc-phronema.md
│   ├── bc-perspective-engine.md
│   ├── bc-business-os.md
│   ├── bc-rig-os-memory.md
│   └── bc-hermes-app-build.md
└── intelligence/
    └── coinvent-theory.md
```
