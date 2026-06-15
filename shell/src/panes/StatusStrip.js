import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
export function StatusStrip({ status }) {
    const ledClass = status.stopped
        ? "idle"
        : status.sealed
            ? "g"
            : "a";
    const stateClass = status.sealed ? "g" : status.stopped ? "" : "a";
    return (_jsxs("div", { className: "statusstrip", children: [_jsxs("div", { className: "stat", children: [_jsx("span", { className: `led ${ledClass}` }), _jsx("span", { className: "lbl", children: "STATE" }), _jsx("span", { className: `val ${stateClass}`, children: status.status })] }), _jsxs("div", { className: "stat", children: [_jsx("span", { className: "lbl", children: "NODE" }), _jsx("span", { className: "val", children: status.currentNode ?? "—" })] }), _jsxs("div", { className: "stat", children: [_jsx("span", { className: "lbl", children: "DETERMINISTIC" }), _jsx("span", { className: "val g", children: status.deterministicPct !== null
                            ? `${status.deterministicPct}%`
                            : "—" })] }), _jsxs("div", { className: "stat", children: [_jsx("span", { className: "lbl", children: "AI SLOTS" }), _jsxs("span", { className: "val", children: [status.aiSlotsFilled, " filled"] })] }), _jsxs("div", { className: "stat", children: [_jsx("span", { className: "lbl", children: "CACHE" }), _jsx("span", { className: "val g", children: status.cacheTotal > 0
                            ? `HIT ${status.cacheHits}/${status.cacheTotal}`
                            : "—" })] }), _jsxs("div", { className: "stat", children: [_jsx("span", { className: "lbl", children: "TOKENS" }), _jsx("span", { className: "val", children: status.tokens })] })] }));
}
