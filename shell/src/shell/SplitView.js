import { jsx as _jsx, Fragment as _Fragment, jsxs as _jsxs } from "react/jsx-runtime";
import { LensView } from "./LensView";
export function SplitView({ left, right, state, focusDecisionId, onFocusDecision, }) {
    return (_jsxs(_Fragment, { children: [_jsx(LensView, { lens: left, state: state, focusDecisionId: focusDecisionId, onFocusDecision: onFocusDecision }), _jsx(LensView, { lens: right, state: state, focusDecisionId: focusDecisionId, onFocusDecision: onFocusDecision })] }));
}
