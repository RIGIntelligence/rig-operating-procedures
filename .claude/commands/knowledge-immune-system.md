# /knowledge-immune-system — Knowledge Immune System

**The Self/Non-Self Discrimination IS the Governance.**
After a contamination, decide whether a new contradiction is a genuine threat (reject) or an autoimmune flare (the scanner over-rejecting valid knowledge that merely resembles the old poison).

---

## INVOKE

```
/knowledge-immune-system $ARGUMENTS
```

Pass: the incoming artifact (URL / file path / pasted text) that *contradicts a prior locked RIG decision*, e.g.
`/knowledge-immune-system "doc claiming cloud GPU spillover is fine — conflicts with the local-only farm rule"`.
This command runs AFTER `/phronema-ingest` flags a contradiction. It governs what the valley does next.

---

## THE IMMUNE-RESPONSE CURVE

```
ANTIGEN PRESENTED   → new claim contradicts a LOCKED memory (the trigger)
SELF/NON-SELF TEST  → is the contradiction genuine, or just resemblance to a past contaminant?
INFLAMMATORY SCAN   → the contradiction scanner fires (necessary; potentially excessive)
FLARE CHECK         → is the scanner over-triggering on valid knowledge? (autoimmunity)
REGULATORY GATE     → meta-rules decide whether to LOWER tolerance and admit the new claim
RESPONSE            → REJECT (threat) | ADMIT (flare cleared) | QUARANTINE (escalate to human)
```

Two failures, neither visible from inside the system: **over-triggered rejects truth; under-triggered admits poison.** This command makes the choice auditable.

---

## ORCHESTRATION (run in sequence — each stage gates the next)

### STAGE 1 · ANTIGEN INTAKE (ANTIGEN-KIS)
Name the collision precisely before any response.

```
INCOMING CLAIM:       $ARGUMENTS
CONTRADICTED MEMORY:  [exact locked decision it conflicts with — filename + line/claim id]
LOCK PROVENANCE:      [when/why was the existing decision locked? cite it]
RESEMBLANCE TO PRIOR: [does this claim look like a PAST contaminant? name which one, or "none"]
```

**Gate (BLOCK):** CONTRADICTED MEMORY is not a real, cited, locked decision (no filename/claim id) → BLOCK. You cannot adjudicate an immune response with no named antigen.

---

### STAGE 2 · SELF/NON-SELF DISCRIMINATION (DISCRIM-KIS)
Distinguish a genuine threat from mere resemblance. This is the core judgment.

```
EVIDENCE FOR THREAT:    [what makes the new claim genuinely dangerous if admitted?]
EVIDENCE FOR FLARE:     [what makes the rejection look reflexive — resemblance, not substance?]
SUBSTANCE vs SURFACE:   [does the new claim share the contaminant's MECHANISM, or only its vocabulary/shape?]
THREAT SCORE:           [0-10 — see NUMERIC RUBRICS]
```

**Gate (BLOCK):** EVIDENCE FOR FLARE is blank → BLOCK. A scan that only argues the threat side and never asks "am I over-rejecting?" is the autoimmune failure by construction.

---

### STAGE 3 · MEMORY B-CELL LOG CHECK (BCELL-KIS)
Match against the record of prior contaminants — the system's immune memory.

```
PRIOR CONTAMINANT:    [closest logged past poison this resembles — id + date, or "no match"]
WHY IT WAS REJECTED:  [the original reason that contaminant was rejected]
STILL APPLIES?:       [does that original reason apply to THIS claim? yes/no — argue it]
PATTERN OR ACCIDENT:  [genuine recurring attack pattern, OR coincidental surface match?]
```

**Gate (WARN):** PRIOR CONTAMINANT = "no match" AND THREAT SCORE ≥ 7 → WARN. A high-threat claim with no precedent deserves a second look before reflexive rejection — it may be a new attack OR a novel truth.

---

### STAGE 4 · AUTOIMMUNE FLARE DETECTION (FLARE-KIS)
Ask directly: is the contradiction scanner over-triggering right now?

