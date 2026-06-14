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

Every gate below is written so a fresh agent can evaluate it true/false from artifacts alone — no interpretation, no asking participants how they feel.

#### Arc Gates
- [ ] **Stakes gate**: PASS = the Act 1 document contains at least one consequence sentence with all three of: (a) a named party who eats the cost, (b) a number, date, or quantity, (c) vocabulary the participants actually use. FAIL = any of the three is absent. ("This is important" fails all three.)
- [ ] **Midpoint win gate**: PASS = the output contract names a specific artifact or external event placed at the 40–60% mark, AND a verification method is written beside it (URL, analytics event, file hash, signed doc). FAIL = the named win is a meeting, review, or status update — or the win has no written verification method.
- [ ] **Hardest beat gate**: PASS = exactly one step in the design doc is labeled "hardest," and that label has a non-empty support field (a named person with decision authority, or a prepared script/playbook) written before the run starts. FAIL = no step labeled hardest, or the label exists with an empty support field.
- [ ] **Act 3 gate**: PASS = the output contract contains three separate lines — ship beat, integration beat, close beat — each with its own written pass/fail observable, all dated before the process begins. FAIL = any of the three lines is missing or has no observable.
- [ ] **Retrospective gate**: PASS = a retrospective entry exists in the telemetry log, dated after the close beat, containing at least one number that could only have been measured during the run. FAIL = no entry, or an entry containing zero run-measured numbers (a backfilled retro has none).

#### Load-Bearing Gates (run on every step)
- [ ] **Output exists**: PASS = the step's output field names a noun you could attach to an email — a file, a URL, a signed document, a calendar invite, a logged decision with a date. FAIL = the output field contains "discussed," "reviewed," "aligned," or "status."
- [ ] **Pass/fail defined**: PASS = the step's completion condition can be evaluated by someone outside the process using artifacts alone. FAIL = the condition requires asking a participant whether they consider it done ("done when approved" with no written approval criteria fails).
- [ ] **Dead-time gate**: PASS = zero steps whose output field references only the state of other steps. FAIL = one or more such steps exist.

#### The "Act 3 Exists" Gate
PASS = all three are true with logged evidence: (1) a ship artifact ID/URL is recorded with a date, (2) at least one action by a person OUTSIDE the process is logged with a date (they signed, replied, deployed, sent assets), (3) the Step 1 problem statement has a written yes/no answer dated after ship.

FAIL = any of the three lacks a logged artifact. The deliverable produced-and-approved-but-not-integrated state fails point (2). Approved deliverable ≠ outcome.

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

## WORKED EXAMPLE — The RIG Pre-Sales Clone Motion

The full procedure run once, end to end, on a real RIG process: scrape and rebuild a prospect's website, overlay strategy annotations, and email the rebuilt site before any signature exists. Pattern-match your own process design from this.

### Output Contract (filled)

```
ENTRY STATE     : Prospect (Ramos Landscaping, a 6-crew local services company) has never
                  heard of RIG. Their site is a 2017 WordPress theme: 11.4s mobile load,
                  no booking flow, phone number rendered inside a footer image so it can't
                  be tapped. RIG has zero relationship and a thin pipeline; a cold text
                  pitch would be deleted unread — that is the entry-state default.
EXIT STATE      : Prospect has seen a working rebuild of THEIR OWN site, replied, taken a
                  20-minute call, and either signed a $2,500 engagement or been cleanly
                  disqualified with a logged reason — within 14 days of first email.
ARC             : problem scene (their site, opened on a phone) → stakes (6 build-hours
                  sunk if unopened; their ~12 missed mobile calls/month) → early progress
                  (rebuild compiles, hero matches) → morale dip (breakpoints fight back;
                  "6 hours for someone who may never reply") → MIDPOINT WIN (prospect
                  opens the rebuilt site — tracked first visit fires) → hardest beat
                  (open → reply → booked call) → ship (signed engagement) → integrate
                  (prospect sends photos, copy, domain access) → close (Step 1 problem
                  re-asked: answered yes) → retrospective
VEHICLE         : Process
MODE            : sprint
DIRECTOR        : Mike Rodgers — owns the arc from prospect pick to signature. The build
                  itself can be delegated; the arc cannot.
NEEDLE METRIC   : open→call conversion (calls booked ÷ rebuilds opened). Open rate and
                  build-hours are telemetry, not the scoreboard.
GATES           : all VC3 gates above, scored with the rubrics below
NOT SHIPPING    : SEO audit, logo redesign, copy overhaul, hosting migration. The teaser
                  proves capability on the hero + one money page. Everything else is
                  sold on the call, not given away in the teaser.
```

