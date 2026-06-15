import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
export function CodeView({ code, path, showHunkControls = false, focusDecisionId = null, showTabs = true, }) {
    if (code.files.length === 0) {
        return (_jsx("div", { className: "no-run", children: "no code yet \u2014 waiting for node.code.* events" }));
    }
    const activePath = path ?? code.activePath ?? code.files[0].path;
    const file = code.files.find((f) => f.path === activePath) ?? code.files[0];
    return (_jsxs("div", { className: "codeview", children: [showTabs && (_jsx("div", { className: "tabstrip", children: code.files.map((f) => (_jsx("div", { className: `tab ${f.path === file.path ? "on" : ""}`, children: basename(f.path) }, f.path))) })), _jsxs("div", { className: "code-pathbar", children: [file.path.split("/").map((seg, i, arr) => (_jsxs("span", { className: i === arr.length - 1 ? "cur" : "", children: [seg, i < arr.length - 1 ? " / " : ""] }, i))), _jsx("span", { className: "spacer" }), _jsx("span", { className: "hunk-pill", children: file.lang })] }), file.integrity === "mismatch" ? (_jsxs("div", { className: "integrity-alarm", children: ["\u26A0 INTEGRITY ALARM \u2014 rendered buffer does NOT match the engine's disk anchor for ", file.path, ".", _jsx("br", {}), "engine anchor: ", short(file.anchor), " \u00B7 renderer: ", short(file.rendererHash), _jsx("br", {}), "The shell refuses to display code it cannot anchor."] })) : (_jsx("div", { className: "codewrap", children: _jsx("pre", { className: "code", children: file.lines.map((l, i) => (_jsx(Line, { op: l.op, line: l.line, text: l.text, tag: l.decisionId, focused: focusDecisionId !== null && l.decisionId === focusDecisionId, showControls: showHunkControls }, i))) }) })), _jsx(AnchorFoot, { file: file })] }));
}
function Line({ op, line, text, tag, focused, showControls, }) {
    const sign = op === "add" ? "+" : op === "del" ? "-" : " ";
    return (_jsxs("span", { className: `ln ${op} ${focused ? "focused" : ""}`, children: [_jsx("span", { className: "gut", children: line }), _jsx("span", { className: "sign", children: sign }), _jsxs("span", { className: "src", children: [text || " ", tag && op === "add" ? _jsx("span", { className: "hunk-pill", children: tag }) : null, showControls && op === "add" ? (_jsxs("span", { className: "hunk-controls", title: "Spectator mode \u2014 accept/reject is replay-only", children: [_jsx("button", { disabled: true, "aria-disabled": "true", children: "accept" }), _jsx("button", { disabled: true, "aria-disabled": "true", children: "reject" })] })) : null] })] }));
}
function AnchorFoot({ file }) {
    const label = file.integrity === "verified"
        ? `disk-verified · ${short(file.anchor)}`
        : file.integrity === "mismatch"
            ? `INTEGRITY MISMATCH · ${short(file.anchor)}`
            : "streaming · not yet anchored";
    return (_jsx("div", { className: "code-foot", children: _jsxs("span", { className: `hash ${file.integrity}`, children: [file.integrity === "verified"
                    ? "✓ "
                    : file.integrity === "mismatch"
                        ? "✕ "
                        : "● ", label] }) }));
}
function basename(path) {
    return path.split("/").pop() ?? path;
}
function short(h) {
    if (!h)
        return "—";
    const hex = h.replace("sha256:", "");
    return `sha256:${hex.slice(0, 8)}…`;
}