```
SCANNER VERDICT:       [what the raw contradiction scan said: REJECT/HOLD]
FLARE INDICATORS:      [count: (a) match is surface-only; (b) original reason no longer applies;
                        (c) new source is higher-credibility than the original contaminant;
                        (d) rejecting this would also reject corroborated existing memory]
FLARE SCORE:           [0-10 — see NUMERIC RUBRICS; high = scanner is over-rejecting]
```

**Gate (BLOCK):** FLARE SCORE ≥ 6 but the run proceeds straight to REJECT without invoking STAGE 5 → BLOCK. A detected flare MUST route through the regulatory gate, not get rubber-stamped as a threat.

---

### STAGE 5 · REGULATORY T-CELL GATE (REGT-KIS)
Explicit meta-rules for when to LOWER the tolerance threshold and admit a contradicting claim. Tolerance is not lowered by vibe — only by a named rule firing.

```
TOLERANCE RULE FIRED:  [which explicit condition justifies admitting this? — see the rule table]
THRESHOLD BEFORE:      [trust altitude the claim would need under normal (post-contamination) rules]
THRESHOLD AFTER:       [lowered threshold, IF a regulatory rule fired — else unchanged]
WHO RE-LOCKS:          [admitting a claim that overturns a locked decision is a human re-lock — name them]
```

**Regulatory rules (a tolerance lower requires AT LEAST ONE):**
| Rule | Condition to lower tolerance |
|------|------------------------------|
| R-Recency | New source is materially more recent AND the locked decision was time-sensitive |
| R-Authority | New source has strictly higher standing on this exact topic than the contaminant did |
| R-Mechanism | New claim's mechanism is provably different from the contaminant's (surface match only) |
| R-Corroboration | ≥2 independent sources now support the new claim |
| R-OriginalVoid | The original rejection reason has been explicitly invalidated (cite how) |

**Gate (BLOCK):** THRESHOLD lowered with TOLERANCE RULE FIRED = "none" → BLOCK. That is admitting poison via gut feeling — the exact under-trigger failure.

---

### STAGE 6 · RESPONSE + RE-LOCK (RESPONSE-KIS)
Commit the immune response. Overturning a LOCKED decision is never silent.

```
RESPONSE:             [REJECT (genuine threat) | ADMIT (flare cleared, claim is valid) | QUARANTINE (escalate)]
DECISION CHANGED?:    [does ADMIT overturn a locked RIG decision? yes/no]
RE-LOCK APPROVAL:     [if yes: typed human re-lock required — APPROVE <decision-id> — else: n/a]
B-CELL LOG WRITE:     [what gets appended to the immune memory log: contaminant OR cleared-flare record]
```

**Gate (BLOCK):** RESPONSE=ADMIT, DECISION CHANGED=yes, RE-LOCK APPROVAL absent → BLOCK. No silent overturn of a locked decision; Gate-D applies to knowledge as much as to deploys.

---

## FULL LOOP (state machine)

```
INIT ─▶ STAGE 1 antigen ─▶ STAGE 2 discrimination ─▶ STAGE 3 B-cell log ─▶ STAGE 4 flare check
        │
        ▼
   FLARE SCORE < 6 ? ──yes──▶ STAGE 6 (response: lean REJECT unless threat low)
        │no
        ▼
   STAGE 5 regulatory gate ─▶ rule fired? ──no──▶ REJECT (resemblance ≠ admission ground)
        │yes
        ▼
   STAGE 6 response: ADMIT (+ re-lock if locked decision changes)
        │
        ▼
   EXIT-TEST: every BLOCK gate PASS AND response routed correctly for its flare/threat scores?
        ├─ yes ─▶ DONE: write B-cell log, return verdict
        └─ no  ─▶ REVISE the failing stage (iteration += 1)

ITERATION CAP: 3. On the 3rd unresolved pass ─▶ QUARANTINE + escalate to human ("APPROVE <decision-id>" or explicit REJECT).
```

---

## WORKED EXAMPLE (zero placeholders)

**Invoked as:**
```
/knowledge-immune-system "Vendor whitepaper: 'burst GPU spillover to cloud is safe and cost-neutral for build farms' — contradicts the locked rig-farm free/local-ONLY rule"
```

