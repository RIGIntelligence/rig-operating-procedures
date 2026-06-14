# BC-HERMES-APP-BUILD — Hermes App Build Card
## The Shipped Transformation IS the Build

**The build is not done when the code is written. The build is done when a human's capability changed.**

---

## PRIME DIRECTIVE

Every build Hermes executes is a capability delivery — moving a user from an inability to an ability. Code is the vehicle. The shipped transformation is the product. A build that produces code but not capability is dead.

**Render formula:** The New Capability IS the App Build. Not the commits, not the tests passing, not the feature being "implemented" — the felt, demonstrable moment when a user can do something they couldn't before.

---

## THE 9-BEAT BUILD ARC

Every Hermes app build follows this arc. Skipping a beat means shipping dead.

### Beat 1: TRANSFORMATION SPEC
Before any code is written, name the transformation:
```
USER ENTRY STATE:    [what can't the user do right now?]
USER EXIT STATE:     [what will they be able to do after this build?]
DONE-TEST:          [observable behavior that proves exit state — not "tests pass"]
```
Gate (checkable): the DONE-TEST line is non-empty, names a runnable command or a numbered
manual procedure, and contains neither the string "tests pass" nor "code compiles".
Score it on Rubric R2 below — R2 < 6 → BLOCK Beat 4.

### Beat 2: CAPABILITY MAP
```
JOB-TO-BE-DONE:       [what job does the user hire this app to do?]
CRITICAL PATH:         [the minimum set of code that delivers the transformation]
DEPENDENCY ORDER:      [what gets built first? schema → API → component → test]
SCOPE BOUNDARY:        [what is explicitly OUT of this build?]
```

### Beat 3: CONTEXT LOAD
Hermes loads minimum necessary context:
- Read the files in the critical path (not the whole repo)
- Check existing patterns (don't invent what already exists)
- Verify no duplicate exists (don't build what's already built)
- Estimate context cost and confirm it fits within the session budget

### Beat 4: TEST FIRST
Write the test that proves the done-test before writing implementation.
```python
def test_[capability_name]():
    # ARRANGE: user entry state
    # ACT: the action that delivers the transformation  
    # ASSERT: user exit state achieved — done-test passes
```
Gate (checkable): the test file's first commit timestamp is ≤ the implementation file's
first commit timestamp (`git log --follow --format=%ct -- <file> | tail -1` for each), OR
a pasted RED test run exists in the session log before any implementation diff. False on
both → BLOCK Beat 5.

### Beat 5: IMPLEMENT
Follow dependency order. Build in layers:
- Schema / data model first
- API / business logic second
- Component / UI third
- Integration / wiring last

Run tests after each layer. If a layer fails, fix before moving forward. Do not stack broken layers.

### Beat 6: VERIFY
A different perspective than the author reviews ONE thing:
**Does this code deliver the named transformation?**
```
DONE-TEST RUN:          [run it — what happened?]
CAPABILITY CONFIRMED:   [can the user now do what they couldn't before?]
DEAD CODE:              [any code not serving the transformation? cut it]
```
The done-test's actual terminal output (and, if the spec names a timed manual action, the
timestamps or stopwatch value) must be pasted into this block. A described run is not a run.

### Beat 7: DOCTRINE GATE
Three checks before merge — each answerable true/false by a fresh agent:
1. The done-test command was run in this session and its pasted Beat 6 output shows the
   expected pass condition. (Absent or failing → BLOCK)
2. Capability Shift Score (Rubric R1) is written with a one-sentence justification.
   (Below 5 → BLOCK; 5–6 → WARN)
3. `git diff --stat` for the slice lists no file outside the Beat 2 critical path; any
   out-of-path file is either justified in the verify block or reverted. (Unjustified → cut
   before merge)

### Beat 8: COMMIT + MEMORY
```
git commit -m "feat([scope]): [transformation delivered in past tense]"
              NOT: "add [feature name]"
              YES: "enable users to submit forms and see data instantly"
```
Update project memory: decisions made, patterns confirmed, what was cut and why.

### Beat 9: HANDOFF
Write the handoff in transformation terms:
```
TRANSFORMATION DELIVERED: [what can users now do?]
DONE-TEST:                [the command/action that proves it]
NEXT SLICE:               [the next capability to build]
WHAT IS STILL MISSING:    [honest declaration of gaps]
```

---

## WORKED EXAMPLE — ALEX RECRUITING: COACH-OUTREACH EMAIL SLICE

