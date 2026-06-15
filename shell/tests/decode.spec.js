/**
 * decode.spec.ts — the closed-vocabulary law + envelope validation
 * (EVENT-SCHEMA §2.1). An unknown `kind` is a HARD error, never silently dropped.
 */
import { describe, it, expect } from "vitest";
import { decodeLine, decodeLog, DecodeError } from "../src/log/decode";
import { sampleRaw, sampleEvents } from "./helpers";
describe("decode", () => {
    it("decodes every line of the committed fixture without error", () => {
        const events = sampleEvents();
        expect(events.length).toBeGreaterThan(0);
        expect(events[0].kind).toBe("run.start");
    });
    it("rejects an unknown kind as a hard error (closed vocabulary)", () => {
        const line = JSON.stringify({
            v: 1,
            seq: 1,
            run_id: "x",
            ts_mono: 0,
            kind: "node.telepathy", // not in the closed set
            node: null,
            payload: {},
        });
        expect(() => decodeLine(line, 1)).toThrow(DecodeError);
        expect(() => decodeLine(line, 1)).toThrow(/unknown kind/);
    });
    it("rejects malformed JSON loudly", () => {
        expect(() => decodeLine("{not json", 3)).toThrow(DecodeError);
    });
    it("rejects an event missing a required envelope field", () => {
        const line = JSON.stringify({
            v: 1,
            seq: 1,
            run_id: "x",
            // ts_mono missing
            kind: "run.start",
            payload: {},
        });
        expect(() => decodeLine(line, 1)).toThrow(/missing required field "ts_mono"/);
    });
    it("rejects a non-integer seq", () => {
        const line = JSON.stringify({
            v: 1,
            seq: "twelve",
            run_id: "x",
            ts_mono: 0,
            kind: "run.start",
            payload: {},
        });
        expect(() => decodeLine(line, 1)).toThrow(/invalid "seq"/);
    });
    it("produces a gap-free monotonic seq sequence (EVENT-SCHEMA §2.1)", () => {
        const events = sampleEvents();
        // The engine's seq is monotonic and gap-free; the start index (0 or 1) is the
        // engine's choice — we assert the INVARIANT (consecutive +1), not a fixed base.
        for (let i = 1; i < events.length; i++) {
            expect(events[i].seq).toBe(events[i - 1].seq + 1);
        }
    });
    it("skips blank lines (a trailing newline is not an event)", () => {
        const raw = sampleRaw() + "\n\n  \n";
        const events = decodeLog(raw);
        expect(events.length).toBe(sampleEvents().length);
    });
});
