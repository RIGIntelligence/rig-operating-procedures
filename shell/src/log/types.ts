/**
 * types.ts — the canonical typed-event vocabulary, mirrored from
 * docs/iqrsqpi/02-spec/EVENT-SCHEMA.md (MF-2 closure, 2026-06-04).
 *
 * The Python engine OWNS this schema (`app_studio/runtime/events.py`); this file
 * is the TypeScript view of it. RIG owns the schema; OTel is an export adapter.
 *
 * Law (EVENT-SCHEMA §0): the engine emits an append-only, ordered,
 * content-addressed JSONL log; every event is one of the closed, dotted-`kind`
 * types below; the shell only RENDERS these fields, never invents them. An
 * unknown `kind` at decode time is a HARD error (§2.1) — never silently dropped.
 */

// ── Closed envelope-level enums ──────────────────────────────────────────────

/** The det/prob zone (02 §1) a byte came from. REQUIRED on emitting events. */
export type Zone = "Z0" | "Z1" | "Z2" | "Z3";

/**
 * The provenance moat field (EVENT-SCHEMA §2, recovered from 05 §8). Coarse
 * origin badge — the per-decision cited source lives in `decision.emit.source`.
 */
export type Source =
  | "deterministic_template"
  | "ai_authored"
  | "vetted_oss"
  | "engine";

/** Node origin kind, rendered as the det/ai/oss badge in the graph + cards. */
export type NodeKind = "det" | "ai" | "oss";

/**
 * The CLOSED set of event kinds (EVENT-SCHEMA §3 — five families). The shell
 * exhaustively switch-matches this; anything outside it is a hard decode error.
 */
export const EVENT_KINDS = [
  // run.*
  "run.start",
  "run.gate_change",
  "run.cost",
  "run.status",
  "run.stop",
  "run.sealed",
  // node.*
  "node.enter",
  "node.exit",
  "node.kind",
  // node.code.*
  "node.code.open",
  "node.code.delta",
  "node.code.anchor",
  // decision.*
  "decision.emit",
  "decision.checklist",
  "decision.cache",
  // proof.*
  "proof.check_start",
  "proof.check_result",
  "proof.packet_seal",
] as const;

export type EventKind = (typeof EVENT_KINDS)[number];

const _KIND_SET: ReadonlySet<string> = new Set<string>(EVENT_KINDS);

/** True iff `k` is one of the closed canonical kinds. */
export function isEventKind(k: unknown): k is EventKind {
  return typeof k === "string" && _KIND_SET.has(k);
}

// ── The canonical envelope (EVENT-SCHEMA §2) ─────────────────────────────────

export interface EventEnvelope {
  /** event-schema version (RIG owns it; OTel is an export adapter). */
  v: number;
  /** monotonic, gap-free per-run counter — THE replay coordinate (lens-shared). */
  seq: number;
  /** == run_envelope.run_id. */
  run_id: string;
  /** monotonic ns since run start — NEVER wall-clock; excluded from replay hash. */
  ts_mono: number;
  /** dotted event type — closed vocabulary. */
  kind: EventKind;
  /** the build node this event belongs to (== run_envelope.current_node); null on run.* */
  node: string | null;
  /** the BuildCard that produced this node (null for run-level). §5 */
  card_id?: string | null;
  /** the det/prob zone the byte came from. REQUIRED on emitting events. */
  zone?: Zone;
  /** provenance moat: coarse origin badge. REQUIRED on emitting events. */
  source?: Source;
  /** kind-specific typed payload. */
  payload: EventPayload;
  /** sha256 of canonical(payload) — display is hash-bound to the event. */
  payload_hash?: string;
  /** hash binding payload to ON-DISK truth where applicable (§4 anchor law). */
  anchor?: string;
  /** for proof.* events: the GateResult id this binds to. */
  proof_ref?: string;
}

// ── Per-kind payload shapes (EVENT-SCHEMA §3) ────────────────────────────────

