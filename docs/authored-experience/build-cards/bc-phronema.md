# Phronema Build Card
**AUTHORED EXPERIENCE BUILD CARD**
**The Earned Truth IS the Memory**

> The transformation is: *untrusted raw artifact → trust-altitude arc → earned canonical memory.*
> Not "data was ingested." Not "records were stored."
> The system takes something raw — a document, a transcript, a data export, a web scrape — and earns the right to remember it by running it through a principled trust ladder. What survives is canonical. What doesn't is archived or flagged, not silently promoted.
> If the system remembers things it shouldn't trust, it is not a second brain — it is a confident hallucination factory.

---

## What This System Produces

**Entry state:** A raw artifact arrives. Its provenance is unknown or partial. Its claims may conflict with what the system already knows. Its quality may be high or low. The system doesn't know yet.
**Exit state:** The artifact has been evaluated against every relevant gate. Its trust altitude is assigned. The portions that earned canonical status are in the memory — cited, confidence-banded, contradiction-scanned, and traceable to origin. The portions that didn't earn it are in the archive with an explanation.

The memory is not a filing cabinet. It is a curated argument — one that can answer questions with declared confidence and declared gaps. The system is only as trustworthy as the trust it assigns to what it keeps.

---

## The Trust-Altitude Curve

Every artifact in Phronema carries a trust altitude score. The score is not static — it rises or falls as more evidence arrives. Canonical promotion is not granted at ingestion; it is earned through the full pipeline.

```
Trust Altitude Scale (0–100):

  0 — RAW
      Arrived, unprocessed. No claims validated.
      May contain anything.

  20 — NORMALIZED
       Structure verified. Format valid.
       Source metadata confirmed.
       Claims extracted but not yet evaluated.

  40 — EXTRACTED
       Named claims separated from narrative.
       Each claim tagged with source citation.
       Confidence contribution calculated.
       Not yet scanned for contradiction.

  30 — CONTRADICTION SCAN ← THE VALLEY
       The pipeline confronts the artifact against what the system already knows.
       Trust altitude drops during this phase — deliberately.
       If no contradiction is found, something may be wrong (or the artifact covers new ground).
       Contradictions are characterized, not resolved by the pipeline.
       Human or domain agent makes the resolution call.

  80 — PROMOTED (Canonical)
       Contradiction scan complete. Contradictions characterized and resolved.
       Confidence band assigned.
       Missing info declared.
       ProofPacket signed.
       Eligible for retrieval.

  ARCHIVED (any altitude)
       Failed a gate. Held with failure reason.
       Not deleted. Not promoted. Traceable.
       Every archival requires a reason — "failed extraction" is not sufficient.
```

**The valley is non-negotiable.** Trust altitude intentionally drops at the contradiction scan phase because that is where the system asks: "Does this conflict with what I already believe?" A pipeline that does not drop altitude at contradiction scan is not doing the hard work — it's just accepting everything. An artifact that rises smoothly from raw to canonical without encountering resistance is a red flag, not a sign of quality.

---

## The 70/30 Dual-Track Architecture

Phronema is not a single pipeline. It runs two tracks in parallel:

### Track 1: 70% — Crystallization (Deterministic Patterns)
For claims that match known, well-evidenced patterns — things the system has seen confirmed across multiple sources — the pipeline crystallizes the pattern with high confidence. These claims are promoted with the highest trust altitude and the narrowest confidence bands.

**Crystallization criteria:**
- Corroborated by 3+ independent sources
- No contradictions found across the full evidence base
- Pattern has been observed over time (not just in recent ingestions)
- Domain agent validation confirms reasoning chain is sound

### Track 2: 30% — Uncertainty Preservation
For claims that are novel, partially supported, or in active contradiction with prior evidence — the pipeline preserves the uncertainty rather than collapsing it. These claims are promoted as `uncertain_canonical`: present in the memory, retrievable, but clearly marked as carrying meaningful uncertainty.

**The rule:** Uncertainty that is declared is useful. Uncertainty that is hidden behind a confident answer is dangerous. The 30% track exists to prevent the system from appearing more confident than it is.

```json
"track": "crystallized | uncertain_canonical | archived",
"confidence_band": {
  "lower": "float 0–1",
  "upper": "float 0–1",
  "basis": "string — what determines this band"
}
```

