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
export function fold(events, cursorSeq) {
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
export function foldAll(events) {
    const last = events.reduce((m, e) => (e.seq > m ? e.seq : m), 0);
    return fold(events, last);
}
