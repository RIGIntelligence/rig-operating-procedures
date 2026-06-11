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

Final gate before merge. Three questions:

1. **Does this deliver the promised transformation?** (done-test passes) YES/NO — BLOCK if NO
2. **Would a user feel something changed?** (not just "feature exists") YES/NO — WARN if NO  
3. **Is there any code present that doesn't serve the transformation?** If yes → cut it

---

## DONE CONTRACT

Ship only when ALL pass:
- [ ] Transformation named (entry → exit state)
- [ ] Done-test defined and passing
- [ ] Tests written BEFORE implementation
- [ ] Review by different perspective
- [ ] Doctrine gate: transformation delivered
- [ ] Memory updated with decisions + patterns

---

## GATE JSON

```json
{
  "transformation_named": "BLOCK if missing",
  "done_test_defined": "BLOCK if missing",
  "done_test_passing": "BLOCK if false",
  "tests_written_first": "BLOCK if false",
  "review_by_different": "BLOCK if false",
  "doctrine_gate": "BLOCK if transformation not delivered",
  "no_dead_code": "WARN if any code present that doesn't serve transformation"
}
```

---

## DEAD VERSION (reject this)

> "Implement the user profile page. Add name, email, avatar fields. Wire up to the API."

No transformation named. No done-test. No entry/exit state. Code ships. User opens the page. Needle: unmoved.

The dead version is a ticket. The alive version is a capability.
