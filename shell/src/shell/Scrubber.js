import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
export function Scrubber({ cursorSeq, maxSeq, playing, live, onSeek, onTogglePlay, }) {
    const ledClass = live ? "a" : cursorSeq >= maxSeq ? "g" : "idle";
    return (_jsxs("div", { className: "scrubber", "aria-label": "Deterministic replay timeline", children: [_jsxs("span", { className: "seg", children: [_jsx("span", { className: `led ${ledClass}` }), live ? "LIVE" : "REPLAY"] }), _jsx("button", { className: "play", onClick: onTogglePlay, "aria-label": playing ? "Pause replay" : "Play replay", title: "Replay the recorded run \u2014 spectator only, no steering", children: playing ? "❚❚" : "▶" }), _jsx("input", { type: "range", min: 0, max: maxSeq, value: cursorSeq, step: 1, "aria-label": "Replay cursor (seq)", onChange: (e) => onSeek(Number(e.target.value)) }), _jsxs("span", { className: "seqlabel", children: ["seq ", cursorSeq, " / ", maxSeq] })] }));
}
