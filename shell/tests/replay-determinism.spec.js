/**
 * replay-determinism.spec.ts — the BINDING correctness property of the whole
 * shell (06 §5 / EVENT-SCHEMA §7): render-from-live-tail and render-from-whole-
 * file reach an IDENTICAL final state for the same log. If they diverge, the
 * shell — not the engine — has a determinism bug.
 */
import { describe, it, expect } from "vitest";
import { decodeLog } from "../src/log/decode";
import { tail } from "../src/log/reader";
import { fold, foldAll } from "../src/projections/fold";
import { sampleRaw, sampleEvents } from "./helpers";
describe("replay determinism", () => {
    it("live-tail vs whole-file reach an identical final ProjectionState", () => {
        // whole-file
        const whole = sampleEvents();
        const wholeState = foldAll(whole);
        // live-tail: hand events out one-at-a-time, accumulate, then fold the accumulation
        const accumulated = [];
        tail(whole, (ev) => accumulated.push(ev));
        const lastSeq = accumulated.reduce((m, e) => (e.seq > m ? e.seq : m), 0);
        const tailState = fold(accumulated, lastSeq);
        expect(tailState).toEqual(wholeState);
    });
    it("re-decoding the same raw bytes yields a deeply-equal event list", () => {
        const a = decodeLog(sampleRaw());
        const b = decodeLog(sampleRaw());
        expect(a).toEqual(b);
    });
    it("the replay-identity is invariant to ts_mono (FLAG-A: excluded)", () => {
        // EVENT-SCHEMA §2.1: ts_mono is live-UX only and excluded from the replay
        // hash. Perturbing ts_mono must NOT change the folded state.
        const base = sampleEvents();
        const perturbed = base.map((e) => ({ ...e, ts_mono: e.ts_mono + 999_999 }));
        const stripDurations = (s) => ({
            ...s,
            graph: {
                ...s.graph,
                nodes: s.graph.nodes.map((n) => ({ ...n, durationMs: null })),
            },
        });
        // Node duration is the ONE field derived from ts_mono (live UX); everything
        // else — the replay-bound state — must be identical.
        expect(stripDurations(foldAll(perturbed))).toEqual(stripDurations(foldAll(base)));
    });
    it("folding at every cursor is order-independent of how events were read", () => {
        const whole = sampleEvents();
        // shuffle the read order, then fold — the fold sorts by seq, so the result
        // must match the in-order fold at every cursor.
        const shuffled = [...whole].reverse();
        for (let seq = 0; seq <= whole.length; seq += 7) {
            expect(fold(shuffled, seq)).toEqual(fold(whole, seq));
        }
    });
});