### Steps (every one passes the load-bearing test)

```
Step 1 — Problem scene (Act 1, 0–5%)                              altitude −5
  Output: 1-paragraph problem statement in the prospect's words + screenshot of
          their current site on an iPhone
  Pass/fail: the statement names a lost-revenue mechanism — "a mobile customer
             cannot tap the phone number; they pinch-zoom, give up, call the
             next crew on Google"

Step 2 — Stakes beat (5–10%)                                      altitude −10 → −5
  Output: cost line written in both directions: prospect's cost (~12 missed
          mobile calls/month at ~$400 avg job) and RIG's cost (6 build-hours,
          sunk if the email is never opened)
  Pass/fail: both numbers in the prospect file before any build hour is spent

Step 3 — Frame beat (10–15%)                                      altitude +8
  Output: done-test written and dated: "signed or disqualified by [date = first
          email + 14 days]"
  Pass/fail: the date exists on the calendar

Step 4 — Scrape + rebuild (Act 2, 15–40%)                         altitude +15 at first compile
  Output: rebuilt site running locally — hero, nav, and the money page (contact/
          booking) at visual fidelity; phone number as a tap target; <2s mobile load
  Pass/fail: side-by-side screenshot of original vs rebuild, plus a Lighthouse
             mobile run showing the load-time delta
  ── morale dip lives here, ~35–50%: fonts mismatch, breakpoints fight,
     "is this worth 6 hours for someone who may never reply" ──

Step 5 — Strategy overlay (40–50%)                                altitude +10
  Output: 3 annotated callouts ON the rebuilt page
          ("this button = a booked job", "11.4s → 1.8s", "tap-to-call above the fold")
  Pass/fail: every annotation names an outcome (calls, bookings, jobs) —
             zero annotations naming features (responsive, modern, clean)

Step 6 — Send + MIDPOINT WIN (50–60%)                             altitude +20
  Output: email sent from mike@rodgersintelligence.com with the live teaser URL;
          the win = the prospect's tracked FIRST VISIT to the rebuilt site
  Pass/fail: analytics shows ≥1 visit attributable to the prospect within 72h.
             This is a real win — an action by someone outside the process —
             not a status update by the team.
  Escape hatch: no open in 72h → one follow-up; no open by day 7 → disqualify,
             close the loop early, log the run anyway.

Step 7 — Hardest beat: open → call (60–85%)                       altitude +5 during, +25 after
  Output: a booked 20-minute call
  Pass/fail: calendar invite accepted
  Support assigned IN ADVANCE: reply scripts for the 3 likely responses —
             "who are you?", "how much?", "we already have a web guy"

Step 8 — Ship beat (Act 3, 85–90%)                                altitude +22
  Output: signed engagement (typed yes + payment link clicked) OR a written
          disqualification with the stated reason
  Pass/fail: the signature artifact exists, or the DQ reason is logged

Step 9 — Integration beat (90–95%)                                altitude +25
  Output: the prospect ACTS — sends photos, copy, or domain access;
          kickoff date booked
  Pass/fail: ≥1 artifact received FROM the prospect, logged with date

Step 10 — Close + retrospective (95–100%)                         altitude +28
  Output: Step 1 problem statement re-read, answered yes/no in writing;
          telemetry block (below) filled and appended to the log
  Pass/fail: the telemetry entry exists, dated after Step 8
```

### Load-bearing audit result for this run
One step was cut at design time: "internal design review meeting" — failed the load-bearing test because the eye-check already happens in Step 4's side-by-side pass/fail. Removing it broke nothing. Step count: 10 (within the sprint cap of 12).

### Rubric scores for this design (scales below)
Stakes Aliveness 8 · Midpoint Win Reality 9 · Act 3 Closure 8 · Handoff Quality 7 · Step Liveness (lowest step) 7. No BLOCKs — cleared to run.

---

## NUMERIC RUBRICS — Score Every Qualitative Gate

Each scale is 1–10 with anchors at 2, 5, and 8. Score at design time, before the run starts. Any single BLOCK halts the design — fix it, don't run past it.

### R1 — Stakes Aliveness (BLOCK below 6)
- **2** — "This is important." Generic risk language; no named party, no number, no date.
- **5** — A real consequence is named but unquantified ("they're losing mobile customers").
- **8** — Consequence with a number AND a mechanism, in participant language ("11.4s load = the mobile caller gives up; ~12 calls/month missed; our 6 build-hours sunk if unopened").

