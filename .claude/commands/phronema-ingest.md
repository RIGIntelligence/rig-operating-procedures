# /phronema-ingest — Trust Arc for Knowledge Ingestion

**The Earned Truth IS the Memory.**
Move a raw artifact through the trust arc to earned, citable, canonical knowledge.

---

## INVOKE

```
/phronema-ingest $ARGUMENTS
```

Pass: a URL, file path, pasted text, or description of the artifact to ingest.

---

## THE TRUST-ALTITUDE CURVE

```
RAW INPUT          → 0   (untrusted, unsorted)
NORMALIZED         → 20  (clean, deduped, metadata-stamped)
EXTRACTED          → 40  (claims pulled, evidence tagged)
CONTRADICTION SCAN → 30  (authored valley — contradictions surface before promotion)
PROMOTED           → 80  (canonical, citable, ProofPacket-bound)
REJECTED           → -∞  (uncited, contradicted, provenance-broken)
```

The valley (30) is not a failure — it is the authored low that makes promotion earned. If no contradictions are found, check harder. A smooth path to promotion is suspicious.

---

## ORCHESTRATION

### STEP 1 · RECEIVE + NORMALIZE

```
SOURCE:           [URL / file path / pasted text]
SOURCE TYPE:      [article / book / conversation / data / research / personal note]
DATE:             [when was this created/published? if unknown, say so]
AUTHOR/ORIGIN:    [who produced this? what is their standing on this topic?]
INITIAL TRUST:    [0-20 — assign based on source credibility]
```

Normalize: clean formatting, remove duplication, extract metadata.

---

### STEP 2 · EXTRACT CLAIMS

Pull discrete claims, facts, decisions, and patterns. Tag each:

```
CLAIM:            [the specific claim]
TYPE:             [fact | hypothesis | opinion | prediction | pattern]
EVIDENCE:         [what supports this claim in the source?]
CITATION:         [exact quote or reference — if none exists, this claim is UNCITED]
CONFIDENCE:       [0-100%]
DOMAIN:           [what domain does this live in?]
```

**Gate:** Uncited claim = HARD BLOCK on promotion. Uncited claims can be logged as hypotheses, never promoted as facts.

---

### STEP 3 · CONTRADICTION SCAN — THE AUTHORED VALLEY

Search existing memory for contradictions. This is the deliberate low point. Do not rush past it.

```
CONFLICTS FOUND:     [list each]
CONFLICT TYPE:       [direct contradiction | tension | outdated version | scope mismatch]
RESOLUTION PATH:     [update existing | reject new | hold both with explicit uncertainty | escalate]
```

**Gate:** Contradiction unresolved = HOLD (do not promote until resolved).
**The valley rule:** If no contradictions are found at all, double-check — novel information rarely contradicts nothing.

---

### STEP 4 · TRUST SCORING

```
EVIDENCE QUALITY:    [primary source / secondary / anecdotal / unknown]
REPLICATION:         [corroborated by other sources? yes/no/unknown]
RECENCY:             [how current is this? does staleness matter for this claim?]
PROVENANCE CHAIN:    [complete / broken / inferred]
TRUST ALTITUDE:      [0-80 — assign final score]
```

**Gate:** Broken provenance chain = BLOCK on promotion. "I read somewhere" is not provenance.

---

### STEP 5 · PROMOTION GATE

For each claim, decide:

| Decision | Condition |
|----------|-----------|
| PROMOTE (canonical) | Cited + corroborated + contradiction resolved + trust ≥ 60 |
| HOLD (hypothesis) | Evidence exists but uncorroborated or contradicted |
| LOG (context only) | Useful but uncitable — flag as opinion/hypothesis |
| REJECT | No provenance, contradicted and unresolved, or source not credible |

**Hard blocks on promotion:**
- Uncited factual claim → REJECT
- Silent write (no gate, no review) → BLOCK
- No provenance → BLOCK

---

### STEP 6 · OUTPUT FORMAT

```
PROMOTED MEMORIES:
  - [claim] | source: [citation] | confidence: X% | gaps: [what is still unknown]

HELD AS HYPOTHESES:
  - [claim] | reason held: [why not promoted] | resolution needed: [what would promote it]

CONTRADICTIONS FLAGGED:
  - [new claim] ↔ [existing memory] | resolution: [how resolved or still open]

WHAT IS STILL MISSING:
  - [gaps in understanding after ingestion — explicit declaration]
```

Every retrieval returns: **evidence + confidence band + declared gaps.** Never just the answer.

---

## WORKED EXAMPLE

Invocation: `/phronema-ingest ~/.rig/recall/doctrine/local-first-2026-04-12.md`

