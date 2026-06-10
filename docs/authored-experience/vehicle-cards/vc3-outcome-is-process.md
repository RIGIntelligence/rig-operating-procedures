# THE OUTCOME IS THE PROCESS — Vehicle Card 3

> Extends `00-ROOT-DOCTRINE.md`. All root doctrine rules apply.
> This card adds process-specific primitives, grammar, gates, and anti-patterns.

---

## TRANSFORMATION

**Entry State:** Team or individual begins a process uncertain and carrying friction — unclear on the end state, unsure how much it costs, possibly burned by prior processes that produced documentation instead of outcomes.
**Exit State:** Team or individual completes the process changed — the outcome is real, integrated, and felt, and they have new capability or clarity they didn't have at entry.

---

## THE ARC — Three Acts Across the Process Journey

### Act 1 — SETUP (frame the problem, set stakes)
Emotional target: **Oriented with stakes clear** (−5 to +10)
Act 1 establishes why this process exists and what it will cost to participate. It does not begin with logistics. It begins with the problem the process is designed to solve — specific, felt, with the consequence of failure made vivid.

Beat sequence:
- **Problem scene**: the exact situation that makes this process necessary; told in the language of the person doing it (altitude −5 to 0)
- **Stakes beat**: what happens if the process doesn't produce the outcome; not generic risk language, specific consequences (altitude −10)
- **Frame beat**: what the process promises, what it will ask of participants, and what "done" looks like (altitude +5 to +10)

Act 1 failure mode: beginning with the first step instead of the problem. When a process opens with logistics, participants don't know why they're there or how much it matters.

### Act 2 — CONFRONTATION (hard work, escalating difficulty)
Emotional target: **Productive struggle with midpoint wins** (+5 to +25)
Act 2 is the work. The difficulty escalates. The morale dip is inevitable — every process has a trough around the 40–60% mark where the initial momentum is gone and the end is not yet in sight.

The midpoint win is mandatory. It must arrive before the hardest part of the process. Its job is to prove progress is real and the destination is reachable.

Beat sequence:
- **Early progress beat**: first concrete output; something exists that didn't before (altitude +15)
- **Morale dip** (the inevitable valley): the hard part arrives; the problem is more complex than it appeared; the team is uncertain (altitude 0 to −5)
- **Midpoint win**: a real, tangible win that proves the process is working — not a milestone meeting, not a status update, but an actual output the team can see and touch (altitude +20)
- **Hardest beat**: the deepest technical or creative difficulty; this is where most processes fail or produce theater instead of outcome (altitude +5 to +10 during; +25 after if crossed)

### Act 3 — RESOLUTION (ship, integrate, close the loop)
Emotional target: **Completion with integration — the outcome is real** (+20 to +30)
Act 3 is the most broken act in most processes. Steps 1–9 are rigorous. Step 10 is "and then we move on." No integration. No close. No confirmation that the outcome is in the world and producing results.

A process without Act 3 produces documents, not outcomes. The deliverable was made. Nothing changed.

Beat sequence:
- **Ship beat**: the outcome leaves the process and enters the world (not just approved — deployed, sent, launched, published) (altitude +22)
- **Integration beat**: the system, workflow, or belief that the process was changing is actually changed; someone acts on the output (altitude +25)
- **Close beat**: the loop is closed; the original problem statement is revisited; has it been answered? (altitude +28)
- **Retrospective beat**: what worked, what didn't, and what the team now knows that they didn't at entry — this is the process's gift to the next iteration (altitude +25)

---

## UNIVERSAL SKELETON APPLIED

### PRIMITIVE — The Step (not the task)
A step is a beat with:
- A specific output (what exists at the end of this step that did not at the beginning)
- An emotional target (what does the participant feel completing it)
- A pass/fail condition (how do we know the step is done — not "complete," not "reviewed," but a specific artifact or decision)
- Stakes for failure (what breaks if this step is skipped or half-done)

A task is what someone does. A step is a beat in the arc that earns its place or gets cut.

Rule: Every step in the process must pass the load-bearing test — if this step were removed, would the arc break? If the answer is "we'd probably be fine," the step is dead weight. Cut it.

### ARC — Energy/Morale Curve

```
+30 |                                        * (close beat / retrospective)
+28 |                                   *---/
+25 |                         *---------/ (integration beat)
+22 |                    *---/ (ship beat)
+20 |          *---------/ (midpoint win)
+15 |   *------/ (early progress beat)
+10 |  /  (frame beat)
  0 |--\
 -5 |   * (problem scene)
-10 |    \* (stakes beat)
 -5 |     \-----* (morale dip — inevitable)
    +-------------------------------------------> process progress
    0%     20%    40%    60%    75%    90%   100%
```

