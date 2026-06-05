/**
 * DecisionCard.tsx — THE MOAT rendered (06 §3.D). One card per decision.emit.
 * Origin badge, named source, the "why this way" rationale, named checklist +
 * score, and AI cache provenance — every field from the event, never narrated.
 *
 * Three densities: protagonist (Guided-Trust), right-rail inspector (IDE-Dense),
 * quadrant (Mission-Control). Clicking a card focuses its authored code lines
 * (cross-projection link via decision_id) — preserved across a lens switch.
 */
import type { DecisionView, ProvenanceProjection } from "../projections/types";

const BADGE_LABEL: Record<string, string> = {
  det: "deterministic template",
  ai: "AI-authored · cached",
  oss: "vetted OSS",
};

interface CardProps {
  decision: DecisionView;
  focused?: boolean;
  showQuestion?: boolean;
  onFocus?: (decisionId: string) => void;
}

export function DecisionCard({
  decision,
  focused = false,
  showQuestion = false,
  onFocus,
}: CardProps) {
  return (
    <div
      className={`decision ${decision.kind} ${focused ? "focused" : ""}`}
      onClick={() => onFocus?.(decision.decisionId)}
      role={onFocus ? "button" : undefined}
      tabIndex={onFocus ? 0 : undefined}
      onKeyDown={(e) => {
        if (onFocus && (e.key === "Enter" || e.key === " ")) {
          e.preventDefault();
          onFocus(decision.decisionId);
        }
      }}
    >
      <div className="rail" />
      <div className="body">
        <div className="dec-top">
          <span className="dec-title">
            {showQuestion && decision.question
              ? decision.question
              : decision.tag ?? decision.decisionId}
          </span>
          <span className={`prov-badge ${decision.kind}`}>
            <span className="pb-dot" />
            {BADGE_LABEL[decision.kind] ?? decision.kind}
          </span>
        </div>
        {decision.source && (
          <div className="dec-src">
            source: <b>{decision.source}</b>
          </div>
        )}
        {decision.rationale && (
          <div className="dec-why">
            <span className="em">Why:</span> {decision.rationale}
          </div>
        )}
        {decision.checklist && (
          <Checklist checklist={decision.checklist} />
        )}
        {decision.cache && (
          <div className="dec-cache">
            cache {decision.cache.cacheKey} →{" "}
            {decision.cache.replayed ? "replayed, not re-rolled" : "re-rolled"} ·
            property-fuzz {decision.cache.propertyFuzz}
            {decision.cache.model ? ` · ${decision.cache.model}` : ""}
          </div>
        )}
      </div>
    </div>
  );
}

function Checklist({
  checklist,
}: {
  checklist: NonNullable<DecisionView["checklist"]>;
}) {
  const passed = checklist.items.filter((i) => i.status === "ok").length;
  const total = checklist.items.length;
  const scoreClass = passed === total ? "pass" : "warn";
  return (
    <div className="checklist">
      <div className="check-hd">
        <span className="cname">{checklist.name}</span>
        <span className={`cscore ${scoreClass}`}>{checklist.score}</span>
      </div>
      <div className="check-bar">
        {checklist.items.map((it, i) => (
          <i key={i} className={it.status} />
        ))}
      </div>
    </div>
  );
}

/** The ledger summary (Guided-Trust footer + Mission-Control quadrant header). */
export function DecisionLedger({ prov }: { prov: ProvenanceProjection }) {
  return (
    <div className="ledger-foot">
      <span>
        <b>{prov.decisions.length}</b> decisions
      </span>
      <span>
        <b>{prov.detCount}</b> deterministic
      </span>
      <span>
        <b>{prov.aiCount}</b> AI-cached
      </span>
      <span>
        <b>{prov.ossCount}</b> vetted OSS
      </span>
    </div>
  );
}