export interface RunStartPayload {
  archetype: string;
  owner: string;
  spec_hash: string;
  stack_manifest_sha: string;
}
export interface RunGateChangePayload {
  gate_id: string;
  status: string;
}
export interface RunCostPayload {
  tokens: number;
  usd?: number;
}
export interface RunStatusPayload {
  status: string;
  current_node: string | null;
  current_gate: string | null;
}
export interface RunStopPayload {
  requested_by: "shell" | "engine";
  reason: string;
}
export interface RunSealedPayload {
  packet_sha256: string;
}

export interface NodeEnterPayload {
  node: string;
  kind: NodeKind;
  /** deterministic DAG layout: the nodes this one depends on. */
  after: string[];
  title?: string;
  lane?: string;
}
export interface NodeExitPayload {
  node: string;
  status: "done" | "fail" | "skip";
  duration_mono: number;
}
export interface NodeKindPayload {
  node: string;
  kind: NodeKind;
}

export type CodeOp = "add" | "del" | "ctx";
export interface NodeCodeOpenPayload {
  path: string;
  lang: string;
}
export interface NodeCodeDeltaPayload {
  path: string;
  hunk: string;
  op: CodeOp;
  line: number;
}
export interface NodeCodeAnchorPayload {
  path: string;
  sha256: string;
}

export interface DecisionEmitPayload {
  decision_id: string;
  kind: NodeKind;
  /** the cited origin: template path + pin / OSS source + license + commit / AI cache key + model. */
  source: string;
  /** the "why this way" rationale — a fixed property of the vetted template, emitted verbatim. */
  rationale: string;
  /** the lines this decision authored (for the code↔provenance cross-link). */
  lines: number[];
  /** human-readable question this decision answers (Guided-Trust heading). */
  question?: string;
  /** short inline tag for the code hunk pill. */
  tag?: string;
}
export interface ChecklistItem {
  id: string;
  status: "ok" | "no" | "skip" | "pending";
}
export interface DecisionChecklistPayload {
  decision_id: string;
  name: string;
  /** e.g. "8/11" — rendered verbatim, never recomputed by the shell. */
  score: string;
  items: ChecklistItem[];
}
export interface DecisionCachePayload {
  decision_id: string;
  cache_key: string;
  replayed: boolean;
  /** e.g. "120/120" — the property-fuzz result. */
  property_fuzz: string;
  model?: string;
}

/** proof.check_result carries a full 04 GateResult verbatim (§4.5). */
export type GateStatus = "pass" | "fail" | "skip" | "error";
export interface GateResult {
  gate_id: string;
  status: GateStatus;
  exit_code: number;
  bound_to: string;
  tool: { name: string; version: string; digest?: string };
  stdout_sha?: string;
  stderr_sha?: string;
  /** human label for the gate row (e.g. "typecheck — mypy --strict"). */
  label?: string;
  /** sub-line detail (e.g. "0 errors · 41 files"). */
  detail?: string;
  /** true if a fail here makes the DoD AND false (blocking gate). */
  blocking?: boolean;
}
export interface ProofCheckStartPayload {
  gate_id: string;
  label?: string;
}
export type ProofCheckResultPayload = GateResult;
export interface ProofPacketSealPayload {
  packet_sha256: string;
}

export type EventPayload =
  | RunStartPayload
  | RunGateChangePayload
  | RunCostPayload
  | RunStatusPayload
  | RunStopPayload
  | RunSealedPayload
  | NodeEnterPayload
  | NodeExitPayload
  | NodeKindPayload
  | NodeCodeOpenPayload
  | NodeCodeDeltaPayload
  | NodeCodeAnchorPayload
  | DecisionEmitPayload
  | DecisionChecklistPayload
  | DecisionCachePayload
  | ProofCheckStartPayload
  | ProofCheckResultPayload
  | ProofPacketSealPayload;

/** A decoded, validated event (envelope + payload). */
export type RigEvent = EventEnvelope;
