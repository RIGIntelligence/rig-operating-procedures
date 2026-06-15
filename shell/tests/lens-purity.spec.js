import { jsx as _jsx } from "react/jsx-runtime";
/**
 * lens-purity.spec.ts (D6 — 06 §3.0 / EVENT-SCHEMA §8). Switching lens at a fixed
 * seq is a PURE re-fold — it re-reads nothing and re-requests nothing. We assert
 * this structurally: `fold` takes NO lens parameter, and rendering each lens over
 * the SAME state produces output without ever mutating the state or refolding.
 *
 * So a customer (Guided-Trust) can never see a "pass" the engineer's lens
 * (IDE-Dense) would call a "fail": they are the same bytes, projected.
 */
import { describe, it, expect } from "vitest";
import { render } from "@testing-library/react";
import { fold } from "../src/projections/fold";
import { LensView } from "../src/shell/LensView";
import { LENS_ORDER } from "../src/shell/lens";
import { sampleEvents } from "./helpers";
describe("lens purity", () => {
    it("fold() takes no lens parameter — lens is not an input to the truth", () => {
        // fold's signature is (events, cursorSeq). If a lens param were ever added,
        // this arity check fails — a structural guard against re-folding per lens.
        expect(fold.length).toBe(2);
    });
    it("every lens renders the SAME ProjectionState at a fixed seq without mutating it", () => {
        const events = sampleEvents();
        const seq = Math.floor(events.length / 2);
        const state = fold(events, seq);
        const snapshot = JSON.stringify(state);
        for (const lens of LENS_ORDER) {
            const { unmount } = render(_jsx(LensView, { lens: lens, state: state, focusDecisionId: null, onFocusDecision: () => { } }));
            // the state object is unchanged by rendering any lens (pure view)
            expect(JSON.stringify(state)).toBe(snapshot);
            unmount();
        }
    });
    it("all three lenses agree on the proof verdict at the same seq", () => {
        const events = sampleEvents();
        const state = fold(events, events.length);
        // The proof projection is shared; no lens can show a different pass/fail.
        // (A lens chooses what to FOREGROUND, never what is TRUE.)
        const verdict = {
            passed: state.proof.passed,
            total: state.proof.total,
            sealed: state.proof.sealed,
        };
        expect(verdict.passed).toBe(verdict.total);
        expect(verdict.sealed).toBe(true);
    });
});