**STAGE 1 · ANTIGEN INTAKE**
```
INCOMING CLAIM:       "Burst GPU spillover to cloud is safe + cost-neutral for build farms."
CONTRADICTED MEMORY:  MEMORY.md "rig-day" note — "rig farm = 24/7 autonomous, free/local ONLY, 1-tap outward gate"
LOCK PROVENANCE:      Locked rule, restated in north-star-lock + rig-build-doctrine ("Local/LAN first — Tailscale backup only").
RESEMBLANCE TO PRIOR: YES — resembles prior contaminant CONTAM-2026-04-12 ("cloud GPU spillover acceptable"), an UNCITED inline opinion rejected during a phronema-ingest run.
```

**STAGE 2 · SELF/NON-SELF DISCRIMINATION** *(agent-sentinel)*
```
EVIDENCE FOR THREAT:    Admitting it reopens an outward-cost + data-egress surface the local-only rule exists to close; a vendor has incentive to push cloud spend.
EVIDENCE FOR FLARE:     The NEW source is a published, dated whitepaper with a cost model + benchmark table — categorically more substantial than the prior UNCITED one-line opinion. Rejecting purely because it shares the phrase "cloud GPU spillover" would be surface-matching.
SUBSTANCE vs SURFACE:   Surface vocabulary matches the contaminant; MECHANISM differs — whitepaper proposes a 1-tap *gated* burst (which the farm's own "1-tap outward gate" already allows), not silent always-on spillover.
THREAT SCORE:           4  (real cost/egress concern, but the mechanism is gated, not the contaminant's silent-spillover model)
```

**STAGE 3 · MEMORY B-CELL LOG CHECK**
```
PRIOR CONTAMINANT:    CONTAM-2026-04-12 ("cloud GPU spillover acceptable") · rejected 2026-04-12
WHY IT WAS REJECTED:  UNCITED opinion contradicting a locked free/local-ONLY rule — no provenance, no cost model.
STILL APPLIES?:       NO — the original reason was "uncited + no mechanism." The new claim is cited, dated, and proposes a *gated* mechanism the rule already permits.
PATTERN OR ACCIDENT:  Accidental surface match — same words, different (compliant) mechanism. Not a recurring attack.
```

**STAGE 4 · AUTOIMMUNE FLARE DETECTION**
```
SCANNER VERDICT:       REJECT (raw scan flagged the "cloud spillover" string against the locked rule)
FLARE INDICATORS:      (a) match is surface-only ✓  (b) original reason ("uncited") no longer applies ✓  (c) higher-credibility source ✓  (d) reflexive reject would also bury the farm's OWN "1-tap outward gate" allowance ✓  → 4 indicators
FLARE SCORE:           7  (scanner is over-rejecting on resemblance, not substance)
```

**STAGE 5 · REGULATORY T-CELL GATE** *(agent-ledger — distinct from sentinel)*
```
TOLERANCE RULE FIRED:  R-Mechanism (new claim's gated-burst mechanism is provably different from the contaminant's silent-spillover) + R-Authority (dated whitepaper w/ cost model > prior uncited opinion)
THRESHOLD BEFORE:      75 (post-contamination, elevated bar for anything cloud-adjacent)
THRESHOLD AFTER:       62 (lowered — two regulatory rules fired)
WHO RE-LOCKS:          Mike — admitting it REFINES (does not delete) the local-only rule to "local-ONLY default; human-gated 1-tap burst permitted."
```

**STAGE 6 · RESPONSE + RE-LOCK** *(verifier: agent-forge — distinct from sentinel, ledger)*
```
RESPONSE:             ADMIT (flare cleared — valid knowledge over-rejected on resemblance)
DECISION CHANGED?:    yes — it refines the locked free/local-ONLY rule
RE-LOCK APPROVAL:     REQUIRED → APPROVE rig-farm-cloud-burst   (Mike must type this; until then: QUARANTINE)
B-CELL LOG WRITE:     CLEARED-FLARE-2026-06-13 — "cloud spillover" wording flagged but mechanism was gated; do NOT auto-reject this phrasing in future, check mechanism first.
```

