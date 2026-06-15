export const meta = {
  name: 'sentinel-harness',
  description: 'Goal-locked converge loop: run Sentinel QA against impacted flows, classify bug|flake|drift, heal-but-never-hide, and loop until the done-test is proven with a real artifact or caps/STOP-gates fire.',
  whenToUse: 'Autonomous or large-suite Sentinel runs where you want a deterministic converge-until-proven loop with parallel flow fan-out and a token budget. Launch from /sentinel-harness --workflow, passing the goal-card.json as args.',
  phases: [
    { title: 'Lock', detail: 'normalize goal -> Goal Card; intake intent' },
    { title: 'Plan', detail: 'diff -> impacted flows (codegraph_impact) ranked by risk' },
    { title: 'Converge', detail: 'pipeline per flow: exercise -> observe -> classify/heal/verify; EVAL vs done-test; loop' },
    { title: 'Seal', detail: 'write GOAL-RESULT.md, arm Gate-D, list parked + next action' },
  ],
}

// This engine DRIVES the Sentinel doctrine; it does not re-spell it.
const DOCTRINE = '~/.claude/commands/sentinel.md'

// ---------- structured-output schemas ----------
const CARD_SCHEMA = {
  type: 'object',
  required: ['goal', 'done_test', 'target'],
  properties: {
    goal: { type: 'string' },
    done_test: { type: 'string', description: 'observable proof in buyer/outcome terms, not a count' },
    target: { type: 'string', description: 'pr:<n> | path:<dir> | running-app' },
    out_of_scope: { type: 'array', items: { type: 'string' } },
    gate_d: { type: 'string', enum: ['merge', 'deploy', 'none'] },
    max_iters: { type: 'number' },
  },
}

const PLAN_SCHEMA = {
  type: 'object',
  required: ['flows'],
  properties: {
    intent_summary: { type: 'string' },
    flows: {
      type: 'array',
      items: {
        type: 'object',
        required: ['id', 'surface', 'type', 'risk'],
        properties: {
          id: { type: 'string' },
          surface: { type: 'string' },
          type: { type: 'string', enum: ['UI', 'API', 'E2E', 'visual', 'a11y', 'mobile'] },
          risk: { type: 'string', enum: ['high', 'medium', 'low'] },
          why_impacted: { type: 'string' },
        },
      },
    },
    coverage_note: { type: 'string', description: 'what was deliberately NOT planned/covered' },
  },
}

const OBS_SCHEMA = {
  type: 'object',
  required: ['flow_id', 'outcome'],
  properties: {
    flow_id: { type: 'string' },
    outcome: { type: 'string', enum: ['pass', 'fail', 'error'] },
    artifact_path: { type: 'string', description: 'video/screenshot/trace path under .sentinel/runs' },
    console_errors: { type: 'array', items: { type: 'string' } },
    network_anomalies: { type: 'array', items: { type: 'string' } },
    retry_outcomes: { type: 'array', items: { type: 'string' }, description: 'result of up to 3 re-runs (for variance)' },
  },
}

const VERDICT_SCHEMA = {
  type: 'object',
  required: ['flow_id', 'classification', 'guard_violation'],
  properties: {
    flow_id: { type: 'string' },
    classification: { type: 'string', enum: ['pass', 'bug', 'flake', 'drift'] },
    evidence: { type: 'string', description: 'which signal decided it: retry-variance | selector-entropy | network | env-delta | assertion-delta' },
    healed: { type: 'boolean', description: 'true if selectors/waits/data were repaired' },
    guard_violation: { type: 'boolean', description: 'TRUE if making it pass would require changing an assertion — this is a real bug, never heal it' },
    patch: { type: 'string', description: 'structured fix: file, line, change (empty if pass)' },
  },
}

