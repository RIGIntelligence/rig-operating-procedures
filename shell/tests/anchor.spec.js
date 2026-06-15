/**
 * anchor.spec.ts — the anchor law (EVENT-SCHEMA §4 / 06 §2.4). A CLOSED file
 * whose rendered buffer matches the engine's disk anchor reads "verified"; a
 * TAMPERED buffer reads "mismatch" → the shell shows a RED integrity alarm, NOT
 * the code. A shell that shows code it cannot anchor is lying.
 */
import { describe, it, expect } from "vitest";
import { foldCode, verifyAnchors } from "../src/projections/code";
import { sha256Anchor, sha256Hex } from "../src/log/sha256";
import { sampleEvents } from "./helpers";
describe("sha256", () => {
    it("matches known SHA-256 test vectors", () => {
        expect(sha256Hex("")).toBe("e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855");
        expect(sha256Hex("abc")).toBe("ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
    });
    it("is deterministic (same bytes → same hash)", () => {
        expect(sha256Anchor("hello\nworld")).toBe(sha256Anchor("hello\nworld"));
    });
});
describe("anchor law", () => {
    it("a faithfully-rendered closed file reads disk-verified", () => {
        const code = verifyAnchors(foldCode(sampleEvents()));
        const closed = code.files.filter((f) => !f.open && f.anchor !== null);
        expect(closed.length).toBeGreaterThan(0);
        for (const f of closed) {
            expect(f.integrity).toBe("verified");
        }
    });
    it("a TAMPERED buffer reads mismatch (integrity alarm, not code)", () => {
        // Corrupt one delta hunk in the stream — the renderer's hash will diverge
        // from the engine's anchor, which must surface as a mismatch.
        const events = sampleEvents();
        let tampered = false;
        const corrupted = events.map((e) => {
            if (!tampered && e.kind === "node.code.delta") {
                tampered = true;
                return {
                    ...e,
                    payload: {
                        ...e.payload,
                        hunk: "### TAMPERED — injected line not on disk ###",
                    },
                };
            }
            return e;
        });
        expect(tampered).toBe(true);
        const code = verifyAnchors(foldCode(corrupted));
        const closed = code.files.filter((f) => !f.open && f.anchor !== null);
        expect(closed.some((f) => f.integrity === "mismatch")).toBe(true);
    });
    it("an open (still-streaming) file is neither verified nor a mismatch", () => {
        const events = sampleEvents();
        // Truncate at the first delta, before any anchor — the file is still open.
        const firstDelta = events.find((e) => e.kind === "node.code.delta");
        const prefix = events.filter((e) => e.seq <= firstDelta.seq);
        const code = verifyAnchors(foldCode(prefix));
        expect(code.files.length).toBeGreaterThan(0);
        for (const f of code.files) {
            expect(f.integrity).toBe("streaming");
        }
    });
});
