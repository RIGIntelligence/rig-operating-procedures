# /stare-decisis-packet — Stare Decisis Packet

**A sealed ProofPacket is binding FORWARD precedent — cite it, distinguish it, or you are silently re-litigating settled ground.**
Indexes sealed packets by typed fact-keys; at mission start forces a cite-or-distinguish decision; an un-distinguished contradiction of binding precedent is a Gate-D STOP.

---

## INVOKE

```
/stare-decisis-packet $ARGUMENTS
```

Pass: `--mission "what we are building"` and `--facts "the material facts: artifact, dependency, gate, baseline"`.
Optionally `--ledger <path>` (defaults to `.rig/precedent-ledger.jsonl`) and `--mode strict|advisory`.

The signature question this command exists to force:
> Has a materially identical fact already been adjudicated by a sealed ProofPacket — and if I'm NOT reusing it, can I state the material difference, or am I silently re-litigating settled ground?

---

## ORCHESTRATION (run in sequence — each stage gates the next)

### STAGE 1 · FACT-KEY THE MISSION (KEY-SD)
Reduce the mission to typed fact-keys, not prose. A fact-key is `dimension=value` over a fixed schema so two missions can be compared mechanically.

```
ARTIFACT:      [the file/module/contract under change]
DEPENDENCY:    [the load-bearing edges this touches]
GATE:          [which gate(s) adjudicate it — G-energy, G-compile, Gate-D...]
BASELINE:      [the env/pin/baseline the prior proof assumed]
FACT-KEYS:     [artifact=... dep=... gate=... baseline=...]
```

**Gate:** Fact-keys written as prose instead of typed `k=v` pairs = BLOCK. Precedent search over prose is unsound — the index must compare keys, not sentences.

### STAGE 2 · PRECEDENT SEARCH (SEARCH-SD)
Query the ledger for sealed packets whose fact-keys overlap the mission's. Return matches ranked by key-overlap count.

```
LEDGER QUERIED:   [path + line/entry count]
MATCHES:          [packet-id · overlap N/4 keys · sealed-date · status]
BINDING SET:      [matches with status=BINDING and overlap ≥ 3/4]
```

**Gate:** Ledger not actually read (no entry count, no packet-ids) = BLOCK. A search that returns "no precedent" without showing the query is theater.

### STAGE 3 · CITE-OR-DISTINGUISH (DECIDE-SD)
For every packet in the BINDING SET, the mission MUST do exactly one of:
- **CITE** — reuse the prior proof; the gate it sealed is inherited, not re-run. State which gate is inherited.
- **DISTINGUISH** — name the *material* difference in fact-keys that makes the precedent not apply. A cosmetic difference (rename, reformat) is NOT material.

```
PER BINDING PACKET:
  packet-id:          [...]
  DECISION:           CITE | DISTINGUISH
  IF CITE:            inherited gate = [...] ; re-run skipped because facts identical
  IF DISTINGUISH:     material diff = [which key changed and why it changes the outcome]
```

**Gate:** Any binding packet left as neither CITE nor DISTINGUISH = BLOCK. Silence over binding precedent is re-litigation.

### STAGE 4 · CONTRADICTION CHECK — THE GATE-D STOP (STOP-SD)
A mission *contradicts* a binding precedent when it asserts the opposite verdict on identical fact-keys (e.g. prior packet sealed "edge X holds"; this mission cuts X and claims green) WITHOUT a distinguishing motion.

```
CONTRADICTIONS:     [binding packet-id where verdict is reversed and DECISION ≠ DISTINGUISH]
```

**Gate:** Any un-distinguished contradiction = **Gate-D STOP**. In `--mode strict` the run halts and demands typed human approval `OVERRULE <packet-id>` before proceeding. An overrule carries a heavier burden than following: it requires its own red-team + ProofPacket (Stage 6).

### STAGE 5 · STALENESS SWEEP (STALE-SD)
A precedent whose BASELINE has drifted (dependency bumped past pin, baseline overruled, gate redefined) loses binding force. Mark it OVERRULED so it stops binding future missions.

```
STALE PRECEDENTS:   [packet-id · drift reason · old baseline → current baseline]
RE-MARKED OVERRULED:[packet-ids whose status flipped BINDING → OVERRULED this run]
```

**Gate:** A precedent cited (Stage 3) whose baseline is provably stale but not swept = BLOCK. You cannot inherit a proof from a world that no longer exists.

### STAGE 6 · SEAL THE MOTION (SEAL-SD)
The cite/distinguish/overrule decisions are themselves adjudication — seal them so they become precedent.

