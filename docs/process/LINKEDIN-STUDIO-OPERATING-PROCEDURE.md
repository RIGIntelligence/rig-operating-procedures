# LINKEDIN-STUDIO — Operating Procedure (RIG OP doctrine)

> **Canonical RIG operating procedure for the LinkedIn Studio.** Governs how we run
> Mike's LinkedIn job-search + outreach. Runnable code + tests live in the source repo
> `rig-linkedin-studio` (branch `feat/luca-job-automation`) at
> `docs/RIG_OP_LINKEDIN_STUDIO.md` (kept in sync with this file). Companion docs there:
> `luca/REFERRAL_ENGINE_RUNBOOK.md`, `REFERRAL_ENGINE_PLAN.md`, `REFERRAL_ENGINE_LESSONS.md`.
> Aligns with: INTENT, NORTH-STAR-LOCK, GATE-D, PROOF-OR-IT-DIDNT-HAPPEN,
> ADVERSARIAL-VERIFICATION, QUALITY-AND-DEBT.

## 0. Mission (North Star)
**Get Mike into interviews for AI-leadership roles.** Metric = *conversations with hiring
managers/recruiters → interviews*. Volume (connects, drafts) is telemetry, not the score.

## 1. Capabilities (source repo `rig-linkedin-studio`)
| Capability | Entry point | State |
|---|---|---|
| Pull Mike's full 1st-degree network (UNCAPPED) | `scripts/pull_own_connections.py` | ✅ |
| Rank own network by relevance to a target | `studio/engines/relevance_ranking.py` | ✅ |
| Draft warm-intro asks (Anthropic) | `studio/engines/warm_intro.py` + `studio/llm.py` | ✅ |
| Own-network referral bridge | `studio/engines/connector_discovery.py` | ✅ |
| Outreach guards (unique / pace / Gate-D) | `studio/engines/outreach_orchestrator.py` | ✅ |
| Goal-harness batch → review queue + ProofPacket | `scripts/referral_harness.py` | ✅ |
| Operator console (front + back) | `dashboard/server.py` → `/referral` | ✅ |
| Health-check goal-loop (11 regression gates) | `scripts/referral_healthcheck.py` | ✅ |
| Armed DM send (Gate-D) | `scripts/send_referral_batch.py` | ⚠️ DOM-fragile, manual default |

## 2. Standing loop
```
1. HEALTH   referral_healthcheck.py        → GREEN or fix (blocks ship)
2. NETWORK  pull_own_connections.py        → own_connections.csv (weekly)
3. TARGETS  build targets.json from luca/data/hiring_managers.json
4. BATCH    referral_harness.py (dry-run)  → REVIEW_QUEUE_*.md  (or operator console /referral)
5. VERIFY+SEND  human confirms referrer is AT the company → personalize → send → mark
6. LOG      every action → a row in the tracker (no row = it didn't happen)
```

## 3. Hard rules (doctrine)
- **Mutual-scrape is a dead end** — a target's connections are account-capped (~1) on a
  free account; never rebuild it. Use Mike's OWN (uncapped) network.
- **Only insiders refer** — relevance ≠ referral; company-match tier floor 0.45. No
  fabrication: below threshold → no draft.
- **Gate-D** — dry-run default everywhere; a send needs explicit arm AND not-dry-run, fails
  closed. Pacing gates only real sends, not drafting.
- **Human-in-loop send** — title-matching is fallible ("Salesforce Certified"); every draft
  is VERIFY-flagged; a human confirms + sends. ≤25 connects/day.
- **No fake success** — report an observable effect (composer cleared) or it didn't send.
- **Keys & paths are config** — provider chain (Anthropic→Ollama→OpenRouter), file-relative paths.
- **Verify the tree, not the report** — confirm targets/data are real before any outward action.

## 4. Regression prevention = DoneContract
`scripts/referral_healthcheck.py` is an 11-gate goal-loop; each gate is a lesson. **GREEN or
it's a regression — don't ship.** A capability is "done" only when its gate is GREEN and a
real ProofPacket (`luca/proof/`) exists. Kept GREEN in CI (`tests/test_referral_healthcheck.py`,
`tests/test_referral_dashboard.py`).

## 5. How new Studio capabilities join RIG OP
Every new capability ships with: **a test + a health-check gate (if it has an invariant) +
a runbook line + an operator-console surface (if a human runs it) + a ProofPacket**. Outward
actions are Gate-D: dry-run + review queue first, human arms. Update the capability table
here and in the source repo's `docs/RIG_OP_LINKEDIN_STUDIO.md` when capabilities change.
