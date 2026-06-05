/**
 * StatusStrip.tsx — the `status` projection rendered (06 §3.E). run.* telemetry.
 * Every number traces to an event field — det%, AI slots, cache hit-rate, cost.
 */
import type { StatusProjection } from "../projections/types";

export function StatusStrip({ status }: { status: StatusProjection }) {
  const ledClass = status.stopped
    ? "idle"
    : status.sealed
      ? "g"
      : "a";
  const stateClass = status.sealed ? "g" : status.stopped ? "" : "a";
  return (
    <div className="statusstrip">
      <div className="stat">
        <span className={`led ${ledClass}`} />
        <span className="lbl">STATE</span>
        <span className={`val ${stateClass}`}>{status.status}</span>
      </div>
      <div className="stat">
        <span className="lbl">NODE</span>
        <span className="val">{status.currentNode ?? "—"}</span>
      </div>
      <div className="stat">
        <span className="lbl">DETERMINISTIC</span>
        <span className="val g">
          {status.deterministicPct !== null
            ? `${status.deterministicPct}%`
            : "—"}
        </span>
      </div>
      <div className="stat">
        <span className="lbl">AI SLOTS</span>
        <span className="val">{status.aiSlotsFilled} filled</span>
      </div>
      <div className="stat">
        <span className="lbl">CACHE</span>
        <span className="val g">
          {status.cacheTotal > 0
            ? `HIT ${status.cacheHits}/${status.cacheTotal}`
            : "—"}
        </span>
      </div>
      <div className="stat">
        <span className="lbl">TOKENS</span>
        <span className="val">{status.tokens}</span>
      </div>
    </div>
  );
}