### R2 — Midpoint Win Reality (BLOCK below 6)
- **2** — A meeting, review, or status update has been labeled the win.
- **5** — A real internal artifact (the rebuild compiles) but invisible outside the team; nobody external touched it.
- **8** — An external, observable event caused by the output, with a written verification method (the prospect's tracked first visit to the rebuilt site).

### R3 — Act 3 Closure (BLOCK below 6)
- **2** — Process ends at "approved" or "sent." Nothing integrated; Step 1 never revisited.
- **5** — Shipped, but no one outside the process has acted on the output yet.
- **8** — An outsider acted (signed, replied, sent assets, deployed) AND the Step 1 problem has a written yes/no answer dated after ship.

### R4 — Handoff (L-Cut) Quality (BLOCK below 5)
- **2** — "Please review and let me know." No named action, no deadline, no definition of done.
- **5** — Artifact handed over with context, but the next action or its deadline is missing.
- **8** — Before the handoff ends, the receiver holds: the artifact, the context, the named next action, the deadline, and the definition of done.

### R5 — Step Liveness (per step; BLOCK below 5 = cut or redesign that step)
- **2** — The step's only output is the status of other steps.
- **5** — The step produces a real decision, but consumed a meeting that an async message would have replaced.
- **8** — The step produces an artifact or decision that the next step consumes within 24 hours.

**Aggregate rule:** the process design ships to run only when R1–R4 each clear their threshold and every surviving step scores ≥5 on R5.

---

## HOW THIS GETS FAKED

The five ways this card gets performed instead of practiced, each with its observable tell.

1. **Altitude decoration.** An existing checklist gets altitude numbers painted on after the steps were already decided; the curve is drawn last, as illustration. *Tell:* the curve has no valley, or the morale dip is annotated at a step containing no hard work (e.g., "dip" placed on a scheduling step).
2. **The meeting-as-midpoint-win.** A demo meeting or status review is declared the win. *Tell:* the "win" has no artifact URL, hash, or external actor. Ask "what did anyone outside the process DO because of it?" — silence means fake.
3. **Director-in-title-only.** The project manager is renamed Director and keeps managing tasks. *Tell:* the "Director" can recite every step's status but cannot state the exit state or the midpoint win design without looking it up.
4. **The backfilled retrospective.** The retro is written at design time, or copy-pasted from the previous run, to pass the retrospective gate. *Tell:* the retro contains zero facts that could only be known after the run — no measured numbers, no dates, no surprises.
5. **The pre-softened valley.** Stakes language gets deleted in review "to keep morale up"; hard beats become optional. *Tell:* no step has an altitude below 0, and the "hardest beat" has no support or scripts assigned — because nobody actually expects it to be hard.

---

## RECORD AFTER EVERY RUN

Append one entry per run to the learning log at `docs/authored-experience/telemetry/process-runs.md`; promote patterns that repeat across 3+ runs into project memory.

| Field | What to log |
|-------|-------------|
| `run_id` | process name + subject + start date (e.g., `clone-motion/ramos/2026-06-10`) |
| `midpoint_win_arrival` | authored % mark vs actual % mark where the win landed |
| `dip_depth` | the lowest observed morale moment — what it was and at what % mark |
| `act3_closed` | yes/no, plus days from ship beat to close beat |
| `steps_cut` | count and names of steps removed at the load-bearing audit |
| `needle_result` | this run's value of the needle metric (e.g., open→call: 1/1) |

---

## EDGE RULES — When NOT to Use This Card

**Do not author an arc for:**
- A single-owner task under one day. No crew, no handoffs, no morale curve worth authoring. Use a checklist.
- A fully mechanical pipeline (CI, cron, batch jobs). No human morale in the loop — keep the gates, skip the arc.
- A process already past its midpoint. Re-authoring a running process at the 60% mark thrashes the team. Finish, run the retrospective, redesign for the NEXT run.

**The degenerate case:** the one-step process — one artifact, one pass/fail condition. Forcing a 3-act structure onto it produces theater. The pass/fail condition IS the process. Write it and go.

**Minimum viable version** (use this for low-stakes runs instead of skipping the card entirely):
1. One sentence: entry state → exit state.
2. Name the midpoint win — a real artifact or external event, placed before the hardest part.
3. Name the hardest beat and who unblocks it.
4. Define ship + close: who outside the process acts, and the date the Step 1 question gets re-asked.
5. Log the run: `run_id`, `act3_closed`, `needle_result` minimum.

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

*VC3 v2 — adds worked example (RIG pre-sales clone motion), numeric rubrics, anti-theater tells, run telemetry, edge rules, checkable gates. Inherits all rules from `00-ROOT-DOCTRINE.md`.*
