import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
const BADGE_LABEL = {
    det: "deterministic template",
    ai: "AI-authored · cached",
    oss: "vetted OSS",
};
export function DecisionCard({ decision, focused = false, showQuestion = false, onFocus, }) {
    return (_jsxs("div", { className: `decision ${decision.kind} ${focused ? "focused" : ""}`, onClick: () => onFocus?.(decision.decisionId), role: onFocus ? "button" : undefined, tabIndex: onFocus ? 0 : undefined, onKeyDown: (e) => {
            if (onFocus && (e.key === "Enter" || e.key === " ")) {
                e.preventDefault();
                onFocus(decision.decisionId);
            }
        }, children: [_jsx("div", { className: "rail" }), _jsxs("div", { className: "body", children: [_jsxs("div", { className: "dec-top", children: [_jsx("span", { className: "dec-title", children: showQuestion && decision.question
                                    ? decision.question
                                    : decision.tag ?? decision.decisionId }), _jsxs("span", { className: `prov-badge ${decision.kind}`, children: [_jsx("span", { className: "pb-dot" }), BADGE_LABEL[decision.kind] ?? decision.kind] })] }), decision.source && (_jsxs("div", { className: "dec-src", children: ["source: ", _jsx("b", { children: decision.source })] })), decision.rationale && (_jsxs("div", { className: "dec-why", children: [_jsx("span", { className: "em", children: "Why:" }), " ", decision.rationale] })), decision.checklist && (_jsx(Checklist, { checklist: decision.checklist })), decision.cache && (_jsxs("div", { className: "dec-cache", children: ["cache ", decision.cache.cacheKey, " \u2192", " ", decision.cache.replayed ? "replayed, not re-rolled" : "re-rolled", " \u00B7 property-fuzz ", decision.cache.propertyFuzz, decision.cache.model ? ` · ${decision.cache.model}` : ""] }))] })] }));
}
function Checklist({ checklist, }) {
    const passed = checklist.items.filter((i) => i.status === "ok").length;
    const total = checklist.items.length;
    const scoreClass = passed === total ? "pass" : "warn";
    return (_jsxs("div", { className: "checklist", children: [_jsxs("div", { className: "check-hd", children: [_jsx("span", { className: "cname", children: checklist.name }), _jsx("span", { className: `cscore ${scoreClass}`, children: checklist.score })] }), _jsx("div", { className: "check-bar", children: checklist.items.map((it, i) => (_jsx("i", { className: it.status }, i))) })] }));
}
/** The ledger summary (Guided-Trust footer + Mission-Control quadrant header). */
export function DecisionLedger({ prov }) {
    return (_jsxs("div", { className: "ledger-foot", children: [_jsxs("span", { children: [_jsx("b", { children: prov.decisions.length }), " decisions"] }), _jsxs("span", { children: [_jsx("b", { children: prov.detCount }), " deterministic"] }), _jsxs("span", { children: [_jsx("b", { children: prov.aiCount }), " AI-cached"] }), _jsxs("span", { children: [_jsx("b", { children: prov.ossCount }), " vetted OSS"] })] }));
}
