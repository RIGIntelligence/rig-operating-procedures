import { jsx as _jsx, jsxs as _jsxs, Fragment as _Fragment } from "react/jsx-runtime";
const STAT_GLYPH = {
    pass: "✓",
    fail: "✕",
    error: "!",
    skip: "⊘",
    running: "",
    queued: "·",
};
export function ProofGate({ proof }) {
    if (proof.gates.length === 0) {
        return (_jsx("div", { className: "no-run", children: "no gates yet \u2014 waiting for proof.* events" }));
    }
    const inProgress = proof.gates.some((g) => g.state === "running" || g.state === "queued");
    return (_jsxs("div", { className: "proof", children: [_jsxs("div", { className: `proof-summary ${proof.sealed ? "sealed" : ""}`, children: [_jsxs("span", { className: "big", children: [proof.passed, "/", proof.total] }), _jsxs("div", { className: "lbls", children: [_jsx("div", { className: "t", children: proof.sealed
                                    ? "Gate: SEALED"
                                    : inProgress
                                        ? "Gate: IN PROGRESS"
                                        : "Gate: COMPLETE" }), _jsx("div", { className: "s", children: "\"done\" = every check PASS, hash-bound" })] }), _jsxs("div", { className: "seal", children: [_jsx("span", { className: "hh", children: proof.packetSha256 ? short(proof.packetSha256) : "unsealed" }), _jsx("span", { children: proof.sealed ? "sealed" : "not yet sealed" })] })] }), proof.gates.map((g) => (_jsx(GateRowView, { gate: g }, g.gateId)))] }));
}
function GateRowView({ gate }) {
    return (_jsxs("div", { className: `gate ${gate.state}`, children: [_jsx("span", { className: "cstat", children: STAT_GLYPH[gate.state] ?? "·" }), _jsxs("div", { children: [_jsx("div", { className: "cname", children: gate.label }), gate.detail && _jsx("div", { className: "csub", children: gate.detail })] }), _jsx("div", { className: "cexit", children: gate.exitCode !== null ? (_jsxs(_Fragment, { children: ["exit ", _jsx("b", { children: gate.exitCode })] })) : gate.state === "running" ? ("running…") : ("queued") })] }));
}
function short(h) {
    const hex = h.replace("sha256:", "");
    return `packet ${hex.slice(0, 7)}`;
}
