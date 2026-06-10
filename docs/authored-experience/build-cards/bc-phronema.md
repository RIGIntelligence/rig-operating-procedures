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

## Gate JSON

```json
{
  "provenance_required": "boolean — BLOCK if any record has unknown provenance",
  "all_claims_cited": "boolean — BLOCK if any claim advances without citation",
  "contradiction_scan_complete": "boolean — BLOCK if any claim bypasses valley",
  "low_resistance_anomaly_reviewed": "boolean — BLOCK if anomaly not reviewed",
  "confidence_band_present": "boolean — BLOCK if any promoted claim lacks band",
  "missing_info_declared": "boolean — BLOCK if any retrieval omits missing_info",
  "silent_writes_impossible": "boolean — architectural check, not policy",
  "audit_log_append_only": "boolean",
  "proofpacket_signed": "boolean — per promoted signal",
  "retrieval_returns_context_package": "boolean — BLOCK if retrieval strips context"
}
```

---

## DoneContract

The build is done when ALL of the following are true:

- [ ] Every artifact carries provenance — unknown origin = immediate archive
- [ ] Every claim carries a source citation — uncited claims are flagged, not promoted
- [ ] Contradiction scan runs on 100% of claims — no bypass path exists
- [ ] Trust altitude drops during the scan phase — the valley is real, not cosmetic
- [ ] `low_resistance_anomaly` triggers human review for implausibly clean artifacts
- [ ] Every promoted claim has a full context package (confidence band + source chain + missing info + contradiction history)
- [ ] Dual-track architecture active: 70% crystallized, 30% uncertainty-preserved
- [ ] Silent writes are architecturally impossible — not just policy-prohibited
- [ ] Audit log is append-only
- [ ] Retrieval API delivers context package with every answer — no naked answer mode
- [ ] ProofPacket signed per promoted signal
- [ ] Human approval gate active for any claim that resolves a direct contradiction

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
