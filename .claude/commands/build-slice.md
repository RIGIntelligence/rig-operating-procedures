# /build-slice — Capability-First Build with Doctrine Gates

**The Shipped Transformation IS the Build.**
Code is the vehicle. The user's new capability is the product.

---

## INVOKE

```
/build-slice $ARGUMENTS
```

Pass the capability in transformation form: `"user can now do X that they couldn't before"`
Not a feature name. Not a ticket title. The transformation.

---

## ORCHESTRATION

### STEP 1 · SPEC — LOCK TRANSFORMATION BEFORE ANY CODE

Block all implementation until these are answered:

```
TRANSFORMATION:   [what can the user DO after this slice that they couldn't before?]
ENTRY STATE:      [what is the user's current inability? be specific]
EXIT STATE:       [what new capability do they have? demonstrate it in one action]
DONE-TEST:        [observable proof this slice works — what behavior is now possible?]
                  NOT: "tests pass" or "code compiles"
                  YES: "user can submit a form and see their data in the table"
```

**Gate (checkable):** the DONE-TEST line is non-empty, names a runnable command or a numbered
manual procedure, and contains neither the string "tests pass" nor "code compiles". Score it
on Rubric R2 (below); R2 < 6 → BLOCK. A slice without a real done-test is not a slice — it is
a feature that will ship dead.

---

### STEP 2 · CAPABILITY SLICE MAP

```
TRANSFORMATION:     [one sentence]
JOB-TO-BE-DONE:    [what job does the user hire this feature to do?]
UX ENTRY MOMENT:    [where does the user start? what do they see/feel?]
UX EXIT MOMENT:     [where do they end up? what do they feel now?]
DATA MODEL:         [what state changes? what is created/updated/deleted?]
APIS TOUCHED:       [endpoints, methods, expected shapes]
TESTS REQUIRED:     [minimum tests to prove the done-test passes]
MEMORY UPDATE:      [what does the project need to remember after this ships?]
```

---

### STEP 3 · WRITE TESTS FIRST

TDD is not optional. Tests are the executable specification.

```python
# Write the test that proves the done-test BEFORE writing implementation
def test_[capability_name]():
    # ARRANGE: entry state
    # ACT: the action that delivers the transformation
    # ASSERT: exit state — done-test passes
```

**Gate (checkable):** the test file's first commit timestamp is ≤ the implementation file's
first commit timestamp (`git log --follow --format=%ct -- <file> | tail -1` for each), OR a
pasted RED test run exists in this session before any implementation diff. False on both →
BLOCK. Retrofitting tests after code proves nothing — the test was written to match the code,
not to verify the transformation.

---

### STEP 4 · IMPLEMENT

Follow dependency order: schema → API → component → test.
Run tests after each logical unit, not at the end.
If implementation reveals the spec was wrong, STOP and update the spec — do not implement past a wrong spec.

---

### STEP 5 · REVIEW (different agent/perspective than author)

The reviewer challenges ONE question: **Does this code ship meaningful capability or just code?**

```
CAPABILITY CHECK:   [can user perform the done-test? yes/no]
DONE-TEST RUN:      [run it — what happened?]
TRANSFORMATION GAP: [anything missing between entry state and exit state?]
DEAD CODE:          [any code that doesn't serve the transformation? cut it]
```

**Gate:** Review by same perspective as author = BLOCK. You cannot adversarially review your own work.

---

### STEP 6 · DOCTRINE GATE

Final gate before merge. Three questions, each answerable true/false by a fresh agent:

1. **Done-test was run this session and its pasted output shows the expected pass line.**
   TRUE/FALSE — BLOCK if FALSE.
2. **Capability Shift Score (R1, 1–10) is written with a one-sentence justification.**
   Below 5 → BLOCK; 5–6 → WARN.
3. **`git diff --stat` for the slice lists no file outside the STEP 2 critical path.**
   Any out-of-path file is justified in the review block or reverted before merge.

---

## WORKED EXAMPLE — ALEX RECRUITING: COACH-OUTREACH EMAIL SLICE

One complete run of `/build-slice` against a real slice from the Alex Recruiting app
(`~/Desktop/alex-recruiting-project/alex-recruiting/`). Shares the canonical example in
`docs/authored-experience/build-cards/bc-hermes-app-build.md` — the two match line-for-line,
including the done-test command. Pattern-match your own run from this.

**Invocation:**
```
/build-slice "Jacob can now generate a coach-ready outreach email from his profile and a target school in under 60 seconds, instead of writing each one from scratch in Notes"
```