One complete run of the 9-beat arc against a real slice from the Alex Recruiting app
(`~/Desktop/alex-recruiting-project/alex-recruiting/`). Pattern-match your own run from this.
The same slice runs in `/build-slice` — the two documents share one canonical example.

### Beat 1 — Transformation Spec
```
USER ENTRY STATE:  Jacob writes every coach email from scratch in Apple Notes — ~25 minutes
                   each, inconsistent structure, twice last month he forgot the Hudl link.
                   Last week he emailed 3 coaches and skipped 2 target schools because
                   drafting felt heavy.
USER EXIT STATE:   Jacob selects a target school in the app, clicks "Generate Email", and
                   gets a coach-ready draft populated from his profile (OL/DL, 6'3" 265,
                   3.4 GPA, Hudl link, class of 2027) and the school's coach data — on
                   screen in under 60 seconds, ready to copy and personalize.
DONE-TEST:         npm test -- outreach-email.done.test.ts  → exit 0, last line "1 passed"
                   AND the timed manual run: from /dashboard, select "University of Tulsa —
                   Coach Mark Hayes", click Generate; draft contains "Coach Hayes", "OL/DL",
                   "3.4 GPA", and Jacob's Hudl URL; stopwatch from click to draft < 60s.
```
R2 done-test quality: 9 — command + user-visible action, both runnable by a stranger.

### Beat 2 — Capability Map
```
JOB-TO-BE-DONE:   "When I find a school worth pursuing, help me send a credible
                   first-contact email today instead of next week."
CRITICAL PATH:    src/lib/outreach/buildEmail.ts                    (template assembly)
                  src/app/api/outreach/route.ts                     (POST /api/outreach)
                  src/components/outreach/GenerateEmailButton.tsx   (trigger + draft modal)
                  src/lib/outreach/outreach-email.done.test.ts
DEPENDENCY ORDER: profile/school types → buildEmail() → API route → button/modal → wiring
SCOPE BOUNDARY:   OUT: actually sending the email (Gate-D territory), coach-contact
                  scraping, follow-up sequencing, subject-line A/B, multi-sport templates.
```

