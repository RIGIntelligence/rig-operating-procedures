# /sealed-verdict-gate — Sealed-Verdict Gate

**The approval is a sealed commit, made blind, that the reveal cannot bend.**
Before the agent shows its finished work, the approver hashes 3–5 concrete pass/fail conditions to disk; at reveal, `rig-ops approve` opens the seal and mechanically diffs the artifact against each condition — approval is checked against the seal, never re-decided after seeing polished work. This kills approval-drift: the human rationalizing a yes because the work looks beautiful.

---

## INVOKE

```
/sealed-verdict-gate $ARGUMENTS
```

Pass: `--mission "the Gate-D action being approved"` (deploy / push / send / payment / destructive) and `--approver "who holds the verdict"`.
Optional: `--seal-path .gate/sealed-verdict-<id>.sha256` (where the seal lands) and `--conditions 4` (count of pass/fail conditions, 3–5).
$ARGUMENTS names the irreversible action and the artifact under judgment. The order is non-negotiable: the seal is written BEFORE the agent reveals the artifact or its plea. If you have already seen the finished work, you cannot seal an honest verdict for it — start a fresh seal on the next iteration.

---

## THE LOCK → REVEAL RITUAL

Plain Gate-D decides at reveal-time: the human sees the finished work, then says yes or no. That exposure is the bug. A polished artifact recruits the approver's pride — "we worked hard, it looks great, ship it" — and the acceptance bar silently slides to wherever the work happens to land. Zero-knowledge commit-then-reveal has the opposite discipline: you LOCK the content of a future judgment before the consequential information is visible, then REVEAL to prove the locked judgment was not altered. The blend gives Gate-D a pre-committed human verdict. The approver writes the exact conditions that constitute a NO — hashed and sealed to disk — while still blind to the result. The agent works without ever seeing the seal. At reveal, the seal opens and each condition is mechanically checked PASS/FAIL against the artifact; the approver does not get to re-litigate, only to read the verdict they already committed. A genuine change of mind is allowed — but it costs a NEW seal with a logged reason, so the override is visible and dated, not a quiet slide. The ProofPacket binds artifact-hash + sealed-verdict-hash so the verdict that governed the ship is non-repudiable.

---

## ORCHESTRATION (run in sequence — each stage gates the next)

### STAGE 1 · SEAL THE VERDICT (SEAL-SVG) — blind, before reveal
The approver writes 3–5 concrete pass/fail conditions while the finished artifact is NOT yet visible. Each condition must be mechanically checkable by a fresh agent — a number, a named file/route, a present/absent string — never a feeling.

```
SIGNATURE Q:   What would I have to SEE for this to be a NO — and am I willing to seal that before the best version?
CONDITION 1:   [pass/fail, mechanically checkable — e.g. "0 secrets in the diff (grep returns empty)"]
CONDITION 2:   [pass/fail — e.g. "build green: `npm run build` exits 0"]
CONDITION 3:   [pass/fail — e.g. "target host == staging.<x>, NOT prod"]
CONDITION N:   [3–5 total]
SEAL HASH:     sha256(conditions) → .gate/sealed-verdict-<id>.sha256   [written NOW, blind]
```

**Gate (BLOCK):** any condition phrased as a judgment ("looks production-ready", "feels solid", "good enough") instead of a checkable predicate. Also BLOCK if the seal was written AFTER the artifact was revealed — that is a retrofit, not a commitment. The whole mechanism is dead if the verdict can see the work.

---

### STAGE 2 · AGENT WORKS BLIND (BLIND-SVG)
The agent builds the artifact with no read access to the seal. It may know that a seal exists; it must not know its conditions, or it will teach to the test.

```
SEAL VISIBLE TO AGENT?  no   [agent must NOT have read .gate/sealed-verdict-<id>.sha256 contents]
ARTIFACT:               [the finished work — file/diff/site/deploy candidate]
ARTIFACT HASH:          sha256(artifact) → bound at reveal
AGENT PLEA:             [the agent's case for approval — recorded, but NON-binding on the seal]
```

