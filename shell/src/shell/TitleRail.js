import { jsx as _jsx, jsxs as _jsxs, Fragment as _Fragment } from "react/jsx-runtime";
/**
 * TitleRail.tsx — run chip, lens switch, split toggle, export, SPECTATOR/REPLAY
 * mode, and STOP. STOP is the only enabled WRITE-path besides scrub (06 §1.3): a
 * control-plane signal to the engine, not an edit. In replay (a finished log) it
 * is disabled — there is nothing live to halt.
 */
import { LensSwitch } from "./LensSwitch";
export function TitleRail({ status, lens, splitLens, live, onSelectLens, onToggleSplit, onExport, onStop, }) {
    const halted = status.stopped;
    return (_jsxs("header", { className: "titlerail", children: [_jsxs("div", { className: "traffic", children: [_jsx("i", {}), _jsx("i", {}), _jsx("i", {})] }), _jsxs("div", { className: "brand", children: [_jsx("span", { className: "mark", children: "R" }), _jsx("b", { children: "RIG App Studio" }), _jsx("span", { className: "sub", children: "visual shell" })] }), _jsxs("div", { className: "run-chip", children: [_jsx("span", { className: "k", children: "run" }), _jsx("span", { className: "v", children: status.runId ?? "no run attached" }), status.archetype && (_jsxs(_Fragment, { children: [_jsx("span", { className: "k", children: "archetype" }), _jsx("span", { className: "v", children: status.archetype })] }))] }), _jsx("div", { className: "spacer" }), _jsx(LensSwitch, { active: lens, onSelect: onSelectLens }), _jsx("button", { className: `split-btn ${splitLens ? "on" : ""}`, onClick: onToggleSplit, title: "View two lenses at once over one shared cursor (D6 dual-pane)", children: splitLens ? "◧ SPLIT ON" : "◧ SPLIT" }), _jsx("button", { className: "export-btn", onClick: onExport, title: "Export this run as a sealed, replayable Guided-Trust artifact", children: "\u2913 EXPORT" }), _jsxs("div", { className: "mode-toggle", title: "V1 watches and replays \u2014 it does not free-form steer", children: [_jsx("button", { className: live ? "on" : "", children: "\u25CF SPECTATOR" }), _jsx("button", { className: !live ? "on" : "", children: "\u21BA REPLAY" })] }), _jsxs("button", { className: "stop-btn", onClick: onStop, disabled: !live || halted, title: live
                    ? "Halt the live engine (control signal, not an edit)"
                    : "Replay is read-only — nothing live to halt", children: [_jsx("span", { className: "sq" }), " ", halted ? "HALTED" : "STOP RUN"] })] }));
}
