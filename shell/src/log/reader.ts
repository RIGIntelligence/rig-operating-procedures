/**
 * reader.ts — ONE decoder, two sources (EVENT-SCHEMA §7 / 06 §2.1).
 *
 * - LIVE   = tail events.jsonl as the engine appends (the engine is the producer).
 * - REPLAY = read the same finalized log from byte 0, drive the cursor with scrub.
 *
 * Same renderer, same input, same output. The shell never reads run state via a
 * second source (no RPC): "live" is just "replay that hasn't finished being
 * written." This collapses {live, replay} × {3 lenses} into one pure renderer
 * with two parameters: `cursorSeq` and `lens`.
 *
 * In the browser/dev build the source is an HTTP fetch of a recorded log
 * (public/sample-run.jsonl). Under Tauri, a read-only file-tail command supplies
 * the same bytes — same decoder, same fold, no divergence. We do not require the
 * Rust toolchain to verify, so the default path is fetch.
 */
import { decodeLog } from "./decode";
import type { RigEvent } from "./types";

export interface LoadedLog {
  events: RigEvent[];
  raw: string;
  source: string;
}

/**
 * Read a whole log from a URL (replay / initial load). Returns the decoded,
 * seq-ordered event list. Throws on a non-OK response so "no run" is honest.
 */
export async function loadLogFromUrl(url: string): Promise<LoadedLog> {
  const res = await fetch(url);
  if (!res.ok) {
    throw new Error(`failed to load event log from ${url}: HTTP ${res.status}`);
  }
  const raw = await res.text();
  return { events: decodeLog(raw), raw, source: url };
}

/** Decode an in-memory log (e.g. a dropped file or a pasted run). */
export function loadLogFromText(raw: string, source = "(memory)"): LoadedLog {
  return { events: decodeLog(raw), raw, source };
}

/**
 * Simulate the LIVE tail of a finalized log: hand events out one-at-a-time in
 * `seq` order via a callback. Used by the live-vs-whole-file determinism test
 * and by the "watch the run play" affordance. It is a pure re-emission of bytes
 * already on disk — it changes nothing and calls nothing.
 */
export function tail(
  events: RigEvent[],
  onEvent: (event: RigEvent, index: number) => void,
): void {
  const ordered = [...events].sort((a, b) => a.seq - b.seq);
  ordered.forEach((event, index) => onEvent(event, index));
}

/** The highest `seq` present in a log (the replay upper bound). */
export function maxSeq(events: RigEvent[]): number {
  return events.reduce((m, e) => (e.seq > m ? e.seq : m), 0);
}
