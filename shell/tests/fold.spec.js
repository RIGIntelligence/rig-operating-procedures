/**
 * fold.spec.ts — pure-fold unit tests, per projection (AAA). The fold is the
 * testable heart: `(events, cursorSeq) -> ProjectionState`.
 */
import { describe, it, expect } from "vitest";
import { fold, foldAll } from "../src/projections/fold";
import { foldGraph } from "../src/projections/graph";
import { foldProvenance } from "../src/projections/provenance";
import { foldProof } from "../src/projections/proof";
import { sampleEvents, aiRunEvents } from "./helpers";
describe("fold — graph projection", () => {
    it("lays out nodes with lanes, kind badges, and a done count", () => {
        const state = foldAll(sampleEvents());
        expect(state.graph.totalCount).toBeGreaterThan(0);
        expect(state.graph.doneCount).toBeGreaterThan(0);
        // the run is grouped into named lanes (the set is per-archetype, from the
        // engine — we assert there IS lane structure, not specific lane names).
        const lanes = new Set(state.graph.nodes.map((n) => n.lane));
        expect(lanes.size).toBeGreaterThan(0);
        // every node carries a det/ai/oss kind
        for (const n of state.graph.nodes) {
            expect(["det", "ai", "oss"]).toContain(n.kind);
        }
    });
    it("marks a node active before its exit, done after", () => {
        const events = sampleEvents();
        const enter = events.find((e) => e.kind === "node.enter");
        const exit = events.find((e) => e.kind === "node.exit" &&
            e.payload.node ===
                enter.payload.node);
        const atEnter = foldGraph(events.filter((e) => e.seq <= enter.seq));
        const atExit = foldGraph(events.filter((e) => e.seq <= exit.seq));
        const id = enter.payload.node;
        expect(atEnter.nodes.find((n) => n.id === id).state).toBe("active");
        expect(atExit.nodes.find((n) => n.id === id).state).toBe("done");
    });
});
describe("fold — provenance projection (the moat)", () => {
    it("renders one card per decision.emit with origin + source + rationale", () => {
        // The shipped run is fully deterministic (det + oss, no AI); assert that
        // EVERY decision has a sourced origin + rationale (the moat invariant).
        const prov = foldProvenance(sampleEvents());
        expect(prov.decisions.length).toBeGreaterThanOrEqual(3);
        expect(prov.detCount).toBeGreaterThan(0);
        expect(prov.detCount + prov.aiCount + prov.ossCount).toBe(prov.decisions.length);
        for (const d of prov.decisions) {
            expect(["det", "ai", "oss"]).toContain(d.kind);
            expect(d.source).toBeTruthy();
            expect(d.rationale).toBeTruthy();
        }
    });
    it("attaches a checklist to its decision", () => {
        const prov = foldProvenance(sampleEvents());
        const withChecklist = prov.decisions.find((d) => d.checklist !== null);
        expect(withChecklist).toBeDefined();
        expect(withChecklist.checklist.score).toMatch(/\d+\/\d+/);
    });
    it("renders all three origins (det/ai/oss) on an AI-bearing run", () => {
        // The A2-style fixture exercises the AI path the shipped A1 run does not.
        const prov = foldProvenance(aiRunEvents());
        expect(prov.detCount).toBeGreaterThan(0);
        expect(prov.aiCount).toBeGreaterThan(0);
        expect(prov.ossCount).toBeGreaterThan(0);
    });
    it("attaches AI cache provenance (replayed, not re-rolled)", () => {
        const prov = foldProvenance(aiRunEvents());
        const ai = prov.decisions.find((d) => d.kind === "ai");
        expect(ai).toBeDefined();
        expect(ai.cache).not.toBeNull();
        expect(ai.cache.replayed).toBe(true);
        expect(ai.cache.propertyFuzz).toMatch(/\d+\/\d+/);
    });
});
describe("fold — proof projection (the hard-AND gate)", () => {
    it("renders gate rows with real exit codes and seals only when all pass", () => {
        const proof = foldProof(sampleEvents());
        expect(proof.total).toBeGreaterThanOrEqual(7);
        expect(proof.passed).toBe(proof.total);
        expect(proof.sealed).toBe(true);
        expect(proof.packetSha256).toBeTruthy();
        for (const g of proof.gates) {
            expect(g.exitCode).toBe(0);
            expect(g.state).toBe("pass");
        }
    });
    it("does NOT seal before the packet_seal event (hard AND)", () => {
        const events = sampleEvents();
        const seal = events.find((e) => e.kind === "proof.packet_seal");
        const before = foldProof(events.filter((e) => e.seq < seal.seq));
        expect(before.sealed).toBe(false);
    });
});
describe("fold — status projection", () => {
    it("derives det% from real events and reaches SEALED on the shipped run", () => {
        const state = foldAll(sampleEvents());
        expect(state.status.deterministicPct).not.toBeNull();
        expect(state.status.deterministicPct).toBeGreaterThan(0);
        expect(state.status.runId).toBeTruthy();
        expect(state.status.sealed).toBe(true);
    });
    it("derives cache hit-rate on an AI-bearing run", () => {
        const state = foldAll(aiRunEvents());
        expect(state.status.cacheTotal).toBeGreaterThan(0);
        expect(state.status.cacheHits).toBeGreaterThan(0);
        expect(state.status.aiSlotsFilled).toBeGreaterThan(0);
    });
});
describe("fold — cursor", () => {
    it("an empty prefix yields an empty, honest state (no run)", () => {
        const state = fold(sampleEvents(), 0);
        expect(state.graph.nodes.length).toBe(0);
        expect(state.provenance.decisions.length).toBe(0);
        expect(state.proof.gates.length).toBe(0);
    });
    it("monotonic cursor → monotonic node completion (no regressions)", () => {
        const events = sampleEvents();
        let prevDone = 0;
        for (let seq = 0; seq <= events.length; seq++) {
            const done = fold(events, seq).graph.doneCount;
            expect(done).toBeGreaterThanOrEqual(prevDone);
            prevDone = done;
        }
    });
});
