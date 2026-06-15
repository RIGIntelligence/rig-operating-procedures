import { jsx as _jsx } from "react/jsx-runtime";
import { GuidedTrust } from "../lenses/GuidedTrust";
import { MissionControl } from "../lenses/MissionControl";
import { IdeDense } from "../lenses/IdeDense";
export function LensView({ lens, state, focusDecisionId, onFocusDecision, }) {
    const shared = { state, focusDecisionId, onFocusDecision };
    switch (lens) {
        case "guided":
            return _jsx(GuidedTrust, { ...shared });
        case "mission":
            return _jsx(MissionControl, { ...shared });
        case "ide":
            return _jsx(IdeDense, { ...shared });
        default: {
            // exhaustiveness guard — an unhandled lens is a hard bug, not a blank pane.
            const _never = lens;
            throw new Error(`unknown lens: ${String(_never)}`);
        }
    }
}
