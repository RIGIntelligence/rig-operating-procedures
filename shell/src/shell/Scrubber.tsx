/**
 * Scrubber.tsx — the deterministic-replay timeline (06 §5). Moves the render
 * cursor (`seq`) over an already-recorded log; changes NOTHING. Play/pause steps
 * the cursor forward in time. This is the ONLY run-navigation affordance besides
 * STOP (which is a control signal, not an edit). No free-form steering exists.
 */
interface Props {
  cursorSeq: number;
  maxSeq: number;
  playing: boolean;
  live: boolean;
  onSeek: (seq: number) => void;
  onTogglePlay: () => void;
}

export function Scrubber({
  cursorSeq,
  maxSeq,
  playing,
  live,
  onSeek,
  onTogglePlay,
}: Props) {
  const ledClass = live ? "a" : cursorSeq >= maxSeq ? "g" : "idle";
  return (
    <div className="scrubber" aria-label="Deterministic replay timeline">
      <span className="seg">
        <span className={`led ${ledClass}`} />
        {live ? "LIVE" : "REPLAY"}
      </span>
      <button
        className="play"
        onClick={onTogglePlay}
        aria-label={playing ? "Pause replay" : "Play replay"}
        title="Replay the recorded run — spectator only, no steering"
      >
        {playing ? "❚❚" : "▶"}
      </button>
      <input
        type="range"
        min={0}
        max={maxSeq}
        value={cursorSeq}
        step={1}
        aria-label="Replay cursor (seq)"
        onChange={(e) => onSeek(Number(e.target.value))}
      />
      <span className="seqlabel">
        seq {cursorSeq} / {maxSeq}
      </span>
    </div>
  );
}