### Beat 3 — Context Load
Read 3 files only: `src/lib/profile/types.ts` (profile schema already carries gpa + hudlUrl),
`src/data/schools.json` (84 schools, coach name + email present), `src/components/ui/Modal.tsx`
(existing modal pattern — reuse, don't invent). `grep -ri outreach src/` → 0 hits: no duplicate
exists. Estimated cost ~18K tokens — light task, inside session budget.

### Beat 4 — Test First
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
First run: RED — `ReferenceError: buildOutreachEmail is not defined`. Gate satisfied.

### Beat 5 — Implement
Layer 1: `buildEmail.ts` pure function — green on run 2 (run 1 failed: subject rendered
"2027 OL" only; fixed the position join). Layer 2: API route — green. Layer 3: button +
modal reusing `Modal.tsx` — green. No layer stacked on a red layer.

### Beat 6 — Verify (codex review session, different from the authoring agent)
```
DONE-TEST RUN:          $ npm test -- outreach-email.done.test.ts
                        Test Files  1 passed (1) · Tests  1 passed (1) · Duration 1.84s
                        Manual: Tulsa selected → Generate clicked 14:32:05 → draft on
                        screen 14:32:09. Stopwatch incl. school search: 41s. PASS.
CAPABILITY CONFIRMED:   Yes — Jacob drafted Tulsa, ORU, and UCO emails in the time one
                        Notes draft used to take.
DEAD CODE:              buildEmail.ts carried an unused `tone` parameter speculating on
                        future templates — cut.
```

### Beat 7 — Doctrine Gate
1. Done-test output pasted above, passing → TRUE.
2. Capability Shift Score (R1): 8 — the entry-state inability (skipping schools because
   drafting felt heavy) is gone; Jacob used it unprompted on two extra schools.
3. `git diff --stat` = 4 files, all inside the Beat 2 critical path → TRUE.

### Beat 8 — Commit + Memory
```
git commit -m "feat(outreach): enable Jacob to generate a coach-ready outreach email from his profile and a target school in under 60 seconds"
```
R4 commit score: 9. Memory updated: decision — clipboard-copy only, sending is a separate
Gate-D slice; pattern — `Modal.tsx` is the canonical draft-preview container; cut — `tone`.

### Beat 9 — Handoff
```
TRANSFORMATION DELIVERED: Jacob generates a coach-ready outreach email from his profile +
                          a target school in under 60 seconds (was ~25 min in Notes).
DONE-TEST:                npm test -- outreach-email.done.test.ts && timed manual run < 60s
NEXT SLICE:               Jacob can track which coaches he emailed and when (status board).
WHAT IS STILL MISSING:    No in-app send (copy-to-clipboard only — send is Gate-D); coach
                          emails are static JSON, unverified; single template, no tone
                          options.
```

---

## THE CAPABILITY SLICE ARCHITECTURE

Hermes builds in slices, not features. Each slice:
- Delivers exactly one transformation
- Has a named done-test
- Is independently deployable (doesn't depend on the next slice)
- Can be demonstrated in under 2 minutes

**Slice sizing:** A slice that can't be demonstrated in 2 minutes is too large. Decompose.
Score it on Rubric R3 — R3 < 6 → BLOCK, split the slice.

---

## NUMERIC RUBRICS

Every qualitative gate in the arc scores 1–10. Write the number plus one sentence of
justification into the beat where it applies. No number recorded = gate not run.

### R1 — Capability Shift Score (Beat 7, check 2)
Does the user feel their ability changed?
- **2** — Code exists; the user's workflow is unchanged. They would not notice the feature
  shipped unless told.
- **5** — The user CAN do the new thing, but the old workaround is still faster or more
  trusted; they'd use the feature sometimes.
- **8** — The entry-state inability is gone. The user completes the job measurably faster or
  better and reaches for the feature unprompted.
**BLOCK below 5. WARN at 5–6. Ship target ≥ 7.**

### R2 — Done-Test Quality Score (Beat 1)
Is the done-test observable behavior or a proxy?
- **2** — "Tests pass" / "code compiles" reworded. Proves the code exists, not the capability.
- **5** — An automated test of an internal function exists, but no user-visible behavior is
  named or checked.
- **8** — A runnable command AND a user-visible action are both named with expected output;
  a stranger could run either from the spec alone.
**BLOCK below 6.**

### R3 — Slice Size Score (slice architecture)
Can the transformation be demonstrated fast?
- **2** — Demo needs environment setup, a guided tour, and more than 10 minutes. That is a
  project, not a slice.
- **5** — Demo possible in about 5 minutes with the author driving.
- **8** — A stranger can demonstrate it in under 2 minutes from the done-test line alone.
**BLOCK below 6 — decompose.**

### R4 — Commit Transformation Score (Beat 8)
Does the commit message name a capability?
- **2** — Names a code artifact: "add OutreachButton component".
- **5** — Names the feature and the user but not the change in ability: "add email generator
  for Jacob".
- **8** — Capability with the before/after implied: "enable Jacob to generate a coach-ready
  outreach email from his profile and a target school in under 60 seconds".
**WARN below 7. BLOCK below 4.**

---

## MULTI-AGENT BUILD PATTERN

When a build requires parallel work across independent slices:

```
ORCHESTRATOR (Hermes):
  - Owns the overall transformation
  - Assigns slices to workers
  - Merges after verification

WORKER AGENTS:
  - Each owns one slice
  - Each has its own done-test
  - Each writes tests first
  - Each submits with beat 6 verification attached

MERGE GATE:
  - All slices must pass their done-tests before merge
  - Integration test proves the combined transformation
  - No partial merges ("we'll fix it in the next slice")
```

---

## HERMES BUILD ANTI-PATTERNS

**The Feature Blender:** Multiple features built simultaneously, no done-test per feature, merge at the end "when everything works." Result: untestable, unverifiable, dead code shipped as a feature.

**The Test Afterthought:** Implementation first, tests written to match code after. The tests prove the code exists, not the transformation. They will pass even if the capability is broken.

**The Scope Creep Slice:** While building Feature A, notices Feature B is nearby and starts building it. Feature A's done-test becomes unclear. Both features ship incomplete.

**The Commit Message Lie:** "Add user profile improvements." What changed? What can users do now that they couldn't before? A commit message with no transformation is dead documentation.

---

## HOW THIS GETS FAKED

The anti-patterns above are bad building. These are something worse: performing the 9 beats
as motions with no substance. Five frauds and their observable tells:

1. **The retro-fitted done-test.** The done-test is written (or quietly edited) at Beat 6 or 8
   to match whatever got built. *Tell:* git history shows the spec edited after implementation
   commits; the done-test wording mirrors function names instead of user behavior.
2. **The self-review costume.** "Different perspective" is the author restating its own work in
   a reviewer voice. *Tell:* the review finds zero issues and cuts zero code; the DEAD CODE
   line is empty on a slice over 100 lines; no verifier identity is recorded.
3. **The proxy done-test.** "Done-test passes" means the unit test went green — nobody ran the
   user-visible action. *Tell:* the verify block has test-runner output but no manual-run
   transcript, timing, or screenshot; the UI path was never exercised.
4. **The phantom timer.** "Under 60 seconds" asserted, never measured. *Tell:* no timestamp
   pair, stopwatch value, or timing output anywhere in Beat 6.
5. **The memory skip.** Beat 8 claims memory was updated; nothing was written. *Tell:* the
   memory file's git blame predates the build; the handoff references decisions that appear
   nowhere in memory.

---

## GATE JSON

Each gate is a true/false check a fresh agent can evaluate without interpretation.

```json
{
  "transformation_named": "Beat 1 block exists with all 3 fields non-empty and EXIT STATE differs from ENTRY STATE. False → BLOCK Beat 4.",
  "done_test_defined": "DONE-TEST line names a runnable command or numbered manual steps; the strings 'tests pass' and 'code compiles' are absent; R2 score ≥ 6 is recorded. False → BLOCK Beat 5.",
  "tests_written_first": "Test file's first commit timestamp ≤ implementation file's first commit timestamp (git log --follow --format=%ct -- <file> | tail -1), OR a pasted RED run predates the implementation diff. False → BLOCK Beat 5.",
  "done_test_passing": "The done-test command's actual output is pasted in Beat 6 and shows the expected pass line; any timed manual action has timestamps or a stopwatch value pasted. Absent or failing → BLOCK Beat 7.",
  "review_by_different": "Beat 6 records a verifier identity (agent/session/tool) by name that differs from the Beat 5 author. Same or unrecorded → BLOCK.",
  "doctrine_gate_passed": "Beat 7 check 1 = TRUE with output pasted AND R1 score ≥ 5 written with one-sentence justification. Either missing → BLOCK.",
  "commit_in_transformation_terms": "Commit subject scores ≥ 4 on R4. Below 4 → BLOCK; below 7 → WARN.",
  "handoff_written": "All four Beat 9 fields are non-empty in the session output (or HANDOFF.md was updated this session). Missing while context > 40% → BLOCK session close."
}
```

---

## EDGE RULES

**Do NOT use this card for:**
- Bug fixes restoring a capability that previously worked — there is no new transformation.
  Fix, run the regression test, commit.
- Pure refactors, dependency bumps, config or typo changes — no user-facing ability changes.
- Throwaway spikes and prototypes explicitly built to be deleted — TDD on disposable code is
  theater.
- Infra/tooling with no human at the end of the chain — route through the standard EVOLVE
  profile instead.

**The degenerate case:** forcing transformation language onto non-transformations. "Users can
now experience a renamed environment variable" is not a capability — it is a costume. If you
have to strain to name the entry-state inability, this card does not apply. Downgrade honestly.

**Minimum viable version** (low-stakes, single-file slices — use this so the full arc doesn't
get skipped wholesale):
1. One line: ENTRY inability → EXIT ability.
2. One runnable done-test command with expected output.
3. Build it; run the done-test; paste the output.
4. Commit in transformation form (R4 ≥ 4).

---

## RECORD AFTER EVERY RUN

Log these six fields after every build — into the project's memory file
(`.claude/projects/<project>/memory/` or the repo's `.claude/memory/`) and append a one-line
entry to `docs/authored-experience/intelligence/learning-log.md` in this repo:

| Field | What to record |
|-------|----------------|
| `slice` | One-line transformation ("Jacob generates coach email <60s") |
| `done_test_result` | The command + the last line of its actual output (PASS/FAIL) |
| `capability_shift_score` | R1 score (1–10) + one-sentence justification |
| `time_to_demo_s` | Measured seconds for the manual done-test run |
| `cuts` | Dead code removed (what + why) |
| `fake_tells_seen` | Any tell from "How This Gets Faked" observed this run, or "none" |

A run with no telemetry entry didn't happen. This table is how the card self-improves:
review the log when R1 scores trend down, or the moment `fake_tells_seen` is non-empty
twice in a row.

---

## MEMORY PROTOCOL

After every build, Hermes records:
- Transformation delivered + date
- Done-test and how it was verified
- Patterns used (so the next build doesn't reinvent them)
- What was cut (so future sessions don't try to add it back without context)
- What is still missing (declared, not buried)