const EVAL_SCHEMA = {
  type: 'object',
  required: ['met', 'guard_violations', 'confirmed_bugs'],
  properties: {
    met: { type: 'boolean', description: 'true ONLY if a proof artifact demonstrates the done-test AND confirmed in-scope bugs == 0 AND guard violations == 0' },
    guard_violations: { type: 'number' },
    confirmed_bugs: { type: 'number' },
    proof_path: { type: 'string' },
    blocking_decision: { type: 'string', description: 'non-empty if a STOP-gate fired (real-bug-needs-decision | foundational-question | infra-two-strikes); empty otherwise' },
    recheck_flow_ids: { type: 'array', items: { type: 'string' }, description: 'flows to re-run next iteration after patching' },
    patches: { type: 'array', items: { type: 'string' } },
  },
}

const SEAL_SCHEMA = {
  type: 'object',
  required: ['result', 'summary'],
  properties: {
    result: { type: 'string', enum: ['MET', 'NOT_MET', 'BLOCKED'] },
    proof_path: { type: 'string' },
    gate_d_state: { type: 'string', enum: ['armed-awaiting-approve', 'approved', 'n/a'] },
    parked: { type: 'array', items: { type: 'string' } },
    next_action: { type: 'string' },
    summary: { type: 'string' },
  },
}

// ---------- 0. LOCK — resolve the Goal Card ----------
phase('Lock')
let card = args && args.goal ? args : null
if (!card) {
  card = await agent(
    `Read .sentinel/goal-card.json in the target repo if it exists; otherwise infer a Goal Card from the latest diff and any docs/SPEC.md or PRD. ` +
    `Follow ${DOCTRINE} Phase 1 (Intake) to normalize intent. The done_test MUST be in buyer/outcome terms, not a count. Return the Goal Card.`,
    { schema: CARD_SCHEMA, phase: 'Lock' }
  )
}
log(`GOAL: ${card.goal}`)
log(`DONE-TEST: ${card.done_test}`)
const maxIters = card.max_iters || 3
const gateD = card.gate_d || 'none'

// ---------- 1. PLAN — impacted flows ----------
phase('Plan')
const plan = await agent(
  `Follow ${DOCTRINE} Phase 2 (Planner) for target "${card.target}". Use codegraph_impact / codegraph_callers on the changed symbols to map the diff out to user-facing flows, plus a shallow live crawl for unreachable surfaces. ` +
  `Rank impacted flows by blast-radius x coverage-gap. State what you deliberately did NOT cover. Return the ranked flow plan.`,
  { schema: PLAN_SCHEMA, phase: 'Plan' }
)
let flows = (plan.flows || []).filter(Boolean)
if (plan.coverage_note) log(`COVERAGE GAP (declared): ${plan.coverage_note}`)
if (!flows.length) {
  return { card, result: 'BLOCKED', reason: 'Planner found no impacted flows — nothing to prove. Re-check the diff/target.' }
}

// ---------- 2. CONVERGE — loop until proven / capped / STOP-gate ----------
phase('Converge')
const history = []
let iter = 0
let met = false
let lastEval = null