```
STEP 1 · NORMALIZE
SOURCE:        ~/.rig/recall/doctrine/local-first-2026-04-12.md
SOURCE TYPE:   research (Recall doctrine doc)
DATE:          2026-04-12 (front-matter date field)
AUTHOR/ORIGIN: Mike Rodgers — repo owner, authority on his own build stack
INITIAL TRUST: 18 (owner-authored, but single source, not yet corroborated)

STEP 2 · EXTRACT CLAIMS
C1  CLAIM:      "All builds run local/LAN first; Tailscale is backup only."
    TYPE:       fact (stated as standing rule)
    EVIDENCE:   "Local/LAN first — Tailscale backup only" (line 14 of doc)
    CITATION:   local-first-2026-04-12.md:14
    CONFIDENCE: 90%   DOMAIN: build-infra
C2  CLAIM:      "Cloud GPU spillover is acceptable when local nodes saturate."
    TYPE:       opinion (no rule cited, framed as "we could")
    EVIDENCE:   none — author speculates inline
    CITATION:   UNCITED
    CONFIDENCE: 35%   DOMAIN: build-infra
C3  CLAIM:      "Recall API returns only the latest 500 items."
    TYPE:       fact
    EVIDENCE:   "fetch-by-ID only past 500" (line 31 of doc)
    CITATION:   local-first-2026-04-12.md:31
    CONFIDENCE: 85%   DOMAIN: integrations/recall

STEP 3 · CONTRADICTION SCAN — VALLEY
CONFLICTS FOUND:  C2 ↔ MEMORY.md "rig-farm: free/local ONLY, 1-tap outward gate"
CONFLICT TYPE:    direct contradiction (cloud spillover vs local-only doctrine)
RESOLUTION PATH:  reject new (C2) — existing memory is a locked standing rule, C2 is uncited opinion
(C1 and C3 corroborate existing memory: no conflict.)

STEP 4 · TRUST SCORING
C1 → primary, corroborated by MEMORY north-star-lock, provenance complete → 78
C3 → primary, corroborated by MEMORY "Recall API Reality" note, complete → 75
C2 → anecdotal, contradicted, provenance broken → 10

STEP 5 · PROMOTION GATE
C1 PROMOTE  (cited + corroborated + no conflict + trust 78 ≥ 60)
C3 PROMOTE  (cited + corroborated + no conflict + trust 75 ≥ 60)
C2 REJECT   (uncited factual-adjacent opinion + contradicts locked rule)
```

```
PROMOTED MEMORIES:
  - Local/LAN first; Tailscale backup only | source: local-first-2026-04-12.md:14 | confidence: 90% | gaps: no failover threshold defined
  - Recall API returns latest 500 only | source: local-first-2026-04-12.md:31 | confidence: 85% | gaps: pagination/by-ID limits unverified against live API

HELD AS HYPOTHESES:
  (none this run)

CONTRADICTIONS FLAGGED:
  - C2 "cloud GPU spillover acceptable" ↔ MEMORY "rig-farm free/local ONLY" | resolution: REJECTED C2, existing rule holds

WHAT IS STILL MISSING:
  - Recall 500-item limit not re-tested against the live endpoint this session
  - No date on when the local-first rule was last reaffirmed
```

---

## HOW THIS GETS FAKED

- **Phantom citation.** Agent writes `CITATION: doc.md:14` without the quoted text matching that line. *Tell:* the EVIDENCE field is a paraphrase, not an exact quote; line number is round/guessed. Open the cited line and string-match the quote.
- **Skipped valley.** Agent reports `CONFLICTS FOUND: none` without searching memory. *Tell:* no MEMORY filename or claim id appears anywhere in STEP 3; every claim sails to PROMOTE. A real scan names what it checked against.
- **Confidence inflation.** Uncited opinion (C2-shape) gets CONFIDENCE 80%+ and slides to PROMOTE. *Tell:* CONFIDENCE high while CITATION says UNCITED — those two fields are inconsistent.
- **Silent promote.** Output lists PROMOTED MEMORIES but no per-claim PROMOTE/HOLD/REJECT verdict precedes it. *Tell:* count of promoted items ≠ count of PROMOTE verdicts in STEP 5.

---

## CHECKABLE GATES

A fresh agent evaluates each as true/false against the run output:

- `G1` Every claim in STEP 2 has a non-empty CITATION **or** TYPE ∈ {hypothesis, opinion}. Expected: TRUE.
- `G2` Every claim with TYPE=fact and CITATION=UNCITED appears in REJECT (never PROMOTE). Expected: TRUE.
- `G3` STEP 3 names ≥1 existing-memory artifact it scanned against (filename or claim id). Expected: TRUE.
- `G4` Count(PROMOTED MEMORIES) == Count(STEP 5 verdicts = PROMOTE). Expected: equal.
- `G5` Every PROMOTE has trust altitude ≥ 60 in STEP 4. Expected: TRUE.
- `G6` Every flagged contradiction has a resolution string (not blank/open without note). Expected: TRUE.
- `G7` WHAT IS STILL MISSING is non-empty. Expected: TRUE (a clean run that claims zero gaps fails — recheck).

If any gate is FALSE → the run is not done. Name the failing gate and re-run that step.

---

## OUTPUT CONTRACT

The command MUST return, in order:
1. STEP 1–5 blocks, fully filled (no `[bracketed]` placeholders left).
2. The four-section OUTPUT FORMAT block (PROMOTED / HELD / CONTRADICTIONS / MISSING).
3. A gate ledger: `G1..G7` each marked `PASS` or `FAIL` with the observed value.
4. A one-line verdict: `INGEST <name>: N promoted, M held, K rejected — gates PASS/FAIL`.

A run missing any of the four is incomplete and must not be reported as done.

---

## DONE CONTRACT

- [ ] Source metadata complete (origin, date, author)
- [ ] Claims extracted and tagged (fact/hypothesis/opinion)
- [ ] All citations verified — uncited claims blocked
- [ ] Contradiction scan run (valley authored)
- [ ] Promotion gate applied per claim
- [ ] Output states what is STILL missing/unknown

---

## DEAD VERSION (reject this)

> "I ingested the article. Key takeaways: [5 bullets]. I'll remember this."

No citations. No contradiction scan. No confidence bands. No declared gaps. Information written to memory without a gate. The dead version feels like notes. The alive version is earned, citable knowledge with explicit uncertainty.
