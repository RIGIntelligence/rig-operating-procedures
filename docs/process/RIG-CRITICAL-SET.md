# RIG Critical-Must-Work Set (3–5)

**Standing rule (Mike, 2026-06-06):** every project/mission names **3–5 capabilities that absolutely
must work** — verified, in place, working really well. It's the verified-not-counted law focused on
what must NOT fail. Now part of EVOLVE.

## Mechanism (enforced by the v1000 harness)
- **SpecPacket** declares `criticalCapabilities`: a list of **3–5**, each `{id, statement, verifyCommand}`.
- **ProofPacket** carries `criticalResults`: one per id `{id, passed, exitCode, evidenceSha256}`.
- **Seal gate:** the harness refuses to seal unless count ∈ [3,5] AND every declared capability has a
  GREEN result whose id matches. Any critical capability not proven GREEN blocks "done." (Rule
  `criticalSet` in `contracts/rig_v1000_rules.json`; `_validate_critical_set` in `checks/rig_v1000_harness.py`;
  logic in `app_studio/critical/critical_set.py`, tests `tests/test_critical_set.py`.)
- Proven non-vacuous: flip a critical result to `passed:false` → harness REJECTS ("not GREEN").

## The current set — true RIG IDE / App Studio build
| # | Critical capability | Verify | State |
|---|---------------------|--------|-------|
| 1 | Generated code compiles | G09 (`tsc --noEmit` + `vite build`) → PASS on a generated app | ✅ |
| 2 | Honest doer loop | `orchestration/tests/test_runner.py` 7/7 + planted failure → NOT-DONE | ✅ |
| 3 | Gate-D holds | outward attempt blocked + secret-scan clean | ✅ |
| 4 | Verified-not-counted | fabricated/fake-pass packet → REJECTED by `rig_v1000_harness` | ✅ |
| 5 | Cockpit boots + runs a task | `shell-theia` build 0 errors + HTTP 200 + doer widget runs a task | ⏳ shell boots; widget pending (W1 m2) |

When #5's widget lands, all five must be GREEN for the IDE mission's ProofPacket to seal.

## How to use it per mission
1. In the SpecPacket, write the 3–5 `criticalCapabilities` (the things that, if broken, sink the mission).
2. Each gets a real `verifyCommand` (a command whose exit/stdout proves it).
3. At seal, run each, record `criticalResults` (passed + evidenceSha256), and let the harness gate the seal.
