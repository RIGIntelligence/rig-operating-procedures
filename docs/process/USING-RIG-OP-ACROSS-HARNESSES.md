# Using RIG Operating Procedures in Claude, Hermes, and Codex

The OS exposes **three interfaces**, and every harness uses the same ones — only the trigger
differs. There is one source of truth (the `rigapp` CLI + the `app_studio` library); the slash
commands and harness hooks are thin wrappers.

| Interface | What it is | Who calls it |
|---|---|---|
| **`rigapp` CLI** | `rigapp mission/next/packet/doctrine/approve/doctor/energy/critical/run/deviate` | any shell — Claude Bash, Hermes, Codex |
| **`/rig-*` slash commands** | thin Markdown wrappers in `.claude/commands/` | Claude Code only |
| **`app_studio` Python library** | `process`, `energy`, `deviate`, `mission`, `contracts.v1`, `process.engines` | any Python caller — Hermes tools, Codex scripts |

Install once so every harness can reach it:
```bash
cd ~/rig-app-studio && pip install -e .     # exposes `rigapp` + `app_studio` on PATH/PYTHONPATH
```

---

## The one mental model (true in all three harnesses)

**The packet chain is the only executable path.** A unit of work is a *mission* — a directory of
typed packets sealed in order, hash-chained, gated. Nothing "done" without a sealed ProofPacket.

```
I1 Intent → Q⇄R grill-loop(≥3) → S Spec → CPS(3-5 critical) → Q(energy) → P Proof → I2 Integrate
            └ GLIM      ESC        SPECTRA   identify_critical   score_energy  harness   Gate-D
```

- **Generate** a packet with an engine (`app_studio.process.engines`), **seal** it
  (`rigapp packet seal`, guard-checked + append-only), **enforce** the whole chain
  (`rigapp run full` → harness PASS + verifying hash chain).
- **Quality** has two honest gates in two domains: `energy` (Calibration-v2, skewed counts) and
  `deviate` (40-engine DES, bounded quality scores). Neither substitutes for the other.
- **Outward actions** (push/deploy/send) need a typed `APPROVE <missionId>` — Gate-D, no bypass.

---

## 1. Claude Code

**Primary: slash commands** (each spins up its process and prints the next legal action):

| Command | Does |
|---|---|
| `/ultraplan` | runs the full IQRSQPI v3 loop (`rigapp run full`) |
| `/rig-mission` | re-anchor: `rigapp mission status` + `rigapp next` |
| `/rig-critical` | Critical Process Spotlight (identify + visual-proof prove) |
| `/rig-energy` | Calibration-v2 energy gate |
| `/rig-deviate` | 40-engine Deviate System quality gate |
| `/rig-approve` | Gate-D typed approval |
| `/rig-proof` | seal/verify ProofPacket |
| `/rig-doctor` | enforcement-OS health check |

**Typical Claude session:**
```
/rig-doctor                       # confirm the OS is healthy
/ultraplan --dir missions/m1      # drive the mission through the loop
# loop blocks at the first failing gate; fix; re-run; seal on green
```

**Claude as the GENERATE side:** Claude writes packet content; the engines validate it.
```python
from app_studio.process.engines import spectra_generate
from app_studio.mission import Mission
m = Mission("missions/m1")
m.seal_packet(spectra_generate(mission_id="m1", acceptance_criteria=[...],
                               deterministic=[...], agentic=[...], critical_capabilities=[...]))
```

**Code-review gate:** before Claude calls work "done", run `rigapp deviate score` (artifact
quality) + `rigapp doctrine lint --dir <mission>` (chain legality). A red gate blocks the claim.

---

## 2. Hermes

Hermes is the orchestrator — it calls the OS at lifecycle moments via **hooks that shell out to
`rigapp` or import `app_studio`** (Master Build Card §6). Wire these:

| Hook | Trigger | Call |
|---|---|---|
| `completion_scorer` | every mission-packet completion | `rigapp deviate score --features <artifact.json> --mode doctrine` → attach scorecard |
| `circuit_breaker` | pre-integration | `rigapp run full --dir <m>` (or `app_studio.deviate.run_des`); block if any L3 physics gate fails or RIG-L < tier min |
| `adversarial_review` | tier ≥ published | spawn an INDEPENDENT reviewer persona (never self-review); feed its features to `run_des` |
| `cron` (weekly) | scheduled | recalibrate the DES generic baseline + the energy frozen baseline (`freeze_baseline`) |
| `kanban_event` | skill-promotion candidate | `run_des(..., mode="doctrine")`; promote only if RIG-L ≥ 5 |

**Hermes calling pattern (Python tool):**
```python
from app_studio.deviate import run_des
res = run_des(features_by_engine, mission_id=mid, tier="published", mode="doctrine")
if not res.ok:                       # physics short-circuit OR RIG-L below tier
    hermes.block(res.weakest_gate, res.detail)
```

**Hermes as the loop driver:** Hermes can run `rigapp run full --dir <m> --serve <built_app_dir>`
to drive a mission to a *real* verified seal (the `--serve` path captures a live browser visual
proof for each critical process). Exit 0 = sealed; 81 = visual proof uncapturable (honest
non-pass); 1 = a gate failed.

---

## 3. Codex

Codex (OpenAI CLI) uses the same CLI + library — it has shell + Python. Two roles:

**As an independent reviewer** (the card mandates the Adversarial Reviewer be a *different* agent
than the author — Codex is ideal):
```bash
# Codex reviews a mission Claude built, independently:
rigapp doctrine lint --dir missions/m1          # chain legality (D1-D8)
rigapp deviate score --features artifact.json --tier published --mode doctrine
rigapp packet verify --dir missions/m1          # harness + hash chain
```
A red from Codex blocks the merge — independence is the point (no self-review).

**As a build agent:** Codex generates packet content + seals via the same library calls as Claude
(§1). The guard + harness enforce the chain regardless of which agent produced the bytes — that is
the OS's value: **the gate doesn't trust the author, it verifies the artifact.**

---

## Cross-harness contract (why this works everywhere)

1. **One enforcement core.** `rigapp` + `app_studio` are the only logic; every harness wraps them.
   A mission sealed by Claude verifies identically when Codex or Hermes runs `rigapp packet verify`.
2. **Verified, not trusted.** The guard (fail-closed stage order), the hash chain (tamper → RED),
   the harness (grill ≥3, critical all-GREEN), and the two quality gates don't care which agent ran
   — they check the bytes. Cross-harness drift is impossible because the proof is content-bound.
3. **Gate-D is universal.** No harness can push/deploy/send without a typed `APPROVE <missionId>`.
   The outward boundary is the same in Claude, Hermes, and Codex.
4. **Honest non-pass everywhere.** A gate that can't run (no browser for visual proof, no toolchain)
   reports a DISTINCT unavailable status (exit 81 / `*_UNAVAILABLE`), never a fake green — in every
   harness.

**Rule of thumb:** Claude and Codex are *agents* that GENERATE and REVIEW; Hermes is the
*orchestrator* that calls the gates at lifecycle moments; the OS is the *substrate* all three trust
because it verifies rather than believes.