---

## Pipeline Architecture

### Stage 1: Source Ingest

**What it does:** Accepts the raw artifact and records its provenance.

```json
"ingest_record": {
  "artifact_id": "string — unique ID",
  "source": "string — origin (URL, system name, person, export path)",
  "source_type": "document | transcript | export | scrape | manual_entry",
  "retrieval_timestamp": "datetime",
  "classification": "public | internal | proprietary | sensitive",
  "ingest_agent_id": "string"
}
```

**Gate:** `source` and `classification` required. No silent ingestion — every artifact must declare its origin. Unknown origin = archived immediately with `reason: provenance_unverifiable`.

---

### Stage 2: Evidence Extract

**What it does:** Separates named claims from narrative. Does not evaluate claims — it separates and tags them.

```json
"extracted_claims": [
  {
    "claim_id": "string",
    "claim_text": "string — the specific stated fact or assertion",
    "claim_type": "quantitative | qualitative | relational | temporal",
    "source_citation": "string — exact location in source artifact",
    "confidence_contribution_initial": "float 0–1 — preliminary weight"
  }
]
```

**Gate:** Every claim must have a `source_citation`. A claim with no citation cannot proceed — it is tagged as `extracted_uncited` and flagged for human review. It does not advance to the contradiction scan in this state.

---

### Stage 3: Memory Promote (Pre-Scan)

**What it does:** Prepares the extracted claims for contradiction scanning. Loads the existing canonical memory relevant to each claim's domain. This is the last moment before the valley.

```json
"pre_scan_package": {
  "claim_id": "string",
  "existing_canonical_matches": [
    {
      "canonical_id": "string",
      "existing_claim": "string",
      "relationship": "corroborates | conflicts | extends | novel"
    }
  ],
  "pre_scan_status": "ready_for_scan"
}
```

**Gate:** If `existing_canonical_matches` is empty for every claim in the artifact, this is not automatically good. Log it as `no_prior_evidence` — a human or domain agent reviews whether this is genuinely novel ground or a sign that ingestion is miscategorized.

---

### Stage 4: Contradiction Scan — THE VALLEY

**What it does:** This is the authored confrontation. The pipeline pits each new claim against the existing canonical memory. Trust altitude drops here — intentionally. The system is not trying to find reasons to accept; it is trying to find reasons to doubt.

**Contradiction types:**

| Type | Description | Resolution Required |
|---|---|---|
| **Direct conflict** | New claim directly contradicts canonical fact | Human or domain agent must resolve before promotion |
| **Temporal conflict** | New claim is true but outdated — canonical memory is newer | Audit trail updated; new claim archived as superseded |
| **Source conflict** | New claim comes from a source that previously produced incorrect claims | Source trust weight penalized; claim flagged for double-verification |
| **Confidence conflict** | New claim asserts higher confidence than the evidence supports | Confidence band reset to evidence-based level |
| **Novelty** | No existing canonical matches — genuinely new information | Reviewed for plausibility before promotion; not auto-promoted |

```json
"contradiction_scan_result": {
  "claim_id": "string",
  "contradictions_found": "boolean",
  "contradiction_type": "direct | temporal | source | confidence | none",
  "contradiction_detail": "string | null",
  "trust_altitude_after_scan": "integer — expected to drop if contradictions found",
  "resolution_status": "resolved | pending_human | pending_domain_agent | archived",
  "valley_completed": "boolean — true only if scan ran fully, even if no contradictions found"
}
```

**Hard rule:** `valley_completed = YES` is required before any claim advances to promotion. A claim that bypasses the contradiction scan is not canonical — it is a gap in the memory's integrity. Treat it as a security violation.

**Hard rule:** If `contradictions_found = false` for every claim in a large artifact, this must be flagged as `low_resistance_anomaly` for human review. A large, complex artifact with zero contradictions is improbable. Either the source is extremely high quality, or the contradiction scan failed silently.

---

### Stage 5: Context Package Build

**What it does:** For each claim that passed the contradiction scan, builds the full context package that will travel with it through every future retrieval. The context package is what makes Phronema useful — it doesn't just return an answer, it returns the answer with the reasoning structure visible.