**STEP 1 — Spec**
```
TRANSFORMATION:   Jacob generates a coach-ready outreach email from his profile + a target
                  school in under 60 seconds.
ENTRY STATE:      Jacob writes every coach email from scratch in Apple Notes — ~25 min each,
                  inconsistent structure, twice last month he forgot the Hudl link; last week
                  he skipped 2 target schools because drafting felt heavy.
EXIT STATE:       Jacob selects a target school, clicks "Generate Email", and gets a draft
                  populated from his profile (OL/DL, 6'3" 265, 3.4 GPA, Hudl link, class of
                  2027) and the school's coach data — on screen in under 60s, ready to copy.
DONE-TEST:        npm test -- outreach-email.done.test.ts  → exit 0, last line "1 passed"
                  AND the timed manual run: from /dashboard, select "University of Tulsa —
                  Coach Mark Hayes", click Generate; draft contains "Coach Hayes", "OL/DL",
                  "3.4 GPA", and Jacob's Hudl URL; stopwatch from click to draft < 60s.
```
R2 done-test quality: 9 — command + user-visible action, both runnable by a stranger. ≥ 6 → PASS.

**STEP 2 — Capability Slice Map**
```
TRANSFORMATION:   Jacob generates a coach-ready outreach email in under 60 seconds.
JOB-TO-BE-DONE:   "When I find a school worth pursuing, help me send a credible first-contact
                  email today instead of next week."
UX ENTRY MOMENT:  /dashboard, a target-school card with no email yet — drafting feels heavy.
UX EXIT MOMENT:   Draft modal open, coach-ready text on screen, copy button — feels light.
DATA MODEL:       No persistence this slice; pure read of profile + school, draft held in
                  component state until copied.
APIS TOUCHED:     POST /api/outreach → { profile, schoolId } → { subject, body }.
TESTS REQUIRED:   outreach-email.done.test.ts — asserts subject + body contain coach name,
                  OL/DL, 3.4 GPA, and the Hudl URL.
MEMORY UPDATE:    Modal.tsx is the canonical draft-preview container; sending is a separate
                  Gate-D slice; `tone` param cut.
```

**STEP 3 — Tests First**
```ts
test('generates coach outreach email from profile + target school', () => {
  // ARRANGE: entry state — a profile and a target school, no draft exists
  const profile = { name: 'Jacob Rodgers', positions: ['OL', 'DL'], heightIn: 75,
    weightLb: 265, gpa: 3.4, gradYear: 2027,
    hudlUrl: 'https://www.hudl.com/profile/jacob-rodgers' };
  const school = { name: 'University of Tulsa', coach: 'Mark Hayes', division: 'FBS' };
  // ACT: the action that delivers the transformation
  const email = buildOutreachEmail(profile, school);
  // ASSERT: exit state — a coach-ready draft exists
  expect(email.subject).toContain('2027 OL/DL');
  expect(email.body).toContain('Coach Hayes');
  expect(email.body).toContain('3.4 GPA');
  expect(email.body).toContain(profile.hudlUrl);
});
```
First run: RED — `ReferenceError: buildOutreachEmail is not defined`. STEP 3 gate satisfied
(pasted RED run predates any implementation diff).

**STEP 4 — Implement**
Layer 1 `buildEmail.ts` (pure fn) — green on run 2 (run 1 rendered subject "2027 OL" only;
fixed the position join). Layer 2 API route — green. Layer 3 button + modal reusing
`Modal.tsx` — green. No layer stacked on a red layer.

**STEP 5 — Review** (codex session, different identity than the authoring agent)
```
CAPABILITY CHECK:    Yes — Jacob can perform the done-test.
DONE-TEST RUN:       $ npm test -- outreach-email.done.test.ts
                     Test Files  1 passed (1) · Tests  1 passed (1) · Duration 1.84s
                     Manual: Tulsa selected → Generate clicked 14:32:05 → draft on screen
                     14:32:09. Stopwatch incl. school search: 41s. PASS.
TRANSFORMATION GAP:  None — entry-state inability (skipping schools) is gone.
DEAD CODE:           buildEmail.ts carried an unused `tone` parameter — cut.
```

**STEP 6 — Doctrine Gate**
1. Done-test output pasted above, passing → TRUE.
2. R1 Capability Shift Score: 8 — Jacob used it unprompted on two extra schools (ORU, UCO).
3. `git diff --stat` = 4 files, all inside the STEP 2 critical path → TRUE.

**Commit:**
```
git commit -m "feat(outreach): enable Jacob to generate a coach-ready outreach email from his profile and a target school in under 60 seconds"
```

---

## HOW THIS GETS FAKED

Performing the steps as motions with no substance. Each fraud and its observable tell:

1. **The retro-fitted done-test.** The DONE-TEST is written or edited at STEP 5 to match
   whatever got built. *Tell:* git history shows the spec edited after implementation commits;
   the done-test wording mirrors function names (`buildOutreachEmail`) instead of user
   behavior ("draft contains Coach Hayes").
