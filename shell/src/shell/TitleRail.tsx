/**
 * TitleRail.tsx — run chip, lens switch, split toggle, export, SPECTATOR/REPLAY
 * mode, and STOP. STOP is the only enabled WRITE-path besides scrub (06 §1.3): a
 * control-plane signal to the engine, not an edit. In replay (a finished log) it
 * is disabled — there is nothing live to halt.
 */
import { LensSwitch } from "./LensSwitch";
import type { LensId } from "./lens";
import type { StatusProjection } from "../projections/types";

interface Props {
  status: StatusProjection;
  lens: LensId;
  splitLens: LensId | null;
  live: boolean;
  onSelectLens: (lens: LensId) => void;
  onToggleSplit: () => void;
  onExport: () => void;
  onStop: () => void;
}

export function TitleRail({
  status,
  lens,
  splitLens,
  live,
  onSelectLens,
  onToggleSplit,
  onExport,
  onStop,
}: Props) {
  const halted = status.stopped;
  return (
    <header className="titlerail">
      <div className="traffic">
        <i />
        <i />
        <i />
      </div>
      <div className="brand">
        <span className="mark">R</span>
        <b>RIG App Studio</b>
        <span className="sub">visual shell</span>
      </div>
      <div className="run-chip">
        <span className="k">run</span>
        <span className="v">{status.runId ?? "no run attached"}</span>
        {status.archetype && (
          <>
            <span className="k">archetype</span>
            <span className="v">{status.archetype}</span>
          </>
        )}
      </div>
      <div className="spacer" />

      <LensSwitch active={lens} onSelect={onSelectLens} />

      <button
        className={`split-btn ${splitLens ? "on" : ""}`}
        onClick={onToggleSplit}
        title="View two lenses at once over one shared cursor (D6 dual-pane)"
      >
        {splitLens ? "◧ SPLIT ON" : "◧ SPLIT"}
      </button>

      <button
        className="export-btn"
        onClick={onExport}
        title="Export this run as a sealed, replayable Guided-Trust artifact"
      >
        ⤓ EXPORT
      </button>

      <div className="mode-toggle" title="V1 watches and replays — it does not free-form steer">
        <button className={live ? "on" : ""}>● SPECTATOR</button>
        <button className={!live ? "on" : ""}>↺ REPLAY</button>
      </div>

      <button
        className="stop-btn"
        onClick={onStop}
        disabled={!live || halted}
        title={
          live
            ? "Halt the live engine (control signal, not an edit)"
            : "Replay is read-only — nothing live to halt"
        }
      >
        <span className="sq" /> {halted ? "HALTED" : "STOP RUN"}
      </button>
    </header>
  );
}