```json
"context_package": {
  "claim_id": "string",
  "canonical_claim": "string — the promoted claim text",
  "track": "crystallized | uncertain_canonical",
  "trust_altitude": "integer 0–100",
  "confidence_band": {
    "lower": "float",
    "upper": "float",
    "basis": "string"
  },
  "source_chain": [
    {
      "source": "string",
      "citation": "string",
      "retrieval_timestamp": "datetime",
      "source_trust_weight": "float"
    }
  ],
  "contradiction_history": ["string — any resolved contradictions and how they were resolved"],
  "missing_info": {
    "gaps": ["string"],
    "impact_on_confidence": "string",
    "resolution_path": "string"
  },
  "proofpacket_id": "string",
  "promoted_at": "datetime",
  "promoted_by": "string — agent ID or human reviewer"
}
```

---

### Stage 6: Retrieval API

**What it does:** Answers queries against the canonical memory. Every retrieval returns the context package — not just the answer. The caller receives evidence + confidence band + declared gaps + contradiction history. This is what makes the system's answers trustworthy, not the answers themselves.

**Retrieval response shape:**

```json
"retrieval_response": {
  "query": "string",
  "canonical_answer": "string — the answer at the confidence band stated",
  "confidence_band": {"lower": "float", "upper": "float"},
  "evidence": [
    {
      "claim": "string",
      "source": "string",
      "trust_altitude": "integer",
      "contribution": "string — why this evidence supports the answer"
    }
  ],
  "missing_info": {
    "gaps": ["string"],
    "impact": "string — how gaps affect answer reliability"
  },
  "contradictions_in_evidence": ["string — any unresolved tensions in the evidence base"],
  "retrieval_timestamp": "datetime"
}
```

**Hard rule:** A retrieval that returns only `canonical_answer` without the context package is not a Phronema retrieval. It is a database lookup. The context package is not optional.

---

## Silent Writes — Hard Block

A silent write is any operation that modifies the canonical memory without:
- A signed ProofPacket
- A logged approval (human or domain agent)
- A traceable change entry in the audit log

Silent writes are a hard block at the build level. The system must be architected such that a silent write is structurally impossible — not just policy-prohibited. This means:
- Every write operation passes through the promotion gate
- The promotion gate requires a ProofPacket signature before committing
- The audit log is append-only — no record can be silently modified after write

---

## Build Sequence

### Layer 1: Ingestion Layer
Connectors + normalization + provenance tracking. Produces ingest records. No evaluation at this layer.

**Gate:** Zero data loss on 1000-record smoke test per source type. Every record has provenance. Unknown provenance = archived immediately.

### Layer 2: Extraction Layer
Claim separator + citation tagger + confidence contribution calculator. Produces extracted claims.

**Gate:** 100% of claims have source citations or are flagged `extracted_uncited`. No claim advances to scan without a citation.

### Layer 3: Trust Scoring + Contradiction Scan
Pre-scan package builder + contradiction detector + trust altitude engine. The valley lives here.

**Gate:** 100% of claims complete contradiction scan before promotion. `low_resistance_anomaly` flagged for human review. No bypass path exists.

### Layer 4: Promotion Gate
Dual-track classifier (crystallized vs. uncertain_canonical) + context package builder + ProofPacket signer + audit log writer.

**Gate:** Every promoted claim has a context package with confidence band, source chain, missing info, and ProofPacket. No naked promotions.

### Layer 5: Retrieval API
Query interface + context package delivery + confidence-banded response.

**Gate:** Every retrieval returns context package. API contracts enforced — no stripped-down "answer only" mode in production.

---

## Numeric Rubrics — Scoring the Soft Gates

Every judgment call in the pipeline becomes a 1–10 score with anchors. Two agents scoring the same run should land within one point of each other — that is what the anchors are for. Each rubric carries a hard threshold; below it, the gate BLOCKS. Scores are recorded in the audit log next to the gate they feed.

### R1 · Provenance Integrity — per artifact, gates Stage 1
| Score | Anchor |
|---|---|
| 2 | Pasted text. No origin system, no author, no date. "Found this somewhere." |
| 5 | Origin system and fetch path named; author or creation date missing or unverified. |
| 8 | Full chain: origin system, reproducible fetch method, author, creation date, classification. A second agent could re-fetch the artifact and get the same bytes. |