2. **The self-review costume.** "Different perspective" is the author restating its own work in
   a reviewer voice. *Tell:* the review finds zero issues and cuts zero code; DEAD CODE is
   empty on a slice over 100 lines; no verifier identity is recorded in STEP 5.
3. **The proxy done-test.** "Done-test passes" means the unit test went green — nobody ran the
   user-visible action. *Tell:* the STEP 5 block has test-runner output but no manual-run
   transcript, timing, or screenshot; the UI path was never exercised.
4. **The phantom timer.** "Under 60 seconds" asserted, never measured. *Tell:* no timestamp
   pair (e.g. 14:32:05 → 14:32:09) or stopwatch value anywhere in STEP 5.

---

## OUTPUT CONTRACT

A `/build-slice` run is verifiable only if the final output returns ALL of these, in order:

```
TRANSFORMATION:   [one sentence, entry → exit state]
DONE-TEST:        [the exact command, e.g. `npm test -- outreach-email.done.test.ts`, plus the
                  user-visible action]
DONE-TEST OUTPUT: [pasted terminal output, last pass/fail line verbatim — NOT described]
MANUAL RUN:       [timestamp pair or stopwatch value if the spec names a timed action]
VERIFIER:         [the reviewing agent/session/tool identity — must differ from the author]
R1 / R2:          [Capability Shift score + Done-Test Quality score, each with one sentence]
FILES CHANGED:    [git diff --stat — every file inside the STEP 2 critical path, exceptions
                  justified]
COMMIT:           [the transformation-form commit subject]
STILL MISSING:    [honest gap declaration]
```

Any field absent → the run is not done; it is a draft. A described output ("the test passed")
where a pasted output is required is a fail, not a pass.

---

## DONE CONTRACT

Ship only when ALL pass:
- [ ] Transformation named (entry → exit state, EXIT differs from ENTRY)
- [ ] Done-test defined (R2 ≥ 6) and its actual output pasted, passing
- [ ] Tests written BEFORE implementation (commit ts or pasted RED run)
- [ ] Review by a recorded different perspective (VERIFIER ≠ author)
- [ ] Doctrine gate: R1 ≥ 5, diff inside critical path
- [ ] OUTPUT CONTRACT returned in full (no described-instead-of-pasted fields)
- [ ] Memory updated with decisions + patterns

---

## GATE JSON

Each gate is a true/false check a fresh agent can evaluate without interpretation.

```json
{
  "transformation_named": "STEP 1 block has all fields non-empty and EXIT STATE differs from ENTRY STATE. False → BLOCK.",
  "done_test_defined": "DONE-TEST names a runnable command or numbered manual steps; strings 'tests pass' and 'code compiles' absent; R2 ≥ 6 recorded. False → BLOCK.",
  "tests_written_first": "Test file's first commit ts ≤ implementation file's first commit ts (git log --follow --format=%ct -- <file> | tail -1), OR a pasted RED run predates the implementation diff. False → BLOCK.",
  "done_test_passing": "Done-test command's actual output is pasted in OUTPUT CONTRACT and shows the expected pass line; any timed action has a timestamp pair or stopwatch value. Absent or failing → BLOCK.",
  "review_by_different": "VERIFIER identity is recorded and differs from the author. Same or unrecorded → BLOCK.",
  "doctrine_gate": "STEP 6 check 1 = TRUE with output pasted AND R1 ≥ 5 written with justification. Either missing → BLOCK.",
  "no_dead_code": "STEP 5 DEAD CODE line is filled (specific cut or explicit 'none, verified'). WARN if empty on a slice over 100 lines."
}
```

---

## DEAD VERSION (reject this)

> "Implement the user profile page. Add name, email, avatar fields. Wire up to the API."

No transformation named. No done-test. No entry/exit state. Code ships. User opens the page. Needle: unmoved.

The dead version is a ticket. The alive version is a capability.


---

## FULL-STACK CODEGEN (this is a builder)

This procedure emits **running code**, not just a plan. Once the harness has designed the
transformation and named the spec, the IMPLEMENT step calls the generator bridge — it does
NOT hand-write the app:

```bash
rig build build-slice "<the spec you authored>" --out ./out --verify
```

or via MCP: `rig_build(procedure="build-slice", spec="...", verify=true)`.

Routing: `build-slice` -> archetype **a1** (the existing app_studio full-stack generator:
FastAPI backend + Alembic migrations + OpenAPI + React frontend + typed TS client where the
archetype includes them).

**Loop exit-test (checkable):** the generated tree exists AND (for full-stack archetypes)
`backend_present` and `frontend_present` are both true AND `--verify` (tsc --noEmit + vite
build) is green. Files written without a green build do NOT pass the gate — that is the dead
version (code that exists but does not run).