```
MOTION PACKET:      [hash-bound record of every CITE/DISTINGUISH/OVERRULE this run]
NEW FACT-KEYS:      [the fact-keys this mission newly adjudicated]
STATUS:             BINDING (forward authority over future overlapping missions)
HASH-CHAIN PREV:    [hash of prior ledger head — non-repudiation]
```

**Gate:** Distinguishing/overrule motion not sealed and appended to the ledger = BLOCK. An unsealed motion has no forward authority — the next mission re-litigates the same ground.

---

## FULL LOOP (state machine)

```
INIT ──> KEY-SD ──> SEARCH-SD ──> DECIDE-SD ──> STOP-SD ──> STALE-SD ──> SEAL-SD ──> EXIT-TEST
                                       ^                                                │
                                       │            revise (un-decided packet,          │
                                       └──────────  un-swept stale, missing seal) ──────┘
EXIT-TEST: every binding packet CITED or DISTINGUISHED · zero un-distinguished contradictions
           (or OVERRULE approved) · stale swept · motion sealed + hash-chained
  PASS  -> DONE (ship + ledger appended)
  FAIL  -> revise the failing stage
ITERATION CAP: 3 revise loops. On the 3rd failure -> ESCALATE: Gate-D STOP, surface to Mike
               with the unresolved packet-id(s). Do not ship past binding precedent on a guess.
```

---

## WORKED EXAMPLE (zero placeholders)

**Invoked as:**
```
/stare-decisis-packet --mission "Alex Recruiting: add a coach-outreach rate limiter to the email sender" \
  --facts "artifact=outreach/sender.ts dep=resend-client gate=Gate-D baseline=resend@4.0.1" --mode strict
```

**STAGE 1 · FACT-KEY**
```
ARTIFACT:    outreach/sender.ts
DEPENDENCY:  resend-client → batch send path
GATE:        Gate-D (outbound send is irreversible)
BASELINE:    resend@4.0.1, send-cap=unset
FACT-KEYS:   artifact=outreach/sender.ts dep=resend-client gate=Gate-D baseline=resend@4.0.1
```

**STAGE 2 · PRECEDENT SEARCH**
```
LEDGER QUERIED:  .rig/precedent-ledger.jsonl (47 entries)
MATCHES:
  PP-0312 · 3/4 keys · sealed 2026-05-02 · BINDING  (artifact=outreach/sender.ts dep=resend-client gate=Gate-D baseline=resend@3.9.0)
  PP-0188 · 2/4 keys · sealed 2026-03-14 · BINDING  (artifact=outreach/sender.ts dep=smtp gate=Gate-D)
BINDING SET:     PP-0312 (overlap 3/4)
```

**STAGE 3 · CITE-OR-DISTINGUISH**
```
PER BINDING PACKET:
  packet-id:   PP-0312
  DECISION:    DISTINGUISH
  material diff: baseline key changed resend@3.9.0 → resend@4.0.1. The 4.0 client changed the
                batch-send signature; PP-0312 sealed "no outbound until armed" against the 3.9 API
                surface. The rate-limiter sits on the new 4.0 batch path, which PP-0312 never adjudicated.
                The Gate-D *invariant* (zero send until armed) still holds and is CITED; the API-surface
                proof is DISTINGUISHED.
```

**STAGE 4 · CONTRADICTION CHECK**
```
CONTRADICTIONS:  none — this mission does not reverse PP-0312's verdict (zero-outbound-until-armed
                 is preserved). It extends adjudication to the 4.0 batch path. No Gate-D STOP fired.
```

**STAGE 5 · STALENESS SWEEP**
```
STALE PRECEDENTS:   PP-0312 partially stale: baseline resend@3.9.0 is below current pin resend@4.0.1.
RE-MARKED OVERRULED: PP-0312 → status BINDING (invariant) but baseline-tier marked SUPERSEDED-BY PP-0419.
                     Its zero-outbound invariant stays binding; its 3.9 API proof no longer binds.
```

**STAGE 6 · SEAL THE MOTION**
```
MOTION PACKET:  PP-0419 — records: CITE(PP-0312 invariant) + DISTINGUISH(PP-0312 API surface, diff=resend 3.9→4.0)
NEW FACT-KEYS:  artifact=outreach/sender.ts dep=resend-client gate=Gate-D baseline=resend@4.0.1 cap=200/hr
STATUS:         BINDING — binds any future change to sender.ts on resend@4.x
HASH-CHAIN PREV: sha256(PP-0418) → sha256(PP-0419)
```

