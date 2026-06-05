/**
 * decode.ts — validate each JSONL line into a typed RigEvent.
 *
 * EVENT-SCHEMA §2.1 / §0: an unknown `kind` is a HARD error surfaced in the
 * consumer, never silently dropped (silent drop = narration-by-omission, which
 * the moat forbids). The decoder is deterministic — generated FROM the contract,
 * not hand-vibed: same bytes in → same typed events out, in any order of reads.
 */
import {
  type RigEvent,
  type EventEnvelope,
  isEventKind,
} from "./types";

export class DecodeError extends Error {
  constructor(
    message: string,
    readonly lineNumber: number,
    readonly raw: string,
  ) {
    super(message);
    this.name = "DecodeError";
  }
}

/** Required envelope keys every event must carry (§2). */
const REQUIRED_KEYS = ["v", "seq", "run_id", "ts_mono", "kind", "payload"] as const;

/**
 * Decode and validate a single JSONL line into a typed event.
 * Throws DecodeError on malformed JSON, missing envelope fields, a non-numeric
 * `seq`, or an unknown `kind` (the closed-vocabulary law).
 */
export function decodeLine(line: string, lineNumber: number): RigEvent {
  let obj: unknown;
  try {
    obj = JSON.parse(line);
  } catch (err) {
    throw new DecodeError(
      `malformed JSON on line ${lineNumber}: ${(err as Error).message}`,
      lineNumber,
      line,
    );
  }
  if (obj === null || typeof obj !== "object" || Array.isArray(obj)) {
    throw new DecodeError(
      `event on line ${lineNumber} is not a JSON object`,
      lineNumber,
      line,
    );
  }
  const rec = obj as Record<string, unknown>;

  for (const key of REQUIRED_KEYS) {
    if (!(key in rec)) {
      throw new DecodeError(
        `event on line ${lineNumber} missing required field "${key}"`,
        lineNumber,
        line,
      );
    }
  }
  if (typeof rec.seq !== "number" || !Number.isInteger(rec.seq) || rec.seq < 0) {
    throw new DecodeError(
      `event on line ${lineNumber} has invalid "seq" (must be a non-negative integer)`,
      lineNumber,
      line,
    );
  }
  // The closed-vocabulary law: unknown kind ⇒ hard error.
  if (!isEventKind(rec.kind)) {
    throw new DecodeError(
      `event on line ${lineNumber} has unknown kind "${String(rec.kind)}" ` +
        `(closed vocabulary; see EVENT-SCHEMA §3)`,
      lineNumber,
      line,
    );
  }
  if (rec.payload === null || typeof rec.payload !== "object") {
    throw new DecodeError(
      `event on line ${lineNumber} has a non-object payload`,
      lineNumber,
      line,
    );
  }
  // `node` is allowed to be null only on run.* — but the renderer tolerates null
  // everywhere and folds it as "run-level". We do not over-validate here; the
  // engine is the producer of well-formed events. The shell's only hard laws are
  // the ones above (well-formed envelope + closed kind).
  return rec as unknown as EventEnvelope;
}

/**
 * Decode an entire JSONL document into an ordered event list.
 * Blank lines are skipped (a trailing newline is not an event). The result is
 * sorted by `seq` so live-tail order and read-whole order yield IDENTICAL
 * sequences (the binding replay-determinism property — EVENT-SCHEMA §7).
 */
export function decodeLog(text: string): RigEvent[] {
  const out: RigEvent[] = [];
  const lines = text.split("\n");
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i].trim();
    if (line === "") continue;
    out.push(decodeLine(line, i + 1));
  }
  out.sort((a, b) => a.seq - b.seq);
  return out;
}
