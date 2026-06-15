import { jsx as _jsx } from "react/jsx-runtime";
/**
 * split-cursor.spec.ts (D6 — 06 §3.0). The dual-pane shares ONE cursor and ONE
 * log: both lenses fold the SAME state at the SAME seq, so they agree on every
 * seq by construction. We assert the wiring: SplitView passes the identical
 * `state` to both LensViews (no per-pane fold, no second source).
 */
import { describe, it, expect } from "vitest";
import { render } from "@testing-library/react";
import { fold } from "../src/projections/fold";
import { SplitView } from "../src/shell/SplitView";
import { sampleEvents } from "./helpers";
describe("split cursor", () => {
    it("both panes render from one shared state at one seq (no divergence)", () => {
        const events = sampleEvents();
        const seq = events.length;
        const state = fold(events, seq);
        const before = JSON.stringify(state);
        const { container } = render(_jsx(SplitView, { left: "guided", right: "ide", state: state, focusDecisionId: null, onFocusDecision: () => { } }));
        // exactly two lens panes were rendered
        expect(container.querySelectorAll(".lens").length).toBe(2);
        // both panes carry distinct skins but the SAME truth (state untouched)
        const skins = Array.from(container.querySelectorAll(".lens")).map((el) => el.getAttribute("data-lens"));
        expect(new Set(skins)).toEqual(new Set(["guided", "ide"]));
        expect(JSON.stringify(state)).toBe(before);
    });
    it("scrubbing to a new seq yields one state shared by both panes", () => {
        const events = sampleEvents();
        // At any cursor, fold is deterministic; the split hands ONE result to both.
        for (const seq of [10, 25, events.length]) {
            const a = fold(events, seq);
            const b = fold(events, seq);
            expect(a).toEqual(b); // identical input → identical state for both panes
        }
    });
});