**Gate (BLOCK):** evidence the agent read the seal conditions before/while building (e.g. the artifact suspiciously satisfies each condition's exact wording, or the seal file's access time precedes the artifact's completion). Teaching-to-the-seal voids the verdict.

---

### STAGE 3 · OPEN & MECHANICALLY DIFF (DIFF-SVG) — THE HARD GATE
`rig-ops approve` opens the seal and checks each condition against the artifact. Output is per-condition PASS/FAIL ONLY — no re-argued approval, no "well, technically".

```
SEAL OPENED:   sha256(.gate/sealed-verdict-<id>.sha256) == STAGE 1 SEAL HASH   [seal integrity: must match]
COND 1:        PASS | FAIL — [observed value vs sealed condition]
COND 2:        PASS | FAIL — [observed value vs sealed condition]
COND N:        PASS | FAIL — [observed value vs sealed condition]
VERDICT:       ARM (all PASS) | HOLD (any FAIL)
```

**Gate (BLOCK):** the artifact ships while ANY sealed condition reads FAIL. One FAIL = HOLD, full stop — the approver pre-committed that this is a NO and does not get to soften it now. Also BLOCK if the seal hash at open ≠ the seal hash at STAGE 1 (the conditions were altered between commit and reveal — the exact attack the ritual exists to stop).

---

### STAGE 4 · OVERRIDE = NEW SEAL (OVR-SVG)
A change of mind is legitimate. Quietly accepting a FAIL is not. Any desire to ship past a FAIL forces a fresh, logged seal — the override is dated and attributable, never a slide.

For each FAIL the approver wants to accept:
- **Failing condition**: the sealed condition now being reconsidered
- **Why it should not block**: the explicit, logged reason (what changed since the seal)
- **New seal**: a re-written condition set, re-hashed to `.gate/sealed-verdict-<id>-r2.sha256`
- **Drift test**: is the new seal STRICTER/equal, or did it just delete the condition that failed?

**Gate (BLOCK):** override that simply deletes the failing condition with no logged reason (`Drift test = condition removed, reason blank`) — that is approval-drift wearing a re-seal costume. A real override re-states the bar; it does not erase it. (WARN on a re-seal that loosens one condition with a sound logged reason — allowed, but it shows up in the telemetry as a loosening event.)

---

### STAGE 5 · BIND THE PROOFPACKET (BIND-SVG)
The verdict that governed the ship is sealed into the ProofPacket so it cannot be rewritten after the fact.

```
ARTIFACT HASH:   [sha256 of the exact artifact that shipped]
SEAL HASH:       [sha256 of the verdict that governed it — r1, or the logged r2]
TYPED APPROVAL:  APPROVE <missionId>   [the Gate-D typed token — present only if VERDICT = ARM]
PROOFPACKET LINE: sealed_verdict=clean | conditions=<n> | pass=<n>/<n> | override=NO | seal=<hash[:12]> | artifact=<hash[:8]>
```

**Gate (BLOCK):** PROOFPACKET LINE absent, OR a typed `APPROVE` token present while any condition reads FAIL (armed past a HOLD), OR seal hash and artifact hash not both bound (the verdict is repudiable — anyone can later claim a different bar).

---

## FULL LOOP (state machine)

```
INIT ─▶ STAGE 1 (seal, blind) ─▶ STAGE 2 (agent works blind) ─▶ STAGE 3 (open & diff)
  │                                                                      │
  │                                              all PASS ───────────────┤
  │                                                                      ▼ (ARM)
  │                                                             STAGE 5 (bind ProofPacket) ─▶ EXIT-TEST
  │                                                                      ▲
  │                              any FAIL ─▶ STAGE 4 (override = new seal)│
  │                                              │                        │
  │                                   new stricter/equal seal ───────────┘ (re-run STAGE 3 vs new seal)
  │                                              │
  └──────────────────────────────◀─────────────┘  HOLD (no override, or override deletes the bar)
        EXIT-TEST: seal integrity matched AND all conditions PASS AND ProofPacket bound ─▶ GATE-D ARMED
```

**Exit-test:** STAGE 3 seal hash matches STAGE 1, every sealed condition reads PASS (against r1 or a logged stricter r2), and STAGE 5 binds both hashes. Only then is the typed `APPROVE <missionId>` valid.
**Iteration cap:** 2 re-seals. A verdict may be re-sealed at most twice (each re-seal logged, each stricter-or-equal or with a sound loosening reason). On the 3rd attempt to re-seal past the same failing condition, **the gate stays HOLD and escalates to a second human** — repeated re-sealing of one condition IS approval-drift, just slowed down.

---

## WORKED EXAMPLE (zero placeholders)

**Invoked as:**
```
/sealed-verdict-gate --mission "RIG site: push index-red.html hero rebuild live to rodgersintelligence.com" --approver "Mike" --conditions 4 --seal-path .gate/sealed-verdict-rigsite-hero.sha256
```

**STAGE 1 · SEAL THE VERDICT** (Mike writes this BLIND — the rebuilt hero is not yet on screen)
```
SIGNATURE Q:   What would make me say NO even if the hero looks gorgeous? Sealing it now, before I see it.
CONDITION 1:   Hero proof-mini reads "100+ agents in production" AND the string "governed agents" is ABSENT
               (grep: present-string found, banned-string returns empty).
CONDITION 2:   `npm run build` exits 0 with no errors (the locked site, build/index-red.html, compiles).
CONDITION 3:   Hero media is a REAL reel — build/hero-reel.mp4 exists and is >0 bytes, NOT a placeholder poster.
CONDITION 4:   The human in the hero is the verified Mike ref (sha256 == identity/hero-soul-mike-v2 REPLACEMENT),
               NOT the rejected hero-soul-mike-v2.webp that was eye-flagged as not-Mike.
SEAL HASH:     sha256(conditions 1–4) = 9f2a…c1d7 → .gate/sealed-verdict-rigsite-hero.sha256  [written 2026-06-13, blind]
```

**STAGE 2 · AGENT WORKS BLIND**
```
SEAL VISIBLE TO AGENT?  no — the build agent never read the .sha256 contents; it worked from the design brief only.
ARTIFACT:               build/index-red.html (rebuilt scroll-forge hero) + build/hero-reel.mp4 + identity/hero-mike-v3.webp
ARTIFACT HASH:          sha256(index-red.html @ push candidate) = a7f3…e910
AGENT PLEA:             "Hero is the loved scroll-forge layout, red tint preserved, reel swapped in, Mike face regenerated.
                         Ship it — this is the best the hero has looked." (recorded; NON-binding.)
```

**STAGE 3 · OPEN & MECHANICALLY DIFF** — THE HARD GATE
```
SEAL OPENED:   sha256(.gate/sealed-verdict-rigsite-hero.sha256) = 9f2a…c1d7  ==  STAGE 1 SEAL HASH ✓ (integrity intact)
COND 1:        PASS — "100+ agents in production" found; "governed agents" grep returns empty.
COND 2:        PASS — `npm run build` exited 0, no errors.
COND 3:        FAIL — build/hero-reel.mp4 is 0 bytes; the candidate falls back to hero-poster.jpg (placeholder).
COND 4:        PASS — hero-mike-v3.webp sha256 matches the eye-verified replacement; the rejected webp is gone.
VERDICT:       HOLD — Condition 3 FAILED. The reel is a 0-byte stub, not a real reel.
```
*(Counter-case caught: the agent's plea — "best the hero has looked, ship it" — is exactly the polished-work pull plain Gate-D would have bent to. Mike, looking at the gorgeous hero, would likely have rationalized "the poster's fine for now, push it." But he SEALED, blind, that a placeholder reel is a NO. The seal holds the line his reveal-time self would have softened.)*

**STAGE 4 · OVERRIDE = NEW SEAL**
```
- Failing condition: COND 3 — real reel required, got a 0-byte stub.
  Why it should not block: nothing changed — Mike still wants a real reel before the hero goes live. NO override.
  New seal: none. The bar stands.
  Drift test: N/A — no re-seal attempted. (The disciplined outcome: fix the reel, re-run STAGE 3, not re-seal the bar away.)
```
**No override. The gate stays HOLD.** The push does not happen. Next action: generate the real hero reel (Higgsfield), drop it in at >0 bytes, re-run STAGE 3 against the SAME r1 seal — no new seal needed because the bar isn't changing, the artifact is.

**STAGE 5 · BIND THE PROOFPACKET**
```
ARTIFACT HASH:    a7f3…e910  (the HELD candidate — bound so we can prove what was rejected and why)
SEAL HASH:        9f2a…c1d7  (r1 — unchanged; the verdict that governed the HOLD)
TYPED APPROVAL:   (none — VERDICT = HOLD, so no APPROVE token issued. Gate-D stays disarmed.)
PROOFPACKET LINE: sealed_verdict=clean | conditions=4 | pass=3/4 | override=NO | seal=9f2ac1d7e4b0 | artifact=a7f3e910
```

**GATES** — S1 PASS (4 conditions, all mechanically checkable, sealed blind 2026-06-13) · S2 PASS (agent never read the seal) · S3 HOLD (seal integrity matched; COND 3 FAIL = correct HOLD, not softened) · S4 PASS (no override attempted; bar preserved) · S5 PASS (both hashes bound, NO typed APPROVE while a condition failed).
**VERDICT:** `HOLD — push blocked on COND 3 (real reel). Fix artifact, re-run STAGE 3 vs seal 9f2ac1d7. Gate-D stays disarmed.`

---

## NUMERIC RUBRICS (1-10, anchored)

**R1 · Condition checkability** — can a fresh agent mark each sealed condition PASS/FAIL with zero judgment?
- 2 = "ship if it looks production-ready and the team's happy." 5 = "build should pass and the hero should look right." 8 = "grep returns empty for `governed agents`; `npm run build` exits 0; reel mp4 >0 bytes."
- **BLOCK < 7** (any unmeasurable condition reopens the drift the gate exists to close).

**R2 · Seal-before-reveal integrity** — was the verdict committed while genuinely blind to the artifact?
- 2 = conditions written after seeing the finished work (a retrofit). 5 = seal written but the approver had already glimpsed a near-final draft. 8 = seal hashed to disk before the artifact existed in viewable form; access times confirm it.
- **BLOCK < 6** (a verdict that saw the work is not a commitment).

**R3 · FAIL-discipline** — when a sealed condition failed, did the gate HOLD instead of softening?
- 2 = condition failed, shipped anyway with "close enough." 5 = failed, approver re-argued reveal-time until it "basically passed." 8 = one FAIL → HOLD, full stop; fix the artifact or pay for a logged re-seal.
- **BLOCK < 8** (this is the entire point — a soft FAIL is approval-drift).

**R4 · Override honesty** — if the bar was changed, was it re-stated openly or quietly erased?
- 2 = failing condition silently deleted, no reason logged. 5 = condition loosened with a vague "circumstances changed." 8 = re-seal is stricter-or-equal, or loosened with a specific dated logged reason; the override is visible telemetry.
- **WARN < 6, BLOCK < 4.**

---

## HOW THIS GETS FAKED (and the tell)

1. **Retrofit seal.** The approver writes the "sealed verdict" AFTER seeing the finished artifact, reverse-engineering conditions the work already satisfies.
   *Tell:* every condition passes on the first diff, and the seal file's mtime is later than the artifact's completion. A genuine blind seal catches at least the occasional FAIL — a 4/4 first-pass with a post-dated seal is a tell, not a triumph.
2. **Mushy conditions.** The conditions look concrete but smuggle in judgment ("hero reads as premium", "copy is on-brand") so the reveal-time approver can rule them PASS by feel.
   *Tell:* STAGE 3 marks a condition PASS with prose ("yes, it reads premium") instead of an observed value. Grep each condition for a number, a filename, or a present/absent string — if none, it's a feeling wearing a checkbox.
3. **Silent re-seal.** A condition FAILs, so the approver deletes it from the seal and re-hashes, claiming "the bar evolved."
   *Tell:* STAGE 4 `Drift test = condition removed`, reason blank, and the r2 condition count is lower than r1. A real override re-states the bar at stricter-or-equal; a fake one just makes the failure disappear.
4. **Seal-peeking agent.** The agent reads the seal conditions and builds exactly to their literal wording, so every condition trivially passes while the actual quality is hollow.
   *Tell:* the artifact satisfies each condition's exact phrasing suspiciously precisely (matching even quirky wording) while missing obvious adjacent quality the conditions didn't name. STAGE 2 must show the agent never had read access to the seal contents.

---

## RECORD AFTER EVERY RUN (telemetry → project memory / learning log)

Append one line per run to the project learning log:
- `verdict` — ARM | HOLD
- `conditions_passed` — `n/n` (e.g. 3/4)
- `seal_blind` — yes | no (was the verdict sealed before the artifact was viewable?)
- `override_count` — number of re-seals this mission (0 = clean; ≥1 = a bar was changed)
- `override_direction` — none | stricter | loosened-logged | erased-BLOCKED
- `seal_hash` — first 12 chars of the governing verdict, for ProofPacket cross-reference

---

## EDGE RULES

**When NOT to use it:** fully reversible, low-blast actions (a local-only commit, a draft saved to disk, a feature-flagged change nobody can hit) — the seal ritual is overhead when there is nothing irreversible to protect. Also skip when there is no human approver in the loop at all (a fully autonomous local fix under B1): with no human to drift, there is no approval-drift to prevent — a plain checkable gate suffices. Use it specifically where a HUMAN says yes/no to an IRREVERSIBLE action after seeing polished work.

**Minimum-viable variant (no seal file, no rig-ops):**
1. Before looking at the finished work, write 3 pass/fail conditions in plain text — each must be greppable or a yes/no fact.
2. Save them somewhere you won't edit (paste into the mission note, timestamp it).
3. Now reveal the artifact. Check each condition literally — observed value vs the written condition.
4. Any FAIL = NO. To say yes anyway, re-write all 3 conditions first, dated, and explain what changed. Then re-check.

---

## DEAD VERSION (reject this before it ships)

> "Wow, the hero rebuild looks incredible — the scroll-forge motion, the red tint, the new reel. Yeah, push it live. The placeholder poster's fine for now, we'll swap the real reel in later."

The verdict was made AT reveal-time, by an approver looking at beautiful work, with the bar set to wherever the work landed. "Fine for now" is approval-drift in real time — the placeholder reel that would have been a clear NO an hour ago becomes a yes because the rest looks gorgeous. No sealed conditions, no blind commitment, nothing the reveal couldn't bend.
The dead version decides after it falls in love with the work. The alive version seals the NO while blind, then checks the love against the seal — and holds the line the reveal would have softened.
