import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
/**
 * App.tsx — the shell's root. Owns the small spectator-state:
 *   - the loaded event log (one source of truth)
 *   - cursorSeq (THE replay coordinate — shared by every lens + the split)
 *   - lens / splitLens (pure view parameters)
 *   - focusDecisionId (cross-projection link, preserved across lens switch)
 *   - live / playing (replay transport)
 *
 * The ProjectionState is `fold(events, cursorSeq)` memoized on JUST those two —
 * so switching lens, toggling split, or focusing a decision NEVER re-folds. That
 * is lens-purity by construction (06 §3.0). V1 = spectator + deterministic
 * replay: STOP, scrub, play/pause, lens-switch, split, export — nothing mutates
 * the run.
 */
import { useEffect, useMemo, useRef, useState } from "react";
import { loadLogFromUrl, maxSeq as computeMaxSeq } from "./log/reader";
import { fold } from "./projections/fold";
import { LensView } from "./shell/LensView";
import { SplitView } from "./shell/SplitView";
import { TitleRail } from "./shell/TitleRail";
import { Scrubber } from "./shell/Scrubber";
import { buildGuidedTrustExport, downloadExport, } from "./export/guidedTrustExport";
import { SentinelPane } from "./panes/SentinelPane";
const SAMPLE_RUN_URL = "./sample-run.jsonl";
/** Replay advances one seq per tick; ~140ms feels like a live build streaming. */
const PLAY_INTERVAL_MS = 140;
export function App() {
    const [events, setEvents] = useState([]);
    const [raw, setRaw] = useState("");
    const [loadError, setLoadError] = useState(null);
    const [cursorSeq, setCursorSeq] = useState(0);
    const [lens, setLens] = useState("mission");
    const [splitLens, setSplitLens] = useState(null);
    const [focusDecisionId, setFocusDecisionId] = useState(null);
    const [playing, setPlaying] = useState(false);
    const [stopped, setStopped] = useState(false);
    const maxSeq = useMemo(() => computeMaxSeq(events), [events]);
    // Load the recorded run once. The shell renders NOTHING until attached to a
    // log; an absent log is an honest "no run", never a fake render.
    useEffect(() => {
        let cancelled = false;
        loadLogFromUrl(SAMPLE_RUN_URL)
            .then(({ events: evs, raw: rawText }) => {
            if (cancelled)
                return;
            setEvents(evs);
            setRaw(rawText);
            setCursorSeq(computeMaxSeq(evs)); // open at the end of the recorded run
        })
            .catch((err) => {
            if (!cancelled)
                setLoadError(err.message);
        });
        return () => {
            cancelled = true;
        };
    }, []);
    // Replay transport: advance the cursor while playing. Pure cursor movement —
    // it re-reads nothing and changes nothing on disk.
    const timer = useRef(null);
    useEffect(() => {
        if (!playing)
            return;
        timer.current = window.setInterval(() => {
            setCursorSeq((s) => {
                if (s >= maxSeq) {
                    setPlaying(false);
                    return s;
                }
                return s + 1;
            });
        }, PLAY_INTERVAL_MS);
        return () => {
            if (timer.current !== null)
                window.clearInterval(timer.current);
        };
    }, [playing, maxSeq]);
    // THE fold — memoized on (events, cursorSeq) ONLY. Lens/split/focus are not
    // inputs, so changing them is a pure re-render of the same state.
    const state = useMemo(() => fold(events, cursorSeq), [events, cursorSeq]);
    // "live" = the cursor sits at the head of a run that is not yet sealed/halted.
    const live = !state.status.sealed && !stopped && cursorSeq >= maxSeq;
    const onStop = () => {
        setStopped(true);
        setPlaying(false);
    };
    const onExport = () => {
        downloadExport(buildGuidedTrustExport(raw, events));
    };
    const onToggleSplit = () => {
        setSplitLens((cur) => {
            if (cur)
                return null;
            // default the second pane to a different lens than the active one
            const other = lens === "ide" ? "guided" : "ide";
            return other === lens ? "mission" : other;
        });
    };
    if (loadError) {
        return (_jsx("div", { className: "app", "data-lens": "mission", children: _jsxs("div", { className: "no-run", children: ["no run attached \u2014 ", loadError, _jsx("br", {}), "(drop an events.jsonl, or ship a recorded run at public/sample-run.jsonl)"] }) }));
    }
    if (events.length === 0) {
        return (_jsx("div", { className: "app", "data-lens": "mission", children: _jsx("div", { className: "no-run", children: "attaching to event log\u2026" }) }));
    }
    return (_jsxs("div", { className: `app ${splitLens ? "split" : ""}`, "data-lens": lens, children: [_jsx(TitleRail, { status: state.status, lens: lens, splitLens: splitLens, live: live, onSelectLens: setLens, onToggleSplit: onToggleSplit, onExport: onExport, onStop: onStop }), _jsx(Scrubber, { cursorSeq: cursorSeq, maxSeq: maxSeq, playing: playing, live: live, onSeek: (s) => {
                    setCursorSeq(s);
                    setPlaying(false);
                }, onTogglePlay: () => setPlaying((p) => !p) }), _jsxs("div", { className: "lens-stage", children: [splitLens ? (_jsx(SplitView, { left: lens, right: splitLens, state: state, focusDecisionId: focusDecisionId, onFocusDecision: setFocusDecisionId })) : (_jsx(LensView, { lens: lens, state: state, focusDecisionId: focusDecisionId, onFocusDecision: setFocusDecisionId })), _jsx(SentinelPane, {})] })] }));
}
