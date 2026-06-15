import { jsx as _jsx } from "react/jsx-runtime";
/**
 * LensSwitch.tsx — the flip-switch (06 §3.0). Selecting a lens re-folds the
 * current seq through that lens. State (cursorSeq, live/replay, decision focus)
 * is preserved across the switch — it is a parameter of the pure renderer, not
 * of any lens. Switching lens is a no-op against the engine (pure frontend).
 */
import { LENS_ORDER, LENS_LABEL } from "./lens";
export function LensSwitch({ active, onSelect }) {
    return (_jsx("div", { className: "lens-switch", role: "tablist", "aria-label": "Role lens", children: LENS_ORDER.map((id) => (_jsx("button", { role: "tab", "aria-selected": id === active, className: id === active ? "on" : "", onClick: () => onSelect(id), children: LENS_LABEL[id] }, id))) }));
}
