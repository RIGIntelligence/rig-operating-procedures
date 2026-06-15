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
import type { RigEvent } from "./log/types";
import { fold } from "./projections/fold";
import { LensView } from "./shell/LensView";
import { SplitView } from "./shell/SplitView";
import { TitleRail } from "./shell/TitleRail";
import { Scrubber } from "./shell/Scrubber";
import type { LensId } from "./shell/lens";
import {
  buildGuidedTrustExport,
  downloadExport,
} from "./export/guidedTrustExport";
import { SentinelPane } from "./panes/SentinelPane";

const SAMPLE_RUN_URL = "./sample-run.jsonl";
/** Replay advances one seq per tick; ~140ms feels like a live build streaming. */
const PLAY_INTERVAL_MS = 140;

export function App() {
  const [events, setEvents] = useState<RigEvent[]>([]);
  const [raw, setRaw] = useState<string>("");
  const [loadError, setLoadError] = useState<string | null>(null);
  const [cursorSeq, setCursorSeq] = useState(0);
  const [lens, setLens] = useState<LensId>("mission");
  const [splitLens, setSplitLens] = useState<LensId | null>(null);
  const [focusDecisionId, setFocusDecisionId] = useState<string | null>(null);
  const [playing, setPlaying] = useState(false);
  const [stopped, setStopped] = useState(false);

  const maxSeq = useMemo(() => computeMaxSeq(events), [events]);

  // Load the recorded run once. The shell renders NOTHING until attached to a
  // log; an absent log is an honest "no run", never a fake render.
  useEffect(() => {
    let cancelled = false;
    loadLogFromUrl(SAMPLE_RUN_URL)
      .then(({ events: evs, raw: rawText }) => {
        if (cancelled) return;
        setEvents(evs);
        setRaw(rawText);
        setCursorSeq(computeMaxSeq(evs)); // open at the end of the recorded run
      })
      .catch((err: Error) => {
        if (!cancelled) setLoadError(err.message);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  // Replay transport: advance the cursor while playing. Pure cursor movement —
  // it re-reads nothing and changes nothing on disk.
  const timer = useRef<number | null>(null);
  useEffect(() => {
    if (!playing) return;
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
      if (timer.current !== null) window.clearInterval(timer.current);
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
      if (cur) return null;
      // default the second pane to a different lens than the active one
      const other: LensId = lens === "ide" ? "guided" : "ide";
      return other === lens ? "mission" : other;
    });
  };

  if (loadError) {
    return (
      <div className="app" data-lens="mission">
        <div className="no-run">
          no run attached — {loadError}
          <br />
          (drop an events.jsonl, or ship a recorded run at public/sample-run.jsonl)
        </div>
      </div>
    );
  }

  if (events.length === 0) {
    return (
      <div className="app" data-lens="mission">
        <div className="no-run">attaching to event log…</div>
      </div>
    );
  }

  return (
    <div className={`app ${splitLens ? "split" : ""}`} data-lens={lens}>
      <TitleRail
        status={state.status}
        lens={lens}
        splitLens={splitLens}
        live={live}
        onSelectLens={setLens}
        onToggleSplit={onToggleSplit}
        onExport={onExport}
        onStop={onStop}
      />
      <Scrubber
        cursorSeq={cursorSeq}
        maxSeq={maxSeq}
        playing={playing}
        live={live}
        onSeek={(s) => {
          setCursorSeq(s);
          setPlaying(false);
        }}
        onTogglePlay={() => setPlaying((p) => !p)}
      />
      <div className="lens-stage">
        {splitLens ? (
          <SplitView
            left={lens}
            right={splitLens}
            state={state}
            focusDecisionId={focusDecisionId}
            onFocusDecision={setFocusDecisionId}
          />
        ) : (
          <LensView
            lens={lens}
            state={state}
            focusDecisionId={focusDecisionId}
            onFocusDecision={setFocusDecisionId}
          />
        )}
        {/* Sentinel — a separate LIVE QA feed (Supabase), not part of the
            replayed event log. Reads its own source; degrades to a
            "not connected" empty state when the backend isn't configured. */}
        <SentinelPane />
      </div>
    </div>
  );
}