**BLOCK below 4** → archive with `reason: provenance_unverifiable`.

### R2 · Citation Precision — per claim, gates Stage 2
| Score | Anchor |
|---|---|
| 2 | Citation names the whole document ("the export", "the article"). |
| 5 | Section-level reference, paraphrased — locatable with effort, not verifiable by string match. |
| 8 | Verbatim quote plus location; grepping the quote against the source hits exactly. |

**Below 5 = treated as `extracted_uncited`** → cannot advance to the valley as a factual claim.

### R3 · Valley Resistance — per run, gates Stage 4
| Score | Anchor |
|---|---|
| 2 | Scan "ran": zero canonical matches loaded, zero contradictions, no anomaly flag. An empty room declared safe. |
| 5 | Canonical matches loaded and relationship-tagged; no contradictions found, but `low_resistance_anomaly` review completed and logged. |
| 8 | Contradictions surfaced, typed (direct/temporal/source/confidence), each with an assigned resolution path. |

**BLOCK below 5** → `valley_completed = false`; rerun the scan with the memory actually loaded.

### R4 · Confidence Band Honesty — per promoted claim, gates Stage 5
| Score | Anchor |
|---|---|
| 2 | Default band (0.7–0.9) stamped on every claim; `basis` empty or boilerplate. |
| 5 | Bands vary by claim; basis names the evidence count. |
| 8 | Band derived from named evidence — source count, independence, recency — and basis states what new evidence would tighten it. |

**BLOCK below 5** → promotion held until the basis is rewritten from the actual evidence.

### R5 · Novelty Plausibility — per novelty-type claim, gates promotion
| Score | Anchor |
|---|---|
| 2 | Auto-promoted because "no conflicts found." Absence of resistance read as proof. |
| 5 | A reviewer glanced and said "seems fine" — logged, but no reasoning recorded. |
| 8 | Plausibility argued against domain knowledge in writing: why this could be true, what would falsify it, why nothing in memory touches it. |

**Below 5 → HOLD.** A novel claim is never promoted on silence alone.

---

## Gate JSON (Checkable)

Every gate is a true/false check a fresh agent can evaluate without interpretation: a specific observable, a specific expected value. If you cannot run the check, the gate is FAIL — not "probably fine."

```json
{
  "provenance_required": "PASS iff a query over ingest records for (source IS NULL OR classification IS NULL) returns 0 rows",
  "all_claims_cited": "PASS iff every claim with a factual type has a source_citation whose quoted text string-matches the source artifact (R2 >= 5); non-matching claims appear in the extracted_uncited list",
  "contradiction_scan_complete": "PASS iff every promoted claim_id has a contradiction_scan_result row with valley_completed=true, timestamped BEFORE its promotion entry",
  "low_resistance_anomaly_reviewed": "PASS iff every artifact with contradictions_found=false on all claims has a reviewer entry (human or domain-agent ID + verdict) in the audit log",
  "confidence_band_present": "PASS iff every promoted claim has confidence_band.lower, .upper, and a non-empty .basis that names its evidence (R4 >= 5)",
  "missing_info_declared": "PASS iff every retrieval response contains a missing_info block with >= 1 named gap, or the literal entry 'no known gaps — basis: <reason>'",
  "silent_writes_impossible": "PASS iff the planted-failure test exists and is red-proven: a direct write bypassing the promotion gate fails with an error in the test suite",
  "audit_log_append_only": "PASS iff an attempted UPDATE/DELETE on an audit row fails in the planted-failure test — log storage rejects mutation",
  "proofpacket_signed": "PASS iff every promoted claim's proofpacket_id resolves to a sealed packet whose timestamp falls AFTER valley_completed and BEFORE promoted_at",
  "retrieval_returns_context_package": "PASS iff the API has no response shape that omits evidence, confidence_band, or missing_info — verified by schema, not by sampling"
}
```

---

## Worked Example — One Recall Export, End to End

