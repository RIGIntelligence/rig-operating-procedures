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
];
const _KIND_SET = new Set(EVENT_KINDS);
/** True iff `k` is one of the closed canonical kinds. */
export function isEventKind(k) {
    return typeof k === "string" && _KIND_SET.has(k);
}
