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
Gate: No code until done-test is named.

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
Gate: Tests not written first = BLOCK on all downstream beats.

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

### Beat 7: DOCTRINE GATE
Three questions before merge:
1. Does the done-test pass? (YES/NO — BLOCK if NO)
2. Would a user feel their capability changed? (YES/NO — WARN if NO)
3. Is there any code present that doesn't serve the transformation? (If yes → cut)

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

## THE CAPABILITY SLICE ARCHITECTURE

Hermes builds in slices, not features. Each slice:
- Delivers exactly one transformation
- Has a named done-test
- Is independently deployable (doesn't depend on the next slice)
- Can be demonstrated in under 2 minutes

**Slice sizing:** A slice that can't be demonstrated in 2 minutes is too large. Decompose.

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

## GATE JSON

```json
{
  "transformation_named": "BLOCK if missing — cannot start Beat 4",
  "done_test_defined": "BLOCK if missing — cannot start Beat 5",
  "tests_written_first": "BLOCK if false — cannot proceed to Beat 5",
  "done_test_passing": "BLOCK if false — cannot proceed to Beat 7",
  "review_by_different": "BLOCK if same agent as author",
  "doctrine_gate_passed": "BLOCK if transformation not confirmed",
  "commit_in_transformation_terms": "WARN if commit message describes code not capability",
  "handoff_written": "BLOCK if context is above 40%"
}
```

---

## MEMORY PROTOCOL

After every build, Hermes records:
- Transformation delivered + date
- Done-test and how it was verified
- Patterns used (so the next build doesn't reinvent them)
- What was cut (so future sessions don't try to add it back without context)
- What is still missing (declared, not buried)
