import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
/**
 * SentinelPane.tsx — the Sentinel continuous-QA proof engine, rendered as a
 * standalone shell pane. Unlike the three role-lenses (which fold ONE replayed
 * event log), Sentinel reads a separate live source: the `sentinel_run_history`
 * table in Supabase (append-only episodic memory of QA runs).
 *
 * The Supabase project does not exist yet — it is provisioned later via Gate-D.
 * So this pane degrades by design: with no VITE_SUPABASE_URL / _ANON_KEY it
 * renders a clear "not connected" state and issues no request. Loading and error
 * states are explicit. The shell never fabricates a verdict — it renders the
 * engine's recorded verdict, exactly like ProofGate renders the engine's gates.
 *
 * Verdict colour mapping uses existing lens tokens:
 *   met → --green (positive) · not_met → --red (negative) · blocked → --amber.
 * A guard_violations count > 0 is a hard fail and is highlighted in --red.
 */
import { useEffect, useState } from "react";
import { fetchSentinelRuns, readSentinelConfig, } from "./sentinelClient";
import "./sentinel.css";
/** Verdict → status colour class (positive / negative / warning). */
const VERDICT_TONE = {
    met: "g",
    not_met: "r",
    blocked: "a",
};
const VERDICT_LABEL = {
    met: "MET",
    not_met: "NOT MET",
    blocked: "BLOCKED",
};
export function SentinelPane() {
    const [state, setState] = useState({ phase: "idle" });
    useEffect(() => {
        const config = readSentinelConfig();
        if (!config.configured) {
            setState({ phase: "not_configured" });
            return;
        }
        const controller = new AbortController();
        setState({ phase: "loading" });
        fetchSentinelRuns(25, controller.signal).then((result) => {
            if (controller.signal.aborted)
                return;
            if (result.status === "not_configured") {
                setState({ phase: "not_configured" });
            }
            else if (result.status === "error") {
                setState({ phase: "error", message: result.message });
            }
            else {
                setState({ phase: "loaded", runs: result.runs });
            }
        });
        return () => controller.abort();
    }, []);
    return (_jsxs("section", { className: "pane sentinel-pane", "data-lens": "mission", children: [_jsxs("div", { className: "pane-hd", children: [_jsx("h2", { children: "Sentinel \u00B7 Continuous QA" }), _jsx("span", { className: "meta", children: "sentinel_run_history \u00B7 live" }), _jsx("span", { className: "spacer" }), _jsx("span", { className: "tag", children: "proof, not assertion" })] }), _jsx("div", { className: "pane-body", children: _jsx(SentinelBody, { state: state }) })] }));
}
function SentinelBody({ state }) {
    switch (state.phase) {
        case "idle":
        case "loading":
            return (_jsxs("div", { className: "no-run sentinel-loading", children: [_jsx("span", { className: "sentinel-spinner" }), " reading Sentinel QA runs\u2026"] }));
        case "not_configured":
            return (_jsxs("div", { className: "no-run", children: ["Sentinel not yet connected", _jsx("br", {}), "set ", _jsx("code", { children: "VITE_SUPABASE_URL" }), " /", " ", _jsx("code", { children: "VITE_SUPABASE_ANON_KEY" }), " to attach the QA proof feed"] }));
        case "error":
            return (_jsxs("div", { className: "no-run sentinel-error", children: ["could not reach Sentinel", _jsx("br", {}), _jsx("span", { className: "sentinel-error-detail", children: state.message })] }));
        case "loaded":
            if (state.runs.length === 0) {
                return (_jsxs("div", { className: "no-run", children: ["connected \u2014 no QA runs recorded yet", _jsx("br", {}), "Sentinel writes a row per run to sentinel_run_history"] }));
            }
            return _jsx(SentinelRuns, { runs: state.runs });
        default: {
            // exhaustiveness guard — an unhandled phase is a hard bug, not a blank pane.
            const _never = state;
            throw new Error(`unknown sentinel phase: ${String(_never)}`);
        }
    }
}
function SentinelRuns({ runs }) {
    return (_jsxs("div", { className: "sentinel", children: [_jsx(SentinelHeadline, { runs: runs }), _jsxs("div", { className: "sentinel-table", role: "table", "aria-label": "Sentinel QA runs", children: [_jsxs("div", { className: "sentinel-row sentinel-head", role: "row", children: [_jsx("span", { role: "columnheader", children: "target" }), _jsx("span", { role: "columnheader", children: "verdict" }), _jsx("span", { role: "columnheader", className: "num", children: "iter" }), _jsx("span", { role: "columnheader", className: "num", children: "bugs" }), _jsx("span", { role: "columnheader", className: "num", children: "healed" }), _jsx("span", { role: "columnheader", className: "num", children: "guard" }), _jsx("span", { role: "columnheader", children: "proof" })] }), runs.map((run) => (_jsx(SentinelRunRow, { run: run }, run.run_id)))] })] }));
}
function SentinelHeadline({ runs }) {
    const latest = runs[0];
    const metCount = runs.filter((r) => r.verdict === "met").length;
    const latestVerdict = latest?.verdict ?? null;
    const ledTone = latestVerdict ? VERDICT_TONE[latestVerdict] : "idle";
    return (_jsxs("div", { className: "statusstrip sentinel-headline", children: [_jsxs("div", { className: "stat", children: [_jsx("span", { className: `led ${ledTone}` }), _jsx("span", { className: "lbl", children: "LATEST" }), _jsx(Verdict, { verdict: latestVerdict })] }), _jsxs("div", { className: "stat", children: [_jsx("span", { className: "lbl", children: "TARGET" }), _jsx("span", { className: "val", children: latest?.target ?? "—" })] }), _jsxs("div", { className: "stat", children: [_jsx("span", { className: "lbl", children: "MET" }), _jsxs("span", { className: "val g", children: [metCount, "/", runs.length] })] }), _jsxs("div", { className: "stat", children: [_jsx("span", { className: "lbl", children: "RUNS" }), _jsx("span", { className: "val", children: runs.length })] })] }));
}
function SentinelRunRow({ run }) {
    const guardViolated = (run.guard_violations ?? 0) > 0;
    return (_jsxs("div", { className: `sentinel-row${guardViolated ? " guard-violated" : ""}`, role: "row", children: [_jsx("span", { className: "target", role: "cell", title: run.run_id, children: run.target }), _jsx("span", { role: "cell", children: _jsx(Verdict, { verdict: run.verdict }) }), _jsx("span", { className: "num", role: "cell", children: fmt(run.iterations) }), _jsx("span", { className: "num", role: "cell", children: fmt(run.bugs_confirmed) }), _jsx("span", { className: "num", role: "cell", children: fmt(run.flakes_healed) }), _jsx("span", { className: `num guard${guardViolated ? " hard-fail" : ""}`, role: "cell", title: guardViolated ? "guard violation — hard fail" : undefined, children: fmt(run.guard_violations) }), _jsx("span", { role: "cell", children: run.proof_packet_sha256 ? (_jsx("span", { className: "proof-badge sealed", title: run.proof_packet_sha256, children: "\u2713 proof sealed" })) : (_jsx("span", { className: "proof-badge unsealed", children: "unsealed" })) })] }));
}
function Verdict({ verdict }) {
    if (!verdict) {
        return _jsx("span", { className: "verdict idle", children: "\u2014" });
    }
    return (_jsx("span", { className: `verdict ${VERDICT_TONE[verdict]}`, children: VERDICT_LABEL[verdict] }));
}
/** PostgREST returns null for unpopulated numeric columns — render an em-dash. */
function fmt(n) {
    return n === null || n === undefined ? "—" : String(n);
}
