/**
 * fold.ts — the testable heart (06 §6). `(events, cursorSeq) -> ProjectionState`.
 *
 * THE binding properties (EVENT-SCHEMA §7, §8):
 *  1. Renderer purity: folding the same log live-tailed vs read-whole reaches an
 *     IDENTICAL state for the same cursorSeq.
 *  2. Lens purity: the fold takes NO `lens` parameter — switching lens re-renders
 *     the SAME ProjectionState. A lens is a pure view of this state, never a
 *     second data source. So a customer can never see a "pass" the engineer's
 *     lens would call a "fail."
 *  3. Cursor sharing: a split/dual-pane folds ONE state at ONE cursorSeq and
 *     hands it to both lenses — they agree on every seq by construction.
 */
import type { RigEvent } from "../log/types";
import type { ProjectionState } from "./types";
import { foldGraph } from "./graph";
import { foldCode, verifyAnchors } from "./code";
import { foldProvenance } from "./provenance";
import { foldProof } from "./proof";
import { foldStatus } from "./status";

/**
 * Fold the events with `seq <= cursorSeq` through all five projections.
 * Pure: same (events, cursorSeq) → deeply-equal state, regardless of how the
 * events were read (live tail or whole-file) — they are seq-ordered first.
 */
export function fold(events: RigEvent[], cursorSeq: number): ProjectionState {
  const prefix = events
    .filter((e) => e.seq <= cursorSeq)
    .sort((a, b) => a.seq - b.seq);

  const graph = foldGraph(prefix);
  const code = verifyAnchors(foldCode(prefix));
  const provenance = foldProvenance(prefix);
  const proof = foldProof(prefix);
  const { status, sourceCounts } = foldStatus(prefix);

  return {
    graph,
    code,
    provenance,
    proof,
    status,
    cursorSeq,
    sourceCounts,
  };
}

/** The full-run cursor (fold everything). */
export function foldAll(events: RigEvent[]): ProjectionState {
  const last = events.reduce((m, e) => (e.seq > m ? e.seq : m), 0);
  return fold(events, last);
}
