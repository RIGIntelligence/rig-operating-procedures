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