Author this curve before writing the first step. The morale dip at 40–60% is not a failure — it is a structural feature of any real process. Author the midpoint win to arrive before the hardest beat. The midpoint win must be real (an actual output) not theatrical (a status meeting).

### GRAMMAR — Process-Specific Transition Rules

**Handoff = cut (L-cut rule)**
A handoff between steps or owners is a transition. Poorly authored handoffs are the #1 cause of momentum loss in processes.

L-cut handoff rule: the next owner is already in motion before the current owner exits. Concretely: the next owner has the context, the specific next action, and the output from the prior step before the handoff meeting ends. Not "please review and let me know." An L-cut handoff names the action, the deadline, and the definition of done.

**Montage: compress dead time**
Waiting, approvals, status-checking, re-explaining context, re-reading prior outputs — this is dead time. It produces no output and destroys morale. In a process arc, dead time is a flat line. Audit every process for dead time and compress it to zero or explain why it's structural.

Dead time categories to eliminate:
- Status meetings that do not produce a decision
- Approval loops with no defined criteria (reviewer doesn't know what "approve" means)
- Re-explanation of context the next owner should already have (handoff failure)
- Waiting for input from someone who was not involved in the setup scene

**Process mode = genre (sprint vs investigation vs crisis)**
A process has a genre. The genre determines pacing, expected altitude curve, and acceptable step count.

| Mode | Pacing | Curve shape | Max steps |
|------|--------|-------------|-----------|
| Sprint | Fast, daily beats | Sharp peak by week 2 | 12 |
| Investigation | Deliberate, uncertain | Long valley, slow climb | 20 |
| Crisis protocol | Compressed, triage | Immediate midpoint win required | 6 |

Applying sprint pacing to an investigation produces panic and bad output. Applying investigation pacing to a crisis protocol produces harm. Match the process mode to the problem genre before designing the steps.

### CONTRACT — Process Output Contract

```
ENTRY STATE     : [what the team/individual knows, believes, can-do at start]
EXIT STATE      : [what they know, believe, can-do at completion — specific delta]
ARC             : [problem scene → stakes → early progress → morale dip → midpoint win → hardest beat → ship → integrate → close]
VEHICLE         : Process
MODE            : [sprint | investigation | crisis | other]
DIRECTOR        : [named — the person who owns the outcome arc, not the project manager]
NEEDLE METRIC   : [process completion rate, outcome integration rate, time to close loop]
GATES           : [see explicit gates below]
NOT SHIPPING    : [what is explicitly out of scope — prevents scope creep mid-process]
```

### CREW — Process Crew

| Role | Owns | Does NOT own |
|------|------|------|
| Director | Outcome arc, output contract, midpoint win design | Task management |
| Process designer | Step design, pass/fail conditions, handoff grammar | Sprint velocity |
| Participants | Execution within authored beats | Arc judgment |
| Editor | Dead-time audit, step count reduction | Content decisions |
| QA | Gate execution, close-loop verification | Arc approval |

**Director must own the outcome arc, not the steps. A Director who manages tasks instead of outcome is a project manager — important, but not the Director role.**

**Rule: If the Director position is held by committee, the outcome arc dies. One Director per process.**

### GATES — Explicit Pass/Fail

#### Arc Gates
- [ ] **Stakes gate**: Act 1 includes a specific consequence of failure, in the participants' language. FAIL = generic risk language ("this is important") with no specific stakes.
- [ ] **Midpoint win gate**: A tangible output exists at the 40–60% mark that participants can see and touch. FAIL = midpoint win is a meeting, a review, or a status update with no concrete output.
- [ ] **Hardest beat gate**: The hardest step in the process is identified in advance, with explicit support or decision authority assigned. FAIL = hardest step arrives without preparation and is navigated on improvisation.
- [ ] **Act 3 gate**: A ship beat, integration beat, and close beat exist and are defined before the process begins. FAIL = process ends at "deliverable approved" without shipping or loop-closure.
- [ ] **Retrospective gate**: A retrospective beat is scheduled and executed; outputs are documented and fed to the next iteration. FAIL = no retrospective, or retrospective conducted but not documented.

#### Load-Bearing Gates (run on every step)
- [ ] **Output exists**: A specific artifact, decision, or state change results from this step. FAIL = step output is "discussed" or "reviewed" with no concrete deliverable.
- [ ] **Pass/fail defined**: A specific condition that constitutes completion exists, known to all participants before the step begins. FAIL = "done when it feels done" or "done when approved" without approval criteria.
- [ ] **Dead-time gate**: No step exists solely to check on other steps. FAIL = any step whose primary output is "status of other steps."

#### The "Act 3 Exists" Gate
PASS condition: At process completion, a Director-level observer can state: "The outcome is in the world, the original problem has been answered, and someone outside the process has acted on the output."

FAIL condition: The deliverable was produced and approved but not yet integrated. The loop was not closed. The original problem was not revisited. Approved deliverable ≠ outcome.

---

## DEAD vs. ALIVE — Concrete Examples

### Dead (process design)
```
Step 1: Kickoff meeting
Step 2: Research phase
Step 3: Draft deliverable
Step 4: Review and revise
Step 5: Final approval
Step 6: Handoff
```
No arc. No stakes. No midpoint win. No Act 3. "Handoff" is not an outcome — it is a step that leads to someone else's problem. Steps 1–6 produce a document. Nothing in the world changes.

### Alive (process design)
```
Step 1: Problem scene — read the brief + restate the problem in your own words
        Pass/fail: you can articulate what breaks if this isn't solved
        Altitude: −5 (stakes visible)

Step 2: Stakes beat — map the cost of failure, specific to this team/client
        Pass/fail: one-sentence consequence statement, stakeholder agrees
        Altitude: −10 → −5

Step 3: Early output — first draft exists; something is in the world
        Pass/fail: reviewable artifact, not outline or notes
        Altitude: +15

Step 4: Hardest beat — external review or adversarial critique
        Pass/fail: at least 3 substantive objections raised and answered
        Altitude: +5 (during critique) → +25 (after resolution)

Step 5: Ship — output leaves the process and enters the world
        Pass/fail: deployed/sent/published; not just approved
        Altitude: +22

Step 6: Close loop — original problem revisited; has it been answered?
        Pass/fail: yes/no answer to the problem statement from Step 1
        Altitude: +28

Retrospective: what do we now know we didn't before? Documented.
```

---

## ANTI-PATTERNS

**The Compliance Checklist**
Process designed to demonstrate that work happened, not to produce an outcome. Steps exist to be checked off. Review cycles exist to distribute accountability. No one owns the outcome arc. The deliverable is produced. Nothing changes.

**The 12-Step Theater**
Steps 1–3 and 11–12 are load-bearing. Steps 4–10 are dead time dressed as process — status meetings, progress reviews, alignment sessions. The actual work happens in the gaps between steps, not in them. The process exists to manage the perception of work.

**The Undirected Process**
No Director assigned. Outcome arc owned by everyone, which means owned by no one. Committee smooths all valleys (removes stakes language, softens hardest beats, eliminates the retrospective because "we're all busy"). The output is safe, competent, and inert.

**The Broken Act 3**
The most common failure. Process designed with rigorous steps through the hard part, then abruptly ending at "approved." No ship beat. No integration beat. No close beat. The deliverable sits in a folder. The problem it was designed to solve is still unsolved. The team considers the process complete.

**The Re-Explaining Loop**
Every handoff requires the next owner to re-read all prior outputs and re-learn context. No L-cut grammar. Each handoff resets the velocity to zero. The morale dip at 40–60% deepens because the team is exhausted by re-orientation, not by the hard work.

**The Morale-Dip Avoidance Trap**
Process redesigned repeatedly to remove the morale dip. Stakes language softened. Hard beats made optional. Valley eliminated. Result: the midpoint win means nothing (there was no valley for it to recover from). The process is comfortable and produces nothing.

---

## THE MIDPOINT WIN IS MANDATORY

Every process has a morale dip at 40–60%. This is not a design failure — it is a structural feature of all meaningful work. The initial excitement is gone. The end is not in sight. The problem is harder than it appeared. The team is uncertain.

The midpoint win must:
- Arrive before the hardest beat (not after, when it is too late)
- Be a real, tangible output (not a meeting, not an update, not a review — an artifact that exists in the world)
- Be visible to everyone on the team (shared, presented, demonstrated — not reported)
- Be genuinely earned (it must reflect real progress, not manufactured positivity)

Designing the midpoint win is the Director's most important Act 2 responsibility. It is not automatic. It does not happen by accident. You author it.

---

## COMMAND

```bash
/authored-experience process "[entry-state]" "[exit-state]" --mode [sprint|investigation|crisis]
```

Example:
```bash
/authored-experience process "team unclear on architecture, misaligned on scope, prior sprint produced nothing shippable" "architecture decided, scope locked, sprint 1 output shipped" --mode sprint
```

Pipeline: output contract → step audit (load-bearing test on every step) → dead-time audit → midpoint win design → Act 3 authoring → handoff grammar design → gate definition → Director assignment → build approval.

---

*VC3 v1. Inherits all rules from `00-ROOT-DOCTRINE.md`.*