**EXIT-TEST:** PP-0312 distinguished ✓ · zero un-distinguished contradictions ✓ · stale baseline swept ✓ · motion PP-0419 sealed + chained ✓ → **DONE.** Ledger now 48 entries; the rate-limiter ships citing PP-0312's Gate-D invariant, re-proving only the new 4.0 batch path. No Gate-D STOP; in strict mode no `OVERRULE` was needed.

---

## NUMERIC RUBRICS (1-10, anchored)

**Fact-key materiality** (is a claimed "distinguishing" difference real?)
- 2 = difference is cosmetic (rename, reformat, comment) dressed as material.
- 5 = difference is real but doesn't change which gate verdict applies.
- 8 = difference provably flips the adjudicated outcome (new API surface, new dep, new baseline).
- **BLOCK if < 6.** Below 6, the "distinguish" is re-litigation wearing a costume.

**Precedent coverage** (did the search find what exists?)
- 2 = no ledger read; "no precedent" asserted blind.
- 5 = ledger read but only exact-key matches surfaced (missed 3/4 overlaps).
- 8 = all packets with ≥3/4 key overlap surfaced and ranked.
- **BLOCK if < 7.** A miss here means binding precedent gets silently re-litigated.

**Seal integrity** (is the motion durably precedent?)
- 2 = decisions made, nothing written to ledger.
- 5 = appended but not hash-chained to prior head.
- 8 = sealed, hash-chained, fact-keyed, status set BINDING.
- **BLOCK if < 7.** Unchained seals have no non-repudiation; the next run can't trust them.

---

## HOW THIS GETS FAKED (and the tell)

1. **Skip-the-search.** Agent asserts "no prior precedent" and proceeds, never opening the ledger.
   *Tell:* STAGE 2 has no entry count and no packet-ids. A real search names the file read and how many entries it held.
2. **Cosmetic distinguish.** Agent "distinguishes" a binding packet by citing a rename or a reformat as the material difference, to dodge inheriting (or contradicting) it.
   *Tell:* the material-diff line names only `path renamed` / `whitespace` / `comment` — no change to dep, gate, or baseline key. Materiality scores < 6.
3. **Phantom seal.** Stage 6 prints a MOTION PACKET id but never appends to the ledger or chains the hash.
   *Tell:* `wc -l` on the ledger is unchanged after the run; HASH-CHAIN PREV is absent or self-referential. Next mission re-litigates the identical facts.
4. **Stale-cite.** Agent CITES a precedent whose baseline has drifted (dep bumped past pin) to skip re-proving, banking a proof from a dead world.
   *Tell:* Stage 3 CITE references a baseline that Stage 5 should have flagged stale but didn't — the BASELINE key in the cited packet is below the current pin.

---

## RECORD AFTER EVERY RUN (telemetry → project memory / learning log)

Append to the project learning log (and `.rig/precedent-ledger.jsonl`):
- `mission_fact_keys` — the typed `k=v` set this run adjudicated.
- `binding_matches` — count of binding precedents with ≥3/4 overlap.
- `cite_vs_distinguish` — N cited / N distinguished / N overruled.
- `gate_d_stops` — count of un-distinguished contradictions that halted the run.
- `motion_packet_id + hash_chain_prev` — the sealed precedent this run produced.
- `overruled_this_run` — packet-ids whose status flipped BINDING → OVERRULED (staleness).

---

## EDGE RULES

**Do NOT use when:** the mission touches an artifact with zero prior sealed packets AND establishes a genuinely new fact-key schema (greenfield, no precedent to bind) — there is nothing to cite or distinguish; just seal a first-of-kind BINDING packet via Stage 6 and skip 2–5. Also skip for throwaway spikes you will never re-run.

**Minimum-viable variant (3 lines):**
```
1. Fact-key the mission (artifact + dep + gate + baseline) and grep the ledger for ≥3/4 key overlap.
2. For each binding match: CITE (inherit its gate) or DISTINGUISH (name the material key that changed); an un-distinguished reversal = STOP.
3. Append a hash-chained motion packet recording the decision so it binds the next run.
```

---

## DEAD VERSION (reject this before it ships)

> "I checked — we built something like this before, looks fine, reusing the approach. Sealing a new ProofPacket."

This is the inert version. It is dead because: the prior packet is referenced from memory, not retrieved by fact-key — so there's no proof the facts are *identical*. Nothing is cited or distinguished, so a reversal of a settled verdict ships unflagged. The new seal has no hash-chain to the prior, so it carries no forward authority. It feels like diligence; it is re-litigation with a confident tone. Precedent that can be silently re-litigated is not precedent — it's a comment.