while (!met && iter < maxIters && (!budget.total || budget.remaining() > 60000)) {
  iter++
  log(`iter ${iter}/${maxIters} — exercising ${flows.length} flow(s); ${budget.total ? Math.round(budget.remaining() / 1000) + 'k tok left' : 'no budget cap'}`)

  // pipeline: each flow runs exercise -> classify independently (no barrier)
  const verdicts = (await pipeline(
    flows,
    (f) => agent(
      `Follow ${DOCTRINE} Phase 3 (Executor): exercise flow "${f.id}" (${f.surface}, ${f.type}) on target "${card.target}" in an isolated dev-server + browser-MCP session. ` +
      `Use mocked auth, never real secrets. Re-run up to 3x to measure retry variance. Capture video/screenshot/console/network under .sentinel/runs/. Return raw observations.`,
      { label: `exec:${f.id}`, phase: 'Converge', schema: OBS_SCHEMA }
    ),
    (obs, f) => agent(
      `Follow ${DOCTRINE} Phase 4 (Oracle): classify flow "${f.id}" as pass|bug|flake|drift from these observations: ${JSON.stringify(obs)}. ` +
      `Weight signals: retry-variance, selector-entropy, network-nondeterminism, env-delta, assertion-delta. ` +
      `Heal selectors/waits/data ONLY. HARD RULE: if making it pass would require weakening/removing/relaxing an assertion, do NOT heal — set guard_violation=true and classify as bug. Return the verdict.`,
      { label: `oracle:${f.id}`, phase: 'Converge', schema: VERDICT_SCHEMA }
    )
  )).filter(Boolean)

  // EVAL vs the done-test (verified, not counted)
  lastEval = await agent(
    `Follow ${DOCTRINE} Phase 5 (Reporter) EVAL. Done-test: "${card.done_test}". Flow verdicts: ${JSON.stringify(verdicts)}. ` +
    `Set met=true ONLY if a real proof artifact demonstrates the done-test, confirmed in-scope bugs == 0, and assertion-guard violations == 0. ` +
    `If any verdict has guard_violation=true OR a confirmed bug changes intended behavior, set blocking_decision and do NOT mark met. ` +
    `Otherwise return structured patches for auto-fixable flakes/drift and the flow ids to re-check next iteration.`,
    { schema: EVAL_SCHEMA, phase: 'Converge' }
  )

  history.push({
    iter,
    met: lastEval.met,
    confirmed_bugs: lastEval.confirmed_bugs,
    guard_violations: lastEval.guard_violations,
    blocking_decision: lastEval.blocking_decision || '',
  })

  if (lastEval.guard_violations > 0 || (lastEval.blocking_decision && lastEval.blocking_decision.length)) {
    log(`STOP-gate fired: ${lastEval.blocking_decision || 'assertion-guard violation'} — handing decision to the human.`)
    break
  }
  if (lastEval.met) { met = true; break }

  // apply patches (test/env fixes; non-behavioral bug fixes) then re-run the affected subset
  if (lastEval.patches && lastEval.patches.length) {
    await agent(
      `Apply these structured patches to the working tree (test/env/selector/wait/data fixes, and non-behavioral bug fixes only — never edit an assertion to force green): ${JSON.stringify(lastEval.patches)}. Report what you changed.`,
      { label: `patch:iter${iter}`, phase: 'Converge' }
    )
  }
  if (lastEval.recheck_flow_ids && lastEval.recheck_flow_ids.length) {
    flows = flows.filter((f) => lastEval.recheck_flow_ids.includes(f.id))
  }
}

// ---------- 3. SEAL — close against the card ----------
phase('Seal')
const stopReason = met
  ? 'done-test met'
  : (lastEval && (lastEval.guard_violations > 0 || lastEval.blocking_decision))
    ? `STOP-gate: ${lastEval.blocking_decision || 'assertion-guard violation'}`
    : iter >= maxIters
      ? `iteration cap (${maxIters}) reached`
      : 'token budget exhausted'

const seal = await agent(
  `Follow ${DOCTRINE} Phase 5 (Reporter): write .sentinel/GOAL-RESULT.md and report it. ` +
  `Goal: "${card.goal}". Done-test: "${card.done_test}". Loop ended because: ${stopReason}. Iteration history: ${JSON.stringify(history)}. ` +
  `Result MET only if the done-test was proven with an artifact — never on a count. ` +
  `Gate-D = "${gateD}": if not "none" and the goal implies merge/deploy, ARM Gate-D and DO NOT merge/deploy — require a typed APPROVE. ` +
  `List parked/uncovered flows (${JSON.stringify(plan.coverage_note || '')}) and the single highest-leverage next action.`,
  { schema: SEAL_SCHEMA, phase: 'Seal' }
)

return {
  goal: card.goal,
  done_test: card.done_test,
  met,
  stopReason,
  iterations: history,
  proof_path: seal.proof_path || (lastEval && lastEval.proof_path) || null,
  gate_d_state: seal.gate_d_state,
  parked: seal.parked || [],
  next_action: seal.next_action,
  result: seal.result,
}