One Recall export, six claims, two contradictions, every verdict type exercised. Pattern-match your own runs against this. (The `/phronema-ingest` command's worked example runs this same artifact through the lightweight templates.)

### The artifact

Mike saved a doctrine note into Recall the night the IdeaWake/falter session ended. Four days later it gets ingested.

**Stage 1 — ingest record (R1 Provenance Integrity: 8 — PASS):**

```json
{
  "artifact_id": "phr-2026-06-09-0042",
  "source": "getrecall.ai API, card rcl_8f3a21 'Website Rebuild Doctrine — falter session lessons', fetched by ID via key at ~/.rig/recall.env, saved to inbox/recall-2026-06-08-rebuild-doctrine.md",
  "source_type": "export",
  "retrieval_timestamp": "2026-06-09T14:12:00Z",
  "classification": "internal",
  "ingest_agent_id": "phronema-ingest@claude"
}
```

Author: Mike Rodgers, self-note, created 2026-06-05 per card metadata. First-hand but written same-day post-failure — facts and frustration interleaved. Initial trust: 15.

**Stage 2 — six claims extracted.** Full JSON for the one that matters most:

```json
{
  "claim_id": "C3",
  "claim_text": "When quality stalls after three iterations, a from-scratch rebuild on a fresh framework is faster than continuing to polish.",
  "claim_type": "qualitative",
  "source_citation": "§3, verbatim: 'burn it down — a from-scratch rebuild on a fresh framework is faster than polishing a corpse'",
  "confidence_contribution_initial": 0.35
}
```

| ID | Claim (compressed) | Type | R2 cite score |
|---|---|---|---|
| C1 | A reference instruction ("make it like X") is a hypothesis to test against the buyer, never a settled order | qualitative | 8 |
| C2 | The falter rebuild consumed ~80% of the session's back half while higher-ranked deliverables sat finished | quantitative/temporal | 8 |
| C3 | Quality stalls after 3 iterations → rebuild from scratch on a fresh framework | qualitative | 8 |
| C4 | WebGL heroes will be standard for agency sites by 2027 | temporal (prediction) | 8 |
| C5 | Proof-first heroes lift conversion 23% | quantitative | 2 — no quote, no source anywhere in the export |
| C6 | The approved RIG hero direction is the noir+gold studio aesthetic | qualitative/temporal | 8 |

C5 scores R2 = 2 → `extracted_uncited`. It never reaches the valley.

**Stage 3 — pre-scan matches:**

| Claim | Canonical match | Relationship |
|---|---|---|
| C1 | `mem-nsd-L2` — north-star doctrine L2, locked 2026-06-05 | corroborates |
| C2 | `mem-nsd-case0` — Case Zero record | corroborates |
| C3 | `mem-rig-site-lock` — HARD LOCK 2026-06-06: never rebuild from scratch, only enhance a copy of build/index-webgl.html | conflicts |
| C4 | — | novel |
| C6 | `mem-site-red-v1` — approved 2026-06-07: original + red hero tint, git tag site-red-v1 | conflicts |

**Stage 4 — the valley (R3 Valley Resistance: 8 — PASS).** Two contradictions surfaced and typed:

```json
{
  "claim_id": "C3",
  "contradictions_found": true,
  "contradiction_type": "direct",
  "contradiction_detail": "Asserts rebuild-from-scratch as doctrine; canonical memory holds a HARD LOCK (2026-06-06, human-confirmed, git tag site-red-v1) that the RIG site is NEVER rebuilt from scratch, only enhanced from a copy.",
  "trust_altitude_after_scan": 25,
  "resolution_status": "pending_human",
  "valley_completed": true
}
```

C6 is a temporal conflict — accurate on 2026-06-05, superseded by the 06-07 red-tint lock. No `low_resistance_anomaly` fires: resistance was found, the valley did its job.

**Human resolution on C3:** the lock stands. It is newer than the note and was an explicit, logged decision; the note was written hot, hours after a failure. C3 is REJECTED for the RIG-site domain and archived with the conflict on record. Its general form ("rebuilds sometimes beat polishing") is re-filed as a held hypothesis in the web-process domain, decoupled from the locked site.

**Stage 5 — context package** for C1, the crystallized promote (R4 Band Honesty: 8):

```json
{
  "claim_id": "C1",
  "canonical_claim": "A reference instruction ('make it like X') is a hypothesis to test against the buyer, never a settled order.",
  "track": "crystallized",
  "trust_altitude": 82,
  "confidence_band": {
    "lower": 0.85,
    "upper": 0.95,
    "basis": "3 separately authored sources locked on different dates (north-star doctrine L2, IdeaWake session handoff, Case Zero record); would tighten with one non-RIG external source"
  },
  "source_chain": [
    {
      "source": "rcl_8f3a21",
      "citation": "§2: 'a reference is a hypothesis — test it against the buyer before a single build hour goes in'",
      "retrieval_timestamp": "2026-06-09T14:12:00Z",
      "source_trust_weight": 0.8
    }
  ],
  "contradiction_history": [],
  "missing_info": {
    "gaps": ["no external (non-RIG) corroboration"],
    "impact_on_confidence": "caps the upper bound at 0.95",
    "resolution_path": "ingest one independent industry source on reference-driven builds"
  },
  "proofpacket_id": "pp-2026-06-09-0042-C1",
  "promoted_at": "2026-06-09T14:41:00Z",
  "promoted_by": "phronema-ingest@claude + human approval (C3 resolution session)"
}
```

C2 promotes on the **uncertainty track**: both its sources (the Recall note and Case Zero) trace to the same session and author — corroborated but not independent. Track `uncertain_canonical`, altitude 74, band 0.60–0.80, basis stating exactly that.

**Final verdicts:**

| Claim | Verdict | Why |
|---|---|---|
| C1 | PROMOTE — crystallized (82) | cited, 3 separately authored corroborations, no conflicts |
| C2 | PROMOTE — uncertain_canonical (74) | cited, corroborated but not independently |
| C3 | REJECT (archived) | direct conflict with a newer, human-confirmed lock; general form re-filed as held hypothesis |
| C4 | HOLD | prediction, zero corroboration; revisit 2027-01 or on 2 independent industry sources |
| C5 | REJECT | uncited quantitative claim — the directional version (proof-first converts better) is already canonical with its own evidence; the number 23% has no source |
| C6 | REJECT (archived, superseded) | temporal conflict; the 06-07 red-tint lock is newer |

**Stage 6 — what retrieval now looks like.** Query: *"Should we rebuild the RIG site from scratch?"* Response: canonical answer **no** (band 0.90–0.98, basis: explicit human lock), evidence: `mem-rig-site-lock`, plus the archived C3 in `contradictions_in_evidence` — showing the rebuild doctrine was confronted and rejected, not never-heard. Missing info: "no measured rebuild-vs-enhance outcome data; the verdict rests on a locked decision, not on experiment." That last sentence is the whole point of the system.

---

## How This Gets Faked

Five ways this pipeline gets performed instead of run. Each has an observable tell — check the tell, not the vibe.

### 1. The cosmetic valley
The altitude number dutifully drops 40→30 in the JSON, but the pre-scan loaded nothing — the scan ran against an empty room and called it clean.
**Tell:** `existing_canonical_matches` is empty for every claim AND there is no `no_prior_evidence` review entry. A real empty-memory run logs the anomaly; a faked one just proceeds.

### 2. Citation theater
`source_citation: "the document"`. Locatable by nobody, verifiable by nothing.
**Tell:** grep the citation's quoted text against the source artifact. No match = no citation, whatever the field says (R2 ≤ 2).

### 3. Self-corroboration crystallization
"Corroborated by 3+ sources" where all three trace to the same author, session, or pipeline output. The system citing itself into confidence.
**Tell:** `source_chain` entries share an author or retrieval root. If removing one origin removes all three "sources," it was one source. Outputs of this system never count as independent corroboration.

### 4. Default confidence bands
Every promoted claim wears 0.7–0.9 with basis "multiple sources." Uncertainty as wallpaper.
**Tell:** identical bands across claims with visibly different evidence strength; duplicated `basis` strings (R4 ≤ 2).

### 5. The backfilled ProofPacket
The packet is signed before the scan finished — promotion was decided first, the gate paperwork generated after.
**Tell:** ProofPacket timestamp earlier than `valley_completed` in the audit log. The append-only log makes this tell permanent.

---

## Record After Every Run

Six fields, logged every ingestion — this is how the pipeline learns where it is weak.

| Field | What |
|---|---|
| `artifact_id` | the run's artifact |
| `claims_extracted` | count |
| `contradictions_found` | count + types (e.g. `2: direct, temporal`) |
| `verdicts` | counts as P/H/L/R (promote/hold/log/reject) |
| `valley_resistance_score` | R3 score for the run |
| `oldest_open_hold` | age in days of the oldest unresolved HOLD |

**Where:** append one line per run to `docs/authored-experience/telemetry/phronema-runs.md`. If a contradiction touched a LOCKED decision, add a one-line note to that lock's project-memory file so the next session knows the lock was challenged and survived. Review monthly: a run history with valley resistance permanently at 5 and zero rejects means the pipeline has gone soft.

---

## Edge Rules — When Not to Run Phronema

**Do not run the full pipeline on:**
- Facts derivable from the repo or git history — read the code; the pipeline adds ceremony, not trust.
- Ephemeral task state, session scratch, anything that will not be retrieved in 30 days.
- Content from a source that is already fully canonical — the source's standing transfers; cite it, do not re-ingest it.

**The degenerate case:** ingesting the system's own prior outputs. Every promoted claim re-ingested becomes "corroboration" for itself; three laps of that loop manufactures a crystallized fact from one original source. Hard rule: Phronema outputs are never counted as independent sources, ever.

**Minimum viable version** — for low-stakes ingestions (≤5 claims, nothing touching a locked decision), run this instead of skipping the discipline entirely:

1. Name source + date + author, one line.
2. Pull only the claims you need — exact quote each.
3. One memory search per claim; paste the hit count.
4. Verdict each claim: PROMOTE with confidence %, or HOLD.
5. One line: what is still unknown.

If step 3 surfaces a conflict with anything locked, stop — you are no longer low-stakes. Run the full pipeline.

---

## DoneContract

The build is done when ALL of the following are checkably true — each item names its observable:

- [ ] **Provenance:** a query for ingest records with null `source` or `classification` returns 0 rows; the unknown-origin test artifact lands in the archive with `reason: provenance_unverifiable`
- [ ] **Citations:** every fact-typed claim's citation quote string-matches its source (R2 ≥ 5); the planted uncited claim sits in the `extracted_uncited` list, not the valley
- [ ] **No bypass:** every promoted claim has a `contradiction_scan_result` with `valley_completed = true` timestamped before its promotion entry; the planted bypass attempt fails with an error
- [ ] **Real valley:** on the acceptance corpus, ≥1 claim shows `trust_altitude_after_scan` < 40, OR every zero-contradiction artifact has a logged anomaly review entry
- [ ] **Anomaly review:** every artifact with zero contradictions across all claims has a reviewer ID + verdict in the audit log
- [ ] **Context packages:** every promoted claim has band + source chain + missing_info + contradiction history — verified by schema, no nullable shortcuts
- [ ] **Dual track:** every promoted claim carries `track ∈ {crystallized, uncertain_canonical}`; the crystallized share is reported per run (70/30 is a posture, not a quota — BLOCK only on a missing track tag)
- [ ] **Silent writes:** the planted direct-write-bypassing-the-gate test exists and fails red
- [ ] **Append-only:** the planted UPDATE/DELETE on an audit row fails red
- [ ] **Retrieval contract:** the API schema has no response shape that omits evidence, band, or missing_info
- [ ] **ProofPackets:** every promoted claim's packet timestamp falls after `valley_completed` and before `promoted_at`
- [ ] **Human gate:** every claim with `contradiction_type = direct` and `resolution_status = resolved` has a human/agent approval entry in the audit log

A memory that appears confident but hides uncertainty is more dangerous than no memory at all. The build is not done until the trust it presents is the trust it earned.

---

## Invocation

```bash
# Invoke via /phronema-build
# Required: --layer ingestion|extraction|trust-scoring|promotion|retrieval|all
# Optional: --source-type document|transcript|export|scrape|manual
# Optional: --run-contradiction-scan (must be true for Layer 3)
# Optional: --dry-run (runs pipeline without writing to canonical memory)
#
# Example:
# /phronema-build --layer all --source-type document --run-contradiction-scan
#
# Silent writes are blocked at the architecture level — no flag disables this.
# ProofPacket sealer runs at promotion gate automatically.
# Human approval required to resolve any direct_conflict contradiction type.
```