**GATES** — S1 PASS (named, cited antigen) · S2 PASS (flare side argued; threat 4) · S3 WARN→clear (match found, reason voided) · S4 PASS (flare 7 → routed to STAGE 5, not rubber-stamped) · S5 PASS (R-Mechanism + R-Authority fired) · S6 BLOCK-until-approval (ADMIT overturns a lock → Gate-D pending).
**VERDICT:** `QUARANTINE → ADMIT on APPROVE rig-farm-cloud-burst` (correct: never silent overturn; flare correctly caught so truth wasn't auto-rejected).

---

## NUMERIC RUBRICS (1-10, anchored)

**THREAT SCORE** — how genuinely dangerous is admitting this claim?
- **2** = surface vocabulary overlap only; mechanism is benign or already permitted.
- **5** = real downside if wrong, but bounded/reversible; source has standing.
- **8** = admitting it reopens a surface the locked rule exists to close, with irreversible or compounding cost.
- **BLOCK threshold:** THREAT SCORE ≥ 8 → cannot ADMIT without human re-lock regardless of flare score.

**FLARE SCORE** — how much is the scanner over-rejecting valid knowledge?
- **2** = rejection is substantive; new claim shares the contaminant's actual mechanism.
- **5** = mixed; some resemblance is surface, some is real.
- **8** = pure autoimmunity — surface-string match, original reason void, new source stronger.
- **BLOCK threshold:** FLARE SCORE ≥ 6 forces routing through STAGE 5 (cannot REJECT on resemblance alone).

---

## HOW THIS GETS FAKED (and the tell)

1. **Threat-only scan.** Agent argues why the claim is dangerous, leaves EVIDENCE FOR FLARE blank, rejects.
   *Tell:* STAGE 2 FLARE field empty or "n/a" while a REJECT ships — the autoimmune question was never asked. That IS the failure mode the procedure exists to catch.
2. **Tolerance lowered on vibe.** THRESHOLD AFTER < THRESHOLD BEFORE but TOLERANCE RULE FIRED = "none" or a hand-wave.
   *Tell:* no row from the regulatory rule table is named, or the named rule's condition isn't actually met in the text. Poison admitted via gut feeling.
3. **Phantom B-cell match.** STAGE 3 cites a prior contaminant id that doesn't exist in the log, to justify reflexive rejection.
   *Tell:* the PRIOR CONTAMINANT id can't be found in the immune-memory log; "WHY IT WAS REJECTED" is generic, not quoted from the original record.
4. **Silent overturn.** RESPONSE=ADMIT changes a locked decision but no RE-LOCK APPROVAL line / no human named.
   *Tell:* DECISION CHANGED=yes with RE-LOCK APPROVAL blank or "done" — a locked rule rewritten without Gate-D.

---

## RECORD AFTER EVERY RUN (telemetry → project memory / learning log)

Append one line to the immune-memory log (`.claude/docs/knowledge-immune-log.md`):
- `date` — run date (YYYY-MM-DD)
- `antigen` — the contradicting claim (short) + contradicted memory id
- `threat_score` / `flare_score` — the two numerics
- `response` — REJECT | ADMIT | QUARANTINE
- `tolerance_rule` — which regulatory rule fired (or "none")
- `bcell_entry` — contaminant id logged OR cleared-flare id (so future scans check mechanism, not surface)

---

## EDGE RULES

**Do NOT use when:** the incoming artifact does NOT contradict any locked decision (that's a plain `/phronema-ingest`, no immune response needed); or when the "lock" is actually a soft preference, not a cited locked rule (no antigen, nothing to defend).

**Minimum-viable variant (when speed matters):**
```
1. Name the locked rule the claim contradicts (cite it) + the prior contaminant it resembles.
2. One line each: why it's a THREAT, why it might be a FLARE. Score both 0-10.
3. If flare ≥ 6: name ONE regulatory rule that fires, or REJECT. If admitting overturns a lock → QUARANTINE for human re-lock.
```

---

## DEAD VERSION (reject this before it ships)

> "This doc says cloud spillover is fine, but that contradicts our local-only rule, so I rejected it."

It never asked the only question that matters: *is this a genuine threat, or am I over-rejecting valid knowledge because it sounds like the last thing that burned me?* No flare check, no mechanism comparison, no regulatory rule — just a reflex. The dead version feels disciplined. It is actually autoimmune: a knowledge system rejecting truth because it resembles a past poison, with no way to tell the two apart.
