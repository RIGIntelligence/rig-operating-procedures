/**
 * MissionControl.tsx — the whole-process lens (06 §3.2). Dark instrument panel,
 * 2×2 grid, step-graph as centerpiece. The comprehension lens: breadth over
 * depth — graph + code + provenance + proof all visible at once.
 */
import type { ProjectionState } from "../projections/types";
import { StepGraph } from "../panes/StepGraph";
import { CodeView } from "../panes/CodeView";
import { DecisionCard } from "../panes/DecisionCard";
import { ProofGate } from "../panes/ProofGate";
import { StatusStrip } from "../panes/StatusStrip";

interface Props {
  state: ProjectionState;
  focusDecisionId: string | null;
  onFocusDecision: (id: string) => void;
}

export function MissionControl({
  state,
  focusDecisionId,
  onFocusDecision,
}: Props) {
  return (
    <div className="lens" data-lens="mission">
      <StatusStrip status={state.status} />
      <div className="mission-grid">
        <section className="pane" style={{ gridRow: 1, gridColumn: 1 }}>
          <div className="pane-hd">
            <h2>Build Pipeline</h2>
            <span className="meta">AG-UI lifecycle · time-travel</span>
            <span className="spacer" />
            <span className="tag">deterministic graph</span>
          </div>
          <div className="pane-body">
            <StepGraph graph={state.graph} density="full" />
          </div>
        </section>

        <section className="pane" style={{ gridRow: 1, gridColumn: 2 }}>
          <div className="pane-hd">
            <h2>Streaming Code</h2>
            <span className="spacer" />
            <span className="tag">hash · disk-anchored</span>
          </div>
          <div className="pane-body">
            <CodeView
              code={state.code}
              focusDecisionId={focusDecisionId}
              showTabs
            />
          </div>
        </section>

        <section className="pane" style={{ gridRow: 2, gridColumn: 1 }}>
          <div className="pane-hd">
            <h2>Decision Provenance</h2>
            <span className="meta">PROV-O · every decision sourced</span>
            <span className="spacer" />
            <span className="tag">{state.provenance.decisions.length} decisions</span>
          </div>
          <div className="pane-body">
            <div className="decisions">
              {state.provenance.decisions.map((d) => (
                <DecisionCard
                  key={d.decisionId}
                  decision={d}
                  focused={d.decisionId === focusDecisionId}
                  onFocus={onFocusDecision}
                />
              ))}
            </div>
          </div>
        </section>

        <section className="pane" style={{ gridRow: 2, gridColumn: 2 }}>
          <div className="pane-hd">
            <h2>ProofPacket Gate</h2>
            <span className="spacer" />
            <span className="tag">hard AND · exit-code bound</span>
          </div>
          <div className="pane-body">
            <ProofGate proof={state.proof} />
          </div>
        </section>
      </div>
    </div>
  );
}
